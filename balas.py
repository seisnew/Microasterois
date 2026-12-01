import pygame
from motorEngine.fisicas import delta_toroidal, envolver_posicion


class BalaJugador:
    """Bala disparada por el jugador en el ángulo de la nave."""

    def __init__(self, pos, angle: float, speed: float = 11.0, radius: float = 2.5, lifetime: int = 90):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(0.0, -speed).rotate(-angle)
        self.radius = float(radius)
        self.lifetime = int(lifetime)

    def actualizar(self, ancho: int, alto: int) -> None:
        self.pos += self.vel
        envolver_posicion(self.pos, ancho, alto)
        self.lifetime -= 1

    @property
    def expirada(self) -> bool:
        return self.lifetime <= 0


class BalaEnemigo:
    """Bala disparada por el enemigo hacia la posición del objetivo."""

    def __init__(
        self,
        pos: pygame.Vector2,
        target_pos: pygame.Vector2,
        ancho: int = 800,
        alto: int = 600,
        speed: float = 7.5,
        radius: float = 3.0,
        lifetime: int = 120,
    ):
        self.pos = pygame.Vector2(pos)
        direccion = delta_toroidal(self.pos, target_pos, ancho, alto)
        if direccion.length_squared() == 0:
            direccion = pygame.Vector2(1.0, 0.0)
        else:
            direccion.normalize_ip()
        self.vel = direccion * speed
        self.radius = float(radius)
        self.lifetime = int(lifetime)

    def actualizar(self, ancho: int, alto: int) -> None:
        self.pos += self.vel
        envolver_posicion(self.pos, ancho, alto)
        self.lifetime -= 1

    @property
    def expirada(self) -> bool:
        return self.lifetime <= 0
