"""Interactive OpenGL model of the Solar System (laboratory variant 15)."""

import math
import os
import sys

import numpy as np
import pygame
from PIL import Image
from OpenGL.GL import *
from OpenGL.GLU import gluPerspective, gluLookAt, gluProject

WIDTH, HEIGHT = 1200, 760
ROOT = os.path.dirname(os.path.abspath(__file__))


def make_texture(kind: str, seed: int) -> int:
    """Build a deterministic, planet-specific equirectangular RGB texture."""
    rng = np.random.default_rng(seed)
    width, height = 256, 128
    u = np.linspace(0, 1, width, endpoint=False)[None, :]
    v = np.linspace(0, 1, height)[:, None]
    noise = rng.normal(0, 1, (height, width, 1))

    if kind == "sun":
        base = np.array([255, 190, 48], dtype=float)
        granules = np.sin((u * 31 + np.sin(v * 19)) * math.tau) * 12
        img = base + granules[:, :, None] + noise * 11
        img += np.clip(rng.normal(0, 9, (height, width, 1)), -24, 24)
    elif kind == "mercury":
        base = np.array([119, 112, 104], dtype=float)
        img = np.broadcast_to(base, (height, width, 3)).copy() + noise * 13
        for _ in range(34):
            cx, cy = rng.random(), rng.uniform(0.08, 0.92)
            radius = rng.uniform(0.012, 0.052)
            dx = np.minimum(np.abs(u - cx), 1 - np.abs(u - cx))
            dy = v - cy
            d = np.sqrt((dx * 1.8) ** 2 + dy ** 2)
            crater = np.clip((radius - d) / (radius * 0.24), 0, 1)
            rim = np.exp(-((d - radius) / (radius * 0.12)) ** 2)
            img += crater[:, :, None] * -28 + rim[:, :, None] * 24
    elif kind == "venus":
        clouds = np.sin((v * 10 + 0.16 * np.sin(u * 12)) * math.tau)
        wisps = np.sin((v * 23 + 0.24 * np.sin(u * 19)) * math.tau) * 0.32
        base = np.array([218, 177, 112], dtype=float)
        img = base + (clouds + wisps)[:, :, None] * np.array([20, 18, 11])
        img += noise * 5
    elif kind == "earth":
        field = (np.sin(u * math.tau * 3 + np.sin(v * 11) * 0.8)
                 + 0.52 * np.sin(u * math.tau * 7 + v * 13)
                 + 0.26 * np.cos(u * math.tau * 13 - v * 9)
                 + noise[:, :, 0] * 0.23)
        land = np.clip((field - 0.28) * 2.0, 0, 1)
        ocean = np.array([24, 82, 164], dtype=float)
        ground = np.array([65, 139, 78], dtype=float)
        img = ocean[None, None, :] * (1 - land[:, :, None]) + ground[None, None, :] * land[:, :, None]
        img += noise * 5
        ice = np.clip((np.abs(v - 0.5) - 0.39) * 16, 0, 1)
        img = img * (1 - ice[:, :, None]) + np.array([220, 229, 227])[None, None, :] * ice[:, :, None]
    elif kind == "mars":
        bands = np.sin((v * 8 + 0.18 * np.sin(u * 9)) * math.tau)
        base = np.array([176, 76, 45], dtype=float)
        img = base + bands[:, :, None] * np.array([20, 12, 7]) + noise * 13
        caps = np.clip((np.abs(v - 0.5) - 0.43) * 18, 0, 0.85)
        img = img * (1 - caps[:, :, None]) + np.array([226, 207, 182])[None, None, :] * caps[:, :, None]
    elif kind == "jupiter":
        bands = np.sin((v * 17 + 0.1 * np.sin(u * 8) + 0.025 * np.sin(u * 21)) * math.tau)
        tone = 0.5 + 0.5 * bands
        light = np.array([224, 195, 151], dtype=float)
        dark = np.array([156, 91, 55], dtype=float)
        img = light[None, None, :] * tone[:, :, None] + dark[None, None, :] * (1 - tone[:, :, None])
        img += noise * 5
        du = np.minimum(np.abs(u - 0.72), 1 - np.abs(u - 0.72))
        storm = ((du / 0.105) ** 2 + ((v - 0.64) / 0.07) ** 2) < 1
        img[storm] = img[storm] * 0.35 + np.array([190, 74, 48]) * 0.65
    elif kind == "saturn":
        bands = np.sin((v * 12 + 0.07 * np.sin(u * 7)) * math.tau)
        base = np.array([205, 177, 119], dtype=float)
        img = base + bands[:, :, None] * np.array([18, 16, 11]) + noise * 4
    elif kind == "uranus":
        bands = np.sin((v * 7 + 0.05 * np.sin(u * 6)) * math.tau)
        base = np.array([105, 203, 207], dtype=float)
        img = base + bands[:, :, None] * np.array([8, 18, 19]) + noise * 3
    elif kind == "neptune":
        bands = np.sin((v * 9 + 0.1 * np.sin(u * 8)) * math.tau)
        base = np.array([38, 80, 185], dtype=float)
        img = base + bands[:, :, None] * np.array([9, 18, 38]) + noise * 5
        du = np.minimum(np.abs(u - 0.3), 1 - np.abs(u - 0.3))
        storm = ((du / 0.08) ** 2 + ((v - 0.38) / 0.07) ** 2) < 1
        img[storm] = img[storm] * 0.35 + np.array([22, 35, 102]) * 0.65
    elif kind == "moon":
        base = np.array([163, 163, 157], dtype=float)
        img = np.broadcast_to(base, (height, width, 3)).copy() + noise * 12
        for _ in range(20):
            cx, cy = rng.random(), rng.uniform(0.1, 0.9)
            radius = rng.uniform(0.015, 0.055)
            dx = np.minimum(np.abs(u - cx), 1 - np.abs(u - cx))
            d = np.sqrt((dx * 1.8) ** 2 + (v - cy) ** 2)
            crater = np.clip((radius - d) / (radius * 0.22), 0, 1)
            img += crater[:, :, None] * -25
    elif kind == "comet":
        base = np.array([191, 236, 184], dtype=float)
        img = base + noise * 14 + np.sin(v * 32 * math.pi)[:, :, None] * 4
    else:
        raise ValueError(f"Unknown texture kind: {kind}")

    pixels = np.ascontiguousarray(np.clip(img, 0, 255).astype(np.uint8))
    texture = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0,
                 GL_RGB, GL_UNSIGNED_BYTE, pixels.tobytes())
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
    return texture


