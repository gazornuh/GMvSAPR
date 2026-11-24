import numpy as np

def convolve(channel: np.ndarray, kernel: np.ndarray) -> np.ndarray:

    kh, kw = kernel.shape
    pad_h, pad_w = kh // 2, kw // 2

    padded = np.pad(channel.astype(np.float64),
                    ((pad_h, pad_h), (pad_w, pad_w)),
                    mode="edge")

    h, w = channel.shape
    result = np.zeros((h, w), dtype=np.float64)

    for i in range(kh):
        for j in range(kw):
            coeff = kernel[i, j]
            if coeff != 0:
                result += coeff * padded[i:i + h, j:j + w]

    return np.clip(result, 0, 255).astype(np.uint8)

def apply_filter(img: np.ndarray, kernel: np.ndarray) -> np.ndarray:

    return np.dstack([convolve(img[:, :, c], kernel) for c in range(3)])

KERNEL_EMBOSS = np.array([
    [-2, -1, 0],
    [-1,  1, 1],
    [ 0,  1, 2],
], dtype=np.float64)

KERNEL_SHARPEN = np.array([
    [ 0, -1,  0],
    [-1,  5, -1],
    [ 0, -1,  0],
], dtype=np.float64)

def emboss(img: np.ndarray) -> np.ndarray:

    return apply_filter(img, KERNEL_EMBOSS)

def sharpen(img: np.ndarray) -> np.ndarray:

    return apply_filter(img, KERNEL_SHARPEN)
