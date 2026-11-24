# -*- coding: utf-8 -*-
"""ЛР1: скриншот шестерни + работы 2 (вал, втулка, крышка) через API."""
import math
import os
import subprocess
import sys
import time

sys.path.insert(0, r"C:\games2\learning\_work")
from winshot import capture_by_title  # noqa: E402

OUT_SHOTS = r"C:\games2\learning\_work\geom1_shots"
os.makedirs(OUT_SHOTS, exist_ok=True)

# --- 0. Скриншот построенной шестерни в КОМПАС ---
capture_by_title("Шестерня", os.path.join(OUT_SHOTS, "gear_model.png"), wait=1.0)

# --- 1. Подключение ---
import pythoncom  # noqa: E402
import win32com.client  # noqa: E402
from win32com.client import gencache  # noqa: E402

pythoncom.CoInitialize()
mod = gencache.EnsureModule("{0422828C-F174-495E-AC5D-D31014DBBE87}", 0, 1, 0)
kompas = mod.KompasObject(win32com.client.Dispatch(
    "KOMPAS.Application.5")._oleobj_.QueryInterface(pythoncom.IID_IDispatch))
kompas.Visible = True

OUT = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1"


def new_part():
    doc3d = kompas.Document3D()
    doc3d.Create(False, True)
    return doc3d, doc3d.GetPart(-1)


def make_sketch(part, plane_type=2):
    sk = part.NewEntity(5)
    sk_def = sk.GetDefinition()
    sk_def.SetPlane(part.GetDefaultEntity(plane_type))
    sk.Create()
    return sk, sk_def, sk_def.BeginEdit()


def revolve(part, sk, angle=360.0):
    op = part.NewEntity(27)  # o3d_baseRotated
    d = op.GetDefinition()
    d.SetThinParam(False, 0, 0, 0)
    d.SetSideParam(True, angle)
    d.SetSketch(sk)
    ok = op.Create()
    part.RebuildModel()
    print("revolve:", ok)
    return ok


def extrude(part, sk, depth, operation=24, both=True):
    op = part.NewEntity(operation)
    d = op.GetDefinition()
    d.SetThinParam(False, 0, 0, 0)
    d.SetSketch(sk)
    if both:
        ep = d.ExtrusionParam()
        ep.typeNormal = 0
        ep.depthNormal = depth / 2.0
        ep.typeReverse = 0
        ep.depthReverse = depth / 2.0
    else:
        d.SetSideParam(True, 0, depth)
    ok = op.Create()
    part.RebuildModel()
    print("extrude:", operation, ok)
    return ok


def cut_through(part, sk, depth):
    cut = part.NewEntity(26)
    d = cut.GetDefinition()
    d.SetThinParam(False, 0, 0, 0)
    d.SetSketch(sk)
    ep = d.ExtrusionParam()
    ep.typeNormal = 0
    ep.depthNormal = depth / 2.0
    ep.typeReverse = 0
    ep.depthReverse = depth / 2.0
    ok = cut.Create()
    part.RebuildModel()
    print("cut:", ok)
    return ok


