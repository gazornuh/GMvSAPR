# -*- coding: utf-8 -*-
"""Отладка: треугольник, чтение буфера ДО flip, версия контекста."""
import os
import sys

import pygame
from PIL import Image

from OpenGL.GL import *  # noqa: F403
from OpenGL.GLU import gluPerspective, gluLookAt  # noqa: E402

pygame.init()
pygame.display.set_mode((800, 600), pygame.DOUBLEBUF | pygame.OPENGL)
print("GL_VERSION:", glGetString(GL_VERSION).decode())
print("GL_RENDERER:", glGetString(GL_RENDERER).decode())

glClearColor(0.1, 0.1, 0.25, 1)
glClear(16640)
glDisable(GL_LIGHTING)
glDisable(GL_DEPTH_TEST)

glMatrixMode(GL_PROJECTION)
glLoadIdentity()
gluPerspective(50, 800 / 600, 0.1, 100)
glMatrixMode(GL_MODELVIEW)
glLoadIdentity()
gluLookAt(0, 0, 5, 0, 0, 0, 0, 1, 0)

glBegin(GL_TRIANGLES)
glColor3f(1, 0, 0)
glVertex3f(-1, -0.5, 0)
glColor3f(0, 1, 0)
glVertex3f(1, -0.5, 0)
glColor3f(0, 0, 1)
glVertex3f(0, 1, 0)
glEnd()

glFinish()
data = glReadPixels(0, 0, 800, 600, GL_RGB, GL_UNSIGNED_BYTE)
img = Image.frombytes("RGB", (800, 600), data).transpose(Image.FLIP_TOP_BOTTOM)
img.save(r"C:\games2\learning\_work\geom3_shots\debug_tri.png")
print("saved before flip")
pygame.display.flip()
pygame.time.wait(500)
pygame.quit()
