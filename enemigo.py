import pygame
from motorEngine.fisicas import delta_toroidal, envolver_posicion, limitar_velocidad


class Enemigo:
    """Entidad enemiga que acelera de forma autónoma hacia el jugador."""

    def __init__(self, pos: pygame.Vector2, radius: float = 16.0):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(0.0, 0.0)
        self.radius = float(radius)
        self.accel = 0.14
        self.max_speed = 3.6
        self.drag = 0.985

    def actualizar(self, target_pos: pygame.Vector2, ancho: int, alto: int) -> None:
        hacia_objetivo = delta_toroidal(self.pos, target_pos, ancho, alto)
        if hacia_objetivo.length_squared() > 0:
            direccion = hacia_objetivo.normalize()
            self.vel += direccion * self.accel

        limitar_velocidad(self.vel, self.max_speed)
        self.pos += self.vel
        self.vel *= self.drag
        envolver_posicion(self.pos, ancho, alto)
