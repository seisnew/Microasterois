import pygame

from settings import ANCHO_VENTANA, ALTO_VENTANA
from persistence import cargar_record


def mostrar_menu(pantalla, fondo, fuente_titulo, fuente_opcion, estrellas, musica_ctrl):
    seleccion = 0
    opciones = ["Jugar", "Instrucciones", "Salir"]
    record = cargar_record()
    musica_ctrl.reproducir("menu")

    while True:
        dt = 0.016
        estrellas.update(dt)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP:
                    seleccion = (seleccion - 1) % len(opciones)
                elif evento.key == pygame.K_DOWN:
                    seleccion = (seleccion + 1) % len(opciones)
                elif evento.key == pygame.K_RETURN:
                    return opciones[seleccion]
                elif evento.key == pygame.K_ESCAPE:
                    return "Salir"
        pantalla.blit(fondo, (0, 0))
        estrellas.draw(pantalla)
        titulo = fuente_titulo.render("MICROASTEROIS", True, (255, 255, 255))
        titulo_rect = titulo.get_rect(center=(ANCHO_VENTANA // 2, 120))
        pantalla.blit(titulo, titulo_rect)
        sub = fuente_opcion.render("Euler Implícito y 8 Segmentos", True, (150, 150, 200))
        sub_rect = sub.get_rect(center=(ANCHO_VENTANA // 2, 170))
        pantalla.blit(sub, sub_rect)
        record_texto = fuente_opcion.render(f"Récord: {record}", True, (255, 220, 100))
        record_rect = record_texto.get_rect(center=(ANCHO_VENTANA // 2, 220))
        pantalla.blit(record_texto, record_rect)
        for i, opcion in enumerate(opciones):
            color = (255, 220, 100) if i == seleccion else (180, 180, 180)
            texto = fuente_opcion.render(
                f"> {opcion} <" if i == seleccion else opcion,
                True,
                color,
            )
            texto_rect = texto.get_rect(center=(ANCHO_VENTANA // 2, 300 + i * 60))
            pantalla.blit(texto, texto_rect)
        ayuda = fuente_opcion.render(
            "Usa ↑↓ para navegar, ENTER para seleccionar",
            True,
            (120, 120, 120),
        )
        ayuda_rect = ayuda.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA - 50))
        pantalla.blit(ayuda, ayuda_rect)
        pygame.display.flip()


def mostrar_instrucciones(pantalla, fondo, fuente_titulo, fuente_opcion):
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.KEYDOWN:
                return True
        pantalla.blit(fondo, (0, 0))
        titulo = fuente_titulo.render("INSTRUCCIONES", True, (255, 255, 255))
        titulo_rect = titulo.get_rect(center=(ANCHO_VENTANA // 2, 60))
        pantalla.blit(titulo, titulo_rect)
        instrucciones = [
            "← → : Rotar la nave",
            "↑ : Impulsar / Avanzar",
            "ESPACIO : Disparar",
            "P : Pausar el juego",
            "",
            "POWER-UPS:",
            "  🛡 Azul: Escudo temporal",
            "  ⚡ Rojo: Disparo triple",
            "  💨 Verde: Velocidad extra",
            "  ❤ Rosa: Vida extra",
            "",
            "PUNTUACIÓN:",
            "  • Asteroide grande: 20 pts",
            "  • Asteroide mediano: 50 pts",
            "  • Asteroide pequeño: 100 pts",
            "",
            "¡Cada 5 oleadas aparece un JEFE FINAL!",
            "",
            "Presiona cualquier tecla para volver",
        ]
        for i, linea in enumerate(instrucciones):
            if i in [5, 6, 7, 8, 9]:
                color = (100, 200, 255)
            elif i in [11, 12, 13, 14]:
                color = (255, 220, 100)
            elif i == 16:
                color = (255, 100, 100)
            else:
                color = (200, 200, 200)
            texto = fuente_opcion.render(linea, True, color)
            texto_rect = texto.get_rect(center=(ANCHO_VENTANA // 2, 110 + i * 25))
            pantalla.blit(texto, texto_rect)
        pygame.display.flip()


def mostrar_game_over(pantalla, fondo, fuente_titulo, fuente_opcion, puntos, nuevo_record):
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    return "reiniciar"
                if evento.key == pygame.K_ESCAPE:
                    return "estadisticas"
        pantalla.blit(fondo, (0, 0))
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        pantalla.blit(overlay, (0, 0))
        titulo = fuente_titulo.render("GAME OVER", True, (255, 50, 50))
        pantalla.blit(titulo, titulo.get_rect(center=(ANCHO_VENTANA // 2, 180)))
        puntos_texto = fuente_opcion.render(f"Puntuación: {puntos}", True, (255, 220, 100))
        pantalla.blit(puntos_texto, puntos_texto.get_rect(center=(ANCHO_VENTANA // 2, 270)))
        if nuevo_record:
            record_msg = fuente_opcion.render("¡NUEVO RÉCORD!", True, (255, 255, 100))
            pantalla.blit(record_msg, record_msg.get_rect(center=(ANCHO_VENTANA // 2, 320)))
        reiniciar = fuente_opcion.render("ENTER: Jugar de nuevo", True, (200, 200, 200))
        reiniciar_rect = reiniciar.get_rect(center=(ANCHO_VENTANA // 2, 380 if nuevo_record else 350))
        pantalla.blit(reiniciar, reiniciar_rect)
        stats = fuente_opcion.render("ESC: Ver estadísticas", True, (200, 200, 200))
        stats_rect = stats.get_rect(center=(ANCHO_VENTANA // 2, 430 if nuevo_record else 400))
        pantalla.blit(stats, stats_rect)
        pygame.display.flip()


def mostrar_estadisticas(pantalla, fondo, fuente_titulo, fuente_opcion, estadisticas):
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "salir"
            if evento.type == pygame.KEYDOWN:
                return "menu"
        pantalla.blit(fondo, (0, 0))
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        pantalla.blit(overlay, (0, 0))
        titulo = fuente_titulo.render("ESTADÍSTICAS", True, (255, 220, 100))
        pantalla.blit(titulo, titulo.get_rect(center=(ANCHO_VENTANA // 2, 60)))
        for i, (texto, color) in enumerate(estadisticas.generar_texto()):
            fuente = fuente_titulo if i == 0 else fuente_opcion
            render = fuente.render(texto, True, color)
            pantalla.blit(render, render.get_rect(center=(ANCHO_VENTANA // 2, 130 + i * 28)))
        ayuda = fuente_opcion.render(
            "Presiona cualquier tecla para volver al menú",
            True,
            (150, 150, 150),
        )
        pantalla.blit(ayuda, ayuda.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA - 40)))
        pygame.display.flip()


def mostrar_pausa(pantalla, fondo, fuente_titulo, fuente_opcion):
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "salir"
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_p, pygame.K_ESCAPE):
                    return "continuar"
        pantalla.blit(fondo, (0, 0))
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        pantalla.blit(overlay, (0, 0))
        titulo = fuente_titulo.render("PAUSA", True, (255, 255, 255))
        pantalla.blit(titulo, titulo.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA // 2 - 50)))
        ayuda = fuente_opcion.render(
            "Presiona P o ESC para continuar",
            True,
            (200, 200, 200),
        )
        pantalla.blit(ayuda, ayuda.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA // 2 + 30)))
        pygame.display.flip()
