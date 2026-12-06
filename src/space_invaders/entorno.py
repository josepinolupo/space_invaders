import math
import random

import pygame
from config import (
    ALTO,
    ANCHO,
    COLOR_AGUJERO_HALO,
    COLOR_AGUJERO_NUCLEO,
    COLOR_METEORITO,
    COLOR_METEORITO_BORDE,
    DURACION_AGUJERO_MS,
    FUERZA_GRAVEDAD_AGUJERO,
    RADIO_ATRACCION_AGUJERO,
)
from utils import envolver_pantalla


class Meteorito(pygame.sprite.Sprite):
    """Roca espacial que flota, rota y bloquea proyectiles."""

    def __init__(self) -> None:
        super().__init__()
        self.radio = random.randint(22, 34)
        self.imagen_base = self._generar_roca(self.radio)
        self.image = self.imagen_base
        self.angulo = random.uniform(0, 360)
        self.velocidad_rotacion = random.uniform(-1.2, 1.2)

        # Aparecer lejos del centro para no golpear la nave al inicio
        while True:
            x = random.uniform(40, ANCHO - 40)
            y = random.uniform(40, ALTO - 40)
            pos = pygame.math.Vector2(x, y)
            if pos.distance_to(pygame.math.Vector2(ANCHO / 2, ALTO / 2)) > 140:
                self.posicion = pos
                break

        angulo_mov = random.uniform(0, 360)
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo_mov) * random.uniform(0.4, 0.9)
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))

    @staticmethod
    def _generar_roca(radio: int) -> pygame.Surface:
        tamano = radio * 2 + 6
        centro = tamano // 2
        superficie = pygame.Surface((tamano, tamano), pygame.SRCALPHA)

        vertices = []
        num_lados = 9
        for i in range(num_lados):
            ang = (2 * math.pi * i) / num_lados
            dist = radio * random.uniform(0.75, 1.0)
            px = centro + math.cos(ang) * dist
            py = centro + math.sin(ang) * dist
            vertices.append((px, py))

        pygame.draw.polygon(superficie, COLOR_METEORITO, vertices)
        pygame.draw.polygon(superficie, COLOR_METEORITO_BORDE, vertices, 2)
        return superficie

    def update(self) -> None:
        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)

        self.angulo = (self.angulo + self.velocidad_rotacion) % 360
        self.image = pygame.transform.rotate(self.imagen_base, self.angulo)
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))


class AgujeroNegro(pygame.sprite.Sprite):
    """Anomalía gravitatoria temporal que atrae nave, invasores y balas cercanas."""

    def __init__(self) -> None:
        super().__init__()
        self.radio_visual = 26
        self.fase_animacion = 0.0
        self.image = pygame.Surface((76, 76), pygame.SRCALPHA)

        margen = 120
        self.posicion = pygame.math.Vector2(
            random.uniform(margen, ANCHO - margen),
            random.uniform(margen, ALTO - margen),
        )
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))
        self.expira_en = pygame.time.get_ticks() + DURACION_AGUJERO_MS

    def aplicar_gravedad(self, entidad: pygame.sprite.Sprite, factor: float = 1.0) -> None:
        """Atrae cualquier entidad que tenga atributos posicion y velocidad."""
        if not hasattr(entidad, "posicion") or not hasattr(entidad, "velocidad"):
            return

        vector_hacia_centro = self.posicion - entidad.posicion
        distancia = vector_hacia_centro.length()

        if 12 < distancia < RADIO_ATRACCION_AGUJERO:
            intensidad = (1.0 - (distancia / RADIO_ATRACCION_AGUJERO)) * FUERZA_GRAVEDAD_AGUJERO
            impulso = vector_hacia_centro.normalize() * (intensidad * factor)
            entidad.velocidad += impulso

    def update(self) -> None:
        if pygame.time.get_ticks() >= self.expira_en:
            self.kill()
            return

        self.fase_animacion += 0.12
        self.image.fill((0, 0, 0, 0))
        centro = (38, 38)

        # Anillos pulsantes de acreción
        pulso = int(4 * math.sin(self.fase_animacion))
        pygame.draw.circle(self.image, (110, 50, 220, 70), centro, 32 + pulso, 2)
        pygame.draw.circle(self.image, COLOR_AGUJERO_HALO, centro, 22 - (pulso // 2), 3)
        pygame.draw.circle(self.image, COLOR_AGUJERO_NUCLEO, centro, 16)