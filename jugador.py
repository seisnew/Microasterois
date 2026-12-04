from enum import Enum
import math
import pygame
from motorEngine.fisicas import EstadoCuerpo, calcular_segmento, paso_euler_implicito


class PlayerStatus(Enum):
    NORMAL = "normal"
    IMPULSANDO = "impulsando"
    INVULNERABLE = "invulnerable"


class PlayerController:
    def leer_entrada(self, keys):
        rotacion = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            rotacion -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            rotacion += 1
        empuje = bool(keys[pygame.K_UP] or keys[pygame.K_w])
        disparar = bool(keys[pygame.K_SPACE])
        return rotacion, empuje, disparar


class Player(pygame.sprite.Sprite):
    def __init__(
        self,
        x_inicial: float,
        y_inicial: float,
        sprites: dict[str, pygame.Surface],
        ancho_mundo: int,
        alto_mundo: int,
        velocidad_giro: float = 240.0,
        aceleracion_empuje: float = 420.0,
        max_velocidad: float = 450.0,
        amortiguacion: float = 1.2,
    ):
        super().__init__()
        self.status = PlayerStatus.NORMAL
        self.controller = PlayerController()
        self.sprites = sprites
        self.sprite_base = sprites[self.status.value]
        self.image = self.sprite_base.copy()

        radio = min(self.sprite_base.get_width(), self.sprite_base.get_height()) * 0.45
        seg_inicial = calcular_segmento(float(x_inicial), float(y_inicial), ancho_mundo, alto_mundo)
        self.estado = EstadoCuerpo(
            x=float(x_inicial),
            y=float(y_inicial),
            vx=0.0,
            vy=0.0,
            radio=radio,
            segmento=seg_inicial,
        )
        self.rect = self.image.get_rect(center=(round(self.estado.x), round(self.estado.y)))

        self.angulo = -90.0
        self.velocidad_giro = velocidad_giro
        self.aceleracion_empuje = aceleracion_empuje
        self.max_velocidad = max_velocidad
        self.amortiguacion = amortiguacion
        self.ancho_mundo = ancho_mundo
        self.alto_mundo = alto_mundo

    def obtener_vector_frente(self) -> tuple[float, float]:
        rad = math.radians(self.angulo)
        return math.cos(rad), math.sin(rad)

    def update(self, dt: float, keys):
        rotacion, empuje, _ = self.controller.leer_entrada(keys)
        self.angulo = (self.angulo + rotacion * self.velocidad_giro * dt) % 360.0

        if empuje:
            fx, fy = self.obtener_vector_frente()
            ax, ay = fx * self.aceleracion_empuje, fy * self.aceleracion_empuje
            if self.status != PlayerStatus.INVULNERABLE:
                self.status = PlayerStatus.IMPULSANDO
        else:
            ax, ay = 0.0, 0.0
            if self.status == PlayerStatus.IMPULSANDO:
                self.status = PlayerStatus.NORMAL

        self.estado = paso_euler_implicito(
            estado=self.estado,
            dt=dt,
            ax_nueva=ax,
            ay_nueva=ay,
            max_velocidad=self.max_velocidad,
            amortiguacion=self.amortiguacion,
            envolver=True,
            ancho_mundo=self.ancho_mundo,
            alto_mundo=self.alto_mundo,
        )

        self.sprite_base = self.sprites[self.status.value]
        self.image = pygame.transform.rotate(self.sprite_base, -self.angulo - 90.0)
        self.rect = self.image.get_rect(center=(round(self.estado.x), round(self.estado.y)))
