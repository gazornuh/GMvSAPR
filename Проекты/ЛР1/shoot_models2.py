# -*- coding: utf-8 -*-
"""Скриншоты моделей ЛР1: перезапуск КОМПАС с каждым файлом."""
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, r"C:\games2\learning\_work")
from winshot import capture_by_title  # noqa: E402

OUT_SHOTS = r"C:\games2\learning\_work\geom1_shots"
LR1 = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1"
TMP = r"C:\games2\learning\_work\geom1_models"
EXE = r"C:\games2\kompas\Bin\KOMPAS.exe"
os.makedirs(TMP, exist_ok=True)


def kill_kompas():
    for proc in ("KOMPAS.exe", "ksinvisible.exe"):
        subprocess.run(["taskkill", "/f", "/im", proc], capture_output=True)
    time.sleep(2.0)


for name in ("Шестерня", "Вал приводной", "Втулка", "Крышка"):
    src = os.path.join(LR1, name + ".m3d")
    dst = os.path.join(TMP, "model.m3d")
    if not os.path.exists(src):
        print("missing", src)
        continue
    kill_kompas()
    if os.path.exists(dst):
        try:
            os.remove(dst)
        except PermissionError:
            pass
    shutil.copyfile(src, dst)
    subprocess.Popen([EXE, dst])
    time.sleep(14.0)
    capture_by_title("КОМПАС-3D", os.path.join(OUT_SHOTS, f"model_{name}.png"),
                     wait=2.0)
kill_kompas()
print("DONE")
