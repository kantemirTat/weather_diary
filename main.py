import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary - Дневник погоды")
        self.root.geometry("850x600")
       
        self.records_file = "weather.json"
        self.records = self.load_records()
       
        self.create_widgets()
        self.display_records()
   
    def create_widgets(self):
        # Рамка для ввода
        input_frame = ttk.LabelFrame(self.root, text="Добавление записи", padding="10")
        input_frame.pack(fill=tk.X, padx=10, pady=5)
       
        # Поля ввода
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=20)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.date_entry.insert(0, datetime.today().strftime("%Y-%m-%d"))
       
        ttk.Label(input_frame, text="Температура (°C):").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.temp_entry = ttk.Entry(input_frame, width=15)
        self.temp_entry.grid(row=0, column=3, padx=5, pady=5)
       
        ttk.Label(input_frame, text="Описание:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.desc_entry = ttk.Entry(input_frame, width=50)
        self.desc_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky=tk.W)
       
        ttk.Label(input_frame, text="Осадки:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.rain_var = tk.BooleanVar()
        self.rain_check = ttk.Checkbutton(input_frame, text="Да", variable=self.rain_var)
        self.rain_check.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
       
        # Кнопка добавления
        self.add_button = ttk.Button(input_frame, text="Добавить запись", command=self.add_record)
        self.add_button.grid(row=2, column=2, columnspan=2, pady=10)
       
        # Рамка для фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding="10")
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
       
        ttk.Label(filter_frame, text="Фильтр по дате:").pack(side=tk.LEFT, padx=5)
        self.filter_date_entry = ttk.Entry(filter_frame, width=15)
        self.filter_date_entry.pack(side=tk.LEFT, padx=5)
        self.filter_date_button = ttk.Button(filter_frame, text="Применить", command=self.filter_by_date)
        self.filter_date_button.pack(side=tk.LEFT, padx=5)
       
        ttk.Label(filter_frame, text="Температура >").pack(side=tk.LEFT, padx=20)
        self.filter_temp_entry = ttk.Entry(filter_frame, width=10)
        self.filter_temp_entry.pack(side=tk.LEFT, padx=5)
        self.filter_temp_button = ttk.Button(filter_frame, text="Применить", command=self.filter_by_temp)
        self.filter_temp_button.pack(side=tk.LEFT, padx=5)
       
        ttk.Button(filter_frame, text="Сбросить всё", command=self.reset_filters).pack(side=tk.LEFT, padx=20)
       
        # Таблица с записями
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        columns = ("date", "temp", "desc", "rain")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
       
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("rain", text="Осадки")
       
        self.tree.column("date", width=120)
        self.tree.column("temp", width=100)
        self.tree.column("desc", width=350)
        self.tree.column("rain", width=80)
       
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
       
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
       
        # Кнопка удаления
        delete_frame = ttk.Frame(self.root)
        delete_frame.pack(fill=tk.X, padx=10, pady=5)
       
        self.delete_button = ttk.Button(delete_frame, text="Удалить выбранную запись", command=self.delete_record)
        self.delete_button.pack(side=tk.LEFT, padx=5)
       
        self.clear_all_button = ttk.Button(delete_frame, text="Очистить всё", command=self.clear_all)
        self.clear_all_button.pack(side=tk.LEFT, padx=5)
       
        # Счётчик записей
        self.count_label = ttk.Label(self.root, text="Всего записей: 0")
        self.count_label.pack(side=tk.BOTTOM, pady=5)
       
        self.update_count()
   
    def add_record(self):
        date = self.date_entry.get().strip()
        temp = self.temp_entry.get().strip()
        desc = self.desc_entry.get().strip()
        rain = "Да" if self.rain_var.get() else "Нет"
       
        # Проверки
        if not date or not temp or not desc:
            messagebox.showwarning("Ошибка", "Заполните все поля!")
            return
       
        try:
            # Проверка формата даты
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
       
        try:
            temp = float(temp)
        except ValueError:
            messagebox.showwarning("Ошибка", "Температура должна быть числом!")
            return
       
        record = {
            "date": date,
            "temp": temp,
            "desc": desc,
            "rain": rain
        }
        self.records.append(record)
        self.save_records()
        self.display_records()
       
        # Очистка полей
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.today().strftime("%Y-%m-%d"))
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.rain_var.set(False)
       
        messagebox.showinfo("Успех", "Запись добавлена!")
   
    def display_records(self, records_to_show=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
       
        if records_to_show is None:
            records_to_show = self.records
       
        for record in records_to_show:
            self.tree.insert("", tk.END, values=(
                record["date"],
                f'{record["temp"]}°C',
                record["desc"],
                record["rain"]
            ))
       
        self.update_count()
   
    def filter_by_date(self):
        date = self.filter_date_entry.get().strip()
        if not date:
            messagebox.showwarning("Ошибка", "Введите дату!")
            return
       
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Ошибка", "Неверный формат даты!")
            return
       
        filtered = [r for r in self.records if r["date"] == date]
        self.display_records(filtered)
        messagebox.showinfo("Результат", f"Найдено записей: {len(filtered)}")
   
    def filter_by_temp(self):
        temp_str = self.filter_temp_entry.get().strip()
        if not temp_str:
            messagebox.showwarning("Ошибка", "Введите значение температуры!")
            return
       
        try:
            temp = float(temp_str)
        except ValueError:
            messagebox.showwarning("Ошибка", "Введите число!")
            return
       
        filtered = [r for r in self.records if r["temp"] > temp]
        self.display_records(filtered)
        messagebox.showinfo("Результат", f"Найдено записей с температурой > {temp}°C: {len(filtered)}")
   
    def reset_filters(self):
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.display_records()
   
    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите запись для удаления!")
            return
       
        item = self.tree.item(selected[0])
        values = item["values"]
        date = values[0]
       
        if messagebox.askyesno("Подтверждение", f"Удалить запись за {date}?"):
            temp_str = values[1].replace("°C", "")
            for i, r in enumerate(self.records):
                if r["date"] == date and r["temp"] == float(temp_str):
                    del self.records[i]
                    break
            self.save_records()
            self.display_records()
   
    def clear_all(self):
        if messagebox.askyesno("Подтверждение", "Удалить все записи?"):
            self.records = []
            self.save_records()
            self.display_records()
   
    def update_count(self):
        self.count_label.config(text=f"Всего записей: {len(self.records)}")
   
    def load_records(self):
        if os.path.exists(self.records_file):
            try:
                with open(self.records_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return []
        return []
   
    def save_records(self):
        with open(self.records_file, "w", encoding="utf-8") as f:
            json.dump(self.records, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()