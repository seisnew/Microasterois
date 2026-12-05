import pygame
from settings import ANCHO_VENTANA, ALTO_VENTANA, FPS
from entities.asteroid import Asteroide
from entities.projectile import Bala
from entities.enemy_ship import Enemigo
from entities.player import Player
from entities.player_status import PlayerStatus
from engines.collider_engine import resolver_colisiones_por_segmento
from media.music_controller import MusicController
from media.media_provider import crear_sprite_circulo, crear_sprite_nave

def _manejar_choque(ent_a: object, ent_b: object) -> None:
    par = {type(ent_a), type(ent_b)}

    if par == {Bala, Asteroide}:
        bala = ent_a if isinstance(ent_a, Bala) else ent_b
        asteroide = ent_b if bala is ent_a else ent_a
        bala.kill()
        asteroide.kill()

    elif par == {Bala, Enemigo}:
        bala = ent_a if isinstance(ent_a, Bala) else ent_b
        enemigo = ent_b if bala is ent_a else ent_a
        bala.kill()
        enemigo.kill()

    elif par == {Player, Asteroide} or par == {Player, Enemigo}:
        jugador = ent_a if isinstance(ent_a, Player) else ent_b
        if jugador.status != PlayerStatus.INVULNERABLE:
            jugador.status = PlayerStatus.INVULNERABLE

def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
    pygame.display.set_caption("Microasterois - Euler Implicito y 8 Segmentos")
    reloj = pygame.time.Clock()

    musica = MusicController()
    musica.reproducir("gameplay")

    sprites_jugador = {
        PlayerStatus.NORMAL.value: crear_sprite_nave((240, 248, 255)),
        PlayerStatus.IMPULSANDO.value: crear_sprite_nave((255, 190, 90)),
        PlayerStatus.INVULNERABLE.value: crear_sprite_nave((120, 210, 255)),
    }
    sprite_bala = crear_sprite_circulo(4, (255, 240, 120))
    sprite_asteroide = crear_sprite_circulo(26, (165, 165, 175))
    sprite_enemigo = crear_sprite_circulo(18, (235, 85, 85))

    jugador = Player(ANCHO_VENTANA * 0.5, ALTO_VENTANA * 0.5, sprites_jugador, ANCHO_VENTANA, ALTO_VENTANA)
    enemigo = Enemigo(120.0, 120.0, sprite_enemigo, ANCHO_VENTANA, ALTO_VENTANA)

    grupo_jugador = pygame.sprite.GroupSingle(jugador)
    grupo_enemigos = pygame.sprite.Group(enemigo)
    grupo_balas = pygame.sprite.Group()
    grupo_asteroides = pygame.sprite.Group(
        Asteroide(160.0, 460.0, 95.0, -60.0, sprite_asteroide, ANCHO_VENTANA, ALTO_VENTANA),
        Asteroide(640.0, 150.0, -80.0, 75.0, sprite_asteroide, ANCHO_VENTANA, ALTO_VENTANA),
    )

    cooldown_disparo = 0.0
    ejecutando = True

    while ejecutando:
        dt = reloj.tick(FPS) / 1000.0
        cooldown_disparo = max(0.0, cooldown_disparo - dt)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

        keys = pygame.key.get_pressed()
        _, _, disparar = jugador.controller.leer_entrada(keys)

        if disparar and cooldown_disparo <= 0.0:
            fx, fy = jugador.obtener_vector_frente()
            rapidez_bala = 620.0
            vx_bala = jugador.estado.vx + fx * rapidez_bala
            vy_bala = jugador.estado.vy + fy * rapidez_bala
            bx = jugador.estado.x + fx * (jugador.estado.radio + 6.0)
            by = jugador.estado.y + fy * (jugador.estado.radio + 6.0)
            grupo_balas.add(Bala(bx, by, vx_bala, vy_bala, sprite_bala, ANCHO_VENTANA, ALTO_VENTANA))
            cooldown_disparo = 0.22

        jugador.update(dt, keys)
        for ast in grupo_asteroides:
            ast.update(dt)
        for en in grupo_enemigos:
            en.update(dt, jugador.estado)
        for bala in grupo_balas:
            bala.update(dt)

        cuerpos_activos = [(jugador, jugador.estado)]
        cuerpos_activos.extend((en, en.estado) for en in grupo_enemigos)
        cuerpos_activos.extend((ast, ast.estado) for ast in grupo_asteroides)
        cuerpos_activos.extend((bala, bala.estado) for bala in grupo_balas)

        for ent_a, ent_b in resolver_colisiones_por_segmento(cuerpos_activos):
            _manejar_choque(ent_a, ent_b)

        pantalla.fill((12, 15, 26))
        grupo_asteroides.draw(pantalla)
        grupo_balas.draw(pantalla)
        grupo_enemigos.draw(pantalla)
        grupo_jugador.draw(pantalla)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()