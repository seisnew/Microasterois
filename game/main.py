import pygame

from settings import ANCHO_VENTANA, ALTO_VENTANA, FPS
from entities.asteroid import crear_grupo_asteroides
from entities.player import Player
from entities.star import CampoEstrellas
from entities.boss import Jefe
from enums.player_status import PlayerStatus
from engines.collider_engine import (
    manejar_choque,
    resolver_colisiones_por_segmento,
)
from media.music_controller import MusicController
from media.media_provider import (
    crear_sprite_circulo,
    cargar_y_escalar,
    cargar_y_escalar_tolerante,
    cargar_fondo,
)
from sonidos import GestorSonidos
from estadisticas import Estadisticas
from persistence import guardar_record
from effects import Particula
from ui.screens import (
    mostrar_menu,
    mostrar_instrucciones,
    mostrar_game_over,
    mostrar_estadisticas,
    mostrar_pausa,
)
from ui.hud import dibujar_hud


ESTADO_MENU = "menu"
ESTADO_JUGANDO = "jugando"
ESTADO_GAME_OVER = "game_over"
ESTADO_INSTRUCCIONES = "instrucciones"
ESTADO_PAUSA = "pausa"
ESTADO_ESTADISTICAS = "estadisticas"
VIDAS_INICIALES = 3