def sphere_mesh(radius: float, slices: int = 40, stacks: int = 28):
    vertices, normals, uvs, indices = [], [], [], []
    for row in range(stacks + 1):
        phi = math.pi * row / stacks
        for col in range(slices + 1):
            theta = math.tau * col / slices
            nx = math.sin(phi) * math.cos(theta)
            ny = math.cos(phi)
            nz = math.sin(phi) * math.sin(theta)
            vertices.append((radius * nx, radius * ny, radius * nz))
            normals.append((nx, ny, nz))
            uvs.append((col / slices, 1 - row / stacks))
    for row in range(stacks):
        for col in range(slices):
            a = row * (slices + 1) + col
            b = a + slices + 1
            indices.extend((a, b, a + 1, b, b + 1, a + 1))
    v = np.asarray(vertices, dtype=np.float32)
    n = np.asarray(normals, dtype=np.float32)
    uv = np.asarray(uvs, dtype=np.float32)
    idx = np.asarray(indices, dtype=np.uint32)
    return v[idx], n[idx], uv[idx]


class Sphere:
    def __init__(self, radius: float, texture: int, emission=(0, 0, 0, 1)):
        self.vertices, self.normals, self.uvs = sphere_mesh(radius)
        self.texture = texture
        self.emission = emission

    def draw(self):
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, self.emission)
        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_NORMAL_ARRAY)
        glEnableClientState(GL_TEXTURE_COORD_ARRAY)
        glVertexPointer(3, GL_FLOAT, 0, self.vertices)
        glNormalPointer(GL_FLOAT, 0, self.normals)
        glTexCoordPointer(2, GL_FLOAT, 0, self.uvs)
        glDrawArrays(GL_TRIANGLES, 0, len(self.vertices))
        glDisableClientState(GL_VERTEX_ARRAY)
        glDisableClientState(GL_NORMAL_ARRAY)
        glDisableClientState(GL_TEXTURE_COORD_ARRAY)
        glDisable(GL_TEXTURE_2D)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))


