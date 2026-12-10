import pygame
from config import (
    ALTO,
    ANCHO,
    COLOR_NAVE,
    DURACION_ESCUDO_MS,
    DURACION_HABILIDAD_MS,
    VELOCIDAD_NAVE,
)
from utils import envolver_pantalla


class Nave(pygame.sprite.Sprite):
    def __init__(self, jugador: int = 1) -> None:
        super().__init__()
        self.jugador = jugador
        color = COLOR_NAVE if jugador == 1 else (70, 190, 255)

        self.imagen_base = self._crear_sprite(color)
        self.image = self.imagen_base

        offset_x = -60 if jugador == 1 else 60
        self.posicion_inicial = pygame.math.Vector2(ANCHO / 2 + offset_x, ALTO / 2)
        self.posicion = pygame.math.Vector2(self.posicion_inicial)
        self.velocidad = pygame.math.Vector2(0, 0)
        self.angulo = -90.0
        self.rect = self.image.get_rect(center=self.posicion)

        # Mejoras permanentes de la tienda entre oleadas
        self.bonus_velocidad = 1.0
        self.bonus_cadencia = 1.0

        self.habilidades_hasta: dict[str, int] = {
            "metralleta": 0,
            "velocidad": 0,
            "invisibilidad": 0,
            "escudo": 0,
            "triple": 0,
        }

    @staticmethod
    def _crear_sprite(color: tuple[int, int, int]) -> pygame.Surface:
        """Nave con alas en flecha, cabina y tobera, apuntando a la derecha."""
        lienzo = pygame.Surface((36, 36), pygame.SRCALPHA)
        oscuro = tuple(int(c * 0.55) for c in color)

        # Alas
        pygame.draw.polygon(
            lienzo, oscuro, [(24, 14), (6, 1), (3, 5), (11, 14), (11, 22), (3, 31), (6, 35), (24, 22)]
        )
        # Tobera del motor
        pygame.draw.rect(lienzo, (255, 170, 60), (1, 15, 4, 6))
        # Fuselaje
        pygame.draw.polygon(
            lienzo, color, [(35, 18), (26, 13), (8, 13), (5, 18), (8, 23), (26, 23)]
        )
        # Cabina
        pygame.draw.ellipse(lienzo, (200, 240, 255), (19, 15, 9, 6))
        return lienzo

    def reaparecer_centro(self) -> None:
        self.posicion = pygame.math.Vector2(self.posicion_inicial)
        self.velocidad = pygame.math.Vector2(0, 0)

    def activar_habilidad(self, tipo: str) -> None:
        if tipo in self.habilidades_hasta:
            duracion = DURACION_ESCUDO_MS if tipo == "escudo" else DURACION_HABILIDAD_MS
            self.habilidades_hasta[tipo] = pygame.time.get_ticks() + duracion

    def consumir_escudo(self) -> bool:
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
                activas.append((f"J{self.jugador}-{nombre.upper()}", segundos_restantes))
        return activas

    def _leer_controles(self, teclas: pygame.key.ScancodeWrapper) -> tuple[bool, bool, bool, bool]:
        """Devuelve (arriba, abajo, izquierda, derecha)."""
        if self.jugador == 1:
            arriba = bool(teclas[pygame.K_w] or teclas[pygame.K_UP])
            abajo = bool(teclas[pygame.K_s] or teclas[pygame.K_DOWN])
            izq = bool(teclas[pygame.K_a] or teclas[pygame.K_LEFT])
            der = bool(teclas[pygame.K_d] or teclas[pygame.K_RIGHT])
            return arriba, abajo, izq, der

        arriba = bool(teclas[pygame.K_i])
        abajo = bool(teclas[pygame.K_k])
        izq = bool(teclas[pygame.K_j])
        der = bool(teclas[pygame.K_l])
        return arriba, abajo, izq, der

    def esta_propulsando(self) -> bool:
        return any(self._leer_controles(pygame.key.get_pressed()))

    def update(self) -> None:
        teclas = pygame.key.get_pressed()
        arriba, abajo, izq, der = self._leer_controles(teclas)

        mult_fruta = 1.6 if self.tiene_habilidad("velocidad") else 1.0
        velocidad_actual = VELOCIDAD_NAVE * mult_fruta * self.bonus_velocidad

        direccion = pygame.math.Vector2(der - izq, abajo - arriba)
        movimiento = pygame.math.Vector2(0, 0)
        if direccion.length() > 0:
            direccion = direccion.normalize()
            self.angulo = direccion.as_polar()[1]   # la nave apunta hacia donde se mueve
            movimiento = direccion * velocidad_actual

        # self.velocidad solo guarda empujes externos (agujero negro, meteoritos)
        # y se apaga rápido; el movimiento del jugador es directo.
        self.velocidad *= 0.9
        self.posicion += movimiento + self.velocidad
        envolver_pantalla(self.posicion)

        nave_rotada = pygame.transform.rotate(self.imagen_base, -self.angulo)
        nave_rotada.set_alpha(85 if self.tiene_habilidad("invisibilidad") else 255)

        if self.tiene_habilidad("escudo"):
            lienzo = pygame.Surface((52, 52), pygame.SRCALPHA)
            pygame.draw.circle(lienzo, (60, 230, 140, 190), (26, 26), 24, 2)
            rect_nave = nave_rotada.get_rect(center=(26, 26))
            lienzo.blit(nave_rotada, rect_nave)
            self.image = lienzo
        else:
            self.image = nave_rotada

        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))