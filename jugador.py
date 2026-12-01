import pygame
from motorEngine.fisicas import envolver_posicion, limitar_velocidad


class Jugador:
    """Entidad del jugador controlada con las teclas de flecha."""

    def __init__(
        self,
        x: float = 400.0,
        y: float = 300.0,
        ancho_hitbox: int = 48,
        alto_hitbox: int = 24,
    ):
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(0.0, 0.0)
        self.angle = 0.0
        self.max_speed = 8.0
        self.rotation_speed = 5.0
        self.thrust = 0.22
        self.drag = 0.99
        self.ancho_hitbox = ancho_hitbox
        self.alto_hitbox = alto_hitbox

    @property
    def hitbox(self) -> pygame.Rect:
        rect = pygame.Rect(0, 0, self.ancho_hitbox, self.alto_hitbox)
        rect.center = (int(self.pos.x), int(self.pos.y))
        return rect

    def aplicar_retroceso(self, cantidad: float = 0.35) -> None:
        recoil = pygame.Vector2(0.0, cantidad).rotate(-self.angle)
        self.vel += recoil
        limitar_velocidad(self.vel, self.max_speed)

    def actualizar(self, ancho: int, alto: int, keys=None) -> None:
        if keys is None:
            keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            self.angle += self.rotation_speed
        if keys[pygame.K_RIGHT]:
            self.angle -= self.rotation_speed

        if keys[pygame.K_UP]:
            aceleracion = pygame.Vector2(0.0, -self.thrust).rotate(-self.angle)
            self.vel += aceleracion
        if keys[pygame.K_DOWN]:
            self.vel *= 0.95

        limitar_velocidad(self.vel, self.max_speed)
        self.pos += self.vel
        self.vel *= self.drag
        envolver_posicion(self.pos, ancho, alto)
