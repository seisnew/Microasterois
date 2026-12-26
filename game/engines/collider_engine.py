import math
import random
from engines.physics_engine import EstadoCuerpo, obtener_pares_en_mismo_segmento
from entities.asteroid import Asteroide
from entities.boss import Jefe
from entities.player import Player
from entities.projectile import Bala
from entities.powerup import (
    PowerUp,
    crear_powerup_aleatorio,
)
from enums.player_status import PlayerStatus
from settings import ANCHO_VENTANA, ALTO_VENTANA


def hay_colision_radial(a: EstadoCuerpo, b: EstadoCuerpo) -> bool:
    return math.hypot(a.x - b.x, a.y - b.y) <= (a.radio + b.radio)


def resolver_colisiones_por_segmento(
    cuerpos: list[tuple[object, EstadoCuerpo]],
) -> list[tuple[object, object]]:
    """
    Filtra pares en el mismo segmento (0..7) mediante el motor de fisica
    y devuelve unicamente las parejas con colision efectiva.
    """
    choques = []
    for ent_a, est_a, ent_b, est_b in obtener_pares_en_mismo_segmento(cuerpos):
        if hay_colision_radial(est_a, est_b):
            choques.append((ent_a, ent_b))
    return choques


def manejar_choque(
    ent_a,
    ent_b,
    grupo_asteroides,
    grupo_powerups,
    vidas,
    sonidos,
    puntos,
    estadisticas,
    jugador=None,
):
    explosion = None
    game_over = False
    par = {type(ent_a), type(ent_b)}

    if par == {Bala, Asteroide}:
        bala = ent_a if isinstance(ent_a, Bala) else ent_b
        asteroide = ent_b if bala is ent_a else ent_a
        bala.kill()
        sonidos.reproducir_explosion()
        estadisticas.registrar_acierto(asteroide.nivel)
        if asteroide.nivel == 3:
            puntos += 20
        elif asteroide.nivel == 2:
            puntos += 50
        else:
            puntos += 100
        if asteroide.nivel > 1:
            nuevo_nivel = asteroide.nivel - 1
            nuevo_radio = asteroide.estado.radio * 0.6
            for _ in range(2):
                offset_x = random.uniform(-80, 80)
                offset_y = random.uniform(-80, 80)
                nueva_x = (asteroide.estado.x + offset_x) % ANCHO_VENTANA
                nueva_y = (asteroide.estado.y + offset_y) % ALTO_VENTANA
                vx = random.uniform(-150, 150)
                vy = random.uniform(-150, 150)
                grupo_asteroides.add(Asteroide(
                    nueva_x,
                    nueva_y,
                    vx,
                    vy,
                    asteroide.image,
                    ANCHO_VENTANA,
                    ALTO_VENTANA,
                    nivel=nuevo_nivel,
                    radio_forzado=nuevo_radio,
                ))
        asteroide.kill()
        if random.random() < 0.15:
            grupo_powerups.add(crear_powerup_aleatorio(ANCHO_VENTANA, ALTO_VENTANA))

    elif par == {Bala, Jefe}:
        bala = ent_a if isinstance(ent_a, Bala) else ent_b
        jefe = ent_b if bala is ent_a else ent_a
        bala.kill()
        sonidos.reproducir_explosion()
        estadisticas.disparos_acertados += 1
        if jefe.recibir_dano():
            explosion = (jefe.estado.x, jefe.estado.y)
            puntos += 500
            estadisticas.registrar_jefe()
            jefe.kill()
            for _ in range(3):
                grupo_powerups.add(crear_powerup_aleatorio(ANCHO_VENTANA, ALTO_VENTANA))

    elif par == {Player, Asteroide}:
        jugador = ent_a if isinstance(ent_a, Player) else ent_b
        if jugador.status != PlayerStatus.INVULNERABLE and not jugador.tiene_escudo:
            explosion = (jugador.estado.x, jugador.estado.y)
            sonidos.reproducir_explosion()
            estadisticas.registrar_vida_perdida()
            vidas -= 1
            if vidas <= 0:
                game_over = True
            else:
                jugador.estado.x = ANCHO_VENTANA * 0.5
                jugador.estado.y = ALTO_VENTANA * 0.5
                jugador.estado.vx = 0.0
                jugador.estado.vy = 0.0
                jugador.status = PlayerStatus.INVULNERABLE

    elif par == {Player, PowerUp}:
        jugador = ent_a if isinstance(ent_a, Player) else ent_b
        powerup = ent_b if jugador is ent_a else ent_a
        powerup.kill()
        sonidos.reproducir_empuje()
        estadisticas.registrar_powerup()
        vidas_extra = jugador.aplicar_powerup(powerup.tipo)
        if vidas_extra:
            vidas = min(vidas + vidas_extra, 5)

    return vidas, puntos, explosion, game_over