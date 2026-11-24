# -*- coding: utf-8 -*-
"""Диагностика: замкнутость контура профиля впадины."""
import math
import sys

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
_, P2 = circle_intersect(0, Rd, s, 0, 0, Rd)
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

doc3d = kompas.Document3D()
doc3d.Create(False, True)
part = doc3d.GetPart(-1)
sk = part.NewEntity(5)
skd = sk.GetDefinition()
skd.SetPlane(part.GetDefaultEntity(2))
sk.Create()
d2 = skd.BeginEdit()

ST = 1
results = []
results.append(("line F4-P4", d2.ksLineSeg(F4[0], F4[1], P4[0], P4[1], ST)))
results.append(("arc P3(P4->P2) d=-1", d2.ksArcByPoint(P3[0], P3[1], Rarc, P4[0], P4[1], P2[0], P2[1], -1, ST)))
results.append(("arc P4->P2 d=1", d2.ksArcByPoint(P3[0], P3[1], Rarc, P4[0], P4[1], P2[0], P2[1], 1, ST)))
results.append(("line P2-Ttop", d2.ksLineSeg(P2[0], P2[1], T_top[0], T_top[1], ST)))
results.append(("arc3 Ttop", d2.ksArcBy3Points(T_top[0], T_top[1], 0, Ra, T_top_m[0], T_top_m[1], ST)))
results.append(("line Ttopm-P2m", d2.ksLineSeg(T_top_m[0], T_top_m[1], P2m[0], P2m[1], ST)))
results.append(("arc P3m(P2m->P4m) d=-1", d2.ksArcByPoint(P3m[0], P3m[1], Rarc, P2m[0], P2m[1], P4m[0], P4m[1], -1, ST)))
results.append(("line P4m-F4m", d2.ksLineSeg(P4m[0], P4m[1], F4m[0], F4m[1], ST)))
midF = (ang4 + 2 * ang5 - math.atan2(F4m[1], F4m[0])) / 2
angF4 = math.atan2(F4[1], F4[0])
angF4m = math.atan2(F4m[1], F4m[0])
Fmid = (Rf * math.cos((angF4 + angF4m) / 2), Rf * math.sin((angF4 + angF4m) / 2))
results.append(("arc3 F4", d2.ksArcBy3Points(F4[0], F4[1], Fmid[0], Fmid[1], F4m[0], F4m[1], ST)))
results.append(("axis", d2.ksLineSeg(0, -5, 0, Rf + 10, 3)))

for name, res in results:
    print(name, "->", res)

# Число объектов в эскизе
try:
    print("objects in sketch:", d2.ksGetViewObjCount(1) if False else "n/a")
except Exception:
    pass
skd.EndEdit()
part.RebuildModel()
print("part objects:", part.GetCountObj())
