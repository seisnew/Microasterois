import math
import pygame
from motorEngine.fisicas import delta_toroidal, envolver_posicion


def rect_circle_overlap(rect: pygame.Rect, center: pygame.Vector2, radius: float) -> float:
    """Devuelve cuántos píxeles penetra un círculo dentro de un rectángulo (0.0 si no hay choque)."""
    closest_x = max(float(rect.left), min(float(center.x), float(rect.right)))
    closest_y = max(float(rect.top), min(float(center.y), float(rect.bottom)))

    dx = float(center.x) - closest_x
    dy = float(center.y) - closest_y
    dist_sq = dx * dx + dy * dy

    if dist_sq == 0.0:
        pen_x = min(abs(center.x - rect.left), abs(rect.right - center.x))
        pen_y = min(abs(center.y - rect.top), abs(rect.bottom - center.y))
        return radius + min(pen_x, pen_y)

    dist = math.sqrt(dist_sq)
    if dist >= radius:
        return 0.0
    return radius - dist


def circulos_colisionan(
    pos_a: pygame.Vector2,
    radio_a: float,
    pos_b: pygame.Vector2,
    radio_b: float,
    ancho: int,
    alto: int,
) -> bool:
    """Comprueba si dos objetos circulares chocan considerando bordes envolventes."""
    dist = delta_toroidal(pos_a, pos_b, ancho, alto).length()
    return dist < (radio_a + radio_b)


def resolver_colision_asteroides(a, b, ancho: int, alto: int, restitucion: float = 0.85) -> None:
    """Separa dos asteroides superpuestos y calcula el rebote elástico según su masa (área)."""
    delta = delta_toroidal(a.pos, b.pos, ancho, alto)
    dist = delta.length()
    min_dist = a.radius + b.radius

    if dist == 0.0 or dist >= min_dist:
        return

    normal = delta / dist
    overlap = min_dist - dist

    masa_a = a.radius ** 2
    masa_b = b.radius ** 2
    masa_total = masa_a + masa_b

    correccion = 0.8
    a.pos -= normal * overlap * (masa_b / masa_total) * correccion
    b.pos += normal * overlap * (masa_a / masa_total) * correccion

    envolver_posicion(a.pos, ancho, alto)
    envolver_posicion(b.pos, ancho, alto)

    vel_relativa = b.vel - a.vel
    vel_normal = vel_relativa.dot(normal)

    if vel_normal > 0:
        return

    impulso = -(1.0 + restitucion) * vel_normal / (1.0 / masa_a + 1.0 / masa_b)
    impulso_vec = normal * impulso

    a.vel -= impulso_vec / masa_a
    b.vel += impulso_vec / masa_b
