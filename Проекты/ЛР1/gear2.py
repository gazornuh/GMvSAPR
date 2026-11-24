# -*- coding: utf-8 -*-
"""ЛР1, работа 1: модель зубчатой шестерни m=10, z=20 через API КОМПАС.

Профиль впадины зуба строится приближенно: дуга по окружности выступов,
боковые поверхности (приближение эвольвенты дугой), линии ножек и дуга
по окружности впадин. Контур замкнут, вырезается выдавливанием,
копируется массивом по концентрической сетке (20 зубьев).
"""
import math
import os

import pythoncom
import win32com.client
from win32com.client import gencache

pythoncom.CoInitialize()
mod = gencache.EnsureModule("{0422828C-F174-495E-AC5D-D31014DBBE87}", 0, 1, 0)
kompas = mod.KompasObject(win32com.client.Dispatch(
    "KOMPAS.Application.5")._oleobj_.QueryInterface(pythoncom.IID_IDispatch))
kompas.Visible = True

# ----------------- параметры зубчатого колеса -----------------
m, z = 10.0, 20
Ra = m * (z + 2) / 2          # 110
Rd = m * z / 2                # 100
Rb = Rd * math.cos(math.radians(20))  # 93.97
Rf = m * (z - 2.5) / 2        # 87.5
s = 0.5 * math.pi * m         # 15.708 - ширина впадины по делительной

# Угловые полуширины впадины на характерных окружностях (радианы)
delta_d = (s / 2) / Rd        # 4.5 град
delta_a = delta_d * 0.55      # к выступу впадина уже
delta_f = delta_d * 1.08      # у впадин шире

# Осевая линия впадины направлена вдоль +X эскиза (угол 0)
# Контур выреза поднят на 3 мм над поверхностью заготовки, чтобы
# границы выреза не совпадали с поверхностью детали
Rcut = Ra + 3.0


def polar(r, ang):
    return (r * math.cos(ang), r * math.sin(ang))


# Точки правой половины профиля (углы от оси впадины)
FL = polar(Rf, -delta_f)                 # низ впадины, левая точка
FB = polar(Rb, -delta_f * 0.92)          # конец ножки на основной окружности
PB = polar(Rb, -delta_d * 0.93)          # начало боковой поверхности
PD = polar((Rb + Rcut) / 2, -delta_d * 0.72)  # середина боковой
PA = polar(Rcut, -delta_a)               # конец боковой (над выступами)
TA = polar(Rcut, 0)                      # вершина впадины (над выступами)
PA2 = polar(Rcut, delta_a)
PD2 = polar((Rb + Rcut) / 2, delta_d * 0.72)
PB2 = polar(Rb, delta_d * 0.93)
FB2 = polar(Rb, delta_f * 0.92)
FR = polar(Rf, delta_f)
TF = polar(Rf, 0)

# ----------------- построение -----------------
doc3d = kompas.Document3D()
doc3d.Create(False, True)
part = doc3d.GetPart(-1)


def make_sketch(plane_type):
    sk = part.NewEntity(5)
    sk_def = sk.GetDefinition()
    sk_def.SetPlane(part.GetDefaultEntity(plane_type))
    sk.Create()
    return sk, sk_def, sk_def.BeginEdit()


def extrude(sk, depth, operation=24):
    op = part.NewEntity(operation)
    d = op.GetDefinition()
    d.SetThinParam(False, 0, 0, 0)
    d.SetSketch(sk)
    ep = d.ExtrusionParam()
    ep.typeNormal = 0
    ep.depthNormal = depth / 2.0
    ep.typeReverse = 0
    ep.depthReverse = depth / 2.0
    ok = op.Create()
    print("extrude:", operation, "ok=", ok)
    part.RebuildModel()
    return op


# --- 1. Заготовка: цилиндр da=220, длина 60, средняя плоскость ---
sk1, sk1d, d2d1 = make_sketch(2)
d2d1.ksCircle(0, 0, Ra, 1)
sk1d.EndEdit()
extrude(sk1, 60.0, 24)

# --- 2. Фаска 4x45 на ребрах цилиндра ---
ch = part.NewEntity(33)
chd = ch.GetDefinition()
chd.SetChamferParam(True, 4.0, 4.0)
print("chamfer:", ch.Create())
part.RebuildModel()

# --- 3. Профиль впадины зуба (полилиния по вычисленным точкам) ---
sk2, sk2d, d2d2 = make_sketch(2)
ST = 1
POLY = [FL, FB, PD, PA, TA, PA2, PD2, FB2, FR, TF, FL]
for i in range(len(POLY) - 1):
    x1, y1 = POLY[i]
    x2, y2 = POLY[i + 1]
    d2d2.ksLineSeg(x1, y1, x2, y2, ST)
# осевая линия впадины
d2d2.ksLineSeg(Rf - 5, 0, Rcut + 5, 0, 3)
sk2d.EndEdit()

# --- 4. Вырез впадины (двунаправленно на 30+30 = сквозной) ---
cut = part.NewEntity(26)
cutd = cut.GetDefinition()
cutd.SetThinParam(False, 0, 0, 0)
cutd.SetSketch(sk2)
ep = cutd.ExtrusionParam()
ep.typeNormal = 0
ep.depthNormal = 30.0
ep.typeReverse = 0
ep.depthReverse = 30.0
print("cut profile:", cut.Create())
part.RebuildModel()

# --- 5. Массив: 20 копий выреза вокруг оси ---
arr = part.NewEntity(38)
arrd = arr.GetDefinition()
for axis_type in (72, 73, 71):
    try:
        arrd.SetAxis(part.GetDefaultEntity(axis_type))
        print("axis", axis_type, "set ok")
        break
    except Exception as e:
        print("axis", axis_type, "failed:", repr(e))
arrd.count1 = 20
arrd.count2 = 1
arrd.step1 = 18.0   # 360/20
arrd.PartArray().Add(cut)
ok = arr.Create()
print("array:", ok)
if not ok:
    # вариант без явного шага
    arrd.step1 = 0.0
    ok = arr.Create()
    print("array (step 0):", ok)
part.RebuildModel()

# --- 6. Ступица: цилиндр 100, длина 90 ---
sk3, sk3d, d2d3 = make_sketch(2)
d2d3.ksCircle(0, 0, 50, 1)
sk3d.EndEdit()
extrude(sk3, 90.0, 25)

# --- 7. Отверстие 60 и шпоночный паз 18x12.4 ---
sk4, sk4d, d2d4 = make_sketch(2)
d2d4.ksCircle(0, 0, 30, 1)
# паз: прямоугольник поверх отверстия (ширина 18 по X, вверх до 30+4.4)
d2d4.ksLineSeg(-9, 22, 9, 22, 1)
d2d4.ksLineSeg(9, 22, 9, 34.4, 1)
d2d4.ksLineSeg(9, 34.4, -9, 34.4, 1)
d2d4.ksLineSeg(-9, 34.4, -9, 22, 1)
sk4d.EndEdit()
cut2 = part.NewEntity(26)
cut2d = cut2.GetDefinition()
cut2d.SetThinParam(False, 0, 0, 0)
cut2d.SetSketch(sk4)
ep2 = cut2d.ExtrusionParam()
ep2.typeNormal = 0
ep2.depthNormal = 45.0
ep2.typeReverse = 0
ep2.depthReverse = 45.0
print("cut hole+keyway:", cut2.Create())
part.RebuildModel()

save_path = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1\Шестерня.m3d"
doc3d.SaveAs(save_path)
print("SAVED:", save_path)
