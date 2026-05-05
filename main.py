import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter — Конвертер валют")
        self.root.geometry("800x600")
        
        # Замените на ваш API-ключ
        self.api_key = "YOUR_API_KEY"
        self.base_url = "https://api.exchangerate-api.com/v4/latest/"
        
        self.history = []
        self.load_history()
        self.currencies = []
        self.fetch_currencies()
        self.create_widgets()

    def fetch_currencies(self):
        """Получает список доступных валют."""
        try:
            response = requests.get(f"{self.base_url}USD")
            data = response.json()
            self.currencies = sorted(data["rates"].keys())
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить валюты: {e}")
            self.currencies = ["USD", "EUR", "RUB", "GBP", "JPY"]

    def create_widgets(self):
        # Фрейм для формы конвертации
        form_frame = ttk.LabelFrame(self.root, text="Конвертация валют", padding=10)
        form_frame.pack(fill=tk.X, padx=10, pady=5)

        # Выбор валют
        ttk.Label(form_frame, text="Из:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.from_currency = ttk.Combobox(form_frame, values=self.currencies, state="readonly", width=10)
        self.from_currency.set("USD")
        self.from_currency.grid(row=0, column=1, pady=2, padx=(0, 10))

        ttk.Label(form_frame, text="В:").grid(row=0, column=2, sticky=tk.W, pady=2)
        self.to_currency = ttk.Combobox(form_frame, values=self.currencies, state="readonly", width=10)
        self.to_currency.set("EUR")
        self.to_currency.grid(row=0, column=3, pady=2, padx=(10, 0))

        # Поле ввода суммы
        ttk.Label(form_frame, text="Сумма:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.amount_entry = ttk.Entry(form_frame, width=20)
        self.amount_entry.grid(row=1, column=1, pady=2, padx=(0, 10))
        self.amount_entry.insert(0, "100")

        # Кнопка конвертации
        ttk.Button(form_frame, text="Конвертировать", command=self.convert_currency).grid(
            row=1, column=2, columnspan=2, pady=10
        )

        # Метка для результата
        self.result_label = ttk.Label(form_frame, text="Результат: ", font=("Arial", 12, "bold"))
        self.result_label.grid(row=2, column=0, columnspan=4, pady=5)

        # Таблица истории
        history_frame = ttk.LabelFrame(self.root, text="История конвертаций", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ("from_curr", "to_curr", "amount", "result", "timestamp")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=15)
        self.tree.heading("from_curr", text="Из валюты")
        self.tree.heading("to_curr", text="В валюту")
        self.tree.heading("amount", text="Сумма")
        self.tree.heading("result", text="Результат")
        self.tree.heading("timestamp", text="Время")

        self.tree.column("from_curr", width=80)
        self.tree.column("to_curr", width=80)
        self.tree.column("amount", width=100)
        self.tree.column("result", width=120)
        self.tree.column("timestamp", width=150)

        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки управления
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(button_frame, text="Обновить курсы", command=self.fetch_currencies).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="Очистить историю", command=self.clear_history).pack(side=tk.LEFT, padx=(10, 0))

        self.refresh_history()

    def convert_currency(self):
        """Выполняет конвертацию валют."""
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        amount_text = self.amount_entry.get().strip()


        # Проверка корректности ввода
        if not amount_text:
            messagebox.showerror("Ошибка", "Введите сумму для конвертации!")
            return

        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
            return

        try:
            # Получаем курс через API
            response = requests.get(f"{self.base_url}{from_curr}")
            data = response.json()
            rate = data["rates"][to_curr]
            result = amount * rate

            # Форматируем результат
            result_text = f"{result:.2f} {to_curr}"
            self.result_label.config(text=f"Результат: {result_text}")

            # Добавляем в историю
            timestamp = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            history_record = {
                "from_curr": from_curr,
                "to_curr": to_curr,
                "amount": amount,
                "result": result_text,
                "timestamp": timestamp
            }
            self.history.append(history_record)
            self.save_history()
            self.refresh_history()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при конвертации: {e}")

    def refresh_history(self):
        """Обновляет отображение истории."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in reversed(self.history):  # Новые записи сверху
            self.tree.insert("", tk.END, values=(
                record["from_curr"],
                record["to_curr"],
                f"{record['amount']}",
                record["result"],
                record["timestamp"]
            ))

    def clear_history(self):
        """Очищает историю конвертаций."""
        self.history.clear()
        self.save_history()
        self.refresh_history()
        messagebox.showinfo("Успех", "История конвертаций очищена!")

    def save_history(self):
        """Сохраняет историю в файл currency_history.json."""
        try:
            with open("currency_history.json", "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю: {e}")
        def load_history(self):
        """Загружает историю из файла currency_history.json при запуске."""
        if os.path.exists("currency_history.json"):
            try:
                with open("currency_history.json", "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except json.JSONDecodeError:
                messagebox.showwarning("Предупреждение", "Файл истории повреждён, создан новый список")
                self.history = []
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить историю: {e}")
                self.history = []
        else:
            self.history = []

def main():
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
