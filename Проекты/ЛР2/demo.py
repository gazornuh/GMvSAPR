# -*- coding: utf-8 -*-
"""Автоматическая демонстрация ЛР2: применение фильтров и скриншоты окна.

Скриншот окна выполняется через WinAPI PrintWindow, поэтому попадает
только содержимое окна программы, независимо от других окон на экране.
"""

import ctypes
import os
import sys
import tkinter as tk

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filters  # noqa: E402
from main import FilterApp, MAX_SIDE  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
SHOTS = r"C:\games2\learning\_work\geom2_shots"
TEST_IMG = os.path.join(BASE, "test_image.png")
os.makedirs(SHOTS, exist_ok=True)


def capture_window(root: tk.Tk, path: str):
    """Сохраняет изображение окна Tkinter (с заголовком) в файл PNG."""
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32

    hwnd = user32.GetAncestor(root.winfo_id(), 2)  # 2 = GA_ROOT
    user32.GetWindowRect.restype = ctypes.c_bool
    rect = ctypes.wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top

    hdc_window = user32.GetWindowDC(hwnd)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_window)
    hbmp = gdi32.CreateCompatibleBitmap(hdc_window, w, h)
    gdi32.SelectObject(hdc_mem, hbmp)
    # 2 = PW_RENDERFULLCONTENT
    user32.PrintWindow(hwnd, hdc_mem, 2)

    bmp_header = ctypes.create_string_buffer(40)
    ctypes.memset(bmp_header, 0, 40)
    import struct
    struct.pack_into("<IiiHHIIiiII", bmp_header, 0, 40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    data = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(hdc_mem, hbmp, 0, h, data, bmp_header, 0)

    img = Image.frombuffer("RGBA", (w, h), data.raw, "raw", "BGRA", 0, 1)
    img.convert("RGB").save(path)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(hwnd, hdc_window)
    print("saved", path, (w, h))


def save_results():
    """Применяет фильтры к тестовому изображению и сохраняет результаты."""
    img = np.asarray(Image.open(TEST_IMG).convert("RGB"), dtype=np.uint8)
    Image.fromarray(filters.emboss(img)).save(os.path.join(SHOTS, "filter1_emboss.png"))
    Image.fromarray(filters.sharpen(img)).save(os.path.join(SHOTS, "filter2_sharpen.png"))
    print("results saved")


def run_gui_demo():
    """Открывает окно программы, выполняет действия и снимает скриншоты."""
    root = tk.Tk()
    app = FilterApp(root)
    root.geometry("+60+40")

    img = Image.open(TEST_IMG).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    app.original = np.asarray(img, dtype=np.uint8)
    app.current = app.original.copy()
    app._show(app.current)
    root.update()
    capture_window(root, os.path.join(SHOTS, "gui_original.png"))

    app.apply_emboss()
    root.update()
    capture_window(root, os.path.join(SHOTS, "gui_emboss.png"))

    app.reset()
    app.apply_sharpen()
    root.update()
    capture_window(root, os.path.join(SHOTS, "gui_sharpen.png"))

    root.destroy()


if __name__ == "__main__":
    import ctypes.wintypes  # noqa: F401  нужен для RECT
    save_results()
    run_gui_demo()
    print("DONE")
