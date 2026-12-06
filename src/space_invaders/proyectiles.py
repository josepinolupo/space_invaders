import pygame
from config import (
    COLOR_BALA_ENEMIGA,
    COLOR_BALA_JUGADOR,
    VELOCIDAD_BALA_ENEMIGA,
    VELOCIDAD_BALA_JUGADOR,
)
from utils import envolver_pantalla


class BalaJugador(pygame.sprite.Sprite):
    def __init__(self, posicion: pygame.math.Vector2, angulo: float) -> None:
        super().__init__()
        self.image = pygame.Surface((6, 6), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COLOR_BALA_JUGADOR, (3, 3), 3)
        self.posicion = pygame.math.Vector2(posicion)
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo) * VELOCIDAD_BALA_JUGADOR
        self.rect = self.image.get_rect(center=self.posicion)
        self.tiempo_vida = 65

    def update(self) -> None:
        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

        self.tiempo_vida -= 1
        if self.tiempo_vida <= 0:
            self.kill()


class BalaEnemiga(pygame.sprite.Sprite):
    def __init__(self, posicion: pygame.math.Vector2, objetivo: pygame.math.Vector2) -> None:
        super().__init__()
        self.image = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COLOR_BALA_ENEMIGA, (4, 4), 4)
        self.posicion = pygame.math.Vector2(posicion)

        direccion = objetivo - self.posicion
        direccion = direccion.normalize() if direccion.length() > 0 else pygame.math.Vector2(1, 0)

        self.velocidad = direccion * VELOCIDAD_BALA_ENEMIGA
        self.rect = self.image.get_rect(center=self.posicion)
        self.tiempo_vida = 140

    def update(self) -> None:
        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

        self.tiempo_vida -= 1
        if self.tiempo_vida <= 0:
            self.kill()