# -*- coding: utf-8 -*-
"""Отладка камеры: два вида звезды."""
import math
import os
import sys

import pygame
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solar  # noqa: E402
from OpenGL.GL import *  # noqa: F403
from OpenGL.GLU import gluPerspective, gluLookAt  # noqa: E402

pygame.init()
pygame.display.set_mode((800, 600), pygame.DOUBLEBUF | pygame.OPENGL)
scene = solar.Scene()


def frame(eye, name):
    glClearColor(0.02, 0.03, 0.07, 1)
    glClear(16640)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_NORMALIZE)
    glShadeModel(GL_SMOOTH)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(50, 800 / 600, 0.5, 5000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(eye[0], eye[1], eye[2], 0, 0, 0, 0, 1, 0)

    glLightfv(GL_LIGHT0, GL_POSITION, (0.0, 0.0, 0.0, 1.0))
    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 0.55)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.0035)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 0.9, 0.45, 1))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 0.9, 0.5, 1))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.05, 0.05, 0.08, 1))
    glEnable(GL_LIGHT0)

    scene.sun.draw()
    glFinish()
    data = glReadPixels(0, 0, 800, 600, GL_RGB, GL_UNSIGNED_BYTE)
    img = Image.frombytes("RGB", (800, 600), data).transpose(Image.FLIP_TOP_BOTTOM)
    img.save(os.path.join(r"C:\games2\learning\_work\geom3_shots", name))
    print("saved", name, "eye=", eye)
    pygame.display.flip()
    pygame.time.wait(250)


frame((0, 0, 60), "cam_close.png")
frame((340, 240, -238), "cam_far.png")
pygame.quit()
