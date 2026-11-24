# -*- coding: utf-8 -*-
"""Открыть Шестерню.m3d напрямую и снять скриншот."""
import os
import subprocess
import sys
import time

sys.path.insert(0, r"C:\games2\learning\_work")
from winshot import capture_by_title  # noqa: E402

EXE = r"C:\games2\kompas\Bin\KOMPAS.exe"
path = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1\Шестерня.m3d"
print("exists:", os.path.exists(path), "size:", os.path.getsize(path))

for proc in ("KOMPAS.exe", "ksinvisible.exe"):
    subprocess.run(["taskkill", "/f", "/im", proc], capture_output=True)
time.sleep(2.0)
subprocess.Popen([EXE, path])
time.sleep(16.0)
capture_by_title("КОМПАС-3D", r"C:\games2\learning\_work\geom1_shots\gear_direct.png", wait=2.0)
print("DONE")
