import random

import pygame
from config import (
    ALTO,
    ANCHO,
    COLOR_INVASOR,
    COLOR_INVASOR_DIVISOR,
    COLOR_INVASOR_JEFE,
    COLOR_INVASOR_KAMIKAZE,
    COLOR_INVASOR_PARALIZADO,
    COLOR_INVASOR_TANQUE,
    DURACION_PARALISIS_MS,
    VELOCIDAD_INVASOR_BASE,
)
from proyectiles import BalaEnemiga
from utils import envolver_pantalla


class Invasor(pygame.sprite.Sprite):
    """Clase base para todos los invasores."""

    def __init__(
        self,
        nivel: int,
        color: tuple[int, int, int] = COLOR_INVASOR,
        tamano: tuple[int, int] = (34, 26),
        vida: int = 1,
        puntos: int = 100,
        factor_velocidad: float = 1.0,
        posicion_inicial: pygame.math.Vector2 | None = None,
    ) -> None:
        super().__init__()
        self.tamano = tamano
        self.color_base = color
        self.imagen_normal = self._crear_sprite(color, tamano)
        self.imagen_paralizada = self._crear_sprite(COLOR_INVASOR_PARALIZADO, tamano)
        self.image = self.imagen_normal

        self.vida = vida
        self.puntos = puntos
        self.paralizado_hasta = 0

        if posicion_inicial is not None:
            self.posicion = pygame.math.Vector2(posicion_inicial)
        else:
            self.posicion = self._generar_posicion_borde()

        angulo_aleatorio = random.uniform(0, 360)
        self.velocidad_magnitud = (VELOCIDAD_INVASOR_BASE + (nivel - 1) * 0.22) * factor_velocidad
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo_aleatorio) * self.velocidad_magnitud
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))

    @staticmethod
    def _generar_posicion_borde() -> pygame.math.Vector2:
        if random.choice([True, False]):
            return pygame.math.Vector2(random.choice([25, ANCHO - 25]), random.uniform(0, ALTO))
        return pygame.math.Vector2(random.uniform(0, ANCHO), random.choice([25, ALTO - 25]))

    @staticmethod
    def _crear_sprite(color: tuple[int, int, int], tamano: tuple[int, int]) -> pygame.Surface:
        ancho, alto = tamano
        superficie = pygame.Surface(tamano, pygame.SRCALPHA)
        pygame.draw.rect(
            superficie,
            color,
            (int(ancho * 0.12), int(alto * 0.15), int(ancho * 0.76), int(alto * 0.54)),
            border_radius=4,
        )
        pygame.draw.rect(superficie, color, (0, int(alto * 0.45), ancho, int(alto * 0.3)))
        ojo_w = max(3, int(ancho * 0.14))
        ojo_h = max(3, int(alto * 0.18))
        pygame.draw.rect(
            superficie, (10, 10, 25), (int(ancho * 0.24), int(alto * 0.3), ojo_w, ojo_h)
        )
        pygame.draw.rect(
            superficie, (10, 10, 25), (int(ancho * 0.62), int(alto * 0.3), ojo_w, ojo_h)
        )
        return superficie

    def paralizar(self) -> None:
        self.paralizado_hasta = pygame.time.get_ticks() + DURACION_PARALISIS_MS

    def esta_paralizado(self) -> bool:
        return pygame.time.get_ticks() < self.paralizado_hasta

    def recibir_dano(self, cantidad: int = 1) -> bool:
        """Resta vida y devuelve True si el invasor ha sido destruido."""
        self.vida -= cantidad
        if self.vida > 0:
            # Oscurecer ligeramente el color para indicar daño visual
            factor = max(0.45, self.vida / 3)
            nuevo_color = (
                int(self.color_base[0] * factor),
                int(self.color_base[1] * factor),
                int(self.color_base[2] * factor),
            )
            self.imagen_normal = self._crear_sprite(nuevo_color, self.tamano)
            return False
        return True

    def al_morir(self, nivel: int) -> list["Invasor"]:
        """Devuelve nuevos invasores generados al morir (por defecto ninguno)."""
        return []

    def actualizar_comportamiento(
        self, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> None:
        if self.esta_paralizado():
            self.image = self.imagen_paralizada
            return

        self.image = self.imagen_normal
        self.posicion += self.velocidad
        envolver_pantalla(self.posicion)
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

    def intentar_disparar(
        self, nivel: int, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> list[BalaEnemiga]:
        if self.esta_paralizado():
            return []
        probabilidad = min(0.002 + (nivel - 1) * 0.002, 0.018)
        if random.random() < probabilidad:
            objetivo = (
                pygame.math.Vector2(random.uniform(0, ANCHO), random.uniform(0, ALTO))
                if nave_invisible
                else posicion_nave
            )
            return [BalaEnemiga(self.posicion, objetivo)]
        return []


class InvasorKamikaze(Invasor):
    """No dispara, pero persigue activamente a la nave del jugador."""

    def __init__(self, nivel: int) -> None:
        super().__init__(
            nivel=nivel,
            color=COLOR_INVASOR_KAMIKAZE,
            tamano=(30, 24),
            vida=1,
            puntos=150,
            factor_velocidad=1.25,
        )

    def actualizar_comportamiento(
        self, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> None:
        if self.esta_paralizado():
            self.image = self.imagen_paralizada
            return

        if not nave_invisible:
            direccion = posicion_nave - self.posicion
            if direccion.length() > 0:
                direccion = direccion.normalize()
                # Giro suave hacia el jugador
                self.velocidad = self.velocidad.lerp(direccion * self.velocidad_magnitud, 0.05)

        super().actualizar_comportamiento(posicion_nave, nave_invisible)

    def intentar_disparar(
        self, nivel: int, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> list[BalaEnemiga]:
        return []


class InvasorTanque(Invasor):
    """Invasor pesado y lento que requiere 3 impactos para morir."""

    def __init__(self, nivel: int) -> None:
        super().__init__(
            nivel=nivel,
            color=COLOR_INVASOR_TANQUE,
            tamano=(48, 36),
            vida=3,
            puntos=300,
            factor_velocidad=0.65,
        )


class MiniInvasor(Invasor):
    """Cría rápida generada al destruir un InvasorDivisor."""

    def __init__(self, nivel: int, posicion: pygame.math.Vector2) -> None:
        super().__init__(
            nivel=nivel,
            color=COLOR_INVASOR_DIVISOR,
            tamano=(20, 16),
            vida=1,
            puntos=75,
            factor_velocidad=1.55,
            posicion_inicial=posicion,
        )

    def intentar_disparar(
        self, nivel: int, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> list[BalaEnemiga]:
        return []


class InvasorDivisor(Invasor):
    """Al ser destruido se divide en dos MiniInvasor."""

    def __init__(self, nivel: int) -> None:
        super().__init__(
            nivel=nivel,
            color=COLOR_INVASOR_DIVISOR,
            tamano=(38, 28),
            vida=1,
            puntos=150,
            factor_velocidad=0.95,
        )

    def al_morir(self, nivel: int) -> list[Invasor]:
        return [MiniInvasor(nivel, self.posicion), MiniInvasor(nivel, self.posicion)]


class JefeFinal(Invasor):
    """Aparece cada 5 niveles con mucha vida y disparo triple."""

    def __init__(self, nivel: int) -> None:
        super().__init__(
            nivel=nivel,
            color=COLOR_INVASOR_JEFE,
            tamano=(84, 60),
            vida=15 + nivel,
            puntos=1500,
            factor_velocidad=0.55,
        )

    def intentar_disparar(
        self, nivel: int, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> list[BalaEnemiga]:
        if self.esta_paralizado():
            return []
        if random.random() < 0.025:
            objetivo_base = (
                pygame.math.Vector2(ANCHO / 2, ALTO / 2) if nave_invisible else posicion_nave
            )
            vector_dir = objetivo_base - self.posicion
            if vector_dir.length() == 0:
                vector_dir = pygame.math.Vector2(1, 0)

            balas = []
            for angulo in (-20, 0, 20):
                objetivo_rotado = self.posicion + vector_dir.rotate(angulo)
                balas.append(BalaEnemiga(self.posicion, objetivo_rotado))
            return balas
        return []


def crear_oleada_invasores(nivel: int) -> list[Invasor]:
    """Fábrica que compone la oleada según el nivel actual."""
    oleada: list[Invasor] = []

    if nivel % 5 == 0:
        oleada.append(JefeFinal(nivel))

    cantidad = 4 + (nivel - 1) * 2
    for _ in range(cantidad):
        tirada = random.random()
        if nivel >= 2 and tirada < 0.25:
            oleada.append(InvasorKamikaze(nivel))
        elif nivel >= 2 and tirada < 0.45:
            oleada.append(InvasorDivisor(nivel))
        elif nivel >= 3 and tirada < 0.65:
            oleada.append(InvasorTanque(nivel))
        else:
            oleada.append(Invasor(nivel))

    return oleada