def iniciar_partida(
    sprite_meteoro,
    sprites_jugador,
    estadisticas,
):
    estadisticas.reset()
    jugador = Player(
        ANCHO_VENTANA * 0.5,
        ALTO_VENTANA * 0.5,
        sprites_jugador,
        ANCHO_VENTANA,
        ALTO_VENTANA,
    )
    jugador.tiene_escudo = False
    jugador.tiene_triple = False
    jugador.tiene_velocidad = False
    grupo_jugador = pygame.sprite.GroupSingle(jugador)
    grupo_balas = pygame.sprite.Group()
    grupo_asteroides = crear_grupo_asteroides(
        3,
        sprite_meteoro,
        ANCHO_VENTANA,
        ALTO_VENTANA,
    )
    grupo_powerups = pygame.sprite.Group()
    grupo_jefes = pygame.sprite.Group()
    return (
        jugador,
        grupo_jugador,
        grupo_balas,
        grupo_asteroides,
        grupo_powerups,
        grupo_jefes,
    )


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
    pygame.display.set_caption("Microasterois - Euler Implicito y 8 Segmentos")
    reloj = pygame.time.Clock()
    sonidos = GestorSonidos()
    musica_ctrl = MusicController()

    try:
        fuente_titulo = pygame.font.SysFont("arial", 60, bold=True)
        fuente_opcion = pygame.font.SysFont("arial", 24)
        fuente_puntos = pygame.font.SysFont("arial", 22, bold=True)
        fuente_small = pygame.font.SysFont("arial", 18)
    except pygame.error:
        fuente_titulo = pygame.font.Font(None, 72)
        fuente_opcion = pygame.font.Font(None, 32)
        fuente_puntos = pygame.font.Font(None, 28)
        fuente_small = pygame.font.Font(None, 24)

    sprite_meteoro = cargar_y_escalar("Meteoro.png", 60, 60)
    sprite_nave = cargar_y_escalar_tolerante("Nave.png", 48, 48)
    sprite_bala = crear_sprite_circulo(4, (255, 240, 120))
    sprites_jugador = {
        PlayerStatus.NORMAL.value: sprite_nave,
        PlayerStatus.IMPULSANDO.value: sprite_nave,
        PlayerStatus.INVULNERABLE.value: sprite_nave,
    }

    fondo = cargar_fondo("Ambiente.png")
    fondo = pygame.transform.scale(fondo, (ANCHO_VENTANA, ALTO_VENTANA))
    estrellas = CampoEstrellas(ANCHO_VENTANA, ALTO_VENTANA, cantidad=150)

    estado_juego = ESTADO_MENU
    puntos = 0
    vidas = VIDAS_INICIALES
    oleada = 1
    nuevo_record = False
    estadisticas = Estadisticas()
    jugador = None
    grupo_jugador = None
    grupo_balas = None
    grupo_asteroides = None
    grupo_powerups = None
    grupo_jefes = None
    particulas = []
    cooldown_disparo = 0.0
    tiempo_invulnerabilidad = 0.0

    ejecutando = True
    while ejecutando:
        dt = reloj.tick(FPS) / 1000.0

        if estado_juego == ESTADO_MENU:
            resultado = mostrar_menu(
                pantalla,
                fondo,
                fuente_titulo,
                fuente_opcion,
                estrellas,
                musica_ctrl,
            )
            if resultado is None or resultado == "Salir":
                ejecutando = False
            elif resultado == "Jugar":
                estado_juego = ESTADO_JUGANDO
                musica_ctrl.reproducir("gameplay")
                puntos = 0
                vidas = VIDAS_INICIALES
                oleada = 1
                nuevo_record = False
                particulas = []
                cooldown_disparo = 0.0
                (
                    jugador,
                    grupo_jugador,
                    grupo_balas,
                    grupo_asteroides,
                    grupo_powerups,
                    grupo_jefes,
                ) = iniciar_partida(sprite_meteoro, sprites_jugador, estadisticas)
            elif resultado == "Instrucciones":
                estado_juego = ESTADO_INSTRUCCIONES
            continue

        if estado_juego == ESTADO_INSTRUCCIONES:
            mostrar_instrucciones(pantalla, fondo, fuente_titulo, fuente_opcion)
            estado_juego = ESTADO_MENU
            continue

        if estado_juego == ESTADO_PAUSA:
            resultado = mostrar_pausa(pantalla, fondo, fuente_titulo, fuente_opcion)
            if resultado == "salir":
                ejecutando = False
            elif resultado == "continuar":
                estado_juego = ESTADO_JUGANDO
            continue

        if estado_juego == ESTADO_ESTADISTICAS:
            resultado = mostrar_estadisticas(
                pantalla,
                fondo,
                fuente_titulo,
                fuente_opcion,
                estadisticas,
            )
            if resultado == "salir":
                ejecutando = False
            elif resultado == "menu":
                estado_juego = ESTADO_MENU
            continue

        if estado_juego == ESTADO_GAME_OVER:
            for particula in particulas:
                particula.update(dt)
            particulas = [particula for particula in particulas if particula.vida > 0]
            pantalla.blit(fondo, (0, 0))
            estrellas.draw(pantalla)
            for particula in particulas:
                particula.draw(pantalla)
            pygame.display.flip()

            resultado = mostrar_game_over(
                pantalla,
                fondo,
                fuente_titulo,
                fuente_opcion,
                puntos,
                nuevo_record,
            )
            if resultado is None:
                ejecutando = False
            elif resultado == "reiniciar":
                estado_juego = ESTADO_JUGANDO
                musica_ctrl.reproducir("gameplay")
                puntos = 0
                vidas = VIDAS_INICIALES
                oleada = 1
                nuevo_record = False
                particulas = []
                cooldown_disparo = 0.0
                (
                    jugador,
                    grupo_jugador,
                    grupo_balas,
                    grupo_asteroides,
                    grupo_powerups,
                    grupo_jefes,
                ) = iniciar_partida(sprite_meteoro, sprites_jugador, estadisticas)
            elif resultado == "estadisticas":
                estadisticas.finalizar(oleada)
                estado_juego = ESTADO_ESTADISTICAS
            continue

        cooldown_disparo = max(0.0, cooldown_disparo - dt)
        tiempo_invulnerabilidad = max(0.0, tiempo_invulnerabilidad - dt)
        if (
            tiempo_invulnerabilidad <= 0.0
            and jugador.status == PlayerStatus.INVULNERABLE
        ):
            jugador.status = PlayerStatus.NORMAL

        jugador.actualizar_powerups(dt)
        estrellas.update(dt)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_p:
                    estado_juego = ESTADO_PAUSA
                elif evento.key == pygame.K_ESCAPE:
                    estado_juego = ESTADO_MENU

        keys = pygame.key.get_pressed()
        _, _, disparar = jugador.controller.leer_entrada(keys)
        if disparar and cooldown_disparo <= 0.0:
            estadisticas.registrar_disparo()
            jugador.disparar(grupo_balas, sprite_bala)
            cooldown_disparo = 0.22
            sonidos.reproducir_disparo()

        _, empuje, _ = jugador.controller.leer_entrada(keys)
        if empuje and jugador.status != PlayerStatus.INVULNERABLE:
            sonidos.reproducir_empuje()

        jugador.update(dt, keys)
        for asteroide in grupo_asteroides:
            asteroide.update(dt)
        for bala in grupo_balas:
            bala.update(dt)
        for powerup in grupo_powerups:
            powerup.update(dt)
        for jefe in grupo_jefes:
            jefe.update(dt, jugador.estado)

        cuerpos_activos = [(jugador, jugador.estado)]
        cuerpos_activos.extend(
            (asteroide, asteroide.estado)
            for asteroide in grupo_asteroides
        )
        cuerpos_activos.extend((bala, bala.estado) for bala in grupo_balas)
        cuerpos_activos.extend((jefe, jefe.estado) for jefe in grupo_jefes)
        cuerpos_activos.extend(
            (powerup, powerup.estado)
            for powerup in grupo_powerups
        )

        for ent_a, ent_b in resolver_colisiones_por_segmento(cuerpos_activos):
            vidas, puntos, explosion, game_over = manejar_choque(
                ent_a,
                ent_b,
                grupo_asteroides,
                grupo_powerups,
                vidas,
                sonidos,
                puntos,
                estadisticas,
                jugador,
            )
            if explosion:
                for _ in range(50):
                    particulas.append(
                        Particula(explosion[0], explosion[1], "explosion")
                    )
                if game_over:
                    musica_ctrl.detener()
                    musica_ctrl.reproducir("gameover", loops=0)
                    if guardar_record(puntos):
                        nuevo_record = True
                    estadisticas.finalizar(oleada)
                    estado_juego = ESTADO_GAME_OVER
                else:
                    jugador.estado.x = ANCHO_VENTANA * 0.5
                    jugador.estado.y = ALTO_VENTANA * 0.5
                    jugador.estado.vx = 0.0
                    jugador.estado.vy = 0.0
                    jugador.status = PlayerStatus.INVULNERABLE
                    tiempo_invulnerabilidad = 2.0

        oleada = 1 + (puntos // 200)
        if (
            len(grupo_asteroides) == 0
            and len(grupo_jefes) == 0
            and estado_juego == ESTADO_JUGANDO
        ):
            if oleada % 5 == 0:
                grupo_jefes.add(
                    Jefe(
                        ANCHO_VENTANA // 2,
                        100,
                        ANCHO_VENTANA,
                        ALTO_VENTANA,
                        oleada,
                    )
                )
            else:
                grupo_asteroides = crear_grupo_asteroides(
                    3 + (puntos // 200),
                    sprite_meteoro,
                    ANCHO_VENTANA,
                    ALTO_VENTANA,
                )

        pantalla.blit(fondo, (0, 0))
        estrellas.draw(pantalla)
        grupo_asteroides.draw(pantalla)
        grupo_balas.draw(pantalla)
        grupo_powerups.draw(pantalla)
        jugador.draw_empuje(pantalla)
        grupo_jugador.draw(pantalla)
        for jefe in grupo_jefes:
            jefe.draw_barra_vida(pantalla)
        for particula in particulas:
            particula.draw(pantalla)

        dibujar_hud(
            pantalla,
            puntos,
            oleada,
            vidas,
            jugador,
            {"puntos": fuente_puntos, "small": fuente_small},
        )
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
