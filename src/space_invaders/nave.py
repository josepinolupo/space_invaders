import pygame
from config import (
    ACELERACION_NAVE,
    ALTO,
    ANCHO,
    COLOR_NAVE,
    DURACION_ESCUDO_MS,
    DURACION_HABILIDAD_MS,
    FRICCION_NAVE,
    VELOCIDAD_GIRO,
    VELOCIDAD_MAX_NAVE,
)
from utils import envolver_pantalla


class Nave(pygame.sprite.Sprite):
    def __init__(self, jugador: int = 1) -> None:
        super().__init__()
        self.jugador = jugador
        color = COLOR_NAVE if jugador == 1 else (70, 190, 255)

        self.imagen_base = pygame.Surface((36, 36), pygame.SRCALPHA)
        pygame.draw.polygon(
            self.imagen_base,
            color,
            [(34, 18), (4, 6), (10, 18), (4, 30)],
        )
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

    def _leer_controles(self, teclas: pygame.key.ScancodeWrapper) -> tuple[bool, bool, bool]:
        if self.jugador == 1:
            izq = bool(teclas[pygame.K_LEFT] or teclas[pygame.K_a])
            der = bool(teclas[pygame.K_RIGHT] or teclas[pygame.K_d])
            impulso = bool(teclas[pygame.K_UP] or teclas[pygame.K_w])
            return izq, der, impulso

        izq = bool(teclas[pygame.K_j])
        der = bool(teclas[pygame.K_l])
        impulso = bool(teclas[pygame.K_i])
        return izq, der, impulso

    def esta_propulsando(self) -> bool:
        return self._leer_controles(pygame.key.get_pressed())[2]

    def update(self) -> None:
        teclas = pygame.key.get_pressed()
        izq, der, impulso = self._leer_controles(teclas)

        mult_fruta = 1.6 if self.tiene_habilidad("velocidad") else 1.0
        multiplicador_total = mult_fruta * self.bonus_velocidad

        giro_actual = VELOCIDAD_GIRO * (1.25 if self.tiene_habilidad("velocidad") else 1.0)
        aceleracion_actual = ACELERACION_NAVE * multiplicador_total
        vel_max_actual = VELOCIDAD_MAX_NAVE * multiplicador_total

        if izq:
            self.angulo -= giro_actual
        if der:
            self.angulo += giro_actual

        if impulso:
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
            lienzo = pygame.Surface((52, 52), pygame.SRCALPHA)
            pygame.draw.circle(lienzo, (60, 230, 140, 190), (26, 26), 24, 2)
            rect_nave = nave_rotada.get_rect(center=(26, 26))
            lienzo.blit(nave_rotada, rect_nave)
            self.image = lienzo
        else:
            self.image = nave_rotada

        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))