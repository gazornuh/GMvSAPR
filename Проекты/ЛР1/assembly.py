# -*- coding: utf-8 -*-
"""ЛР1, работа 3: сборка узла приводной шестерни.

Компоненты (вал, шестерня, втулка, крышка) строятся со смещением вдоль
оси OZ, соответствующим их посадке на вал, после чего вставляются в
сборку в начало координат - узел получается собранным без сопряжений.
"""
import math
import os
import shutil

import pythoncom
import win32com.client
from win32com.client import gencache

pythoncom.CoInitialize()
mod = gencache.EnsureModule("{0422828C-F174-495E-AC5D-D31014DBBE87}", 0, 1, 0)
kompas = mod.KompasObject(win32com.client.Dispatch(
    "KOMPAS.Application.5")._oleobj_.QueryInterface(pythoncom.IID_IDispatch))
kompas.Visible = True

TMP = r"C:\games2\learning\_work\asm"
os.makedirs(TMP, exist_ok=True)


def new_doc(part_mode=True):
    doc3d = kompas.Document3D()
    doc3d.Create(False, part_mode)
    return doc3d, doc3d.GetPart(-1)


def make_sketch(part, plane_type):
    sk = part.NewEntity(5)
    sk_def = sk.GetDefinition()
    sk_def.SetPlane(part.GetDefaultEntity(plane_type))
    sk.Create()
    return sk, sk_def, sk_def.BeginEdit()


def revolve(part, sk, angle=360.0):
    op = part.NewEntity(27)
    d = op.GetDefinition()
    d.SetThinParam(False, 0, 0, 0)
    d.SetSideParam(True, angle)
    d.SetSketch(sk)
    ok = op.Create()
    part.RebuildModel()
    print("revolve:", ok)
    return ok


def save_and_copy(doc3d, tmp_name, final_name):
    tmp = os.path.join(TMP, tmp_name)
    doc3d.SaveAs(tmp)
    final = os.path.join(TMP, final_name)
    if os.path.exists(final):
        os.remove(final)
    shutil.copyfile(tmp, final)
    print("saved:", final)
    return final


# ---------- 1. Вал (без изменений, z = 0..365) ----------
doc3d, part = new_doc()
sk, skd, d2 = make_sketch(part, 2)
R, L = 30.0, 365.0
r1, r2_, r3 = 27.5, 35.0, 15.5
l1, l2, l3, l4 = 40.0, 100.0, 84.0, 36.0
zA, zB, zC, zD, zE = l4, l4 + 45, l4 + 45 + l3, l4 + 45 + l3 + l2, L
segs = [
    ((0, 0), (r3, 0)), ((r3, 0), (r3, zA)), ((r3, zA), (r2_, zA)),
    ((r2_, zA), (r2_, zB)), ((r2_, zB), (R, zB)), ((R, zB), (R, zC)),
    ((R, zC), (r1, zC)), ((r1, zC), (r1, zD)), ((r1, zD), (r2_, zD)),
    ((r2_, zD), (r2_, zE)), ((r2_, zE), (R, zE)), ((R, zE), (R, zE - 60)),
    ((R, zE - 60), (15.5, zE - 60)), ((15.5, zE - 60), (15.5, zE)),
    ((15.5, zE), (0, zE)), ((0, zE), (0, 0)),
]
for (x1, y1), (x2, y2) in segs:
    d2.ksLineSeg(x1, y1, x2, y2, 1)
d2.ksLineSeg(0, -5, 0, L + 5, 3)
skd.EndEdit()
revolve(part, sk)
shaft = save_and_copy(doc3d, "shaft.m3d", "Вал приводной.m3d")
doc3d.close()

# ---------- 2. Шестерня со сдвигом +93 (посадка z = 81..165) ----------
SHIFT = 93.0
doc3d, part = new_doc()
m, z = 10.0, 20
Ra = m * (z + 2) / 2
Rb = Rd = m * z / 2 * math.cos(math.radians(20))
Rf = m * (z - 2.5) / 2
s = 0.5 * math.pi * m
delta_d = (s / 2) / Rd
delta_a = delta_d * 0.55
delta_f = delta_d * 1.08
Rcut = Ra + 3.0
STEP = 2 * math.pi / z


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


def new_sk():
    return make_sketch(part, 3)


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
    part.RebuildModel()
    print("extrude:", operation, ok)
    return op


sk1, sk1d, d2d1 = new_sk()
d2d1.ksCircle(0, SHIFT, Ra, 1)
sk1d.EndEdit()
extrude(sk1, 60.0, 24)

