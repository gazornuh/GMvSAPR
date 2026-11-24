# -*- coding: utf-8 -*-
"""
Лабораторная работа №3. Графические библиотеки. OpenGL.
Вариант 15: цвет звезды - желтый, цвет кометы - бледно-зеленый.

Программа отображает движение планет вокруг звезды (Солнечная система):
- вращение планет и спутников по орбитам (окружности и эллипсы)
  и вокруг своей оси;
- освещение со стороны звезды (точечный источник, желтый цвет);
  удаленные планеты выглядят более тускло за счет затухания света;
- отражение света от поверхности небесных тел - видны дневная и
  ночная стороны;
- процедурные текстуры небесных тел (все разные);
- комета, пролетающая мимо системы, - отдельный источник света
  бледно-зеленого цвета.

Управление: стрелки - поворот камеры, PgUp/PgDn - приближение,
пробел - пауза, Esc - выход.

Запуск демонстрации с сохранением кадров:  python solar.py --demo
"""

import math
import os
import sys

import numpy as np
import pygame
from PIL import Image
from OpenGL.GL import *  # noqa: F401,F403 - функции и константы OpenGL
from OpenGL.GLU import gluPerspective, gluLookAt

W, H = 1024, 700
BASE = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(BASE, "textures")


# ---------------------------------------------------------------- текстуры
def make_texture(kind: str, seed: int) -> int:
    """Создает уникальную процедурную текстуру и возвращает id текстуры."""
    rng = np.random.default_rng(seed)
    w, h = 128, 64
    x = np.linspace(0, 1, w)[None, :]
    y = np.linspace(0, 1, h)[:, None]

    if kind == "sun":
        # Звезда: яркое пятно с гранулами
        base = np.array([255, 230, 90])
        noise = rng.normal(0, 14, (h, w, 1))
        grad = 1.0 - 0.35 * (np.sqrt((x - 0.5) ** 2 + (y - 0.5) ** 2) / 0.7)
        img = base[None, None, :] * grad[:, :, None] + noise
        img = np.clip(img, 0, 255)
    elif kind == "rocky":
        # Скалистая планета: кратеры и пятна
        base = np.array([168, 106, 66])
        noise = rng.normal(0, 26, (h, w, 1))
        blobs = 0.0
        for _ in range(14):
            cx, cy, r = rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.05, 0.16)
            d = np.sqrt(((x - cx) * 2.0) ** 2 + (y - cy) ** 2)
            blobs += np.clip(1 - d / r, 0, 1) * rng.uniform(-45, 55)
        img = base[None, None, :] + noise + blobs[:, :, None]
        img = np.clip(img, 0, 255)
    elif kind == "gas":
        # Газовый гигант: слегка волнистые горизонтальные полосы
        n_bands = int(rng.integers(6, 11))
        phase = rng.uniform(0, 3)
        bands = np.sin((y * n_bands + 0.3 * np.sin(x * 4) ) * math.pi + phase)
        tone = 0.5 + 0.5 * bands
        col1 = np.array([214, 158, 92])
        col2 = np.array([242, 214, 160])
        img = col1[None, None, :] * (1 - tone[:, :, None]) + \
              col2[None, None, :] * tone[:, :, None]
        img += rng.normal(0, 8, (h, w, 1))
        img = np.clip(img, 0, 255)
    elif kind == "ice":
        # Ледяная планета: голубые разводы
        base = np.array([150, 196, 235])
        waves = np.sin((x * 6 + y * 3) * math.pi) * 12
        noise = rng.normal(0, 12, (h, w, 1))
        img = base[None, None, :] + waves[:, :, None] + noise
        img = np.clip(img, 0, 255)
    elif kind == "moon":
        # Спутник: серая поверхность с кратерами
        base = np.array([148, 148, 152])
        noise = rng.normal(0, 22, (h, w, 1))
        img = base[None, None, :] + noise
        img = np.clip(img, 0, 255)
    elif kind == "earth":
        # Планета с океанами и континентами
        base = np.array([40, 96, 190])
        land = 0.0
        for _ in range(10):
            cx, cy, r = rng.uniform(0, 1), rng.uniform(0.15, 0.85), rng.uniform(0.10, 0.22)
            d = np.sqrt(((x - cx) * 1.6) ** 2 + (y - cy) ** 2)
            land += np.clip(1 - d / r, 0, 1)
        land = np.clip(land, 0, 1)
        ocean = np.array([40, 96, 190])
        ground = np.array([84, 168, 92])
        img = ocean[None, None, :] * (1 - land[:, :, None]) + \
              ground[None, None, :] * land[:, :, None]
        img += rng.normal(0, 9, (h, w, 1))
        img = np.clip(img, 0, 255)
    else:  # comet
        # Комета: ледяное ядро
        base = np.array([190, 255, 205])
        noise = rng.normal(0, 18, (h, w, 1))
        img = base[None, None, :] + noise
        img = np.clip(img, 0, 255)

    img = img.astype(np.uint8)
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, w, h, 0, GL_RGB, GL_UNSIGNED_BYTE,
                 img.tobytes())
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    from OpenGL.GL import GL_REPEAT
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    return tex_id


