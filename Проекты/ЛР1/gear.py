# -*- coding: utf-8 -*-
"""ЛР1, работа 1: модель зубчатой шестерни в КОМПАС-3D через API.

m = 10, z = 20. Профиль впадины зуба строится дугами по вычисленным
точкам; при недоступности дуг используется полилиния.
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

# ----------------- математика профиля зуба -----------------
m, z = 10.0, 20
Ra = m * (z + 2) / 2
Rd = m * z / 2
Rb = Rd * math.cos(math.radians(20))
Rf = m * (z - 2.5) / 2
s = 0.5 * math.pi * m
Rarc = Rd / 6


def circle_intersect(cx1, cy1, r1, cx2, cy2, r2):
    dx, dy = cx2 - cx1, cy2 - cy1
    d = math.hypot(dx, dy)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(r1 * r1 - a * a, 0))
    xm, ym = cx1 + a * dx / d, cy1 + a * dy / d
    return ((xm + h * dy / d, ym - h * dx / d),
            (xm - h * dy / d, ym + h * dx / d))


P1 = (0.0, Rd)
P2 = max(circle_intersect(0, Rd, s, 0, 0, Rd), key=lambda p: p[0])
P3 = max(circle_intersect(P2[0], P2[1], Rarc, 0, 0, Rb), key=lambda p: p[0])
P4 = min(circle_intersect(P3[0], P3[1], Rarc, 0, 0, Rb), key=lambda p: p[0])
ang4 = math.atan2(P4[1], P4[0])
F4 = (Rf * math.cos(ang4), Rf * math.sin(ang4))
P5 = max(circle_intersect(0, Rd, 0.75 * m, 0, 0, Rd), key=lambda p: p[0])
ang5 = math.atan2(P5[1], P5[0])
T_top = max(circle_intersect(P3[0], P3[1], Rarc, 0, 0, Ra), key=lambda p: p[1])
angTop = math.atan2(T_top[1], T_top[0])
angTopMir = 2 * ang5 - angTop
T_top_m = (Ra * math.cos(angTopMir), Ra * math.sin(angTopMir))


def mirror(pt):
    a = 2 * ang5
    return (pt[0] * math.cos(a) + pt[1] * math.sin(a),
            -pt[0] * math.sin(a) + pt[1] * math.cos(a))


P3m, P4m, F4m, P2m = mirror(P3), mirror(P4), mirror(F4), mirror(P2)


def arc_mid_point(center, p1, p2, radius):
    a1 = math.atan2(p1[1] - center[1], p1[0] - center[0])
    a2 = math.atan2(p2[1] - center[1], p2[0] - center[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    am = a1 + da / 2
    return (center[0] + radius * math.cos(am),
            center[1] + radius * math.sin(am))


def ring_mid(p1, p2, radius):
    """Точка на окружности радиуса radius между углами p1 и p2."""
    a1 = math.atan2(p1[1], p1[0])
    a2 = math.atan2(p2[1], p2[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    am = a1 + da / 2
    return (radius * math.cos(am), radius * math.sin(am))


# Точки профиля впадины
MP = arc_mid_point(P3, P4, P2, Rarc)          # на дуге P3 (левая боковая)
ML = ring_mid(P2, T_top, Ra + 2.0)            # выпуклость боковой к выступам
TMID = ring_mid(T_top, T_top_m, Ra)           # вершина впадины на выступах
MR = ring_mid(T_top_m, P2m, Ra + 2.0)         # правая боковая выпуклость
MPm = arc_mid_point(P3m, P2m, P4m, Rarc)      # правая боковая на дуге P3m
FMID = ring_mid(F4, F4m, Rf)                  # низ впадины на впадинной

# Замкнутый контур впадины: список вершин полилинии
PROFILE = [F4, P4, MP, P2, ML, T_top, TMID, T_top_m, MR, P2m, MPm, P4m,
           F4m, FMID]

print("profile points:", len(PROFILE))

# ----------------- построение -----------------
doc3d = kompas.Document3D()
doc3d.Create(False, True)
part = doc3d.GetPart(-1)


def make_sketch(plane_type):
    sk = part.NewEntity(5)
    sk_def = sk.GetDefinition()
    plane = part.GetDefaultEntity(plane_type)
    sk_def.SetPlane(plane)
    sk.Create()
    doc2d = sk_def.BeginEdit()
    return sk, sk_def, doc2d


def extrude(sk, depth, operation=24):
    """Двунаправленное выдавливание (эквивалент средней плоскости)."""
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


# --- 1. Заготовка ---
sk1, sk1d, d2d1 = make_sketch(2)
d2d1.ksCircle(0, 0, Ra, 1)
sk1d.EndEdit()
extrude(sk1, 60.0, 24)

# --- 2. Фаска 4x45 ---
try:
    ch = part.NewEntity(33)
    chd = ch.GetDefinition()
    chd.SetChamferParam(True, 4.0, 4.0)
    ok = ch.Create()
    print("chamfer:", ok)
    part.RebuildModel()
except Exception as e:
    print("chamfer failed:", repr(e))

# --- 3. Профиль впадины (дуги по 3 точкам) ---
sk2, sk2d, d2d2 = make_sketch(2)
ST = 1
n = len(PROFILE)
for i in range(n):
    x1, y1 = PROFILE[i]
    x2, y2 = PROFILE[(i + 1) % n]
    d2d2.ksLineSeg(x1, y1, x2, y2, ST)
# осевая линия
d2d2.ksLineSeg(0, -5, 0, Rf + 10, 3)
sk2d.EndEdit()

# --- 4. Вырез профиля впадины ---
cut = part.NewEntity(26)
cutd = cut.GetDefinition()
cutd.SetThinParam(False, 0, 0, 0)
cutd.SetSideParam(True, 3, 60.0)
cutd.SetSideParam(False, 3, 60.0)
cutd.SetSketch(sk2)
ok = cut.Create()
print("cut profile:", ok)
part.RebuildModel()

# --- 5. Массив по концентрической сетке ---
arr = part.NewEntity(38)
arrd = arr.GetDefinition()
arrd.SetAxis(part.GetDefaultEntity(72))  # o3d_axisOY
arrd.count1 = 20
arrd.count2 = 1
pa = arrd.PartArray()
pa.Add(cut)
ok = arr.Create()
print("array:", ok)
part.RebuildModel()

# --- 6. Ступица ---
sk3, sk3d, d2d3 = make_sketch(2)
d2d3.ksCircle(0, 0, 50, 1)
sk3d.EndEdit()
extrude(sk3, 90.0, 25)

# --- 7. Отверстие и шпоночный паз ---
sk4, sk4d, d2d4 = make_sketch(2)
d2d4.ksCircle(0, 0, 30, 1)
d2d4.ksLineSeg(-9, 22, 9, 22, 1)
d2d4.ksLineSeg(9, 22, 9, 34.4, 1)
d2d4.ksLineSeg(9, 34.4, -9, 34.4, 1)
d2d4.ksLineSeg(-9, 34.4, -9, 22, 1)
sk4d.EndEdit()
cut2 = part.NewEntity(26)
cut2d = cut2.GetDefinition()
cut2d.SetThinParam(False, 0, 0, 0)
cut2d.SetSideParam(True, 3, 90.0)
cut2d.SetSideParam(False, 3, 90.0)
cut2d.SetSketch(sk4)
ok = cut2.Create()
print("cut hole+keyway:", ok)
part.RebuildModel()

save_path = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1\Шестерня.m3d"
doc3d.SaveAs(save_path)
print("SAVED:", save_path)
