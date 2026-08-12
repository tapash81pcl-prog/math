from datetime import datetime
import os
import random
import sqlite3
import time
import flet as ft


def is_prime_num(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def random_prime(low, high):
    while True:
        candidate = random.randint(low, high)
        if is_prime_num(candidate):
            return candidate


def get_factors(n):
    factors = []
    i = 1
    while i * i <= n:
        if n % i == 0:
            factors.append(i)
            if i != n // i:
                factors.append(n // i)
        i += 1
    return sorted(factors)


def random_composite(low, high, max_factors=8):
    while True:
        candidate = random.randint(low, high)
        if is_prime_num(candidate) or candidate < 4:
            continue
        factors = get_factors(candidate)
        if 2 <= len(factors) <= max_factors:
            return candidate, factors


def get_db_path():
    return "math_practice.db"


def init_db():
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            mode TEXT,
            question TEXT,
            user_ans TEXT,
            correct_ans TEXT,
            status TEXT,
            time REAL,
            comment TEXT
        )
    """
    )
    conn.commit()
    conn.close()


def save_to_db(record):
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO history (date, mode, question, user_ans, correct_ans, status, time, comment)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            record["date"],
            record["mode"],
            record["question"],
            record["user_ans"],
            record["correct_ans"],
            record["status"],
            record["time"],
            record["comment"],
        ),
    )
    conn.commit()
    conn.close()


def fetch_from_db():
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute(
        "SELECT date, mode, question, user_ans, correct_ans, status, time, comment FROM history ORDER BY id DESC"
    )
    rows = cursor.fetchall()
    conn.close()

    history_list = []
    for row in rows:
        history_list.append(
            {
                "date": row[0],
                "mode": row[1],
                "question": row[2],
                "user_ans": row[3],
                "correct_ans": row[4],
                "status": row[5],
                "time": row[6],
                "comment": row[7],
            }
        )
    return history_list


def clear_db():
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history")
    conn.commit()
    conn.close()


def main(page: ft.Page):
    init_db()
    page.title = "Iham's Math"
    page.window.icon = "icon.png"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.bgcolor = "#FFFFFF"

    def bg_wrap(content):
        """Wrap page content in a clean white background."""
        return ft.Container(
            content=content,
            expand=True,
            alignment=ft.Alignment(0, 0),
            bgcolor="#FFFFFF",
        )

    def bold_button(text, on_click, width=260, height=50, bgcolor="#FF6A00", color="#FFFFFF", outlined=False):
        text_ctrl = ft.Text(text, weight=ft.FontWeight.BOLD, size=17, color=color)
        if outlined:
            return ft.OutlinedButton(
                content=text_ctrl,
                on_click=on_click,
                width=width,
                height=height,
                style=ft.ButtonStyle(
                    side=ft.BorderSide(2, color),
                    shape=ft.RoundedRectangleBorder(radius=12),
                ),
            )
        return ft.Button(
            content=text_ctrl,
            on_click=on_click,
            width=width,
            height=height,
            style=ft.ButtonStyle(
                bgcolor=bgcolor,
                shape=ft.RoundedRectangleBorder(radius=12),
                elevation=6,
            ),
        )

    state = {
        "mode": None,
        "num1": 0,
        "num2": 0,
        "correct_quotient": 0,
        "correct_remainder": 0,
        "correct_answer": 0,
        "score": 0,
        "start_time": 0,
        "streak": 0,
        "total_time": 0.0,
        "attempts": 0,
        "is_prime": False,
        "prime_divisor": 0,
        "prime_remainder": 0,
        "factors": [],
    }

    def generate_problem():
        if state["mode"] == "multiplication":
            state["num1"] = random.randint(1000, 99999)
            digit_choice = random.choice([2, 3])
            if digit_choice == 2:
                state["num2"] = random.randint(10, 99)
            else:
                state["num2"] = random.randint(100, 999)

            state["correct_answer"] = state["num1"] * state["num2"]
        elif state["mode"] == "division":
            state["num2"] = random.randint(2, 99)
            state["num1"] = random.randint(100, 99999)
            state["correct_quotient"] = state["num1"] // state["num2"]
            state["correct_remainder"] = state["num1"] % state["num2"]
        elif state["mode"] == "prime":
            if random.choice([True, False]):
                num = random_prime(11, 9973)
                if num % 3 == 0:
                    divisor = 7
                else:
                    divisor = 3
                state["num1"] = num
                state["is_prime"] = True
                state["prime_divisor"] = divisor
                state["prime_remainder"] = num % divisor
            else:
                num, factors = random_composite(4, 9999)
                state["num1"] = num
                state["is_prime"] = False
                state["factors"] = factors

    def mode_tile(icon, label, on_click, bgcolor, text_color):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Icon(icon, size=32, color=text_color),
                    ft.Container(height=6),
                    ft.Text(label, weight=ft.FontWeight.BOLD, size=15, color=text_color),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
            ),
            width=120,
            height=110,
            bgcolor=bgcolor,
            border_radius=16,
            alignment=ft.Alignment(0, 0),
            on_click=on_click,
            ink=True,
        )

    def show_home(e=None):
        state["mode"] = None
        state["score"] = 0
        state["streak"] = 0
        state["total_time"] = 0.0
        state["attempts"] = 0
        page.clean()

        header = ft.Container(
            content=ft.Column(
                [
                    ft.Icon(ft.Icons.CALCULATE, size=56, color="#7B2FF7"),
                    ft.Text(
                        "Iham's Math",
                        size=30,
                        weight=ft.FontWeight.BOLD,
                        color="#1A237E",
                    ),

                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding(20, 50, 20, 10),
        )

        tile_mul = mode_tile(
            ft.Icons.CLOSE, "Multiplication",
            lambda _: start_practice("multiplication"),
            bgcolor="#00E676", text_color="#00381A",
        )
        tile_div = mode_tile(
            ft.Icons.PERCENT, "Division",
            lambda _: start_practice("division"),
            bgcolor="#40C4FF", text_color="#00263B",
        )
        tile_prime = mode_tile(
            ft.Icons.NUMBERS, "Prime Number",
            lambda _: start_practice("prime"),
            bgcolor="#FFAB40", text_color="#4A2600",
        )

        tile_row1 = ft.Row(
            [tile_mul, tile_div],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=16,
        )
        tile_row2 = ft.Row(
            [tile_prime],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=16,
        )

        btn_report = bold_button("View Performance Report", lambda _: show_report(), bgcolor="#7B2FF7", color="#FFFFFF")

        page.add(
            bg_wrap(
                ft.Column(
                    [header, tile_row1, tile_row2, btn_report],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=20,
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                )
            )
        )
        page.update()

    def start_practice(mode):
        state["mode"] = mode
        generate_problem()
        show_quiz_screen()

    def show_quiz_screen():
        page.clean()
        state["start_time"] = time.time()

        if state["mode"] == "prime":
            q_str = str(state["num1"])
            question_display = q_str
            question_subtitle = "Prime naki na, select korun"
        else:
            op_symbol = "×" if state["mode"] == "multiplication" else "÷"
            q_str = f"{state['num1']} {op_symbol} {state['num2']}"
            question_display = f"{q_str} = ?"
            question_subtitle = None

        card_children = [
            ft.Text(
                question_display,
                size=34,
                weight=ft.FontWeight.BOLD,
                color="#FFFFFF",
                text_align=ft.TextAlign.CENTER,
            ),
        ]
        if question_subtitle:
            card_children.append(
                ft.Text(
                    question_subtitle,
                    size=13,
                    weight=ft.FontWeight.BOLD,
                    color="#FFFFFF",
                    text_align=ft.TextAlign.CENTER,
                )
            )

        question_card = ft.Card(
            content=ft.Container(
                content=ft.Column(
                    card_children,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=5,
                ),
                padding=20,
                alignment=ft.Alignment(0, 0),
                bgcolor="#F107A3",
                border_radius=14,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment(-1, -1),
                    end=ft.Alignment(1, 1),
                    colors=["#F107A3", "#7B2FF7"],
                ),
            ),
            elevation=8,
        )

        if state["mode"] == "division":
            quotient_input = ft.TextField(
                label="Vagfol (Quotient)",
                keyboard_type=ft.KeyboardType.NUMBER,
                width=240,
                text_align=ft.TextAlign.CENTER,
                text_size=18,
                text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#1A237E"),
                label_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#7B2FF7"),
                border_radius=10,
                border_color="#B39DDB",
                focused_border_color="#00C853",
                bgcolor="#FFFFFF",
            )
            remainder_input = ft.TextField(
                label="Vagsesh (Remainder)",
                keyboard_type=ft.KeyboardType.NUMBER,
                width=240,
                text_align=ft.TextAlign.CENTER,
                text_size=18,
                text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#1A237E"),
                label_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#7B2FF7"),
                border_radius=10,
                border_color="#B39DDB",
                focused_border_color="#00C853",
                bgcolor="#FFFFFF",
            )
            input_controls = [quotient_input, remainder_input]
        elif state["mode"] == "prime":
            prime_status_group = ft.RadioGroup(
                content=ft.Row(
                    [
                        ft.Radio(value="prime", label="Prime"),
                        ft.Radio(value="not_prime", label="Not Prime"),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                )
            )

            remainder_input = ft.TextField(
                label="Vagsesh Koto?",
                keyboard_type=ft.KeyboardType.NUMBER,
                width=260,
                text_align=ft.TextAlign.CENTER,
                text_size=18,
                text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#1A237E"),
                label_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#7B2FF7"),
                border_radius=10,
                border_color="#B39DDB",
                focused_border_color="#00C853",
                bgcolor="#FFFFFF",
            )
            remainder_box = ft.Container(content=remainder_input, visible=False)

            factor_inputs = [
                ft.TextField(
                    label=f"F{i + 1}",
                    keyboard_type=ft.KeyboardType.NUMBER,
                    width=60,
                    content_padding=ft.Padding(4, 8, 4, 8),
                    text_align=ft.TextAlign.CENTER,
                    text_size=14,
                    text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#1A237E"),
                    label_style=ft.TextStyle(weight=ft.FontWeight.BOLD, size=11, color="#7B2FF7"),
                    border_radius=8,
                    border_color="#B39DDB",
                    focused_border_color="#00C853",
                    bgcolor="#FFFFFF",
                )
                for i in range(len(state["factors"]))
            ]
            factor_rows = []
            for i in range(0, len(factor_inputs), 4):
                factor_rows.append(
                    ft.Row(
                        factor_inputs[i : i + 4],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=6,
                        wrap=True,
                    )
                )
            factor_box = ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            f"Shob {len(factor_inputs)}ti factor likho:",
                            size=13,
                            weight=ft.FontWeight.BOLD,
                            color="#37474F",
                            text_align=ft.TextAlign.CENTER,
                        ),
                        *factor_rows,
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                ),
                visible=False,
            )

            def on_prime_choice_change(e):
                remainder_box.visible = prime_status_group.value == "prime"
                factor_box.visible = prime_status_group.value == "not_prime"
                page.update()

            prime_status_group.on_change = on_prime_choice_change

            input_controls = [prime_status_group, remainder_box, factor_box]
        else:
            answer_input = ft.TextField(
                label="Tomar answer likho",
                keyboard_type=ft.KeyboardType.NUMBER,
                width=240,
                text_align=ft.TextAlign.CENTER,
                text_size=20,
                text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#1A237E"),
                label_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color="#7B2FF7"),
                border_radius=10,
                border_color="#B39DDB",
                focused_border_color="#00C853",
                bgcolor="#FFFFFF",
            )
            input_controls = [answer_input]

        def submit_answer(e):
            end_time = time.time()
            time_taken = round(end_time - state["start_time"], 2)
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            try:
                if state["mode"] == "division":
                    if not quotient_input.value or not remainder_input.value:
                        return
                    user_q = int(quotient_input.value)
                    user_r = int(remainder_input.value)

                    is_correct = (user_q == state["correct_quotient"]) and (
                        user_r == state["correct_remainder"]
                    )
                    status = "Correct" if is_correct else "Incorrect"

                    user_ans_str = f"Vagfol: {user_q}, Vagsesh: {user_r}"
                    correct_ans_str = f"Vagfol: {state['correct_quotient']}, Vagsesh: {state['correct_remainder']}"
                elif state["mode"] == "prime":
                    if not prime_status_group.value:
                        return
                    user_choice = prime_status_group.value
                    choice_correct = (user_choice == "prime") == state["is_prime"]

                    if user_choice == "prime":
                        if not remainder_input.value:
                            return
                        user_remainder = int(remainder_input.value)
                        secondary_correct = user_remainder == state["prime_remainder"]
                        user_ans_str = f"Prime, Vagshesh({state['prime_divisor']}): {user_remainder}"
                    else:
                        if not all(fi.value for fi in factor_inputs):
                            return
                        user_factors = sorted(int(fi.value) for fi in factor_inputs)
                        secondary_correct = user_factors == state["factors"]
                        user_ans_str = "Not Prime, Factors: " + ", ".join(str(f) for f in user_factors)

                    is_correct = choice_correct and secondary_correct
                    status = "Correct" if is_correct else "Incorrect"

                    if state["is_prime"]:
                        correct_ans_str = f"Prime, Vagshesh({state['prime_divisor']}): {state['prime_remainder']}"
                    else:
                        correct_ans_str = "Not Prime, Factors: " + ", ".join(str(f) for f in state["factors"])
                else:
                    if not answer_input.value:
                        return
                    user_ans = float(answer_input.value)
                    is_correct = user_ans == state["correct_answer"]
                    status = "Correct" if is_correct else "Incorrect"

                    user_ans_str = str(user_ans)
                    correct_ans_str = str(state["correct_answer"])

                time_comment = ""
                if is_correct:
                    state["score"] += 1
                    state["streak"] += 1
                    if time_taken <= 180:
                        time_comment = "Lightning Fast"
                    elif time_taken <= 240:
                        time_comment = "Great speed"
                    elif time_taken <= 300:
                        time_comment = "Good job"
                    else:
                        time_comment = "You are slow"
                else:
                    time_comment = "You should practice more"
                    state["streak"] = 0

                state["attempts"] += 1
                state["total_time"] += time_taken

                record = {
                    "date": current_date,
                    "mode": state["mode"],
                    "question": q_str,
                    "user_ans": user_ans_str,
                    "correct_ans": correct_ans_str,
                    "status": status,
                    "time": time_taken,
                    "comment": time_comment,
                }
                save_to_db(record)

                show_next_screen(status, time_taken, correct_ans_str, time_comment)

            except ValueError:
                pass

        submit_btn = bold_button("Submit Answer", submit_answer, width=240, height=45, bgcolor="#00C853")

        back_btn = ft.TextButton(
            content=ft.Text("<- Back to Home", weight=ft.FontWeight.BOLD, color="#7B2FF7"),
            on_click=show_home,
        )

        page.add(
            bg_wrap(
                ft.Column(
                    [
                        ft.Text(
                            f"Mode: {state['mode'].capitalize()}",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color="#37474F",
                        ),
                        question_card,
                        *input_controls,
                        submit_btn,
                        back_btn,
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                    expand=True,
                )
            )
        )
        page.update()

    def show_next_screen(status, time_taken, correct_ans_str, time_comment):
        page.clean()
        is_correct = status == "Correct"
        result_color = "#00E676" if is_correct else "#FF1744"
        avg_time = round(state["total_time"] / state["attempts"], 1) if state["attempts"] else 0

        icon_circle = ft.Container(
            content=ft.Icon(
                ft.Icons.CHECK if is_correct else ft.Icons.CLOSE,
                size=32,
                color="#FFFFFF",
            ),
            width=64,
            height=64,
            bgcolor=result_color,
            border_radius=32,
            alignment=ft.Alignment(0, 0),
        )

        result_text = ft.Text(
            f"{'Correct! ' if is_correct else 'Not quite. '}{time_comment}",
            size=18,
            weight=ft.FontWeight.BOLD,
            color="#FFFFFF",
            text_align=ft.TextAlign.CENTER,
        )
        detail_text = ft.Text(
            f"Sothik Uttar: {correct_ans_str}  |  Time: {time_taken}s",
            size=13,
            weight=ft.FontWeight.BOLD,
            color="#FFFFFF",
            text_align=ft.TextAlign.CENTER,
        )

        streak_badge = None
        if state["streak"] >= 3:
            streak_badge = ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, size=18, color="#412402"),
                        ft.Text(
                            f"{state['streak']} correct in a row",
                            size=13,
                            weight=ft.FontWeight.BOLD,
                            color="#412402",
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=6,
                ),
                bgcolor="#FFD400",
                border_radius=10,
                padding=10,
            )

        metric_cards = ft.Row(
            [
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text("Score", size=12, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                            ft.Text(str(state["score"]), size=22, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=2,
                    ),
                    bgcolor="#F107A3",
                    border_radius=10,
                    padding=12,
                    width=130,
                    alignment=ft.Alignment(0, 0),
                ),
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text("Avg time", size=12, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                            ft.Text(f"{avg_time}s", size=22, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=2,
                    ),
                    bgcolor="#2979FF",
                    border_radius=10,
                    padding=12,
                    width=130,
                    alignment=ft.Alignment(0, 0),
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
        )

        card_content = [icon_circle, result_text, detail_text]
        if streak_badge:
            card_content.append(streak_badge)
        card_content.append(metric_cards)

        summary_card = ft.Card(
            content=ft.Container(
                content=ft.Column(
                    card_content,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                ),
                padding=20,
                bgcolor="#7B2FF7",
                border_radius=14,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment(-1, -1),
                    end=ft.Alignment(1, 1),
                    colors=["#7B2FF7", "#F107A3"],
                ),
            )
        )

        btn_next = bold_button("Next Problem", lambda _: (generate_problem(), show_quiz_screen()), width=240, height=45, bgcolor="#00C853")
        btn_home = bold_button("Home", show_home, width=240, height=45, bgcolor="#FFFFFF", color="#7B2FF7", outlined=True)

        page.add(
            bg_wrap(
                ft.Column(
                    [summary_card, btn_next, btn_home],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=15,
                    expand=True,
                )
            )
        )
        page.update()

    def show_report():
        page.clean()
        history_data = fetch_from_db()

        title = ft.Text(
            "Performance Report (Average)",
            size=20,
            weight=ft.FontWeight.BOLD,
            color="#1A237E",
            text_align=ft.TextAlign.CENTER,
        )

        report_list = ft.ListView(expand=1, spacing=10, padding=10, height=320)

        if not history_data:
            report_list.controls.append(
                ft.Text("Kono practice record nei!", italic=True, weight=ft.FontWeight.BOLD, color="#37474F")
            )
        else:
            total_attempts = len(history_data)
            total_time = sum([item["time"] for item in history_data])
            avg_time = round(total_time / total_attempts, 2)
            correct_count = sum(
                1 for item in history_data if item["status"] == "Correct"
            )

            summary_header = ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            f"Total Solved: {total_attempts}",
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                        ),
                        ft.Text(
                            f"Total Correct: {correct_count} / {total_attempts}",
                            weight=ft.FontWeight.BOLD,
                            color="#00E676",
                        ),
                        ft.Text(
                            f"Average Time: {avg_time} sec/problem",
                            weight=ft.FontWeight.BOLD,
                            color="#FFD400",
                        ),
                    ]
                ),
                padding=10,
                bgcolor="#F107A3",
                border_radius=8,
            )
            report_list.controls.append(summary_header)

            for item in history_data:
                report_list.controls.append(
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column(
                                [
                                    ft.Row(
                                        [
                                            ft.Text(
                                                item["date"],
                                                size=11,
                                                weight=ft.FontWeight.BOLD,
                                                color="#FFD400",
                                            ),
                                            ft.Text(
                                                item["status"],
                                                color="#00E676"
                                                if item["status"] == "Correct"
                                                else "#FF1744",
                                                weight=ft.FontWeight.BOLD,
                                                size=12,
                                            ),
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    ),
                                    ft.Text(
                                        f"Q: {item['question']}",
                                        weight=ft.FontWeight.BOLD,
                                        color="#FFFFFF",
                                    ),
                                    ft.Text(
                                        f"Your Ans: {item['user_ans']} | Correct: {item['correct_ans']}",
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        color="#FFFFFF",
                                    ),
                                    ft.Text(
                                        f"Comment: {item.get('comment', '')}",
                                        size=11,
                                        weight=ft.FontWeight.BOLD,
                                        color="#FFD400",
                                    ),
                                ],
                                spacing=4,
                            ),
                            padding=10,
                            bgcolor="#7B2FF7",
                            border_radius=10,
                        )
                    )
                )

        def clear_report_click(e):
            clear_db()
            show_report()

        clear_btn = bold_button("Clear Report", clear_report_click, width=160, height=45, bgcolor="#FF1744")
        back_btn = bold_button("<- Home", show_home, width=160, height=45, bgcolor="#2979FF")

        report_buttons_row = ft.Row(
            [clear_btn, back_btn],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
            wrap=True,
        )

        page.add(
            bg_wrap(
                ft.Column(
                    [title, report_list, report_buttons_row],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                    expand=True,
                )
            )
        )
        page.update()

    show_home()


ft.run(main, assets_dir="assets")
