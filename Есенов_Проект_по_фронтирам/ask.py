import json
import math
import os
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


class EncyclopediaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Энциклопедия калмыцких традиций и обрядов | RAG")
        self.root.geometry("1120x820")
        self.root.minsize(850, 650)
        self.records = []
        self.client = None
        self._style()
        self._build_ui()
        self._load_index()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground="#7a3e18")
        style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#555555")
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=8)

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Энциклопедия калмыцких традиций и обрядов", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Интеллектуальный поиск по источникам • RAG / сравнение ответов", style="Sub.TLabel").pack(anchor="w", pady=(2, 12))

        top = ttk.Frame(outer)
        top.pack(fill="x", pady=(0, 8))
        self.status = tk.StringVar(value="Загрузка индекса…")
        ttk.Label(top, textvariable=self.status).pack(side="left")
        ttk.Button(top, text="Обновить индекс", command=self._load_index).pack(side="right")

        ttk.Label(outer, text="Задайте вопрос об обычаях, праздниках, жилище, одежде или фольклоре:").pack(anchor="w")
        qrow = ttk.Frame(outer)
        qrow.pack(fill="x", pady=6)
        self.question = tk.StringVar()
        entry = ttk.Entry(qrow, textvariable=self.question, font=("Segoe UI", 11))
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _e: self.ask())
        self.ask_button = ttk.Button(qrow, text="Найти ответ", style="Accent.TButton", command=self.ask)
        self.ask_button.pack(side="right")

        examples = ttk.Frame(outer)
        examples.pack(fill="x", pady=(0, 8))
        ttk.Label(examples, text="Примеры:").pack(side="left")
        for sample in ["Что такое праздник Зул?", "Как готовились к Цаган Сару?", "Как была устроена калмыцкая кибитка?", "Что такое йорелы?"]:
            ttk.Button(examples, text=sample, command=lambda s=sample: self._set_question(s)).pack(side="left", padx=3)

        panes = ttk.Panedwindow(outer, orient="vertical")
        panes.pack(fill="both", expand=True)
        found_frame = ttk.Labelframe(panes, text="Три найденных фрагмента (сходство и источник)", padding=8)
        answer_frame = ttk.Labelframe(panes, text="Сравнение ответов языковой модели", padding=8)
        panes.add(found_frame, weight=3)
        panes.add(answer_frame, weight=4)
        self.found = self._text_area(found_frame, height=13)
        self.answers = self._text_area(answer_frame, height=17)
        self._set_text(self.found, "После вопроса здесь появятся три наиболее близких фрагмента корпуса.")
        self._set_text(self.answers, "Здесь будут показаны два независимых ответа: с RAG и без RAG.")

        footer = ttk.Label(outer, text="Материалы носят справочно-образовательный характер. Сведения сопровождаются названиями источников.", style="Sub.TLabel")
        footer.pack(anchor="w", pady=(8, 0))

    def _text_area(self, parent, height=10):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        widget = tk.Text(frame, wrap="word", height=height, font=("Segoe UI", 10), padx=8, pady=8)
        scroll = ttk.Scrollbar(frame, command=widget.yview)
        widget.configure(yscrollcommand=scroll.set)
        widget.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        widget.configure(state="disabled")
        return widget

    @staticmethod
    def _set_text(widget, value):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", value)
        widget.configure(state="disabled")

    def _set_question(self, value):
        self.question.set(value)
        self.ask()

    def _load_index(self):
        path = BASE_DIR / "index.json"
        if not path.exists():
            self.records = []
            self.status.set("Индекс не найден. Сначала запустите build_index.py (F5 в IDLE).")
            return
        try:
            self.records = json.loads(path.read_text(encoding="utf-8"))
            self.status.set(f"Индекс загружен: {len(self.records)} фрагментов")
        except Exception as exc:
            self.status.set(f"Ошибка чтения индекса: {exc}")

    def _get_client(self):
        if self.client is None:
            api_key = os.getenv("LLM_API_KEY")
            base_url = os.getenv("LLM_BASE_URL")
            if not api_key or not base_url:
                raise RuntimeError("Заполните LLM_API_KEY и LLM_BASE_URL в .env (данные выдаёт преподаватель).")
            self.client = OpenAI(api_key=api_key, base_url=base_url)
        return self.client

    def ask(self):
        question = self.question.get().strip()
        if not question:
            messagebox.showinfo("Вопрос", "Введите вопрос для энциклопедии.")
            return
        if not self.records or "embedding" not in self.records[0]:
            messagebox.showwarning("Нет индекса", "Сначала запустите build_index.py и создайте index.json.")
            return
        self.ask_button.configure(state="disabled")
        self.status.set("Идёт поиск и генерация ответов…")
        self._set_text(self.found, "Выполняется поиск трёх наиболее близких фрагментов…")
        self._set_text(self.answers, "Ожидайте ответа модели…")
        threading.Thread(target=self._work, args=(question,), daemon=True).start()

    def _work(self, question):
        try:
            client = self._get_client()
            embedding_model = os.getenv("EMBEDDING_MODEL")
            if not embedding_model:
                raise RuntimeError("Не указана EMBEDDING_MODEL в .env")
            query = os.getenv("QUERY_PREFIX", "") + question
            q_vector = client.embeddings.create(model=embedding_model, input=[query]).data[0].embedding
            ranked = sorted(((cosine_similarity(q_vector, r["embedding"]), r) for r in self.records), key=lambda x: x[0], reverse=True)
            top3 = ranked[:3]
            fragments = "\n\n".join(f'[{r["id"]}] {r["text"]}\nИсточник: {r["source"]}' for score, r in top3)
            found_text = ""
            for rank, (score, record) in enumerate(top3, 1):
                found_text += f'{rank}. {record["id"]} | сходство: {score:.3f}\n{record["text"]}\nИсточник: {record["source"]}\n\n' + "─" * 80 + "\n\n"

            model = os.getenv("LLM_MODEL")
            if not model:
                raise RuntimeError("Не указана LLM_MODEL в .env")
            instruction = ("Ты — справочный помощник энциклопедии калмыцких традиций. "
                           "Отвечай по-русски, ясно и нейтрально. Не выдумывай факты. "
                           "Если контекста недостаточно, прямо скажи об этом. "
                           "В ответе с контекстом обязательно указывай ID фрагментов, на которые опираешься.")
            rag_input = f"Вопрос: {question}\n\nМатериалы корпуса:\n{fragments}\n\nОтветь на вопрос только на основе материалов. Укажи ID использованных фрагментов."
            no_rag_input = f"Вопрос: {question}\n\nОтветь на вопрос, используя свои общие знания. Если не уверен, обозначь неопределённость."
            rag_response = client.responses.create(model=model, instructions=instruction, input=rag_input)
            no_rag_response = client.responses.create(model=model, instructions=instruction, input=no_rag_input)
            rag_answer = getattr(rag_response, "output_text", "") or str(rag_response)
            no_rag_answer = getattr(no_rag_response, "output_text", "") or str(no_rag_response)
            answer_text = "ОТВЕТ С RAG (с найденными материалами)\n\n" + rag_answer + "\n\n" + "=" * 80 + "\n\nОТВЕТ БЕЗ RAG (только вопрос модели)\n\n" + no_rag_answer
            self.root.after(0, self._show_result, found_text, answer_text, len(self.records))
        except Exception as exc:
            self.root.after(0, self._show_error, str(exc))

    def _show_result(self, found_text, answer_text, count):
        self._set_text(self.found, found_text)
        self._set_text(self.answers, answer_text)
        self.status.set(f"Готово • найдено 3 фрагмента из {count}")
        self.ask_button.configure(state="normal")

    def _show_error(self, error):
        self.status.set("Не удалось выполнить запрос")
        self._set_text(self.answers, "Ошибка:\n" + error + "\n\nПроверьте .env, доступ к API и названия моделей.")
        self.ask_button.configure(state="normal")


def main():
    root = tk.Tk()
    EncyclopediaApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