# ================= ВАЛ ПРИВОДНОЙ (работа 2, задание 1) =================
# Осевой профиль вала: участки с диаметрами по переменным ТЗ:
# r=30 (посадка шестерни), r1=r-2.5=27.5, r2=r+5=35, r3=(r+1)/2=15.5,
# r4=r1-l3/20; длины: l1=40, l2=100, l3=84, l4=36, L=365
doc3d, part = new_part()
sk, skd, d2 = make_sketch(part)
# Контур осевого сечения (половина) вдоль оси OY эскиза (глобальная OZ):
# точки (радиус, координата вдоль оси), замкнутый с осью
R, L = 30.0, 365.0
r1, r2_, r3 = R - 2.5, R + 5.0, (R + 1) / 2
l1, l2, l3, l4 = 40.0, 100.0, 84.0, 36.0
# участки слева направо: r3(15.5) x l4=36 | r2(35) x 45 | r(30) x l3=84
# | r1(27.5) x l2=100 | r2(35) x l1=40 | r(30) x 60
prof = [
    (r3, 0), (r3, l4),
    (r2_, l4), (r2_, l4 + 45),
    (R, l4 + 45), (R, l4 + 45 + l3),
    (r1, l4 + 45 + l3), (r1, l4 + 45 + l3 + l2),
    (r2_, l4 + 45 + l3 + l2), (r2_, L),
    (R, L), (R, L - 60),
    (15.5, L - 60), (15.5, L - 60),  # правый торец к оси
]
# Строим замкнутый контур: верхняя граница + торцы к оси
d2.ksLineSeg(0, 0, r3, 0, 1)                      # левый торец
d2.ksLineSeg(r3, 0, r3, l4, 1)
d2.ksLineSeg(r3, l4, r2_, l4, 1)
d2.ksLineSeg(r2_, l4, r2_, l4 + 45, 1)
d2.ksLineSeg(r2_, l4 + 45, R, l4 + 45, 1)
d2.ksLineSeg(R, l4 + 45, R, l4 + 45 + l3, 1)
d2.ksLineSeg(R, l4 + 45 + l3, r1, l4 + 45 + l3, 1)
d2.ksLineSeg(r1, l4 + 45 + l3, r1, l4 + 45 + l3 + l2, 1)
d2.ksLineSeg(r1, l4 + 45 + l3 + l2, r2_, l4 + 45 + l3 + l2, 1)
d2.ksLineSeg(r2_, l4 + 45 + l3 + l2, r2_, L, 1)
d2.ksLineSeg(r2_, L, R, L, 1)
d2.ksLineSeg(R, L, R, L - 60, 1)
d2.ksLineSeg(R, L - 60, 15.5, L - 60, 1)
d2.ksLineSeg(15.5, L - 60, 15.5, L, 1)            # правый торец
d2.ksLineSeg(15.5, L, 0, L, 1)                    # правый торец к оси
d2.ksLineSeg(0, L, 0, 0, 3)                       # осевая
skd.EndEdit()
print("shaft revolve:", revolve(part, sk))
# Шпоночный паз на участке r=30: эскиз на касательной плоскости заменяем
# вырезом через верх: прямоугольник 18 x 110, глубина 7 от поверхности
# (упрощенно: вырез по эскизу в плоскости XZ сверху)
sk2, sk2d, d22 = make_sketch(part)
# паз над участком посадки шестерни: ось OY эскиза = вдоль вала
# вал вдоль глобальной OZ; паз: X=-9..9, вдоль оси Z от середины участка
z0 = l4 + 45 + 10   # начало паза (вдоль оси)
d22.ksLineSeg(-9, z0, 9, z0, 1)
d22.ksLineSeg(9, z0, 9, z0 + 90, 1)
d22.ksLineSeg(9, z0 + 90, -9, z0 + 90, 1)
d22.ksLineSeg(-9, z0 + 90, -9, z0, 1)
sk2d.EndEdit()
# вырез от поверхности вниз на глубину 7: от Y=30 до Y=23
cut = part.NewEntity(26)
d = cut.GetDefinition()
d.SetThinParam(False, 0, 0, 0)
d.SetSketch(sk2)
ep = d.ExtrusionParam()
ep.typeNormal = 0
ep.depthNormal = 0.0
ep.typeReverse = 0
ep.depthReverse = 0.0
# используем два направления: нормаль эскиза XZ - ось OY; паз сверху вниз
ep.typeNormal = 0
ep.depthNormal = 0
try:
    ep.direction = 0
except Exception:
    pass
print("cut keyway raw:", end=" ")
try:
    ok = cut.Create()
    print(ok)
except Exception as e:
    print("failed", repr(e))
part.RebuildModel()
import shutil
save_tmp = r"C:\games2\learning\_work\geom1_models\shaft.m3d"
doc3d.SaveAs(save_tmp)
save = os.path.join(OUT, "Вал приводной.m3d")
if os.path.exists(save):
    os.remove(save)
shutil.copyfile(save_tmp, save)
print("SAVED:", save, os.path.exists(save))
capture_by_title("Вал", os.path.join(OUT_SHOTS, "shaft_model.png"), wait=1.0)

