import math
import random

import pygame
from config import ALTO, ANCHO, COLOR_FONDO


class CampoEstrellas:
    """Fondo con estrellas en 3 capas (parallax lento), parpadeo y nebulosa."""

    def __init__(self, cantidad: int = 100) -> None:
        self.estrellas = [
            {
                "pos": pygame.math.Vector2(random.uniform(0, ANCHO), random.uniform(0, ALTO)),
                "capa": random.choice((1, 1, 2, 3)),
                "fase": random.uniform(0, math.tau),
            }
            for _ in range(cantidad)
        ]
        self.nebulosa = self._crear_nebulosa()

    @staticmethod
    def _crear_nebulosa() -> pygame.Surface:
        superficie = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        colores = [(90, 40, 160), (30, 70, 160), (150, 40, 110)]
        for color in colores:
            cx = random.randint(100, ANCHO - 100)
            cy = random.randint(100, ALTO - 100)
            for radio in range(220, 40, -20):
                alpha = int(14 * (1 - radio / 260)) + 2
                pygame.draw.circle(superficie, (*color, alpha), (cx, cy), radio)
        return superficie

    def update(self) -> None:
        for estrella in self.estrellas:
            estrella["pos"].y = (estrella["pos"].y + 0.12 * estrella["capa"]) % ALTO
            estrella["fase"] += 0.04 * estrella["capa"]

    def dibujar(self, pantalla: pygame.Surface) -> None:
        pantalla.fill(COLOR_FONDO)
        pantalla.blit(self.nebulosa, (0, 0))
        for estrella in self.estrellas:
            brillo = max(60, min(255, 150 + int(90 * math.sin(estrella["fase"]))))
            color = (brillo, brillo, min(255, brillo + 30))
            x, y = int(estrella["pos"].x), int(estrella["pos"].y)
            if estrella["capa"] == 3:
                pygame.draw.circle(pantalla, color, (x, y), 2)
            else:
                pantalla.set_at((x, y), color)


class SistemaParticulas:
    """Partículas para explosiones, chispas de impacto y llama del propulsor."""

    def __init__(self) -> None:
        self.particulas: list[dict] = []

    def explosion(
        self,
        posicion: pygame.math.Vector2,
        color: tuple[int, int, int],
        cantidad: int = 18,
        velocidad: float = 3.5,
    ) -> None:
        for _ in range(cantidad):
            direccion = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
            vida = random.randint(22, 42)
            self.particulas.append(
                {
                    "pos": pygame.math.Vector2(posicion),
                    "vel": direccion * random.uniform(0.5, velocidad),
                    "vida": vida,
                    "vida_max": vida,
                    "color": random.choice((color, (255, 255, 255), (255, 200, 90))),
                    "radio": random.choice((1, 2, 2, 3)),
                }
            )

    def llama_propulsor(self, posicion: pygame.math.Vector2, angulo: float) -> None:
        """Emite 2 partículas hacia atrás respecto a la nave."""
        for _ in range(2):
            direccion = pygame.math.Vector2(-1, 0).rotate(angulo + random.uniform(-14, 14))
            vida = random.randint(8, 16)
            self.particulas.append(
                {
                    "pos": pygame.math.Vector2(posicion),
                    "vel": direccion * random.uniform(1.5, 3.0),
                    "vida": vida,
                    "vida_max": vida,
                    "color": random.choice(((255, 160, 40), (255, 90, 30), (255, 230, 120))),
                    "radio": 2,
                }
            )

    def update(self) -> None:
        for p in self.particulas:
            p["pos"] += p["vel"]
            p["vel"] *= 0.96
            p["vida"] -= 1
        self.particulas = [p for p in self.particulas if p["vida"] > 0]

    def dibujar(self, pantalla: pygame.Surface) -> None:
        for p in self.particulas:
            factor = p["vida"] / p["vida_max"]
            color = tuple(int(c * factor) for c in p["color"])
            radio = max(1, int(p["radio"] * (0.5 + factor / 2)))
            pygame.draw.circle(pantalla, color, (int(p["pos"].x), int(p["pos"].y)), radio)

    def limpiar(self) -> None:
        self.particulas.clear()


class SacudidaPantalla:
    """Temblor de cámara al recibir daño o al morir un jefe."""

    def __init__(self) -> None:
        self.frames = 0
        self.intensidad = 0

    def iniciar(self, intensidad: int = 6, frames: int = 14) -> None:
        self.intensidad = intensidad
        self.frames = frames

    def update(self) -> None:
        if self.frames > 0:
            self.frames -= 1

    def aplicar(self, pantalla: pygame.Surface) -> None:
        if self.frames <= 0:
            return
        fuerza = max(1, int(self.intensidad * self.frames / 14))
        desplazamiento = (random.randint(-fuerza, fuerza), random.randint(-fuerza, fuerza))
        copia = pantalla.copy()
        pantalla.fill(COLOR_FONDO)
        pantalla.blit(copia, desplazamiento)