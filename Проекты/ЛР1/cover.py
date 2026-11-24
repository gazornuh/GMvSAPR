# -*- coding: utf-8 -*-
"""ЛР1: сквозная торцевая крышка (D0=56, D2=140, D4=90, B=20, B2=8)."""
import os
import sys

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

doc3d = kompas.Document3D()
doc3d.Create(False, True)
part = doc3d.GetPart(-1)

sk = part.NewEntity(5)
skd = sk.GetDefinition()
skd.SetPlane(part.GetDefaultEntity(2))
sk.Create()
d2 = skd.BeginEdit()

# Осевое сечение (замкнутое, без касания оси):
# тарелка D2=140 (r=70) x B2=8, ступица D4=90 (r=45) x B=20,
# сквозное отверстие D0=56 (r=28)
LINES = [
    ((28, 0), (70, 0)),     # нижний торец тарелки
    ((70, 0), (70, 8)),     # внешний край тарелки
    ((70, 8), (45, 8)),     # внутренний торец тарелки
    ((45, 8), (45, 20)),    # внешний край ступицы
    ((45, 20), (28, 20)),   # торец ступицы
    ((28, 20), (28, 0)),    # поверхность отверстия
]
for (x1, y1), (x2, y2) in LINES:
    d2.ksLineSeg(x1, y1, x2, y2, 1)
d2.ksLineSeg(0, -2, 0, 22, 3)   # осевая
skd.EndEdit()

op = part.NewEntity(27)  # o3d_baseRotated
d = op.GetDefinition()
d.SetThinParam(False, 0, 0, 0)
d.SetSideParam(True, 360.0)
d.SetSketch(sk)
print("cover revolve:", op.Create())
part.RebuildModel()

import shutil
save_tmp = r"C:\games2\learning\_work\geom1_models\cover.m3d"
doc3d.SaveAs(save_tmp)
save = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1\Крышка.m3d"
if os.path.exists(save):
    os.remove(save)
shutil.copyfile(save_tmp, save)
print("SAVED:", save, os.path.exists(save))
capture_by_title("КОМПАС", r"C:\games2\learning\_work\geom1_shots\cover_model.png", wait=1.0)