class Moon:
    def __init__(self, radius: float, distance: float, speed: float, texture: int):
        self.distance = distance
        self.speed = speed
        self.angle = 0.0
        self.body = Sphere(radius, texture)

    def step(self, dt):
        self.angle = (self.angle + self.speed * dt) % math.tau

    def draw(self):
        glPushMatrix()
        glRotatef(math.degrees(self.angle), 0, 1, 0)
        glTranslatef(self.distance, 0, 0)
        self.body.draw()
        glPopMatrix()


class Planet:
    def __init__(self, name, texture_kind, seed, orbit_a, orbit_b, inclination,
                 radius, orbit_speed, spin_speed, phase=0, moons=None, ring=False):
        self.name = name
        self.orbit_a, self.orbit_b = orbit_a, orbit_b
        self.inclination = inclination
        self.orbit_speed = orbit_speed
        self.spin_speed = spin_speed
        self.orbit_angle = phase
        self.spin_angle = 0.0
        self.radius = radius
        self.body = Sphere(radius, make_texture(texture_kind, seed))
        self.moons = moons or []
        self.has_rings = ring

    def position(self):
        x = self.orbit_a * math.cos(self.orbit_angle)
        z0 = self.orbit_b * math.sin(self.orbit_angle)
        tilt = math.radians(self.inclination)
        return x, -math.sin(tilt) * z0, math.cos(tilt) * z0

    def step(self, dt):
        self.orbit_angle = (self.orbit_angle + self.orbit_speed * dt) % math.tau
        self.spin_angle = (self.spin_angle + self.spin_speed * dt) % 360
        for moon in self.moons:
            moon.step(dt)

    def draw_orbit(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glColor4f(0.40, 0.48, 0.62, 0.60)
        glLineWidth(1.15)
        glPushMatrix()
        glRotatef(self.inclination, 1, 0, 0)
        glBegin(GL_LINE_LOOP)
        for point in range(180):
            angle = math.tau * point / 180
            glVertex3f(self.orbit_a * math.cos(angle), 0,
                       self.orbit_b * math.sin(angle))
        glEnd()
        glPopMatrix()
        glEnable(GL_LIGHTING)

    def draw_saturn_rings(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(False)
        glPushMatrix()
        glRotatef(24, 1, 0, 0)
        bands = [
            (1.28, 1.48, (0.56, 0.42, 0.24, 0.65)),
            (1.50, 1.76, (0.82, 0.70, 0.48, 0.86)),
            (1.78, 1.91, (0.42, 0.34, 0.24, 0.48)),
            (1.94, 2.38, (0.76, 0.65, 0.45, 0.72)),
        ]
        for inner, outer, color in bands:
            glColor4f(*color)
            glBegin(GL_TRIANGLE_STRIP)
            for i in range(97):
                a = math.tau * i / 96
                ca, sa = math.cos(a), math.sin(a)
                glVertex3f(inner * self.radius * ca, 0, inner * self.radius * sa)
                glVertex3f(outer * self.radius * ca, 0, outer * self.radius * sa)
            glEnd()
        glPopMatrix()
        glDepthMask(True)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)
        glColor4f(1, 1, 1, 1)

    def draw(self):
        x, y, z = self.position()
        glPushMatrix()
        glTranslatef(x, y, z)
        for moon in self.moons:
            moon.draw()
        glRotatef(self.spin_angle, 0, 1, 0)
        self.body.draw()
        if self.has_rings:
            self.draw_saturn_rings()
        glPopMatrix()


class Scene:
    def __init__(self):
        self.paused = False
        self.yaw = -55.0
        self.pitch = 18.0
        self.distance = 740.0
        self.comet_phase = 0.0
        self.star_points = self._make_starfield()
        pygame.font.init()
        self.label_font = pygame.font.Font(None, 21)

        self.sun = Sphere(15.5, make_texture("sun", 1), (1.0, 0.83, 0.30, 1))
        moon_texture = make_texture("moon", 10)
        earth_moon = Moon(1.35, 10.5, 1.25, moon_texture)
        # Orbital dimensions are intentionally enlarged so every planet is visible.
        self.planets = [
            Planet("Меркурий", "mercury", 2, 39, 38, 2, 3.2, 1.65, 38, -1.05),
            Planet("Венера", "venus", 3, 60, 59, 3, 5.2, 1.25, -12, -0.38),
            Planet("Земля", "earth", 4, 84, 82, 1, 5.8, 1.00, 50, 0.22, [earth_moon]),
            Planet("Марс", "mars", 5, 111, 108, 2, 4.4, 0.80, 47, 1.10),
            Planet("Юпитер", "jupiter", 6, 151, 145, 1, 13.2, 0.48, 67, 2.05),
            Planet("Сатурн", "saturn", 7, 197, 188, 2, 10.6, 0.34, 58, 2.90, ring=True),
            Planet("Уран", "uranus", 8, 244, 235, 1, 8.3, 0.25, -42, 3.80),
            Planet("Нептун", "neptune", 9, 292, 280, 2, 8.1, 0.19, 34, 4.60),
        ]
        self.comet_texture = make_texture("comet", 13)
        self.comet = Sphere(3.1, self.comet_texture, (0.18, 0.42, 0.17, 1))

    @staticmethod
    def _make_starfield():
        rng = np.random.default_rng(27)
        points = []
        for _ in range(420):
            direction = rng.normal(size=3)
            direction /= np.linalg.norm(direction)
            radius = rng.uniform(650, 850)
            color = rng.uniform(0.42, 0.95)
            points.append((*(direction * radius), color))
        return points

    def comet_position(self):
        # The comet crosses the planetary plane on a steep, inclined path.
        t = self.comet_phase
        return (420 - t * 125, 60 - t * 18, -310 + t * 88)

    def _draw_starfield(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glPointSize(1.6)
        glBegin(GL_POINTS)
        for x, y, z, brightness in self.star_points:
            glColor3f(brightness, brightness * 0.98, brightness * 0.90)
            glVertex3f(x, y, z)
        glEnd()
        glPointSize(1.0)
        glEnable(GL_LIGHTING)
        glColor4f(1, 1, 1, 1)

    def _draw_comet_tail(self, position):
        x, y, z = position
        length = 62.0
        radial = np.array([x, y, z], dtype=float)
        norm = np.linalg.norm(radial)
        if norm < 1e-6:
            return
        radial /= norm  # points away from the Sun
        reference = np.array([0.0, 1.0, 0.0])
        side = np.cross(radial, reference)
        if np.linalg.norm(side) < 1e-6:
            side = np.cross(radial, np.array([1.0, 0.0, 0.0]))
        side /= np.linalg.norm(side)

        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)
        glDepthMask(False)
        glBegin(GL_TRIANGLE_STRIP)
        for i in range(19):
            t = i / 18
            width = 3.4 * (1 - t) + 0.18
            glColor4f(0.63, 1.0, 0.70, 0.72 * (1 - t) ** 1.4)
            center = radial * (length * t)
            offset = side * width
            glVertex3f(*(center + offset))
            glVertex3f(*(center - offset))
        glEnd()
        glDepthMask(True)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)
        glColor4f(1, 1, 1, 1)

    def _draw_labels(self, size):
        """Draw readable names at projected planet positions."""
        width, height = size
        projected = []
        for planet in self.planets:
            x, y, z = planet.position()
            sx, sy, depth = gluProject(x, y, z)
            if 0.0 <= depth <= 1.0:
                projected.append((planet, sx, sy))

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, width, 0, height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        occupied = []
        for planet, sx, sy in projected:
            if not (12 < sx < width - 12 and 14 < sy < height - 12):
                continue
            label = self.label_font.render(planet.name, True, (239, 243, 250, 255))
            label = label.convert_alpha()
            w, h = label.get_size()
            lx = int(max(5, min(width - w - 5, sx - w / 2)))
            ly = int(min(height - h - 5, sy + planet.radius + 7))
            while any(abs(lx - ox) < w + 6 and abs(ly - oy) < h + 4 for ox, oy in occupied):
                ly = max(4, ly - h - 5)
            occupied.append((lx, ly))
            panel = pygame.Surface((w + 10, h + 6), pygame.SRCALPHA)
            pygame.draw.rect(panel, (7, 12, 23, 190), panel.get_rect(), border_radius=4)
            panel.blit(label, (5, 3))
            glRasterPos2i(lx, ly)
            glDrawPixels(panel.get_width(), panel.get_height(), GL_RGBA,
                         GL_UNSIGNED_BYTE, pygame.image.tostring(panel, "RGBA", True))
        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def draw(self, size):
        width, height = size
        glClearColor(0.008, 0.012, 0.035, 1)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_NORMALIZE)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        glShadeModel(GL_SMOOTH)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(47, width / height, 1, 2200)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        yaw, pitch = math.radians(self.yaw), math.radians(self.pitch)
        eye = (self.distance * math.cos(pitch) * math.cos(yaw),
               self.distance * math.sin(pitch),
               self.distance * math.cos(pitch) * math.sin(yaw))
        gluLookAt(*eye, 0, 0, 0, 0, 1, 0)

        glDepthMask(False)
        glDisable(GL_DEPTH_TEST)
        self._draw_starfield()
        glEnable(GL_DEPTH_TEST)
        glDepthMask(True)

        glLightfv(GL_LIGHT0, GL_POSITION, (0, 0, 0, 1))
        glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 0.55)
        glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.0016)
        glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, 0.0)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 0.91, 0.65, 1))
        glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 0.92, 0.68, 1))
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.10, 0.10, 0.12, 1))
        glEnable(GL_LIGHT0)

        comet_position = self.comet_position()
        glLightfv(GL_LIGHT1, GL_POSITION, (*comet_position, 1))
        glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, 0.85)
        glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, 0.012)
        glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.56, 0.94, 0.63, 1))
        glLightfv(GL_LIGHT1, GL_SPECULAR, (0.52, 0.92, 0.58, 1))
        glEnable(GL_LIGHT1)

        glColor4f(1, 1, 1, 1)
        self.sun.draw()
        for planet in self.planets:
            planet.draw_orbit()
        for planet in self.planets:
            glColor4f(1, 1, 1, 1)
            planet.draw()

        glPushMatrix()
        glTranslatef(*comet_position)
        self.comet.draw()
        self._draw_comet_tail(comet_position)
        glPopMatrix()
        self._draw_labels(size)

    def step(self, dt):
        if self.paused:
            return
        for planet in self.planets:
            planet.step(dt)
        self.comet_phase += dt * 0.72
        if self.comet_phase > 7.0:
            self.comet_phase = -2.4


