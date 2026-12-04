import pygame
from entidad.asteroides import Asteroide
from entidad.balas import Bala
from entidad.enemigo import Enemigo
from entidad.jugador import Player, PlayerStatus
from motorEngine.colision import resolver_colisiones_por_segmento


class MusicController:
    def reproducir(self, pista: str):
        pass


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
    ancho, alto = 800, 600
    pantalla = pygame.display.set_mode((ancho, alto))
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

    jugador = Player(ancho * 0.5, alto * 0.5, sprites_jugador, ancho, alto)
    enemigo = Enemigo(120.0, 120.0, sprite_enemigo, ancho, alto)

    grupo_jugador = pygame.sprite.GroupSingle(jugador)
    grupo_enemigos = pygame.sprite.Group(enemigo)
    grupo_balas = pygame.sprite.Group()
    grupo_asteroides = pygame.sprite.Group(
        Asteroide(160.0, 460.0, 95.0, -60.0, sprite_asteroide, ancho, alto),
        Asteroide(640.0, 150.0, -80.0, 75.0, sprite_asteroide, ancho, alto),
    )

    cooldown_disparo = 0.0
    ejecutando = True

    while ejecutando:
        dt = reloj.tick(60) / 1000.0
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
            grupo_balas.add(Bala(bx, by, vx_bala, vy_bala, sprite_bala, ancho, alto))
            cooldown_disparo = 0.22

        # 1. Integracion fisica por Euler implicito y asignacion de segmento (0..7)
        jugador.update(dt, keys)
        for ast in grupo_asteroides:
            ast.update(dt)
        for en in grupo_enemigos:
            en.update(dt, jugador.estado)
        for bala in grupo_balas:
            bala.update(dt)

        # 2. Colisiones filtradas por los 8 segmentos calculados en el motor fisico
        cuerpos_activos = [(jugador, jugador.estado)]
        cuerpos_activos.extend((en, en.estado) for en in grupo_enemigos)
        cuerpos_activos.extend((ast, ast.estado) for ast in grupo_asteroides)
        cuerpos_activos.extend((bala, bala.estado) for bala in grupo_balas)

        for ent_a, ent_b in resolver_colisiones_por_segmento(cuerpos_activos):
            _manejar_choque(ent_a, ent_b)

        # 3. Dibujado
        pantalla.fill((12, 15, 26))
        grupo_asteroides.draw(pantalla)
        grupo_balas.draw(pantalla)
        grupo_enemigos.draw(pantalla)
        grupo_jugador.draw(pantalla)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
