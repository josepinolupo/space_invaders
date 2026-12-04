import random

import pygame
from config import (
    ACELERACION_NAVE,
    ALTO,
    ANCHO,
    COLOR_BALA_ENEMIGA,
    COLOR_BALA_JUGADOR,
    COLOR_INVASOR,
    COLOR_NAVE,
    FRICCION_NAVE,
    VELOCIDAD_BALA_ENEMIGA,
    VELOCIDAD_BALA_JUGADOR,
    VELOCIDAD_GIRO,
    VELOCIDAD_INVASOR_BASE,
    VELOCIDAD_MAX_NAVE,
)


def envolver_pantalla(posicion: pygame.math.Vector2) -> None:
    """Hace que cualquier entidad que salga por un borde aparezca por el opuesto."""
    posicion.x %= ANCHO
    posicion.y %= ALTO


class Nave(pygame.sprite.Sprite):
    def __init__(self) -> None:
        super().__init__()
        self.imagen_base = pygame.Surface((36, 36), pygame.SRCALPHA)
        # Dibujamos un triángulo apuntando hacia la derecha (0 grados)
        pygame.draw.polygon(
            self.imagen_base,
            COLOR_NAVE,
            [(34, 18), (4, 6), (10, 18), (4, 30)],
        )
        self.image = self.imagen_base
        self.posicion = pygame.math.Vector2(ANCHO / 2, ALTO / 2)
        self.velocidad = pygame.math.Vector2(0, 0)
        self.angulo = -90.0  # Apuntando hacia arriba al empezar
        self.rect = self.image.get_rect(center=self.posicion)

    def update(self) -> None:
        teclas = pygame.key.get_pressed()

        # Rotación 360 grados
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.angulo -= VELOCIDAD_GIRO
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.angulo += VELOCIDAD_GIRO

        # Impulso hacia adelante según el ángulo actual
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            direccion = pygame.math.Vector2(1, 0).rotate(self.angulo)
            self.velocidad += direccion * ACELERACION_NAVE

        # Limitar velocidad máxima y aplicar ligera fricción espacial
        if self.velocidad.length() > VELOCIDAD_MAX_NAVE:
            self.velocidad.scale_to_length(VELOCIDAD_MAX_NAVE)
        self.velocidad *= FRICCION_NAVE

        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)

        # Rotar el sprite visualmente (pygame rota en sentido antihorario)
        self.image = pygame.transform.rotate(self.imagen_base, -self.angulo)
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))


class BalaJugador(pygame.sprite.Sprite):
    def __init__(self, posicion: pygame.math.Vector2, angulo: float) -> None:
        super().__init__()
        self.image = pygame.Surface((6, 6), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COLOR_BALA_JUGADOR, (3, 3), 3)
        self.posicion = pygame.math.Vector2(posicion)
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo) * VELOCIDAD_BALA_JUGADOR
        self.rect = self.image.get_rect(center=self.posicion)
        self.tiempo_vida = 65  # Frames antes de desaparecer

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
        if direccion.length() > 0:
            direccion = direccion.normalize()
        else:
            direccion = pygame.math.Vector2(1, 0)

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


class Invasor(pygame.sprite.Sprite):
    def __init__(self, nivel: int) -> None:
        super().__init__()
        self.image = pygame.Surface((34, 26), pygame.SRCALPHA)
        # Forma clásica estilo marciano arcade
        pygame.draw.rect(self.image, COLOR_INVASOR, (4, 4, 26, 14), border_radius=4)
        pygame.draw.rect(self.image, COLOR_INVASOR, (0, 12, 34, 8))
        pygame.draw.rect(self.image, (10, 10, 25), (8, 8, 5, 5))
        pygame.draw.rect(self.image, (10, 10, 25), (21, 8, 5, 5))

        # Aparecer en los bordes para no chocar de golpe con la nave en el centro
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

    def update(self) -> None:
        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

    def intentar_disparar(self, nivel: int, posicion_nave: pygame.math.Vector2) -> BalaEnemiga | None:
        # En el nivel 1 apenas disparan; a medida que sube el nivel disparan más
        probabilidad = min(0.002 + (nivel - 1) * 0.0025, 0.02)
        if random.random() < probabilidad:
            return BalaEnemiga(self.posicion, posicion_nave)
        return None