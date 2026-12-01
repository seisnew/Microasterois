import pygame


def delta_toroidal(a_pos: pygame.Vector2, b_pos: pygame.Vector2, ancho: int, alto: int) -> pygame.Vector2:
    """Devuelve el vector más corto de a_pos a b_pos en un espacio con bordes envolventes."""
    dx = b_pos.x - a_pos.x
    dy = b_pos.y - a_pos.y

    if dx > ancho / 2:
        dx -= ancho
    elif dx < -ancho / 2:
        dx += ancho

    if dy > alto / 2:
        dy -= alto
    elif dy < -alto / 2:
        dy += alto

    return pygame.Vector2(dx, dy)


def envolver_posicion(pos: pygame.Vector2, ancho: int, alto: int) -> pygame.Vector2:
    """Envuelve la posición dentro de [0, ancho) y [0, alto)."""
    pos.x %= ancho
    pos.y %= alto
    return pos


def limitar_velocidad(vel: pygame.Vector2, max_speed: float) -> pygame.Vector2:
    """Limita la magnitud de un vector de velocidad a max_speed."""
    if max_speed >= 0 and vel.length() > max_speed:
        vel.scale_to_length(max_speed)
    return vel
