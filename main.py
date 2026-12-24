import flet as ft
import os


DENSITY = 0.789
LIFE_FACTOR = 0.0002
KCAL_PER_GRAM = 7
ELIMINATION_RATE = 0.15

DRINKS = [
    {"id": "beer", "name": "Пиво", "icon": "🍺", "abv": 5, "defaultVolume": 500},
    {"id": "wine", "name": "Вино", "icon": "🍷", "abv": 12, "defaultVolume": 150},
    {"id": "strong", "name": "Крепкое", "icon": "🥃", "abv": 40, "defaultVolume": 50},
    {"id": "cocktail", "name": "Коктейль", "icon": "🍸", "abv": 15, "defaultVolume": 250},
]


def get_drink(drink_id):
    for d in DRINKS:
        if d["id"] == drink_id:
            return d
    return DRINKS[0]


def alcohol_grams(drink, volume):
    return volume * (drink["abv"] / 100) * DENSITY


def life_years(grams):
    return grams * LIFE_FACTOR


def main(page: ft.Page):
    page.title = "АлкоТрекер"
    page.bgcolor = "#0e1116"
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.DARK

    gender = ft.Dropdown(
        label="Пол",
        options=[ft.dropdown.Option("male", "Мужской"), ft.dropdown.Option("female", "Женский")],
        value="male", color="white", border_color="#30363d",
    )
    age = ft.TextField(label="Возраст", value="20", color="white", border_color="#30363d")
    weight = ft.TextField(label="Вес (кг)", value="70", color="white", border_color="#30363d")
    height = ft.TextField(label="Рост (см)", value="175", color="white", border_color="#30363d")
    body_type = ft.Dropdown(
        label="Телосложение",
        options=[
            ft.dropdown.Option("asthenic", "Астеник"),
            ft.dropdown.Option("normosthenic", "Нормостеник"),
            ft.dropdown.Option("hypersthenic", "Гиперстеник"),
        ],
        value="normosthenic", color="white", border_color="#30363d",
    )
    hours = ft.TextField(label="Часов прошло", value="1", color="white", border_color="#30363d")

    bmi_text = ft.Text("ИМТ: —", color="#8b949e", size=14)

    def update_bmi(e=None):
        try:
            w = float(weight.value)
            h = float(height.value) / 100
            v = w / (h * h)
            if v < 18.5:
                cat = "недостаточный вес"
            elif v < 25:
                cat = "норма"
            elif v < 30:
                cat = "избыточный вес"
            else:
                cat = "ожирение"
            bmi_text.value = f"ИМТ: {v:.1f} — {cat}"
        except (ValueError, ZeroDivisionError):
            bmi_text.value = "ИМТ: —"
        page.update()

    weight.on_change = update_bmi
    height.on_change = update_bmi

    check_liver = ft.Checkbox(label="Болезни печени", value=False, label_style=ft.TextStyle(color="white"))
    check_heart = ft.Checkbox(label="Болезни сердца", value=False, label_style=ft.TextStyle(color="white"))
    check_stomach = ft.Checkbox(label="Болезни ЖКТ", value=False, label_style=ft.TextStyle(color="white"))

    selected_drink_id = DRINKS[0]["id"]
    volume = ft.TextField(label="Объём (мл)", value=str(DRINKS[0]["defaultVolume"]),
                          color="white", border_color="#30363d", width=140)
    estimate_text = ft.Text("", color="#93736d", size=12)

    def update_estimate():
        d = get_drink(selected_drink_id)
        try:
            v = float(volume.value or 0)
        except ValueError:
            v = 0
        g = alcohol_grams(d, v)
        estimate_text.value = f"≈ {g:.1f} г спирта · {g * KCAL_PER_GRAM:.0f} ккал · −{life_years(g):.2f} лет условно"
        page.update()

    drink_buttons = ft.Row(spacing=8, wrap=True)

    def make_drink_button(d):
        def on_click(e):
            nonlocal selected_drink_id
            selected_drink_id = d["id"]
            volume.value = str(d["defaultVolume"])
            rebuild_buttons()
            update_estimate()

        return ft.Button(
            content=ft.Column([
                ft.Text(d["icon"], size=22),
                ft.Text(d["name"], size=11, color="white", weight=ft.FontWeight.BOLD),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
            on_click=on_click,
            bgcolor="#161b22",
            color="white",
            width=85,
            height=75,
        )

    def rebuild_buttons():
        drink_buttons.controls.clear()
        for d in DRINKS:
            b = make_drink_button(d)
            if d["id"] == selected_drink_id:
                b.bgcolor = "#2a1b18"
            drink_buttons.controls.append(b)
        page.update()

    volume.on_change = update_estimate

    records = []
    records_column = ft.Column(spacing=8)

    def render_records():
        records_column.controls.clear()
        if not records:
            records_column.controls.append(
                ft.Text("Записей пока нет. Добавь напиток.", color="#9ba7b6", size=12)
            )
        else:
            for idx, r in enumerate(records):
                d = get_drink(r["drinkId"])
                g = alcohol_grams(d, r["volume"])

                def make_delete(i):
                    def on_del(e):
                        records.pop(i)
                        render_records()
                        update_results()
                    return on_del

                records_column.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Text(d["icon"], size=20),
                            ft.Column([
                                ft.Text(f"{d['name']} · {r['volume']} мл", color="white", size=13,
                                        weight=ft.FontWeight.BOLD),
                                ft.Text(f"{g:.1f} г спирта · −{life_years(g):.2f} лет", color="#98a4b2", size=10),
                            ], spacing=2, expand=True),
                            ft.Button(content=ft.Text("×"), on_click=make_delete(idx),
                                      bgcolor="#2d1517", color="#f85149", width=36, height=36),
                        ]),
                        bgcolor="#161b22", padding=10, border_radius=10,
                    )
                )
        page.update()

    def add_record(e):
        try:
            v = float(volume.value or 0)
        except ValueError:
            v = 0
        if v <= 0:
            return
        records.append({"drinkId": selected_drink_id, "volume": v})
        render_records()

    results_block = ft.Column(spacing=10, visible=False)
    bar_controls = {}

    def make_bar(key, label, color):
        fill = ft.Container(width=0, height=10, bgcolor=color, border_radius=5,
                            animate=ft.Animation(800, ft.AnimationCurve.EASE_OUT))
        bar_controls[key] = fill
        return ft.Column([
            ft.Row([
                ft.Text(label, color="white", size=14),
                ft.Text("0/100", color=color, size=14, weight=ft.FontWeight.BOLD, key=f"{key}_val"),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(
                content=fill,
                bgcolor="#21262d", height=10, border_radius=5, width=200,
            ),
        ])

    def update_results():
        total_g = sum(alcohol_grams(get_drink(r["drinkId"]), r["volume"]) for r in records)
        years = life_years(total_g)
        kcal = total_g * KCAL_PER_GRAM

        try:
            w = float(weight.value or 70)
            h = float(hours.value or 0)
            r_coef = 0.68 if gender.value == "male" else 0.55
            if int(float(age.value or 20)) > 50:
                r_coef -= 0.02
            if body_type.value == "asthenic":
                r_coef -= 0.03
            if body_type.value == "hypersthenic":
                r_coef += 0.03
            peak = total_g / (w * r_coef)
            bac = max(0, peak - ELIMINATION_RATE * h)
        except ValueError:
            peak = 0
            bac = 0

        base = min(100, total_g / 2)
        liver = min(100, base * (1.6 if check_liver.value else 1))
        stomach = min(100, base * 0.7 * (1.4 if check_stomach.value else 1))
        brain = min(100, peak * 25)
        heart = min(100, peak * 15 * (1.3 if check_heart.value else 1))

        results_block.controls.clear()
        results_block.controls.extend([
            ft.Text(f"−{years:.2f} лет условно", size=28, color="white", weight=ft.FontWeight.BOLD),
            ft.Text(f"Порций: {len(records)} · Спирт: {total_g:.1f} г · Калории: {kcal:.0f} ккал",
                    color="#58a6ff", size=13),
            ft.Text(f"Пик промилле: {peak:.2f} ‰ · Сейчас: {bac:.2f} ‰ · Выветрится: {(bac / ELIMINATION_RATE):.1f} ч",
                    color="#58a6ff", size=13),
            ft.Divider(color="#30363d"),
            make_bar("liver", "Печень", "#f85149"),
            make_bar("brain", "Мозг", "#d29922"),
            make_bar("stomach", "ЖКТ", "#3fb950"),
            make_bar("heart", "Сердце", "#58a6ff"),
            ft.Container(
                content=ft.Text(f"Сокращённые минуты жизни: {(total_g / 14) * 30:.0f} мин",
                                color="white", size=16, weight=ft.FontWeight.BOLD),
                bgcolor="#2d1517", padding=12, border_radius=10,
            ),
        ])

        def set_bar(key, val):
            fill = bar_controls[key]
            fill.width = max(0, val * 2)
            results_block.controls[4 + list(bar_controls.keys()).index(key)].controls[0].controls[1].value = f"{val:.0f}/100"

        set_bar("liver", liver)
        set_bar("brain", brain)
        set_bar("stomach", stomach)
        set_bar("heart", heart)
        results_block.visible = True
        page.update()

    add_btn = ft.Button(content=ft.Text("+ Добавить напиток"), on_click=add_record,
                        bgcolor="#ef7c62", color="white")
    calc_btn = ft.Button(content=ft.Text("Рассчитать вред"), on_click=lambda e: update_results(),
                         bgcolor="#58a6ff", color="black")

    rebuild_buttons()
    update_estimate()
    render_records()

    page.add(
        ft.Text("АлкоТрекер", size=32, weight=ft.FontWeight.BOLD, color="white"),
        ft.Text("осознанный контроль", size=12, color="#8b949e"),
        ft.Divider(color="#30363d"),
        ft.Text("Профиль", size=20, color="white", weight=ft.FontWeight.BOLD),
        gender, age, weight, height, bmi_text, body_type, hours,
        ft.Text("Хронические заболевания:", size=16, color="white"),
        check_liver, check_heart, check_stomach,
        ft.Divider(color="#30363d"),
        ft.Text("Что пил?", size=20, color="white", weight=ft.FontWeight.BOLD),
        drink_buttons,
        volume,
        estimate_text,
        add_btn,
        records_column,
        ft.Divider(color="#30363d"),
        calc_btn,
        results_block,
        ft.Text("Внимание: это учебный проект. Расчёты приблизительны.", size=12, color="#f85149", italic=True),
    )


ft.run(main, view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=8550)