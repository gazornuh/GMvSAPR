# -*- coding: utf-8 -*-
"""Шестерня m=10, z=20 с осью вдоль глобальной OZ (для сборки узла)."""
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

m, z = 10.0, 20
Ra = m * (z + 2) / 2
Rb = Rd = m * z / 2 * math.cos(math.radians(20))  # основная
Rd0 = m * z / 2
Rf = m * (z - 2.5) / 2
s = 0.5 * math.pi * m
delta_d = (s / 2) / Rd0
delta_a = delta_d * 0.55
delta_f = delta_d * 1.08
Rcut = Ra + 3.0


def polar(r, ang):
    return (r * math.cos(ang), r * math.sin(ang))


def profile_points(offset_angle):
    def p(r, ang):
        return polar(r, ang + offset_angle)
    return [
        p(Rf, -delta_f), p(Rb, -delta_f * 0.92), p(Rb, -delta_d * 0.93),
        p((Rb + Rcut) / 2, -delta_d * 0.72), p(Rcut, -delta_a),
        p(Rcut, delta_a), p((Rb + Rcut) / 2, delta_d * 0.72),
        p(Rb, delta_d * 0.93), p(Rf, delta_f),
    ]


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


def cut_through(sk, depth):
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
    return ok


# 1. Заготовка (эскиз на YZ, ось вращения вдоль эскизной OY = глобальной OZ)
sk1, sk1d, d2d1 = make_sketch(3)
d2d1.ksCircle(0, 0, Ra, 1)
sk1d.EndEdit()
extrude(sk1, 60.0, 24)

# 2. Фаска
ch = part.NewEntity(33)
ch.GetDefinition().SetChamferParam(True, 4.0, 4.0)
print("chamfer:", ch.Create())
part.RebuildModel()

# 3-4. 20 вырезов впадин (эскизы на YZ, осевая вдоль эскизной OY)
STEP = 2 * math.pi / z
fails = 0
for k in range(z):
    pts = profile_points(k * STEP)
    sk2, sk2d, d2d2 = make_sketch(3)
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        d2d2.ksLineSeg(x1, y1, x2, y2, 1)
    d2d2.ksLineSeg(0, Rf - 5, 0, Rcut + 5, 3)  # осевая вдоль OY эскиза
    sk2d.EndEdit()
    if not cut_through(sk2, 60.0):
        fails += 1
print("teeth fails:", fails)

# 5. Ступица
sk3, sk3d, d2d3 = make_sketch(3)
d2d3.ksCircle(0, 0, 50, 1)
sk3d.EndEdit()
extrude(sk3, 90.0, 25)

# 6. Отверстие 60 + шпоночный паз (паз вверх по эскизной Y = глобальная Z)
sk4, sk4d, d2d4 = make_sketch(3)
d2d4.ksCircle(0, 0, 30, 1)
d2d4.ksLineSeg(-9, 22, 9, 22, 1)
d2d4.ksLineSeg(9, 22, 9, 34.4, 1)
d2d4.ksLineSeg(9, 34.4, -9, 34.4, 1)
d2d4.ksLineSeg(-9, 34.4, -9, 22, 1)
sk4d.EndEdit()
print("cut hole+keyway:", cut_through(sk4, 90.0))

import shutil
save_tmp = r"C:\games2\learning\_work\geom1_models\gear_oz.m3d"
doc3d.SaveAs(save_tmp)
final = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1\Шестерня.m3d"
if os.path.exists(final):
    os.remove(final)
shutil.copyfile(save_tmp, final)
print("SAVED:", final)
