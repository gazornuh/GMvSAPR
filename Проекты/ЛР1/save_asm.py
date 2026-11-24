# -*- coding: utf-8 -*-
"""Сохранение открытой сборки узла."""
import os
import shutil
import sys
import time

import pythoncom
import win32com.client
from win32com.client import gencache

pythoncom.CoInitialize()
mod = gencache.EnsureModule("{0422828C-F174-495E-AC5D-D31014DBBE87}", 0, 1, 0)
kompas = mod.KompasObject(win32com.client.Dispatch(
    "KOMPAS.Application.5")._oleobj_.QueryInterface(pythoncom.IID_IDispatch))

doc3d = kompas.ActiveDocument3D()
print("active doc:", bool(doc3d))

tmp = r"C:\games2\learning\_work\asm\unit.m3d"
if os.path.exists(tmp):
    os.remove(tmp)
print("SaveAs:", doc3d.SaveAs(tmp))
print("tmp exists:", os.path.exists(tmp))

final = r"C:\games2\learning\Геометрическое моделирование\Проекты\ЛР1\Узел_шестерни.m3d"
if os.path.exists(final):
    os.remove(final)
shutil.copyfile(tmp, final)
print("SAVED:", final, os.path.getsize(final))