def main(demo=False):
    pygame.init()
    pygame.display.set_caption("ЛР №3 — Солнечная система, вариант 15")
    pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF | pygame.OPENGL)
    scene = Scene()
    clock = pygame.time.Clock()
    screenshots = os.path.join(ROOT, "screenshots")
    if demo:
        os.makedirs(screenshots, exist_ok=True)
    captured = set()
    targets = (0.25, 2.0, 3.8, 5.6)
    running = True
    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    scene.paused = not scene.paused
                elif event.key == pygame.K_PAGEUP:
                    scene.distance = max(380, scene.distance - 30)
                elif event.key == pygame.K_PAGEDOWN:
                    scene.distance = min(1200, scene.distance + 30)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            scene.yaw -= 50 * dt
        if keys[pygame.K_RIGHT]:
            scene.yaw += 50 * dt
        if keys[pygame.K_UP]:
            scene.pitch = min(75, scene.pitch + 35 * dt)
        if keys[pygame.K_DOWN]:
            scene.pitch = max(-75, scene.pitch - 35 * dt)

        scene.step(dt)
        scene.draw((WIDTH, HEIGHT))
        if demo:
            for index, target in enumerate(targets):
                if index not in captured and abs(scene.comet_phase - target) < 0.025:
                    glFinish()
                    pixels = glReadPixels(0, 0, WIDTH, HEIGHT, GL_RGB, GL_UNSIGNED_BYTE)
                    image = Image.frombytes("RGB", (WIDTH, HEIGHT), pixels)
                    image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(
                        os.path.join(screenshots, f"scene_{index + 1}.png"))
                    captured.add(index)
                    print(f"Saved scene_{index + 1}.png")
            if len(captured) == len(targets):
                running = False
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main(demo="--demo" in sys.argv)
