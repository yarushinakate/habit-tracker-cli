"""Графическое окно для трекера привычек (обёртка над CLI-логикой)."""
from __future__ import annotations
import tkinter as tk
from collections import Counter
from pathlib import Path
from tkinter import filedialog, messagebox

from src.habit_tracker import (
    HabitTracker,
    create_category_filter,
    create_pipeline,
    create_streak_filter,
)


class HabitApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Трекер привычек")
        self.root.geometry("650x500")

        self.tracker: HabitTracker | None = None

        top = tk.Frame(root)
        top.pack(pady=8)

        tk.Button(top, text="Открыть habits.json", command=self.load_file).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Показать все", command=self.show_all).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Анализ (streak)", command=self.analyze).pack(side=tk.LEFT, padx=4)
        tk.Button(top, text="Статистика", command=self.stats).pack(side=tk.LEFT, padx=4)

        filt = tk.Frame(root)
        filt.pack(pady=4)

        tk.Label(filt, text="Категория:").pack(side=tk.LEFT)
        self.cat_entry = tk.Entry(filt, width=12)
        self.cat_entry.pack(side=tk.LEFT, padx=4)

        tk.Label(filt, text="Мин. серия:").pack(side=tk.LEFT, padx=(8, 0))
        self.streak_entry = tk.Entry(filt, width=5)
        self.streak_entry.pack(side=tk.LEFT, padx=4)

        tk.Button(filt, text="Применить фильтр", command=self.filter_habits).pack(side=tk.LEFT, padx=4)

        self.text = tk.Text(root, wrap="word")
        self.text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.load_file(Path("data/habits.json"))

    def write(self, text: str) -> None:
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, text)

    def load_file(self, path: Path | None = None) -> None:
        if path is None or not isinstance(path, Path):
            selected = filedialog.askopenfilename(
                title="Выбери JSON с привычками",
                initialdir="data",
                filetypes=[("JSON files", "*.json")],
            )
            if not selected:
                return
            path = Path(selected)

        try:
            self.tracker = HabitTracker.from_json(path)
        except Exception as exc:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{exc}")
            return

        self.write(f"Загружено привычек: {len(self.tracker)} из {path}\n\nНажми кнопку выше.")

    def show_all(self) -> None:
        if not self.tracker:
            return
        lines = [
            f"{h.name} | {h.category} | цель={h.goal_per_week} | streak={h.longest_streak()}"
            for h in self.tracker
        ]
        self.write("Все привычки:\n" + "\n".join(lines))

    def analyze(self) -> None:
        if not self.tracker:
            return
        lines = [
            f"{h.name}: серия подряд = {h.longest_streak()} дн., цель = {h.goal_per_week} раз/нед."
            for h in self.tracker
        ]
        self.write("Анализ серий:\n" + "\n".join(lines))

    def stats(self) -> None:
        if not self.tracker or len(self.tracker) == 0:
            self.write("Нет привычек.")
            return
        cats = Counter(h.category for h in self.tracker)
        avg = sum(h.goal_per_week for h in self.tracker) / len(self.tracker)
        self.write(
            f"Всего привычек: {len(self.tracker)}\n"
            f"По категориям: {dict(cats)}\n"
            f"Средняя цель в неделю: {avg:.2f}"
        )

    def filter_habits(self) -> None:
        if not self.tracker:
            return
        raw = [h.to_dict() for h in self.tracker]
        filters = []
        cat = self.cat_entry.get().strip()
        if cat:
            filters.append(create_category_filter(cat))
        streak_text = self.streak_entry.get().strip()
        if streak_text:
            try:
                filters.append(create_streak_filter(int(streak_text)))
            except ValueError:
                messagebox.showwarning("Внимание", "Мин. серия должна быть числом.")
                return

        result = create_pipeline(filters)(raw)
        if not result:
            self.write("По фильтру ничего не найдено.")
            return
        lines = [
            f"{h['name']} | {h['category']} | цель={h['goal_per_week']} | дат={len(h['dates'])}"
            for h in result
        ]
        self.write(f"Отфильтровано ({len(result)}):\n" + "\n".join(lines))


if __name__ == "__main__":
    root = tk.Tk()
    HabitApp(root)
    root.mainloop()