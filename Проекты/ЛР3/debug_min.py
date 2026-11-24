# -*- coding: utf-8 -*-
"""Минимальный отладочный рендер: звезда + 2 планеты."""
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
pygame.display.set_mode((1024, 700), pygame.DOUBLEBUF | pygame.OPENGL)
scene = solar.Scene()

def frame(cam_dist, pitch, yaw, name):
    glClearColor(0.02, 0.03, 0.07, 1)
    glClear(16640)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_NORMALIZE)
    glShadeModel(GL_SMOOTH)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(50, 1024 / 700, 1, 4000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    ex = cam_dist * math.cos(math.radians(pitch)) * math.cos(math.radians(yaw))
    ey = cam_dist * math.sin(math.radians(pitch))
    ez = cam_dist * math.cos(math.radians(pitch)) * math.sin(math.radians(yaw))
    gluLookAt(ex, ey, ez, 0, 0, 0, 0, 1, 0)

    glLightfv(GL_LIGHT0, GL_POSITION, (0.0, 0.0, 0.0, 1.0))
    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 0.55)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.0035)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, 0.0)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 0.9, 0.45, 1))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 0.9, 0.5, 1))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.05, 0.05, 0.08, 1))
    glEnable(GL_LIGHT0)

    scene.sun.draw()
    # Марс на фиксированной позиции
    glPushMatrix()
    glTranslatef(106, 0, 0)
    scene.planets[3].sphere.draw()
    glPopMatrix()
    # Сатурн
    glPushMatrix()
    glTranslatef(0, 0, -182)
    scene.planets[5].sphere.draw()
    glPopMatrix()

    pygame.display.flip() if False else None
    glFinish()
    data = glReadPixels(0, 0, 1024, 700, GL_RGB, GL_UNSIGNED_BYTE)
    img = Image.frombytes("RGB", (1024, 700), data).transpose(Image.FLIP_TOP_BOTTOM)
    img.save(os.path.join(r"C:\games2\learning\_work\geom3_shots", name))
    print("saved", name)
    pygame.display.flip()
    pygame.time.wait(300)

frame(480, 30, -35, "debug_1.png")
frame(300, 10, -80, "debug_2.png")
pygame.quit()
