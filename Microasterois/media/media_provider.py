import pygame


def crear_sprite_circulo(radio: int, color: tuple[int, int, int]) -> pygame.Surface:
    diametro = radio * 2
    surf = pygame.Surface((diametro, diametro), pygame.SRCALPHA)
    pygame.draw.circle(surf, color, (radio, radio), radio)
    return surf


def crear_sprite_nave(color: tuple[int, int, int]) -> pygame.Surface:
    surf = pygame.Surface((36, 36), pygame.SRCALPHA)
    puntos = [(18, 2), (32, 32), (18, 24), (4, 32)]
    pygame.draw.polygon(surf, color, puntos)
    return surf