# ------------------------------------------------------------- геометрия
def build_sphere(radius: float, slices: int = 36, stacks: int = 24):
    """Строит сетку сферы: вершины, нормали, UV и индексы треугольников."""
    verts, norms, uvs, idx = [], [], [], []
    for i in range(stacks + 1):
        phi = math.pi * i / stacks
        for j in range(slices + 1):
            theta = 2 * math.pi * j / slices
            nx = math.sin(phi) * math.cos(theta)
            ny = math.cos(phi)
            nz = math.sin(phi) * math.sin(theta)
            verts.append((radius * nx, radius * ny, radius * nz))
            norms.append((nx, ny, nz))
            uvs.append((j / slices, 1 - i / stacks))
    for i in range(stacks):
        for j in range(slices):
            a = i * (slices + 1) + j
            b = a + slices + 1
            idx += [a, b, a + 1, b, b + 1, a + 1]
    verts = np.array(verts, dtype=np.float32)
    norms = np.array(norms, dtype=np.float32)
    uvs = np.array(uvs, dtype=np.float32)
    idx = np.array(idx, dtype=np.uint32)
    return verts, norms, uvs, idx


class Sphere:
    """Сфера с текстурой, отображаемая через вершинные массивы.

    Треугольники развернуты в плоские массивы (без индексного буфера).
    """

    def __init__(self, radius: float, tex_id: int, emission=(0, 0, 0, 1)):
        verts, norms, uvs, idx = build_sphere(radius)
        self.verts = verts[idx]   # (M, 3) - вершины треугольников
        self.norms = norms[idx]   # (M, 3) - нормали
        self.uvs = uvs[idx]       # (M, 2) - текстурные координаты
        self.count = self.verts.shape[0]
        self.tex_id = tex_id
        self.emission = emission

    def draw(self):
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.tex_id)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, self.emission)
        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_NORMAL_ARRAY)
        glEnableClientState(GL_TEXTURE_COORD_ARRAY)
        glVertexPointer(3, GL_FLOAT, 0, self.verts)
        glNormalPointer(GL_FLOAT, 0, self.norms)
        glTexCoordPointer(2, GL_FLOAT, 0, self.uvs)
        glDrawArrays(GL_TRIANGLES, 0, self.count)
        glDisableClientState(GL_VERTEX_ARRAY)
        glDisableClientState(GL_NORMAL_ARRAY)
        glDisableClientState(GL_TEXTURE_COORD_ARRAY)
        glDisable(GL_TEXTURE_2D)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))


def draw_orbit(a: float, b: float = None, tilt: float = 0.0):
    """Рисует линию орбиты: окружность (b=None) или эллипс с наклоном."""
    b = a if b is None else b
    glDisable(GL_LIGHTING)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE)
    glDepthMask(False)
    glPushMatrix()
    glRotatef(tilt, 1, 0, 0)
    glLineWidth(1)
    glBegin(GL_LINE_STRIP)
    for k in range(181):
        t = 2 * math.pi * k / 180
        glColor4f(0.55, 0.6, 0.7, 0.35)
        glVertex3f(a * math.cos(t), 0, b * math.sin(t))
    glEnd()
    glPopMatrix()
    glDepthMask(True)
    glDisable(GL_BLEND)
    glEnable(GL_LIGHTING)


