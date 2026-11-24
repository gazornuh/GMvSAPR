# -*- coding: utf-8 -*-
"""
Лабораторная работа №2. Графические фильтры.
Вариант 15: фильтр №1 - Рельеф, фильтр №2 - Четкость.

Модуль реализует двумерную свертку изображения с ядрами фильтров.
"""

import numpy as np


def convolve(channel: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """Выполняет двумерную свертку одного канала изображения с ядром.

    Для обработки краевых пикселей используется дополнение изображения
    по границе (репликация крайних пикселей).

    :param channel: двумерный массив (H, W) со значениями канала 0..255.
    :param kernel: двумерный массив ядра свертки.
    :return: обработанный канал (H, W), обрезанный до диапазона 0..255.
    """
    kh, kw = kernel.shape
    pad_h, pad_w = kh // 2, kw // 2

    # Дополняем изображение по краям копиями крайних пикселей
    padded = np.pad(channel.astype(np.float64),
                    ((pad_h, pad_h), (pad_w, pad_w)),
                    mode="edge")

    h, w = channel.shape
    result = np.zeros((h, w), dtype=np.float64)

    # Накапливаем взвешенные суммы: свертка как сумма сдвинутых срезов
    for i in range(kh):
        for j in range(kw):
            coeff = kernel[i, j]
            if coeff != 0:
                result += coeff * padded[i:i + h, j:j + w]

    # Обрезаем значения до допустимого диапазона
    return np.clip(result, 0, 255).astype(np.uint8)


def apply_filter(img: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """Применяет свертку с заданным ядром ко всем каналам цвета.

    :param img: массив изображения (H, W, 3) со значениями 0..255.
    :param kernel: ядро свертки (K, K).
    :return: новое изображение (H, W, 3).
    """
    return np.dstack([convolve(img[:, :, c], kernel) for c in range(3)])


# Ядро фильтра "Рельеф" (emboss): имитирует рельефную поверхность,
# подсвечивая границы объектов в направлении света сверху-слева.
KERNEL_EMBOSS = np.array([
    [-2, -1, 0],
    [-1,  1, 1],
    [ 0,  1, 2],
], dtype=np.float64)

# Ядро фильтра "Четкость" (sharpen): усиливает границы деталей,
# добавляя к пикселю разность с соседями.
KERNEL_SHARPEN = np.array([
    [ 0, -1,  0],
    [-1,  5, -1],
    [ 0, -1,  0],
], dtype=np.float64)


def emboss(img: np.ndarray) -> np.ndarray:
    """Фильтр №1 "Рельеф" (вариант 15)."""
    return apply_filter(img, KERNEL_EMBOSS)


def sharpen(img: np.ndarray) -> np.ndarray:
    """Фильтр №2 "Четкость" (вариант 15)."""
    return apply_filter(img, KERNEL_SHARPEN)
