# -*- coding: utf-8 -*-
"""
Лабораторная работа №2. Графические фильтры.
Вариант 15: фильтр №1 - Рельеф, фильтр №2 - Четкость.

Графический интерфейс: загрузка изображения, применение фильтров,
отмена изменений (возврат к оригиналу) и сохранение результата.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from PIL import Image, ImageTk

import filters

MAX_SIDE = 640  # ограничение размера изображения для отображения


class FilterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ЛР №2. Графические фильтры: Рельеф и Четкость (вариант 15)")
        self.root.resizable(False, False)

        self.original = None  # исходное изображение (numpy, H, W, 3)
        self.current = None   # текущее изображение
        self.photo = None     # ссылка на PhotoImage, чтобы не удалился сборщиком

        self._build_ui()

    # ---------- построение интерфейса ----------
    def _build_ui(self):
        panel = ttk.Frame(self.root, padding=8)
        panel.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(panel, text="Открыть изображение",
                   command=self.open_image).pack(side=tk.LEFT, padx=4)
        ttk.Button(panel, text="Фильтр №1: Рельеф",
                   command=self.apply_emboss).pack(side=tk.LEFT, padx=4)
        ttk.Button(panel, text="Фильтр №2: Четкость",
                   command=self.apply_sharpen).pack(side=tk.LEFT, padx=4)
        ttk.Button(panel, text="Вернуть оригинал",
                   command=self.reset).pack(side=tk.LEFT, padx=4)
        ttk.Button(panel, text="Сохранить результат",
                   command=self.save_result).pack(side=tk.LEFT, padx=4)

        self.status = ttk.Label(self.root, text="Изображение не загружено",
                                padding=(8, 0))
        self.status.pack(side=tk.TOP, fill=tk.X)

        self.canvas = tk.Label(self.root, bg="#f0f0f0")
        self.canvas.pack(side=tk.TOP, padx=8, pady=8)

    # ---------- вспомогательные методы ----------
    def _show(self, arr: np.ndarray):
        img = Image.fromarray(arr)
        self.photo = ImageTk.PhotoImage(img)
        self.canvas.configure(image=self.photo)
        self.status.configure(
            text=f"Размер изображения: {arr.shape[1]}x{arr.shape[0]} пикселей")

    def _require_image(self) -> bool:
        if self.current is None:
            messagebox.showwarning("Нет изображения",
                                   "Сначала откройте изображение.")
            return False
        return True

    # ---------- обработчики кнопок ----------
    def open_image(self):
        path = filedialog.askopenfilename(
            title="Выбор изображения",
            filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp *.gif"),
                       ("Все файлы", "*.*")])
        if not path:
            return
        try:
            img = Image.open(path).convert("RGB")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть файл:\n{e}")
            return
        # Уменьшаем слишком большие изображения для отображения
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        self.original = np.asarray(img, dtype=np.uint8)
        self.current = self.original.copy()
        self._show(self.current)

    def apply_emboss(self):
        if not self._require_image():
            return
        self.current = filters.emboss(self.current)
        self._show(self.current)

    def apply_sharpen(self):
        if not self._require_image():
            return
        self.current = filters.sharpen(self.current)
        self._show(self.current)

    def reset(self):
        if not self._require_image():
            return
        self.current = self.original.copy()
        self._show(self.current)

    def save_result(self):
        if not self._require_image():
            return
        path = filedialog.asksaveasfilename(
            title="Сохранение результата",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if not path:
            return
        Image.fromarray(self.current).save(path)
        self.status.configure(text="Сохранено: " + os.path.basename(path))


if __name__ == "__main__":
    root = tk.Tk()
    app = FilterApp(root)
    root.mainloop()
