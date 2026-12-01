import random
import pygame
from motorEngine.fisicas import envolver_posicion


class Asteroides:
    """Entidad de asteroide con tamaños 3 (96px), 2 (64px) y 1 (32px) de diámetro."""

    SIZE_RADII = {3: 48.0, 2: 32.0, 1: 16.0}
    SIZE_SPEED_FACTOR = {3: 1.0, 2: 1.35, 1: 1.75}

    def __init__(self, pos=None, size: int = 3):
        self.size = max(1, min(3, int(size)))
        self.radius = self.SIZE_RADII[self.size]
        self.pos = pygame.Vector2(pos) if pos is not None else pygame.Vector2(0.0, 0.0)

        factor_vel = self.SIZE_SPEED_FACTOR[self.size]
        direccion = pygame.Vector2(random.uniform(-1.0, 1.0), random.uniform(-1.0, 1.0))
        if direccion.length_squared() == 0:
            direccion = pygame.Vector2(1.0, 0.0)
        direccion.normalize_ip()

        self.vel = direccion * 1.2 * factor_vel
        self.rot_angle = random.uniform(0.0, 360.0)
        self.rot_speed = random.uniform(-1.8, 1.8) * factor_vel

    def dividir(self) -> list["Asteroides"]:
        """Divide el asteroide en dos más pequeños si su tamaño es mayor a 1."""
        if self.size <= 1:
            return []
        nuevo_tamano = self.size - 1
        return [
            Asteroides(pos=self.pos, size=nuevo_tamano),
            Asteroides(pos=self.pos, size=nuevo_tamano),
        ]

    def actualizar(self, ancho: int, alto: int) -> None:
        self.pos += self.vel
        self.rot_angle = (self.rot_angle + self.rot_speed) % 360.0
        envolver_posicion(self.pos, ancho, alto)
