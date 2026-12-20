"""Мягкое розовое окно с округлыми элементами для трекера привычек."""
from __future__ import annotations

import json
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

# Нежная розовая палитра
COLORS = {
    "bg": "#FFF0F5",          # фон окна
    "card": "#FFFFFF",        # карточки
    "row": "#FFF8FB",         # строка списка
    "row_selected": "#FCE7F3",# выбранная строка
    "border": "#FBCFE8",      # нежная рамка
    "primary": "#F472B6",     # розовая кнопка
    "primary_hover": "#EC4899",
    "soft": "#FCE7F3",        # мягкая кнопка
    "soft_hover": "#FBCFE8",
    "danger": "#FDA4AF",      # кнопка удаления
    "danger_hover": "#FB7185",
    "text": "#831843",        # тёмный ягодный текст
    "muted": "#9D6B7B",       # подписи
}


class HabitApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")

        self.title("🌸 Трекер привычек 🎀")
        self.geometry("1080x740")
        self.minsize(960, 640)
        self.configure(fg_color=COLORS["bg"])

        self.habits: list[Habit] = []
        self.tracker = HabitTracker([])
        self.filtered_tracker: HabitTracker | None = None
        self.selected_name: str | None = None

        self._build_ui()
        self._load_default()

    # ---------- Вспомогательные фабрики элементов ----------
    def _font(self, size: int = 13, bold: bool = False):
        return ctk.CTkFont(
            family="Segoe UI",
            size=size,
            weight="bold" if bold else "normal",
        )

    def _make_card(self, parent, **kwargs) -> ctk.CTkFrame:
        defaults = dict(
            fg_color=COLORS["card"],
            corner_radius=22,
            border_width=1,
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
            fg, hover, text_color = COLORS["danger"], COLORS["danger_hover"], "#881337"

        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            fg_color=fg,
            hover_color=hover,
            text_color=text_color,
            corner_radius=18,
            height=height,
            font=self._font(13, bold=True),
            cursor="hand2",
        )

    # ---------- Интерфейс ----------
    def _build_ui(self) -> None:
        # Шапка
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=(16, 8))

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")

        ctk.CTkLabel(
            title_box,
            text="🌸 Трекер привычек 🎀",
            text_color=COLORS["text"],
            font=self._font(24, bold=True),
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text="✨ Маленькие шаги каждый день — и ты уже супер! 💖",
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

        # Карточки статистики
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=22, pady=(0, 14))
        for i in range(4):
            stats_frame.grid_columnconfigure(i, weight=1)

        self.stat_total = self._make_stat_card(stats_frame, 0, "💖 Всего привычек")
        self.stat_avg = self._make_stat_card(stats_frame, 1, "⭐ Средняя цель/нед")
        self.stat_best = self._make_stat_card(stats_frame, 2, "🔥 Лучшая серия, дн")
        self.stat_dates = self._make_stat_card(stats_frame, 3, "📅 Всего отметок")

        # Основная часть
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=22, pady=(0, 10))
        main.grid_columnconfigure(0, weight=0)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(main, fg_color="transparent", width=330)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        left.grid_propagate(False)

        # --- Карточка «Новая привычка» ---
        card_add = self._make_card(left)
        card_add.pack(fill="x", pady=(0, 14))

        inner_add = ctk.CTkFrame(card_add, fg_color="transparent")
        inner_add.pack(fill="x", padx=18, pady=16)

        ctk.CTkLabel(
            inner_add,
            text="🌷 Новая привычка",
            text_color=COLORS["text"],
            font=self._font(15, bold=True),
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            inner_add, text="Название", text_color=COLORS["muted"], font=self._font(11)
        ).pack(anchor="w")
        self.entry_name = ctk.CTkEntry(
            inner_add,
            placeholder_text="Например: Пить воду",
            corner_radius=14,
            height=36,
            fg_color=COLORS["row"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=self._font(12),
        )
        self.entry_name.pack(fill="x", pady=(3, 10))

        ctk.CTkLabel(
            inner_add, text="Категория", text_color=COLORS["muted"], font=self._font(11)
        ).pack(anchor="w")
        self.combo_cat = ctk.CTkComboBox(
            inner_add,
            values=["здоровье", "спорт", "учёба", "работа", "творчество", "дом", "другое"],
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
        self.combo_cat.set("здоровье")
        self.combo_cat.pack(fill="x", pady=(3, 10))

        ctk.CTkLabel(
            inner_add,
            text="Цель раз в неделю",
            text_color=COLORS["muted"],
            font=self._font(11),
        ).pack(anchor="w")
        self.seg_goal = ctk.CTkSegmentedButton(
            inner_add,
            values=["1", "2", "3", "4", "5", "6", "7"],
            selected_color=COLORS["primary"],
            selected_hover_color=COLORS["primary_hover"],
            unselected_color=COLORS["row"],
            unselected_hover_color=COLORS["soft"],
            text_color=COLORS["text"],
            font=self._font(12),
            corner_radius=14,
        )
        self.seg_goal.set("5")
        self.seg_goal.pack(fill="x", pady=(3, 14))

        self._make_button(
            inner_add, "➕ Добавить привычку ✨", self.add_habit, kind="primary", height=40
        ).pack(fill="x")

        # --- Карточка «Отметить выполнение» ---
        card_mark = self._make_card(left)
        card_mark.pack(fill="x")

        inner_mark = ctk.CTkFrame(card_mark, fg_color="transparent")
        inner_mark.pack(fill="x", padx=18, pady=16)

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
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            inner_mark, text="Дата (ГГГГ-ММ-ДД)", text_color=COLORS["muted"], font=self._font(11)
        ).pack(anchor="w")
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

        self._make_button(
            inner_mark, "🗑️ Удалить выбранную", self.delete_selected, kind="danger"
        ).pack(fill="x", pady=(12, 0))

        # --- Правая часть: фильтр + мягкий список ---
        right = ctk.CTkFrame(main, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        filter_card = self._make_card(right, corner_radius=20)
        filter_card.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        pad_f = ctk.CTkFrame(filter_card, fg_color="transparent")
        pad_f.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            pad_f, text="🔍 Категория:", text_color=COLORS["text"], font=self._font(12)
        ).pack(side="left")
        self.filter_cat = ctk.CTkComboBox(
            pad_f,
            values=["Все"],
            width=150,
            corner_radius=14,
            height=34,
            fg_color=COLORS["row"],
            border_color=COLORS["border"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            text_color=COLORS["text"],
            font=self._font(12),
        )
        self.filter_cat.set("Все")
        self.filter_cat.pack(side="left", padx=(6, 16))

        ctk.CTkLabel(
            pad_f, text="🔥 Мин. серия:", text_color=COLORS["text"], font=self._font(12)
        ).pack(side="left")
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

        self._make_button(pad_f, "Применить", self.apply_filter, kind="primary", height=34).pack(
            side="left", padx=(0, 6)
        )
        self._make_button(pad_f, "Сбросить", self.reset_filter, kind="soft", height=34).pack(
            side="left"
        )

        # Область прокрутки со скруглёнными карточками-строками
        self.list_frame = ctk.CTkScrollableFrame(
            right,
            fg_color=COLORS["card"],
            corner_radius=22,
            border_width=1,
            border_color=COLORS["border"],
        )
        self.list_frame.grid(row=1, column=0, sticky="nsew")
        self.list_frame.grid_columnconfigure(0, weight=1)

        # Строка состояния
        self.status_var = tk.StringVar(value="🌸 Готово! Всё сохраняется автоматически 💾")
        status_box = ctk.CTkFrame(
            self,
            fg_color=COLORS["soft"],
            corner_radius=16,
            height=34,
        )
        status_box.pack(fill="x", padx=22, pady=(0, 14))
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
        inner.pack(fill="x", padx=16, pady=12)

        val = ctk.CTkLabel(
            inner,
            text="0",
            text_color=COLORS["primary_hover"],
            font=self._font(22, bold=True),
        )
        val.pack(anchor="w")

        ctk.CTkLabel(
            inner,
            text=caption,
            text_color=COLORS["muted"],
            font=self._font(11),
        ).pack(anchor="w")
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
            self.status_var.set(f"🌸 Загружено привычек: {len(self.habits)}")
        except Exception as exc:
            messagebox.showerror("Ошибка загрузки", str(exc))

    def _save(self) -> None:
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        payload = [h.to_dict() for h in self.habits]
        DATA_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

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

        # Очищаем список
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        if len(source) == 0:
            ctk.CTkLabel(
                self.list_frame,
                text="Пока пусто 🌸 Добавь первую привычку слева!",
                text_color=COLORS["muted"],
                font=self._font(13),
            ).pack(pady=40)
            return

        # Заголовок списка
        header_row = ctk.CTkFrame(self.list_frame, fg_color="transparent", height=28)
        header_row.pack(fill="x", padx=10, pady=(4, 6))
        header_row.grid_columnconfigure(0, weight=2)
        header_row.grid_columnconfigure(1, weight=1)
        header_row.grid_columnconfigure(2, weight=1)
        header_row.grid_columnconfigure(3, weight=1)
        header_row.grid_columnconfigure(4, weight=1)

        for col, text in enumerate(["🌸 Привычка", "🏷️ Категория", "🎯 Цель", "🔥 Серия", "📅 Отметок"]):
            ctk.CTkLabel(
                header_row,
                text=text,
                text_color=COLORS["muted"],
                font=self._font(11, bold=True),
                anchor="w" if col == 0 else "center",
            ).grid(row=0, column=col, sticky="ew", padx=4)

        # Строки-карточки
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
            row.grid_columnconfigure(0, weight=2)
            row.grid_columnconfigure(1, weight=1)
            row.grid_columnconfigure(2, weight=1)
            row.grid_columnconfigure(3, weight=1)
            row.grid_columnconfigure(4, weight=1)

            values = [
                h.name,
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

    # ---------- Выбор и действия ----------
    def select_habit(self, name: str) -> None:
        self.selected_name = name
        self._refresh()

    def _select_and_mark_today(self, name: str) -> None:
        self.selected_name = name
        self.mark_today()

    def add_habit(self) -> None:
        name = self.entry_name.get().strip()
        category = self.combo_cat.get().strip() or "другое"
        try:
            goal = int(self.seg_goal.get())
            if goal < 1 or goal > 7:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка", "Цель должна быть от 1 до 7 🌸")
            return

        if not name:
            self.status_var.set("💡 Введи название привычки 🌸")
            return

        if any(h.name.lower() == name.lower() for h in self.habits):
            self.status_var.set("💡 Такая привычка уже есть 🎀")
            return

        self.habits.append(Habit(name=name, category=category, goal_per_week=goal, dates=[]))
        self.tracker = HabitTracker(self.habits)
        self.filtered_tracker = None
        self._save()
        self.entry_name.delete(0, "end")
        self._refresh(select_name=name)
        self.status_var.set(f"🌷 Добавлена привычка «{name}» ✨")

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
        self.status_var.set(
            f"🔍 Фильтр: найдено {len(self.filtered_tracker)} из {len(self.habits)}"
        )

    def reset_filter(self) -> None:
        self.filter_cat.set("Все")
        self.filter_streak.delete(0, "end")
        self.filtered_tracker = None
        self._refresh()
        self.status_var.set("🔄 Фильтр сброшен 🌸")


if __name__ == "__main__":
    app = HabitApp()
    app.mainloop()