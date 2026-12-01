import random
import pygame
from entidad.jugador import Jugador
from entidad.asteroides import Asteroides
from entidad.enemigo import Enemigo
from entidad.balas import BalaJugador, BalaEnemigo
from motorEngine.pantalla import ANCHO_VENTANA, ALTO_VENTANA, FPS, COLOR_FONDO, crear_ventana
from motorEngine.colision import (
    rect_circle_overlap,
    circulos_colisionan,
    resolver_colision_asteroides,
)


def main() -> None:
    pygame.init()
    ventana = crear_ventana(ANCHO_VENTANA, ALTO_VENTANA, "Asteroids GAMJ")
    reloj = pygame.time.Clock()

    jugador = Jugador(x=ANCHO_VENTANA // 2, y=ALTO_VENTANA // 2)
    asteroides = [
        Asteroides(pos=(random.randint(0, ANCHO_VENTANA), random.randint(0, ALTO_VENTANA)), size=3)
        for _ in range(4)
    ]
    enemigos = [Enemigo(pos=pygame.Vector2(100, 100))]
    balas_jugador: list[BalaJugador] = []
    balas_enemigo: list[BalaEnemigo] = []

    cooldown_disparo_enemigo = 90
    run = True

    while run:
        reloj.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                balas_jugador.append(BalaJugador(jugador.pos, jugador.angle))
                jugador.aplicar_retroceso()

        jugador.actualizar(ANCHO_VENTANA, ALTO_VENTANA)

        for ast in asteroides:
            ast.actualizar(ANCHO_VENTANA, ALTO_VENTANA)

        for enemigo in enemigos:
            enemigo.actualizar(jugador.pos, ANCHO_VENTANA, ALTO_VENTANA)

        cooldown_disparo_enemigo -= 1
        if cooldown_disparo_enemigo <= 0 and enemigos:
            for enemigo in enemigos:
                balas_enemigo.append(
                    BalaEnemigo(enemigo.pos, jugador.pos, ANCHO_VENTANA, ALTO_VENTANA)
                )
            cooldown_disparo_enemigo = 110

        for bala in balas_jugador:
            bala.actualizar(ANCHO_VENTANA, ALTO_VENTANA)
        balas_jugador = [b for b in balas_jugador if not b.expirada]

        for bala in balas_enemigo:
            bala.actualizar(ANCHO_VENTANA, ALTO_VENTANA)
        balas_enemigo = [b for b in balas_enemigo if not b.expirada]

        for i in range(len(asteroides)):
            for j in range(i + 1, len(asteroides)):
                resolver_colision_asteroides(
                    asteroides[i], asteroides[j], ANCHO_VENTANA, ALTO_VENTANA
                )

        nuevos_asteroides: list[Asteroides] = []
        asteroides_restantes: list[Asteroides] = []
        for ast in asteroides:
            impactado = False
            for bala in balas_jugador[:]:
                if circulos_colisionan(
                    bala.pos, bala.radius, ast.pos, ast.radius, ANCHO_VENTANA, ALTO_VENTANA
                ):
                    balas_jugador.remove(bala)
                    nuevos_asteroides.extend(ast.dividir())
                    impactado = True
                    break
            if not impactado:
                asteroides_restantes.append(ast)
        asteroides = asteroides_restantes + nuevos_asteroides

        for ast in asteroides:
            if rect_circle_overlap(jugador.hitbox, ast.pos, ast.radius) > 0:
                jugador.pos = pygame.Vector2(ANCHO_VENTANA // 2, ALTO_VENTANA // 2)
                jugador.vel = pygame.Vector2(0.0, 0.0)
                break

        ventana.fill(COLOR_FONDO)

        for ast in asteroides:
            pygame.draw.circle(ventana, (160, 160, 175), ast.pos, int(ast.radius), 2)

        for enemigo in enemigos:
            pygame.draw.circle(ventana, (220, 70, 70), enemigo.pos, int(enemigo.radius), 2)

        for bala in balas_jugador:
            pygame.draw.circle(ventana, (255, 240, 120), bala.pos, int(bala.radius))

        for bala in balas_enemigo:
            pygame.draw.circle(ventana, (255, 100, 100), bala.pos, int(bala.radius))

        punta = jugador.pos + pygame.Vector2(0, -18).rotate(-jugador.angle)
        izq = jugador.pos + pygame.Vector2(-12, 14).rotate(-jugador.angle)
        der = jugador.pos + pygame.Vector2(12, 14).rotate(-jugador.angle)
        pygame.draw.polygon(ventana, (90, 220, 255), [punta, izq, der], 2)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()
