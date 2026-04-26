import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class TrainingPlannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")

        self.trainings = []
        self.data_file = "trainings.json"

        # --- Форма ввода ---
        input_frame = ttk.LabelFrame(root, text="Добавить тренировку")
        input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        ttk.Label(input_frame, text="Дата (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.date_entry = ttk.Entry(input_frame)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Тип тренировки:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.type_entry = ttk.Entry(input_frame)
        self.type_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Длительность (мин):").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.duration_entry = ttk.Entry(input_frame)
        self.duration_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        add_button = ttk.Button(input_frame, text="Добавить тренировку", command=self.add_training)
        add_button.grid(row=3, column=0, columnspan=2, pady=10)

        input_frame.columnconfigure(1, weight=1)

        # --- Таблица тренировок ---
        tree_frame = ttk.Frame(root)
        tree_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        self.tree = ttk.Treeview(tree_frame, columns=("Date", "Type", "Duration"), show="headings")
        self.tree.heading("Date", text="Дата")
        self.tree.heading("Type", text="Тип тренировки")
        self.tree.heading("Duration", text="Длительность (мин)")
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # --- Фильтрация ---
        filter_frame = ttk.LabelFrame(root, text=" Фильтр ")
        filter_frame.grid(row=0, column=1, rowspan=2, padx=10, pady=10, sticky="nsew")

        ttk.Label(filter_frame, text="По типу:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.filter_type_entry = ttk.Entry(filter_frame)
        self.filter_type_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.filter_type_entry.bind("<KeyRelease>", self.apply_filter)

        ttk.Label(filter_frame, text="По дате:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.filter_date_entry = ttk.Entry(filter_frame)
        self.filter_date_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.filter_date_entry.bind("<KeyRelease>", self.apply_filter)

        filter_frame.columnconfigure(1, weight=1)

        # --- Кнопки управления ---
        control_frame = ttk.Frame(root)
        control_frame.grid(row=2, column=0, columnspan=2, pady=10)

        save_button = ttk.Button(control_frame, text="Сохранить", command=self.save_data)
        save_button.grid(row=0, column=0, padx=5)

        load_button = ttk.Button(control_frame, text="Загрузить", command=self.load_data)
        load_button.grid(row=0, column=1, padx=5)

        clear_filter_button = ttk.Button(control_frame, text="Сбросить фильтр", command=self.clear_filter)
        clear_filter_button.grid(row=0, column=2, padx=5)


        root.columnconfigure(0, weight=1)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        self.load_data() # Загружаем данные при запуске

    def is_valid_date(self, date_str):
        """Проверяет, соответствует ли строка формату YYYY-MM-DD."""
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    def is_valid_duration(self, duration_str):
        """Проверяет, является ли строка положительным числом."""
        try:
            duration = int(duration_str)
            return duration > 0
        except ValueError:
            return False

    def add_training(self):
        """Добавляет новую тренировку в таблицу после валидации."""
        date = self.date_entry.get()
        training_type = self.type_entry.get()
        duration = self.duration_entry.get()

        if not date or not training_type or not duration:
            messagebox.showwarning("Внимание", "Все поля должны быть заполнены!")
            return

        if not self.is_valid_date(date):
            messagebox.showerror("Ошибка", "Некорректный формат даты. Используйте YYYY-MM-DD.")
            return

        if not self.is_valid_duration(duration):
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом.")
            return

        self.trainings.append({"Date": date, "Type": training_type, "Duration": duration})
        self.update_tree()
        self.clear_entries()

    def update_tree(self):
        """Обновляет таблицу с тренировками."""
        # Очищаем текущее содержимое таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        # Вставляем отфильтрованные данные
        for training in self.get_filtered_trainings():
            self.tree.insert("", tk.END, values=(training["Date"], training["Type"], training["Duration"]))

    def clear_entries(self):
        """Очищает поля ввода."""
        self.date_entry.delete(0, tk.END)
        self.type_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)

    def get_filtered_trainings(self):
        """Возвращает список тренировок, отфильтрованных по введенным значениям."""
        filter_type = self.filter_type_entry.get().lower()
        filter_date = self.filter_date_entry.get().lower()
        filtered = []
        for training in self.trainings:
            match_type = filter_type in training["Type"].lower()
            match_date = filter_date in training["Date"].lower()
            if match_type and match_date:
                filtered.append(training)
        return filtered

    def apply_filter(self, event=None):
        """Применяет фильтр к таблице."""
        self.update_tree()

    def save_data(self):
        """Сохраняет данные тренировок в JSON файл."""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.trainings, f, indent=4, ensure_ascii=False)
            messagebox.showinfo("Успех", "Данные успешно сохранены!")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить данные: {e}")

    def load_data(self):
        """Загружает данные тренировок из JSON файла."""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.trainings = json.load(f)
            self.update_tree()
            messagebox.showinfo("Успех", "Данные успешно загружены!")
        except FileNotFoundError:
            self.trainings = [] # Файл еще не существует, начинаем с пустого списка
        except json.JSONDecodeError:
            messagebox.showerror("Ошибка загрузки", "Не удалось прочитать JSON файл. Файл может быть поврежден.")
            self.trainings = []
        except Exception as e:
            messagebox.showerror("Ошибка загрузки", f"Не удалось загрузить данные: {e}")
            self.trainings = []


    def clear_filter(self):
        """Очищает поля фильтра и обновляет таблицу."""
        self.filter_type_entry.delete(0, tk.END)
        self.filter_date_entry.delete(0, tk.END)
        self.update_tree()

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlannerApp(root)
    root.mainloop()
