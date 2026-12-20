"""Красное новогоднее окно со снеговиками, снежинками и мотивацией."""
from __future__ import annotations

import json
import random
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk

from src.habit_tracker import (
    Habit,
    HabitTracker,
    create_category_filter,
    create_pipeline,
    create_streak_filter,
)

DATA_PATH = Path("data/habits.json")

# Шрифт «другой» — мультяшный и зимний
FONT_FAMILY = "Comic Sans MS"

# Красная новогодняя палитра
COLORS = {
    "bg": "#FFF5F5",           # снежно-кремовый фон с красным отливом
    "banner": "#FEE2E2",       # фон зимней шапки
    "card": "#FFFFFF",         # белые карточки
    "row": "#FFF8F8",          # строки
    "row_selected": "#FEE2E2", # выбранная привычка
    "border": "#F87171",       # красная рамка
    "primary": "#DC2626",      # праздничный красный
    "primary_hover": "#B91C1C",
    "soft": "#FEE2E2",         # мягкая красно-розовая кнопка
    "soft_hover": "#FECACA",
    "danger": "#991B1B",       # тёмно-красная кнопка удаления
    "danger_hover": "#7F1D1D",
    "text": "#7F1D1D",         # тёмно-бордовый текст
    "muted": "#9B5C5C",        # приглушённый текст
    "gold": "#D97706",         # золотые акценты
    "snow": "#FFFFFF",
}

MOTIVATION_PHRASES = [
    "⛄ Снеговик верит в тебя! +1 привычка — и ты уже герой зимы! ❄️",
    "🎅 Дед Мороз заглядывает в календарь: «Ого, какая серия!» 🎁",
    "❄️ Каждая маленькая привычка — как снежинка: вместе они создают волшебство!",
    "🧣 Укутайся в плед, улыбнись и отметь ещё одну победу!",
    "🌟 Серия из маленьких дел превращается в большую магию. Не разрывай цепочку!",
    "🍫 Горячий какао, красная шапка и +1 привычка — идеальный зимний вечер.",
    "🎄 Новый год — это не только 31 декабря, это каждый день заботы о себе.",
    "🔔 Звенит не только колокольчик, но и твой прогресс! +1 в копилку!",
    "💖 Твоя дисциплина — это форма любви к себе. Обнимаю!",
    "☃️ Если сегодня не идеально — ничего страшного. Снег тоже падает тихо.",
]


class HabitApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")

        self.title("⛄🎄 Красный новогодний трекер привычек 🎅✨")
        self.geometry("1120x780")
        self.minsize(1000, 680)
        self.configure(fg_color=COLORS["bg"])

        self.habits: list[Habit] = []
        self.tracker = HabitTracker([])
        self.filtered_tracker: HabitTracker | None = None
        self.selected_name: str | None = None

        self._phrase_index = random.randrange(len(MOTIVATION_PHRASES))
        self._snow_items: list[tuple[int, float]] = []

        self._build_ui()
        self._start_snow_banner()
        self._rotate_phrase()
        self._load_default()

    def _font(self, size: int = 13, bold: bool = False):
        return ctk.CTkFont(
            family=FONT_FAMILY,
            size=size,
            weight="bold" if bold else "normal",
        )

    def _make_card(self, parent, **kwargs) -> ctk.CTkFrame:
        defaults = dict(
            fg_color=COLORS["card"],
            corner_radius=22,
            border_width=2,
            border_color=COLORS["border"],
        )
        defaults.update(kwargs)
        return ctk.CTkFrame(parent, **defaults)

    def _make_button(
        self, parent, text: str, command, kind: str = "primary", height: int = 38
    ) -> ctk.CTkButton:
        if kind == "primary":
            fg, hover, text_color = COLORS["primary"], COLORS["primary_hover"], "#FFFFFF"
        elif kind == "soft":
            fg, hover, text_color = COLORS["soft"], COLORS["soft_hover"], COLORS["text"]
        else:
            fg, hover, text_color = COLORS["danger"], COLORS["danger_hover"], "#FFFFFF"

        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            fg_color=fg,
            hover_color=hover,
            text_color=text_color,
            corner_radius=18,
            height=height,
            font=self._font(12, bold=True),
            cursor="hand2",
        )

    # ---------- Зимняя шапка: снеговики и падающие снежинки ----------
    def _start_snow_banner(self) -> None:
        self.banner = tk.Canvas(
            self,
            height=86,
            bg=COLORS["banner"],
            highlightthickness=0,
            bd=0,
        )
        self.banner.pack(fill="x", padx=22, pady=(10, 6))

        # Нарисуем двух снеговиков: слева и справа
        self._draw_snowman(self.banner, 55, 58, scale=1.0)
        self._draw_snowman(self.banner, 150, 66, scale=0.75)

        # Снежинки, которые падают
        for _ in range(26):
            x = random.randint(180, 1050)
            y = random.randint(4, 78)
            speed = random.uniform(0.4, 1.5)
            item = self.banner.create_text(
                x,
                y,
                text=random.choice(["❄", "❅", "❆", "✦", "•", "⛄"]),
                fill=random.choice(["#DC2626", "#F87171", "#FCA5A5", "#FFFFFF", "#D97706"]),
                font=(FONT_FAMILY, random.choice([10, 12, 14]), "bold"),
            )
            self._snow_items.append((item, speed))

        self._animate_snow_banner()

    def _draw_snowman(self, canvas: tk.Canvas, cx: int, bottom_y: int, scale: float = 1.0) -> None:
        """Рисует милого снеговика на Canvas."""
        # Тени/основание
        r1 = int(22 * scale)
        r2 = int(17 * scale)
        r3 = int(13 * scale)

        # Нижний ком
        canvas.create_oval(
            cx - r1, bottom_y - 2 * r1, cx + r1, bottom_y,
            fill="#FFFFFF", outline="#9CA3AF", width=2
        )
        # Средний ком
        mid_y = bottom_y - 2 * r1 - r2 + 6
        canvas.create_oval(
            cx - r2, mid_y - r2, cx + r2, mid_y + r2,
            fill="#FFFFFF", outline="#9CA3AF", width=2
        )
        # Голова
        head_y = mid_y - r2 - r3 + 4
        canvas.create_oval(
            cx - r3, head_y - r3, cx + r3, head_y + r3,
            fill="#FFFFFF", outline="#9CA3AF", width=2
        )

        # Красная шапка-ведро
        hat_top = head_y - r3 - int(14 * scale)
        canvas.create_rectangle(
            cx - int(11 * scale), hat_top,
            cx + int(11 * scale), head_y - r3 + 3,
            fill=COLORS["primary"], outline="#991B1B", width=2
        )
        canvas.create_line(
            cx - int(15 * scale), head_y - r3 + 3,
            cx + int(15 * scale), head_y - r3 + 3,
            fill="#991B1B", width=3
        )

        # Глазки-уголёчки
        canvas.create_oval(cx - 5, head_y - 4, cx - 2, head_y - 1, fill="#111827", outline="")
        canvas.create_oval(cx + 2, head_y - 4, cx + 5, head_y - 1, fill="#111827", outline="")

        # Морковка-нос
        canvas.create_polygon(
            cx, head_y + 1,
            cx + int(12 * scale), head_y + 4,
            cx, head_y + 6,
            fill="#F97316", outline="#C2410C"
        )

        # Красный шарфик
        canvas.create_line(
            cx - r3 + 2, head_y + r3 - 2,
            cx + r3 - 2, head_y + r3 - 2,
            fill=COLORS["primary"], width=int(5 * scale)
        )
        canvas.create_line(
            cx + int(6 * scale), head_y + r3,
            cx + int(12 * scale), head_y + r3 + int(14 * scale),
            fill=COLORS["primary"], width=int(4 * scale)
        )

        # Пуговки
        for i in (-6, 4):
            canvas.create_oval(
                cx - 2, mid_y + i,
                cx + 2, mid_y + i + 4,
                fill="#111827", outline=""
            )

    def _animate_snow_banner(self) -> None:
        try:
            width = max(self.banner.winfo_width(), 1050)
            for item, speed in self._snow_items:
                self.banner.move(item, -speed, 0)
                pos = self.banner.coords(item)
                if pos and pos[0] < 160:
                    self.banner.coords(item, width + random.randint(0, 40), random.randint(4, 78))
            self.after(110, self._animate_snow_banner)
        except tk.TclError:
            pass

    # ---------- Мотивационные фразы ----------
    def _rotate_phrase(self) -> None:
        phrase = MOTIVATION_PHRASES[self._phrase_index % len(MOTIVATION_PHRASES)]
        self._phrase_index += 1
        if hasattr(self, "motivation_label"):
            self.motivation_label.configure(text=phrase)
        self.after(4500, self._rotate_phrase)

    def _next_phrase_click(self) -> None:
        phrase = MOTIVATION_PHRASES[self._phrase_index % len(MOTIVATION_PHRASES)]
        self._phrase_index += 1
        self.motivation_label.configure(text=phrase)

    def _show_celebration_phrase(self, habit_name: str) -> None:
        phrases = [
            f"⛄ Снеговик радуется! «{habit_name}» выполнена! ❄️",
            f"🎅 «{habit_name}» в копилке! Дед Мороз гордится тобой! 🎁",
            f"🔔 +1 к новогодней магии: «{habit_name}» — ты супер! ✨",
            f"🥳 Ура! «{habit_name}» отмечена! Сияешь ярче гирлянды! 🌟",
        ]
        self.motivation_label.configure(text=random.choice(phrases))

    # ---------- Интерфейс ----------
    def _build_ui(self) -> None:
        # Заголовок под баннером
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=(0, 6))

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")

        ctk.CTkLabel(
            title_box,
            text="⛄🎄 Новый год близко, Вы готовы? 🎅✨",
            text_color=COLORS["text"],
            font=self._font(22, bold=True),
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="❄️ Снеговики, снежинки и уютные шаги к волшебству! 🎁",
            text_color=COLORS["muted"],
            font=self._font(12),
        ).pack(anchor="w")

        self.file_label = ctk.CTkLabel(
            header,
            text="",
            text_color=COLORS["muted"],
            font=self._font(11),
        )
        self.file_label.pack(side="right")

        # Карточка мотивации
        mood_card = self._make_card(self, corner_radius=20)
        mood_card.pack(fill="x", padx=22, pady=(4, 10))
        mood_inner = ctk.CTkFrame(mood_card, fg_color="transparent")
        mood_inner.pack(fill="x", padx=16, pady=10)

        self.motivation_label = ctk.CTkLabel(
            mood_inner,
            text=MOTIVATION_PHRASES[self._phrase_index % len(MOTIVATION_PHRASES)],
            text_color=COLORS["text"],
            font=self._font(13, bold=True),
            anchor="w",
            justify="left",
            wraplength=760,
        )
        self.motivation_label.pack(side="left", fill="x", expand=True)

        self._make_button(
            mood_inner,
            "⛄ Вдохновить ещё",
            self._next_phrase_click,
            kind="soft",
            height=34,
        ).pack(side="right", padx=(10, 0))

        # Карточки статистики
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=22, pady=(0, 10))
        for i in range(4):
            stats_frame.grid_columnconfigure(i, weight=1)

        self.stat_total = self._make_stat_card(stats_frame, 0, "🎁 Всего привычек")
        self.stat_avg = self._make_stat_card(stats_frame, 1, "⭐ Средняя цель/нед")
        self.stat_best = self._make_stat_card(stats_frame, 2, "🔥 Лучшая серия, дн")
        self.stat_dates = self._make_stat_card(stats_frame, 3, "❄️ Всего отметок")

        # Основная область
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=22, pady=(0, 8))
        main.grid_columnconfigure(0, weight=0)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(main, fg_color="transparent", width=335)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        left.grid_propagate(False)

        # Новая привычка
        card_add = self._make_card(left)
        card_add.pack(fill="x", pady=(0, 12))
        inner_add = ctk.CTkFrame(card_add, fg_color="transparent")
        inner_add.pack(fill="x", padx=18, pady=14)

        ctk.CTkLabel(
            inner_add,
            text="⛄ Новая привычка",
            text_color=COLORS["text"],
            font=self._font(15, bold=True),
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(inner_add, text="Название", text_color=COLORS["muted"], font=self._font(11)).pack(anchor="w")
        self.entry_name = ctk.CTkEntry(
            inner_add,
            placeholder_text="Например: Слепить снеговика",
            corner_radius=14,
            height=36,
            fg_color=COLORS["row"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=self._font(12),
        )
        self.entry_name.pack(fill="x", pady=(3, 8))

        ctk.CTkLabel(inner_add, text="Категория", text_color=COLORS["muted"], font=self._font(11)).pack(anchor="w")
        self.combo_cat = ctk.CTkComboBox(
            inner_add,
            values=["новогодний вайб", "уют", "здоровье", "спорт", "учёба", "творчество", "дом"],
            corner_radius=14,
            height=36,
            fg_color=COLORS["row"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            text_color=COLORS["text"],
            dropdown_fg_color=COLORS["card"],
            dropdown_text_color=COLORS["text"],
            dropdown_hover_color=COLORS["soft"],
            font=self._font(12),
        )
        self.combo_cat.set("новогодний вайб")
        self.combo_cat.pack(fill="x", pady=(3, 8))

        ctk.CTkLabel(inner_add, text="Цель раз в неделю", text_color=COLORS["muted"], font=self._font(11)).pack(anchor="w")
        self.seg_goal = ctk.CTkSegmentedButton(
            inner_add,
            values=["1", "2", "3", "4", "5", "6", "7"],
            selected_color=COLORS["primary"],
            selected_hover_color=COLORS["primary_hover"],
            unselected_color=COLORS["row"],
            unselected_hover_color=COLORS["soft"],
            text_color=COLORS["text"],
            font=self._font(11),
            corner_radius=14,
        )
        self.seg_goal.set("5")
        self.seg_goal.pack(fill="x", pady=(3, 12))

        self._make_button(inner_add, "➕ Добавить привычку ✨", self.add_habit, kind="primary", height=38).pack(fill="x")

        # Отметить выполнение
        card_mark = self._make_card(left)
        card_mark.pack(fill="x")
        inner_mark = ctk.CTkFrame(card_mark, fg_color="transparent")
        inner_mark.pack(fill="x", padx=18, pady=14)

        ctk.CTkLabel(
            inner_mark,
            text="🎀 Отметить выполнение",
            text_color=COLORS["text"],
            font=self._font(15, bold=True),
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            inner_mark,
            text="Нажми на привычку в списке справа 👉",
            text_color=COLORS["muted"],
            font=self._font(11),
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(inner_mark, text="Дата (ГГГГ-ММ-ДД)", text_color=COLORS["muted"], font=self._font(11)).pack(anchor="w")
        self.entry_date = ctk.CTkEntry(
            inner_mark,
            corner_radius=14,
            height=36,
            fg_color=COLORS["row"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=self._font(12),
        )
        self.entry_date.insert(0, date.today().isoformat())
        self.entry_date.pack(fill="x", pady=(3, 10))

        btn_row = ctk.CTkFrame(inner_mark, fg_color="transparent")
        btn_row.pack(fill="x")
        btn_row.grid_columnconfigure(0, weight=1)
        btn_row.grid_columnconfigure(1, weight=1)

        self._make_button(btn_row, "✅ Сегодня", self.mark_today, kind="primary").grid(
            row=0, column=0, sticky="ew", padx=(0, 5)
        )
        self._make_button(btn_row, "📅 Дата", self.mark_custom_date, kind="soft").grid(
            row=0, column=1, sticky="ew", padx=(5, 0)
        )

        self._make_button(inner_mark, "🗑️ Удалить выбранную", self.delete_selected, kind="danger").pack(
            fill="x", pady=(10, 0)
        )

        # Правая часть
        right = ctk.CTkFrame(main, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        filter_card = self._make_card(right, corner_radius=20)
        filter_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        pad_f = ctk.CTkFrame(filter_card, fg_color="transparent")
        pad_f.pack(fill="x", padx=16, pady=10)

        ctk.CTkLabel(pad_f, text="🔍 Категория:", text_color=COLORS["text"], font=self._font(12)).pack(side="left")
        self.filter_cat = ctk.CTkComboBox(
            pad_f,
            values=["Все"],
            width=160,
            corner_radius=14,
            height=34,
            fg_color=COLORS["row"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            text_color=COLORS["text"],
            font=self._font(11),
        )
        self.filter_cat.set("Все")
        self.filter_cat.pack(side="left", padx=(6, 16))

        ctk.CTkLabel(pad_f, text="🔥 Мин. серия:", text_color=COLORS["text"], font=self._font(12)).pack(side="left")
        self.filter_streak = ctk.CTkEntry(
            pad_f,
            width=70,
            corner_radius=14,
            height=34,
            fg_color=COLORS["row"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=self._font(12),
        )
        self.filter_streak.pack(side="left", padx=(6, 16))

        self._make_button(pad_f, "Применить", self.apply_filter, kind="primary", height=34).pack(side="left", padx=(0, 6))
        self._make_button(pad_f, "Сбросить", self.reset_filter, kind="soft", height=34).pack(side="left")

        self.list_frame = ctk.CTkScrollableFrame(
            right,
            fg_color=COLORS["card"],
            corner_radius=22,
            border_width=2,
            border_color=COLORS["border"],
        )
        self.list_frame.grid(row=1, column=0, sticky="nsew")
        self.list_frame.grid_columnconfigure(0, weight=1)

        self.status_var = tk.StringVar(value="⛄ Готово! Всё сохраняется автоматически 💾")
        status_box = ctk.CTkFrame(self, fg_color=COLORS["soft"], corner_radius=16, height=34)
        status_box.pack(fill="x", padx=22, pady=(0, 12))
        ctk.CTkLabel(
            status_box,
            textvariable=self.status_var,
            text_color=COLORS["text"],
            font=self._font(11),
        ).pack(side="left", padx=16, pady=6)

    def _make_stat_card(self, parent, col: int, caption: str) -> ctk.CTkLabel:
        card = self._make_card(parent, corner_radius=18)
        card.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 10, 0))
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=16, pady=10)
        val = ctk.CTkLabel(inner, text="0", text_color=COLORS["primary"], font=self._font(20, bold=True))
        val.pack(anchor="w")
        ctk.CTkLabel(inner, text=caption, text_color=COLORS["muted"], font=self._font(11)).pack(anchor="w")
        return val

    # ---------- Данные ----------
    def _load_default(self) -> None:
        if DATA_PATH.exists():
            self.load_file(DATA_PATH)
        else:
            self._save()
            self._refresh()

    def load_file(self, path: Path) -> None:
        try:
            tracker = HabitTracker.from_json(path)
            self.habits = list(tracker)
            self.tracker = HabitTracker(self.habits)
            self.filtered_tracker = None
            self.selected_name = None
            self.file_label.configure(text=f"📁 {path}")
            self._refresh()
            self.status_var.set(f"❄️ Загружено привычек: {len(self.habits)}")
        except Exception as exc:
            messagebox.showerror("Ошибка загрузки", str(exc))

    def _save(self) -> None:
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        payload = [h.to_dict() for h in self.habits]
        DATA_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _refresh(self, select_name: str | None = None) -> None:
        if select_name is not None:
            self.selected_name = select_name

        cats = sorted({h.category for h in self.habits})
        self.filter_cat.configure(values=["Все"] + cats)
        if self.filter_cat.get() not in ["Все"] + cats:
            self.filter_cat.set("Все")

        total = len(self.habits)
        avg_goal = sum(h.goal_per_week for h in self.habits) / total if total else 0
        best_streak = max((h.longest_streak() for h in self.habits), default=0)
        total_dates = sum(len(h.dates) for h in self.habits)

        self.stat_total.configure(text=str(total))
        self.stat_avg.configure(text=f"{avg_goal:.1f}")
        self.stat_best.configure(text=str(best_streak))
        self.stat_dates.configure(text=str(total_dates))

        source = self.filtered_tracker if self.filtered_tracker is not None else self.tracker

        for widget in self.list_frame.winfo_children():
            widget.destroy()

        if len(source) == 0:
            ctk.CTkLabel(
                self.list_frame,
                text="⛄ Пока пусто! Добавь первую новогоднюю привычку слева ❄️",
                text_color=COLORS["muted"],
                font=self._font(13),
            ).pack(pady=40)
            return

        header_row = ctk.CTkFrame(self.list_frame, fg_color="transparent", height=28)
        header_row.pack(fill="x", padx=10, pady=(4, 6))
        for i, w in enumerate([2, 1, 1, 1, 1]):
            header_row.grid_columnconfigure(i, weight=w)

        for col, text in enumerate(["⛄ Привычка", "🏷️ Категория", "🎯 Цель", "🔥 Серия", "🎁 Отметок"]):
            ctk.CTkLabel(
                header_row,
                text=text,
                text_color=COLORS["muted"],
                font=self._font(11, bold=True),
                anchor="w" if col == 0 else "center",
            ).grid(row=0, column=col, sticky="ew", padx=4)

        for h in source:
            is_selected = h.name == self.selected_name
            row_bg = COLORS["row_selected"] if is_selected else COLORS["row"]
            row_border = COLORS["primary"] if is_selected else COLORS["border"]

            row = ctk.CTkFrame(
                self.list_frame,
                fg_color=row_bg,
                corner_radius=16,
                border_width=1,
                border_color=row_border,
                height=46,
            )
            row.pack(fill="x", padx=6, pady=5)
            for i, w in enumerate([2, 1, 1, 1, 1]):
                row.grid_columnconfigure(i, weight=w)

            values = [
                f"⛄ {h.name}",
                h.category,
                f"{h.goal_per_week}/нед",
                f"{h.longest_streak()} дн",
                str(len(h.dates)),
            ]
            for col, val in enumerate(values):
                lbl = ctk.CTkLabel(
                    row,
                    text=val,
                    text_color=COLORS["text"],
                    font=self._font(12, bold=(col == 0)),
                    anchor="w" if col == 0 else "center",
                )
                lbl.grid(row=0, column=col, sticky="ew", padx=8, pady=8)
                lbl.bind("<Button-1>", lambda _e, name=h.name: self.select_habit(name))
                lbl.bind("<Double-Button-1>", lambda _e, name=h.name: self._select_and_mark_today(name))

            row.bind("<Button-1>", lambda _e, name=h.name: self.select_habit(name))
            row.bind("<Double-Button-1>", lambda _e, name=h.name: self._select_and_mark_today(name))

    def select_habit(self, name: str) -> None:
        self.selected_name = name
        self._refresh()

    def _select_and_mark_today(self, name: str) -> None:
        self.selected_name = name
        self.mark_today()

    def add_habit(self) -> None:
        name = self.entry_name.get().strip()
        category = self.combo_cat.get().strip() or "новогодний вайб"
        try:
            goal = int(self.seg_goal.get())
            if goal < 1 or goal > 7:
                raise ValueError
        except ValueError:
            self.status_var.set("💡 Цель должна быть от 1 до 7 ❄️")
            return

        if not name:
            self.status_var.set("💡 Введи название привычки ⛄")
            return

        if any(h.name.lower() == name.lower() for h in self.habits):
            self.status_var.set("💡 Такая привычка уже есть 🎁")
            return

        self.habits.append(Habit(name=name, category=category, goal_per_week=goal, dates=[]))
        self.tracker = HabitTracker(self.habits)
        self.filtered_tracker = None
        self._save()
        self.entry_name.delete(0, "end")
        self._refresh(select_name=name)
        self.status_var.set(f"🌷 Добавлена привычка «{name}» ✨")
        self._next_phrase_click()

    def _find_selected_habit(self) -> Habit | None:
        if not self.selected_name:
            self.status_var.set("👉 Сначала нажми на привычку в списке справа")
            return None
        for h in self.habits:
            if h.name == self.selected_name:
                return h
        return None

    def _add_date_to_selected(self, date_str: str) -> None:
        habit = self._find_selected_habit()
        if habit is None:
            return
        try:
            parsed = date.fromisoformat(date_str)
        except ValueError:
            self.status_var.set("💡 Дата должна быть в формате ГГГГ-ММ-ДД 📅")
            return

        if parsed in habit.dates:
            self.status_var.set(f"💡 Дата {date_str} уже отмечена у «{habit.name}»")
            return

        habit.dates.append(parsed)
        habit.dates.sort()
        self._save()
        self._refresh(select_name=habit.name)
        self.status_var.set(f"💖 Отмечено {date_str}: «{habit.name}» ✅")
        self._show_celebration_phrase(habit.name)

    def mark_today(self) -> None:
        today = date.today().isoformat()
        self.entry_date.delete(0, "end")
        self.entry_date.insert(0, today)
        self._add_date_to_selected(today)

    def mark_custom_date(self) -> None:
        self._add_date_to_selected(self.entry_date.get().strip())

    def delete_selected(self) -> None:
        habit = self._find_selected_habit()
        if habit is None:
            return
        if not messagebox.askyesno("Удаление", f"Удалить привычку «{habit.name}»? 🥺"):
            return
        self.habits = [h for h in self.habits if h.name != habit.name]
        self.tracker = HabitTracker(self.habits)
        self.filtered_tracker = None
        self.selected_name = None
        self._save()
        self._refresh()
        self.status_var.set(f"🗑️ Удалена привычка «{habit.name}»")

    def apply_filter(self) -> None:
        filters = []
        cat = self.filter_cat.get().strip()
        if cat and cat != "Все":
            filters.append(create_category_filter(cat))
        streak_text = self.filter_streak.get().strip()
        if streak_text:
            try:
                filters.append(create_streak_filter(int(streak_text)))
            except ValueError:
                self.status_var.set("💡 Мин. серия должна быть числом 🔥")
                return
        raw = [h.to_dict() for h in self.habits]
        result = create_pipeline(filters)(raw)
        self.filtered_tracker = HabitTracker.from_habits_list(result)
        self._refresh()
        self.status_var.set(f"🔍 Фильтр: найдено {len(self.filtered_tracker)} из {len(self.habits)}")

    def reset_filter(self) -> None:
        self.filter_cat.set("Все")
        self.filter_streak.delete(0, "end")
        self.filtered_tracker = None
        self._refresh()
        self.status_var.set("🔄 Фильтр сброшен ⛄")


if __name__ == "__main__":
    app = HabitApp()
    app.mainloop()