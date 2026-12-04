import sys
import pygame

ANCHO = 800
ALTO = 600
FPS = 60
COLOR_FONDO = (10, 10, 25)


def iniciar_juego() -> None:
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Space Invaders - Versión Básica")
    reloj = pygame.time.Clock()

    ejecutando = True
    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

        pantalla.fill(COLOR_FONDO)
        pygame.display.flip()
        reloj.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    iniciar_juego()