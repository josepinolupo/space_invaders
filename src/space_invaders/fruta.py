import random

import pygame
from config import (
    ALTO,
    ANCHO,
    COLOR_FRUTA_BOMBA,
    COLOR_FRUTA_ESCUDO,
    COLOR_FRUTA_INVISIBILIDAD,
    COLOR_FRUTA_METRALLETA,
    COLOR_FRUTA_TRIPLE,
    COLOR_FRUTA_VELOCIDAD,
)


class Fruta(pygame.sprite.Sprite):
    TIPOS = ("metralleta", "velocidad", "invisibilidad", "escudo", "triple", "bomba")

    def __init__(self) -> None:
        super().__init__()
        self.tipo = random.choice(self.TIPOS)
        self.image = self._dibujar_fruta(self.tipo)

        margen = 50
        self.posicion = pygame.math.Vector2(
            random.uniform(margen, ANCHO - margen),
            random.uniform(margen, ALTO - margen),
        )
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))
        self.expira_en = pygame.time.get_ticks() + 10000

    @staticmethod
    def _dibujar_fruta(tipo: str) -> pygame.Surface:
        lienzo = pygame.Surface((28, 28), pygame.SRCALPHA)

        if tipo == "metralleta":
            pygame.draw.line(lienzo, (80, 200, 80), (9, 14), (14, 4), 2)
            pygame.draw.line(lienzo, (80, 200, 80), (19, 16), (14, 4), 2)
            pygame.draw.circle(lienzo, COLOR_FRUTA_METRALLETA, (8, 18), 6)
            pygame.draw.circle(lienzo, COLOR_FRUTA_METRALLETA, (19, 19), 6)
        elif tipo == "velocidad":
            pygame.draw.arc(lienzo, COLOR_FRUTA_VELOCIDAD, (4, 4, 20, 20), 0.3, 2.8, 6)
        elif tipo == "invisibilidad":
            pygame.draw.circle(lienzo, COLOR_FRUTA_INVISIBILIDAD, (14, 15), 9)
            pygame.draw.polygon(lienzo, (150, 255, 255), [(10, 7), (14, 2), (18, 7)])
        elif tipo == "escudo":
            pygame.draw.circle(lienzo, COLOR_FRUTA_ESCUDO, (14, 14), 11)
            pygame.draw.circle(lienzo, (235, 70, 90), (14, 14), 8)
            for semilla in [(11, 13), (17, 13), (14, 17)]:
                pygame.draw.circle(lienzo, (20, 20, 20), semilla, 1)
        elif tipo == "triple":
            pygame.draw.line(lienzo, (80, 200, 80), (14, 2), (14, 7), 2)
            for pos in [(10, 10), (18, 10), (8, 16), (14, 16), (20, 16), (14, 22)]:
                pygame.draw.circle(lienzo, COLOR_FRUTA_TRIPLE, pos, 4)
        else:
            pygame.draw.ellipse(lienzo, COLOR_FRUTA_BOMBA, (4, 7, 20, 14))
            pygame.draw.circle(lienzo, COLOR_FRUTA_BOMBA, (4, 14), 2)
            pygame.draw.circle(lienzo, COLOR_FRUTA_BOMBA, (24, 14), 2)

        return lienzo

    def update(self) -> None:
        if pygame.time.get_ticks() >= self.expira_en:
            self.kill()