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
            lienzo = pygame.Surface((52, 52), pygame.SRCALPHA)
            pygame.draw.circle(lienzo, (60, 230, 140, 190), (26, 26), 24, 2)
            rect_nave = nave_rotada.get_rect(center=(26, 26))
            lienzo.blit(nave_rotada, rect_nave)
            self.image = lienzo
        else:
            self.image = nave_rotada

        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))