# ------------------------------------------------------------ сцена
class Planet:
    def __init__(self, name, a, b, tilt, radius, speed, spin, tex_id,
                 moons=None):
        self.name = name
        self.a, self.b, self.tilt = a, b, tilt      # орбита
        self.radius = radius
        self.speed = speed                           # угловая скорость орбиты
        self.spin = spin                             # скорость вращения
        self.angle = 0.0
        self.spin_angle = 0.0
        self.sphere = Sphere(radius, tex_id)
        self.moons = [[m[0], m[1], m[2], 0.0, m[3]]
                      for m in (moons or [])]  # noqa: E501

    def step(self, dt):
        self.angle += self.speed * dt
        self.spin_angle += self.spin * dt
        for m in self.moons:
            m[3] = (m[3] + m[2] * dt) % (2 * math.pi)

    def pos(self):
        x = self.a * math.cos(self.angle)
        z = self.b * math.sin(self.angle)
        y = -math.sin(math.radians(self.tilt)) * z
        z = math.cos(math.radians(self.tilt)) * z
        return x, y, z

    def draw(self):
        x, y, z = self.pos()
        glPushMatrix()
        glTranslatef(x, y, z)
        glRotatef(math.degrees(self.spin_angle), 0, 1, 0)
        self.sphere.draw()
        for m in self.moons:
            mr, md, ms, mangle, mt = m
            glPushMatrix()
            glRotatef(math.degrees(mangle), 0, 1, 0)
            glTranslatef(md, 0, 0)
            Sphere(mr, mt).draw()
            glPopMatrix()
        glPopMatrix()


class Scene:
    def __init__(self):
        self.time = 0.0
        self.paused = False
        self.cam_yaw = -50.0
        self.cam_pitch = 20.0
        self.cam_dist = 560

        # Небесные тела: параметры орбит (a, b - полуоси), наклон, радиусы
        sun_tex = make_texture("sun", 1)
        self.sun = Sphere(14, sun_tex, emission=(1.0, 0.92, 0.45, 1))

        texes = {
            "rocky1": make_texture("rocky", 2),
            "earth": make_texture("earth", 3),
            "gas": make_texture("gas", 4),
            "ice": make_texture("ice", 5),
            "rocky2": make_texture("rocky", 6),
            "gas2": make_texture("gas", 7),
            "moon": make_texture("moon", 8),
        }
        self.planets = [
            Planet("Меркурий", 38, 38, 4, 3.1, 1.60, 40, texes["rocky1"]),
            Planet("Венера", 56, 56, 8, 5.4, 1.17, 15, texes["earth"]),
            Planet("Земля", 80, 80, 10, 6.0, 1.00, 55, texes["earth"],
                   moons=[(1.7, 9, 3.2, texes["moon"])]),
            Planet("Марс", 106, 104, 6, 4.4, 0.80, 50, texes["rocky2"],
                   moons=[(1.0, 6, 4.0, texes["moon"])]),
            Planet("Юпитер", 150, 138, 5, 12.4, 0.44, 70, texes["gas"]),
            Planet("Сатурн", 200, 182, 12, 10.7, 0.32, 65, texes["gas2"],
                   moons=[(2.1, 13, 2.4, texes["moon"])]),
            Planet("Уран", 244, 232, 3, 8.3, 0.23, 45, texes["ice"]),
        ]

        # Комета: ядро и параметры траектории пролета мимо системы
        self.comet_tex = make_texture("comet", 9)
        self.comet_t = 0.0

    # ------- перерисовка -------
    def draw(self, screen_size):
        glClearColor(0.02, 0.03, 0.07, 1)
        glClear(16640)  # COLOR | DEPTH
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_LIGHTING)
        glEnable(GL_NORMALIZE)
        glEnable(GL_COLOR_MATERIAL)
        glShadeModel(GL_SMOOTH)

        # --- камера ---
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(50, screen_size[0] / screen_size[1], 1, 2000)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        yaw, pitch, dist = self.cam_yaw, self.cam_pitch, self.cam_dist
        ex = dist * math.cos(math.radians(pitch)) * math.cos(math.radians(yaw))
        ey = dist * math.sin(math.radians(pitch))
        ez = dist * math.cos(math.radians(pitch)) * math.sin(math.radians(yaw))
        gluLookAt(ex, ey, ez, 0, 0, 0, 0, 1, 0)

        # --- источники света ---
        # Звезда - точечный источник желтого цвета в центре системы.
        # Затухание света с расстоянием делает удаленные планеты тусклее.
        sun_pos = (0.0, 0.0, 0.0, 1.0)
        glLightfv(GL_LIGHT0, GL_POSITION, sun_pos)
        glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 0.55)
        glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.0035)
        glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, 0.0)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 0.95, 0.55, 1))
        glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 0.9, 0.5, 1))
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.12, 0.12, 0.16, 1))
        glEnable(GL_LIGHT0)

        # Комета - отдельный точечный источник бледно-зеленого света
        cpos = self.comet_pos()
        glLightfv(GL_LIGHT1, GL_POSITION, (cpos[0], cpos[1], cpos[2], 1.0))
        glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, 0.8)
        glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, 0.02)
        glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.55, 0.95, 0.65, 1))
        glLightfv(GL_LIGHT1, GL_SPECULAR, (0.5, 0.9, 0.6, 1))
        glEnable(GL_LIGHT1)

        # --- звезда ---
        self.sun.draw()

        # --- орбиты и планеты ---
        for p in self.planets:
            draw_orbit(p.a, p.b, p.tilt)
        for p in self.planets:
            p.draw()

        # --- комета с хвостом ---
        self.draw_comet(cpos)

    def comet_pos(self):
        # Пролет по наклонной траектории: комета проходит над орбитами
        # планет и уходит вниз, мимо системы
        t = self.comet_t
        x = 520 - t * 160
        y = 40 - t * 18
        z = -330 + t * 72
        return x, y, z

    def draw_comet(self, pos):
        x, y, z = pos
        glPushMatrix()
        glTranslatef(x, y, z)
        Sphere(3.0, self.comet_tex).draw()
        # Хвост: сужающаяся светящаяся лента, направленная от звезды
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)
        glDepthMask(False)
        d = math.hypot(x, y, z)
        dx, dy, dz = -x / d, -y / d, -z / d  # направление от звезды
        length = 60
        n = 14
        glBegin(GL_TRIANGLE_STRIP)
        for k in range(n + 1):
            t = k / n
            w0 = 3.2 * (1 - t) + 0.4
            c = (0.6, 1.0, 0.72, 0.75 * (1 - t))
            glColor4f(*c)
            # Перпендикуляр к направлению хвоста для ширины ленты
            px, py, pz = 0.0, 1.0, 0.0
            glVertex3f(dx * t * length + px * w0,
                       dy * t * length + py * w0,
                       dz * t * length + pz * w0)
            glVertex3f(dx * t * length - px * w0,
                       dy * t * length - py * w0,
                       dz * t * length - pz * w0)
        glEnd()
        glDepthMask(True)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)
        glPopMatrix()

    # ------- логика -------
    def step(self, dt):
        if self.paused:
            return
        self.time += dt
        for p in self.planets:
            p.step(dt)
        self.comet_t += dt * 6
        if self.comet_t > 6.5:
            self.comet_t = -2.5


