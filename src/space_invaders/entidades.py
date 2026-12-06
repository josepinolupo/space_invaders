import random

import pygame
from config import (
    ACELERACION_NAVE,
    ALTO,
    ANCHO,
    COLOR_BALA_ENEMIGA,
    COLOR_BALA_JUGADOR,
    COLOR_FRUTA_BOMBA,
    COLOR_FRUTA_ESCUDO,
    COLOR_FRUTA_INVISIBILIDAD,
    COLOR_FRUTA_METRALLETA,
    COLOR_FRUTA_TRIPLE,
    COLOR_FRUTA_VELOCIDAD,
    COLOR_INVASOR,
    COLOR_INVASOR_PARALIZADO,
    COLOR_NAVE,
    DURACION_ESCUDO_MS,
    DURACION_HABILIDAD_MS,
    DURACION_PARALISIS_MS,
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

        self.habilidades_hasta: dict[str, int] = {
            "metralleta": 0,
            "velocidad": 0,
            "invisibilidad": 0,
            "escudo": 0,
            "triple": 0,
        }

    def activar_habilidad(self, tipo: str) -> None:
        if tipo in self.habilidades_hasta:
            duracion = DURACION_ESCUDO_MS if tipo == "escudo" else DURACION_HABILIDAD_MS
            self.habilidades_hasta[tipo] = pygame.time.get_ticks() + duracion

    def consumir_escudo(self) -> bool:
        """Consume el escudo si está activo y devuelve True si absorbió el golpe."""
        if self.tiene_habilidad("escudo"):
            self.habilidades_hasta["escudo"] = 0
            return True
        return False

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

        nave_rotada = pygame.transform.rotate(self.imagen_base, -self.angulo)
        nave_rotada.set_alpha(85 if self.tiene_habilidad("invisibilidad") else 255)

        if self.tiene_habilidad("escudo"):
            # Dibujar burbuja de escudo alrededor de la nave
            lienzo = pygame.Surface((52, 52), pygame.SRCALPHA)
            pygame.draw.circle(lienzo, (60, 230, 140, 190), (26, 26), 24, 2)
            rect_nave = nave_rotada.get_rect(center=(26, 26))
            lienzo.blit(nave_rotada, rect_nave)
            self.image = lienzo
        else:
            self.image = nave_rotada

        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))


class Fruta(pygame.sprite.Sprite):
    TIPOS = ("metralleta", "velocidad", "invisibilidad", "escudo", "triple", "bomba")

    def __init__(self) -> None:
        super().__init__()
        self.tipo = random.choice(self.TIPOS)
        self.image = pygame.Surface((28, 28), pygame.SRCALPHA)

        if self.tipo == "metralleta":
            # Cerezas rojas
            pygame.draw.line(self.image, (80, 200, 80), (9, 14), (14, 4), 2)
            pygame.draw.line(self.image, (80, 200, 80), (19, 16), (14, 4), 2)
            pygame.draw.circle(self.image, COLOR_FRUTA_METRALLETA, (8, 18), 6)
            pygame.draw.circle(self.image, COLOR_FRUTA_METRALLETA, (19, 19), 6)
        elif self.tipo == "velocidad":
            # Plátano amarillo
            pygame.draw.arc(self.image, COLOR_FRUTA_VELOCIDAD, (4, 4, 20, 20), 0.3, 2.8, 6)
        elif self.tipo == "invisibilidad":
            # Arándano cian
            pygame.draw.circle(self.image, COLOR_FRUTA_INVISIBILIDAD, (14, 15), 9)
            pygame.draw.polygon(self.image, (150, 255, 255), [(10, 7), (14, 2), (18, 7)])
        elif self.tipo == "escudo":
            # Rodaja de sandía verde y roja
            pygame.draw.circle(self.image, COLOR_FRUTA_ESCUDO, (14, 14), 11)
            pygame.draw.circle(self.image, (235, 70, 90), (14, 14), 8)
            pygame.draw.circle(self.image, (20, 20, 20), (11, 13), 1)
            pygame.draw.circle(self.image, (20, 20, 20), (17, 13), 1)
            pygame.draw.circle(self.image, (20, 20, 20), (14, 17), 1)
        elif self.tipo == "triple":
            # Racimo de uvas moradas
            pygame.draw.line(self.image, (80, 200, 80), (14, 2), (14, 7), 2)
            for pos in [(10, 10), (18, 10), (8, 16), (14, 16), (20, 16), (14, 22)]:
                pygame.draw.circle(self.image, COLOR_FRUTA_TRIPLE, pos, 4)
        else:
            # Limón amarillo brillante (Bomba PEM)
            pygame.draw.ellipse(self.image, COLOR_FRUTA_BOMBA, (4, 7, 20, 14))
            pygame.draw.circle(self.image, COLOR_FRUTA_BOMBA, (4, 14), 2)
            pygame.draw.circle(self.image, COLOR_FRUTA_BOMBA, (24, 14), 2)

        margen = 50
        self.posicion = pygame.math.Vector2(
            random.uniform(margen, ANCHO - margen),
            random.uniform(margen, ALTO - margen),
        )
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))
        self.expira_en = pygame.time.get_ticks() + 10000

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