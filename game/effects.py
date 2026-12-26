import random

import pygame


class Particula:
    def __init__(self, x, y, tipo="explosion"):
        self.x = x
        self.y = y
        angulo = random.uniform(0, 360)
        if tipo == "explosion":
            velocidad = random.uniform(100, 350)
            self.vida = random.uniform(0.5, 1.5)
            self.tamano = random.randint(3, 7)
            self.color = random.choice([
                (255, 200, 50),
                (255, 100, 30),
                (255, 50, 50),
                (255, 255, 100),
            ])
        else:
            velocidad = random.uniform(50, 200)
            self.vida = random.uniform(0.3, 0.8)
            self.tamano = random.randint(2, 4)
            self.color = (255, 220, 100)
        rad = pygame.math.Vector2(1, 0).rotate(angulo)
        self.vx = rad.x * velocidad
        self.vy = rad.y * velocidad

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vida -= dt

    def draw(self, pantalla):
        if self.vida > 0:
            alpha = max(0, int(255 * (self.vida / 1.5)))
            surf = pygame.Surface((self.tamano, self.tamano), pygame.SRCALPHA)
            pygame.draw.circle(
                surf,
                (*self.color, alpha),
                (self.tamano // 2, self.tamano // 2),
                self.tamano // 2,
            )
            pantalla.blit(surf, (int(self.x), int(self.y)))
