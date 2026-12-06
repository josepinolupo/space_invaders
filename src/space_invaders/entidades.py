import random

import pygame
from config import (
    ACELERACION_NAVE,
    ALTO,
    ANCHO,
    COLOR_BALA_ENEMIGA,
    COLOR_BALA_JUGADOR,
    COLOR_FRUTA_INVISIBILIDAD,
    COLOR_FRUTA_METRALLETA,
    COLOR_FRUTA_VELOCIDAD,
    COLOR_INVASOR,
    COLOR_NAVE,
    DURACION_HABILIDAD_MS,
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
        pygame.draw.polygon(
            self.imagen_base,
            COLOR_NAVE,
            [(34, 18), (4, 6), (10, 18), (4, 30)],
        )
        self.image = self.imagen_base
        self.posicion = pygame.math.Vector2(ANCHO / 2, ALTO / 2)
        self.velocidad = pygame.math.Vector2(0, 0)
        self.angulo = -90.0
        self.rect = self.image.get_rect(center=self.posicion)

        # Diccionario con el tiempo límite (en ms) de cada habilidad activa
        self.habilidades_hasta: dict[str, int] = {
            "metralleta": 0,
            "velocidad": 0,
            "invisibilidad": 0,
        }

    def activar_habilidad(self, tipo: str) -> None:
        if tipo in self.habilidades_hasta:
            self.habilidades_hasta[tipo] = pygame.time.get_ticks() + DURACION_HABILIDAD_MS

    def tiene_habilidad(self, tipo: str) -> bool:
        return pygame.time.get_ticks() < self.habilidades_hasta.get(tipo, 0)

    def obtener_habilidades_activas(self) -> list[tuple[str, float]]:
        ahora = pygame.time.get_ticks()
        activas = []
        for nombre, fin in self.habilidades_hasta.items():
            if fin > ahora:
                segundos_restantes = (fin - ahora) / 1000.0
                activas.append((nombre.upper(), segundos_restantes))
        return activas

    def update(self) -> None:
        teclas = pygame.key.get_pressed()

        multiplicador_vel = 1.6 if self.tiene_habilidad("velocidad") else 1.0
        giro_actual = VELOCIDAD_GIRO * (1.25 if self.tiene_habilidad("velocidad") else 1.0)
        aceleracion_actual = ACELERACION_NAVE * multiplicador_vel
        vel_max_actual = VELOCIDAD_MAX_NAVE * multiplicador_vel

        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.angulo -= giro_actual
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.angulo += giro_actual

        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            direccion = pygame.math.Vector2(1, 0).rotate(self.angulo)
            self.velocidad += direccion * aceleracion_actual

        if self.velocidad.length() > vel_max_actual:
            self.velocidad.scale_to_length(vel_max_actual)
        self.velocidad *= FRICCION_NAVE

        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)

        self.image = pygame.transform.rotate(self.imagen_base, -self.angulo)
        # Efecto visual semitransparente si está invisible
        self.image.set_alpha(85 if self.tiene_habilidad("invisibilidad") else 255)
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))


class Fruta(pygame.sprite.Sprite):
    TIPOS = ("metralleta", "velocidad", "invisibilidad")

    def __init__(self) -> None:
        super().__init__()
        self.tipo = random.choice(self.TIPOS)
        self.image = pygame.Surface((26, 26), pygame.SRCALPHA)

        if self.tipo == "metralleta":
            # Dos cerezas rojas con tallo verde
            pygame.draw.line(self.image, (80, 200, 80), (9, 14), (14, 4), 2)
            pygame.draw.line(self.image, (80, 200, 80), (18, 16), (14, 4), 2)
            pygame.draw.circle(self.image, COLOR_FRUTA_METRALLETA, (8, 17), 6)
            pygame.draw.circle(self.image, COLOR_FRUTA_METRALLETA, (18, 18), 6)
        elif self.tipo == "velocidad":
            # Forma curva amarilla estilo plátano
            pygame.draw.arc(self.image, COLOR_FRUTA_VELOCIDAD, (3, 3, 20, 20), 0.3, 2.8, 6)
        else:
            # Baya azul cian brillante para invisibilidad
            pygame.draw.circle(self.image, COLOR_FRUTA_INVISIBILIDAD, (13, 14), 9)
            pygame.draw.polygon(self.image, (120, 255, 255), [(9, 6), (13, 2), (17, 6)])

        margen = 50
        self.posicion = pygame.math.Vector2(
            random.uniform(margen, ANCHO - margen),
            random.uniform(margen, ALTO - margen),
        )
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))
        self.expira_en = pygame.time.get_ticks() + 10000  # Desaparece a los 10s si no se recoge

    def update(self) -> None:
        if pygame.time.get_ticks() >= self.expira_en:
            self.kill()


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


class Invasor(pygame.sprite.Sprite):
    def __init__(self, nivel: int) -> None:
        super().__init__()
        self.image = pygame.Surface((34, 26), pygame.SRCALPHA)
        pygame.draw.rect(self.image, COLOR_INVASOR, (4, 4, 26, 14), border_radius=4)
        pygame.draw.rect(self.image, COLOR_INVASOR, (0, 12, 34, 8))
        pygame.draw.rect(self.image, (10, 10, 25), (8, 8, 5, 5))
        pygame.draw.rect(self.image, (10, 10, 25), (21, 8, 5, 5))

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
        probabilidad = min(0.002 + (nivel - 1) * 0.0025, 0.02)
        if random.random() < probabilidad:
            return BalaEnemiga(self.posicion, posicion_nave)
        return None