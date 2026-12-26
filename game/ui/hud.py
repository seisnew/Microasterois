import pygame

from settings import ANCHO_VENTANA
from enums.player_status import PlayerStatus


def dibujar_corazones(pantalla, vidas, x, y, tamano=25):
    for i in range(vidas):
        cx = x + i * (tamano + 8)
        cy = y
        color = (255, 50, 50)
        pygame.draw.circle(pantalla, color, (cx - tamano // 4, cy), tamano // 3)
        pygame.draw.circle(pantalla, color, (cx + tamano // 4, cy), tamano // 3)
        puntos = [(cx - tamano // 2, cy), (cx + tamano // 2, cy), (cx, cy + tamano // 2)]
        pygame.draw.polygon(pantalla, color, puntos)


def dibujar_hud(pantalla, puntos, oleada, vidas, jugador, fuentes):
    fuente_puntos = fuentes["puntos"]
    fuente_small = fuentes["small"]
    puntos_surf = fuente_puntos.render(f"Puntos: {puntos}", True, (255, 255, 255))
    pantalla.blit(puntos_surf, (20, 20))
    oleada_surf = fuente_puntos.render(f"Oleada: {oleada}", True, (255, 220, 100))
    pantalla.blit(oleada_surf, (ANCHO_VENTANA - 150, 20))
    dibujar_corazones(pantalla, vidas, 20, 55, tamano=20)

    y_powerup = 90
    if jugador.tiene_escudo:
        txt = fuente_small.render(
            f"🛡 Escudo: {jugador.tiempo_escudo:.1f}s",
            True,
            (100, 200, 255),
        )
        pantalla.blit(txt, (20, y_powerup))
        y_powerup += 22
    if jugador.tiene_triple:
        txt = fuente_small.render(
            f"⚡ Triple: {jugador.tiempo_triple:.1f}s",
            True,
            (255, 100, 100),
        )
        pantalla.blit(txt, (20, y_powerup))
        y_powerup += 22
    if jugador.tiene_velocidad:
        txt = fuente_small.render(
            f"💨 Velocidad: {jugador.tiempo_velocidad:.1f}s",
            True,
            (100, 255, 100),
        )
        pantalla.blit(txt, (20, y_powerup))

    if jugador.status == PlayerStatus.INVULNERABLE:
        if int(pygame.time.get_ticks() / 100) % 2 == 0:
            inv_surf = fuente_puntos.render("¡INVULNERABLE!", True, (120, 210, 255))
            pantalla.blit(inv_surf, (ANCHO_VENTANA // 2 - 80, 20))
