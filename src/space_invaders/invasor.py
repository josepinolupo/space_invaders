import random

import pygame
from config import (
    ALTO,
    ANCHO,
    COLOR_INVASOR,
    COLOR_INVASOR_PARALIZADO,
    DURACION_PARALISIS_MS,
    VELOCIDAD_INVASOR_BASE,
)
from proyectiles import BalaEnemiga
from utils import envolver_pantalla


class Invasor(pygame.sprite.Sprite):
    def __init__(self, nivel: int) -> None:
        super().__init__()
        self.imagen_normal = self._crear_sprite(COLOR_INVASOR)
        self.imagen_paralizada = self._crear_sprite(COLOR_INVASOR_PARALIZADO)
        self.image = self.imagen_normal
        self.paralizado_hasta = 0

        if random.choice([True, False]):
            x = random.choice([20, ANCHO - 20])
            y = random.uniform(0, ALTO)
        else:
            x = random.uniform(0, ANCHO)
            y = random.choice([20, ALTO - 20])

        self.posicion = pygame.math.Vector2(x, y)
        angulo_aleatorio = random.uniform(0, 360)
        velocidad_escalada = VELOCIDAD_INVASOR_BASE + (nivel - 1) * 0.25
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo_aleatorio) * velocidad_escalada
        self.rect = self.image.get_rect(center=self.posicion)

    @staticmethod
    def _crear_sprite(color: tuple[int, int, int]) -> pygame.Surface:
        superficie = pygame.Surface((34, 26), pygame.SRCALPHA)
        pygame.draw.rect(superficie, color, (4, 4, 26, 14), border_radius=4)
        pygame.draw.rect(superficie, color, (0, 12, 34, 8))
        pygame.draw.rect(superficie, (10, 10, 25), (8, 8, 5, 5))
        pygame.draw.rect(superficie, (10, 10, 25), (21, 8, 5, 5))
        return superficie

    def paralizar(self) -> None:
        self.paralizado_hasta = pygame.time.get_ticks() + DURACION_PARALISIS_MS

    def esta_paralizado(self) -> bool:
        return pygame.time.get_ticks() < self.paralizado_hasta

    def update(self) -> None:
        if self.esta_paralizado():
            self.image = self.imagen_paralizada
            return

        self.image = self.imagen_normal
        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

    def intentar_disparar(self, nivel: int, posicion_nave: pygame.math.Vector2) -> BalaEnemiga | None:
        if self.esta_paralizado():
            return None
        probabilidad = min(0.002 + (nivel - 1) * 0.0025, 0.02)
        if random.random() < probabilidad:
            return BalaEnemiga(self.posicion, posicion_nave)
        return None