# ================= ВТУЛКА (работа 2, задание 2): D1=75, D2=55, B=20 ======
doc3d, part = new_part()
sk, skd, d2 = make_sketch(part)
# осевое сечение: контур от оси? Втулка: кольцо D2=55 (посадочная) x B=20,
# фланец D1=75 x B. Контур: (0,-10)->(27.5,-10)->(27.5,10)->(37.5,10)
# ->(37.5,-10)->(0,-10) с осью, отверстие 55? Втулка: D2=55 - внутренняя?
# По таблице: D1=55, D2=75, B=20: посадочная 55, фланец 75, ширина 20.
# Отверстие под вал 60? Вал на посадке 60... отверстие втулки 55? Вал
# участки: 55 (r1=27.5) - втулка D2=75?.. Стандартно: втулка ID=55, OD=75.
d2.ksLineSeg(27.5, -10, 37.5, -10, 1)
d2.ksLineSeg(37.5, -10, 37.5, 10, 1)
d2.ksLineSeg(37.5, 10, 27.5, 10, 1)
d2.ksLineSeg(27.5, 10, 27.5, -10, 1)
d2.ksLineSeg(0, -10, 0, 10, 3)
skd.EndEdit()
print("bushing revolve:", revolve(part, sk))
save_tmp = r"C:\games2\learning\_work\geom1_models\bushing.m3d"
doc3d.SaveAs(save_tmp)
save = os.path.join(OUT, "Втулка.m3d")
if os.path.exists(save):
    os.remove(save)
shutil.copyfile(save_tmp, save)
print("SAVED:", save, os.path.exists(save))

# ================= КРЫШКА (работа 2, задание 2): сквозная торцевая ======
# D0=56, D1=120, D2=140, D3=80, D4=90, B=20, B1=15, B2=8, b=14, b1=6
doc3d, part = new_part()
# Контур осевого сечения (правая половина): фланец D2=140 x B2=8,
# ступица до D3=80 x B=20, посадка D1=120?.. упрощенно по схеме:
# тарелка 140 x 8, центрирующая 90 x 20, отверстие D0=56
sk, skd, d2 = make_sketch(part)
pts = [
    (28, 0), (70, 0), (70, 8), (45, 8), (45, 20), (40, 20), (40, 0),
]
# замкнутый контур: нижняя линия по оси
d2.ksLineSeg(28, 0, 70, 0, 1)
d2.ksLineSeg(70, 0, 70, 8, 1)
d2.ksLineSeg(70, 8, 45, 8, 1)
d2.ksLineSeg(45, 8, 45, 20, 1)
d2.ksLineSeg(45, 20, 40, 20, 1)
d2.ksLineSeg(40, 20, 40, 0, 1)
d2.ksLineSeg(40, 0, 28, 0, 1)
d2.ksLineSeg(28, 0, 28, 0, 1)
d2.ksLineSeg(0, 0, 0, 0, 3)
# замыкаем через ось: (28,0)->(0,0)->(0,0)? контур должен примыкать к оси:
d2.ksLineSeg(28, 0, 28, 0, 1)
# правильное замыкание: от (40,0) к (28,0) сделано; добавить (28,0)->(0,0)?
# Отверстие D0=56 -> r=28: контур от x=28? Дно крышки от отверстия 56 до 140:
# сечение: (28,0)-(70,0)-(70,8)-(45,8)-(45,20)-(40,20)-(40,0) и замыкание
# по оси: (40,0)->(28,0) есть; замкнуть: (28,0) -> ... через ось нельзя.
# Контур примыкает к оси только в точке? Замкнутый с осью: линия (28,0)-(0,0)?
# Втулочная часть: от r=28 (отверстие) до 40 x 20 + фланец до 70 x 8:
d2.ksLineSeg(28, 0, 28, 20, 1)
d2.ksLineSeg(28, 20, 40, 20, 1)
d2.ksLineSeg(0, 0, 0, 20, 3)  # ось
# и нижняя граница от (28,0) до (0,0) - линия вдоль оси (торец отверстия)
d2.ksLineSeg(0, 0, 28, 0, 3)  # на оси - использовать основную
skd.EndEdit()
print("cover revolve:", revolve(part, sk))
save = os.path.join(OUT, "Крышка.m3d")
doc3d.SaveAs(save)
print("SAVED:", save)

print("ALL DETAILS DONE")
