# -*- coding: utf-8 -*-
"""Скриншоты моделей ЛР1 через копирование в ASCII-путь."""
import os
import shutil
import sys
import time

sys.path.insert(0, r"C:\games2\learning\_work")
from winshot import capture_by_title  # noqa: E402

import pythoncom  # noqa: E402
import win32com.client  # noqa: E402
from win32com.client import gencache  # noqa: E402

pythoncom.CoInitialize()
mod = gencache.EnsureModule("{0422828C-F174-495E-AC5D-D31014DBBE87}", 0, 1, 0)
kompas = mod.KompasObject(win32com.client.Dispatch(
    "KOMPAS.Application.5")._oleobj_.QueryInterface(pythoncom.IID_IDispatch))
kompas.Visible = True

OUT_SHOTS = r"C:\games2\learning\_work\geom1_shots"
LR1 = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1"
TMP = r"C:\games2\learning\_work\geom1_models"
os.makedirs(TMP, exist_ok=True)

for name in ("Шестерня", "Вал приводной", "Втулка", "Крышка"):
    src = os.path.join(LR1, name + ".m3d")
    dst = os.path.join(TMP, "model_" + str(abs(hash(name)) % 100) + ".m3d")
    if not os.path.exists(src):
        print("missing:", src)
        continue
    shutil.copyfile(src, dst)
    doc3d = kompas.Document3D()
    ok = doc3d.Open(dst, False)
    print("open", name, "->", ok)
    if ok:
        doc3d.SetActive()
        time.sleep(6.0)
        capture_by_title("КОМПАС-3D", os.path.join(OUT_SHOTS, f"model_{name}.png"),
                         wait=1.0)
        doc3d.close()
        time.sleep(0.7)
print("DONE")