ch = part.NewEntity(33)
ch.GetDefinition().SetChamferParam(True, 4.0, 4.0)
print("chamfer:", ch.Create())
part.RebuildModel()

fails = 0
for k in range(z):
    pts = [(x, y + SHIFT) for (x, y) in profile_points(k * STEP)]
    sk2, sk2d, d2d2 = new_sk()
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        d2d2.ksLineSeg(x1, y1, x2, y2, 1)
    d2d2.ksLineSeg(0, SHIFT + Rf - 5, 0, SHIFT + Rcut + 5, 3)
    sk2d.EndEdit()
    cut = part.NewEntity(26)
    d = cut.GetDefinition()
    d.SetThinParam(False, 0, 0, 0)
    d.SetSketch(sk2)
    ep = d.ExtrusionParam()
    ep.typeNormal = 0
    ep.depthNormal = 30.0
    ep.typeReverse = 0
    ep.depthReverse = 30.0
    if not cut.Create():
        fails += 1
    part.RebuildModel()
print("teeth fails:", fails)

sk3, sk3d, d2d3 = new_sk()
d2d3.ksCircle(0, SHIFT, 50, 1)
sk3d.EndEdit()
extrude(sk3, 90.0, 25)

sk4, sk4d, d2d4 = new_sk()
d2d4.ksCircle(0, SHIFT, 30, 1)
d2d4.ksLineSeg(-9, SHIFT + 22, 9, SHIFT + 22, 1)
d2d4.ksLineSeg(9, SHIFT + 22, 9, SHIFT + 34.4, 1)
d2d4.ksLineSeg(9, SHIFT + 34.4, -9, SHIFT + 34.4, 1)
d2d4.ksLineSeg(-9, SHIFT + 34.4, -9, SHIFT + 22, 1)
sk4d.EndEdit()
cut2 = part.NewEntity(26)
d = cut2.GetDefinition()
d.SetThinParam(False, 0, 0, 0)
d.SetSketch(sk4)
ep = d.ExtrusionParam()
ep.typeNormal = 0
ep.depthNormal = 45.0
ep.typeReverse = 0
ep.depthReverse = 45.0
print("cut hole+keyway:", cut2.Create())
part.RebuildModel()
gear = save_and_copy(doc3d, "gear_shift.m3d", "Шестерня_в_узле.m3d")
doc3d.close()

# ---------- 3. Втулка со сдвигом +165 (посадка z = 165..265) ----------
SHIFT = 165.0
doc3d, part = new_doc()
sk, skd, d2 = make_sketch(part, 2)
d2.ksLineSeg(27.5, SHIFT - 10, 37.5, SHIFT - 10, 1)
d2.ksLineSeg(37.5, SHIFT - 10, 37.5, SHIFT + 10, 1)
d2.ksLineSeg(37.5, SHIFT + 10, 27.5, SHIFT + 10, 1)
d2.ksLineSeg(27.5, SHIFT + 10, 27.5, SHIFT - 10, 1)
d2.ksLineSeg(0, SHIFT - 12, 0, SHIFT + 12, 3)
skd.EndEdit()
revolve(part, sk)
bushing = save_and_copy(doc3d, "bushing_shift.m3d", "Втулка_в_узле.m3d")
doc3d.close()

# ---------- 4. Крышка со сдвигом +355 (примыкает к торцу вала) ----------
SHIFT = 355.0
doc3d, part = new_doc()
sk, skd, d2 = make_sketch(part, 2)
for (x1, y1), (x2, y2) in [
    ((28, SHIFT), (70, SHIFT)), ((70, SHIFT), (70, SHIFT + 8)),
    ((70, SHIFT + 8), (45, SHIFT + 8)), ((45, SHIFT + 8), (45, SHIFT + 20)),
    ((45, SHIFT + 20), (28, SHIFT + 20)), ((28, SHIFT + 20), (28, SHIFT)),
]:
    d2.ksLineSeg(x1, y1, x2, y2, 1)
d2.ksLineSeg(0, SHIFT - 2, 0, SHIFT + 22, 3)
skd.EndEdit()
revolve(part, sk)
cover = save_and_copy(doc3d, "cover_shift.m3d", "Крышка_в_узле.m3d")
doc3d.close()

# ---------- 5. Сборка узла ----------
doc3d, part = new_doc(part_mode=False)
print("assembly created:", bool(part))
for path in (shaft, gear, bushing, cover):
    ok = doc3d.SetPartFromFile(path, part, True)
    print("insert:", os.path.basename(path), "->", ok)
part.RebuildModel()

asm = save_and_copy(doc3d, "Узел_шестерни.m3d", "Узел_шестерни.m3d")
print("ASSEMBLY DONE:", asm)