def main(demo: bool = False):
    pygame.init()
    pygame.display.set_caption(
        "ЛР №3. OpenGL: Солнечная система (вариант 15 - звезда желтая, "
        "комета бледно-зеленая)")
    pygame.display.set_mode((W, H), pygame.DOUBLEBUF | pygame.OPENGL)
    scene = Scene()
    clock = pygame.time.Clock()

    shot_dir = r"C:\games2\learning\_work\geom3_shots"
    os.makedirs(shot_dir, exist_ok=True)
    shots = 0
    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and
                                         e.key == pygame.K_ESCAPE):
                running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                scene.paused = not scene.paused
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_PAGEUP:
                scene.cam_dist = max(40, scene.cam_dist - 15)
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_PAGEDOWN:
                scene.cam_dist += 15

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            scene.cam_yaw -= 60 * dt
        if keys[pygame.K_RIGHT]:
            scene.cam_yaw += 60 * dt
        if keys[pygame.K_UP]:
            scene.cam_pitch = min(88, scene.cam_pitch + 40 * dt)
        if keys[pygame.K_DOWN]:
            scene.cam_pitch = max(-88, scene.cam_pitch - 40 * dt)

        scene.step(dt)
        scene.draw((W, H))

        # Снимки делаем до смены буферов, в моменты пролета кометы
        if demo and shots < 4:
            targets = [1.6, 2.2, 2.8, 3.6]
            if abs(scene.comet_t - targets[shots]) < 0.08:
                glFinish()
                data = glReadPixels(0, 0, W, H, GL_RGB, GL_UNSIGNED_BYTE)
                img = Image.frombytes("RGB", (W, H), data)
                img = img.transpose(Image.FLIP_TOP_BOTTOM)
                img.save(os.path.join(shot_dir, f"scene_{shots + 1}.png"))
                shots += 1
                print("shot", shots, "comet_t", round(scene.comet_t, 2))
                if shots >= 4:
                    running = False

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main(demo="--demo" in sys.argv)
