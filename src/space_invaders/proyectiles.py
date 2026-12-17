"""Clases de proyectiles disparados por el jugador y por los invasores."""

# Importa la librería principal de videojuegos
import pygame
# Importa colores y velocidades de ambos tipos de bala desde config.py
from config import (
    COLOR_BALA_ENEMIGA,
    COLOR_BALA_JUGADOR,
    VELOCIDAD_BALA_ENEMIGA,
    VELOCIDAD_BALA_JUGADOR,
)
# Importa la utilidad que envuelve las coordenadas al salir por un borde
from utils import envolver_pantalla


class BalaJugador(pygame.sprite.Sprite):
    """Proyectil rápido disparado desde el morro de la nave del jugador."""

    def __init__(self, posicion: pygame.math.Vector2, angulo: float) -> None:
        """Inicializa la bala orientada según el ángulo de la nave.

        Args:
            posicion: Punto de origen (punta de la nave).
            angulo: Dirección de disparo en grados.
        """
        # Inicializa la clase padre pygame.sprite.Sprite
        super().__init__()
        # Crea un lienzo transparente pequeño de 6x6 píxeles
        self.image = pygame.Surface((6, 6), pygame.SRCALPHA)
        # Dibuja un círculo amarillo sólido de radio 3 centrado en (3, 3)
        pygame.draw.circle(self.image, COLOR_BALA_JUGADOR, (3, 3), 3)
        # Copia el vector de posición inicial para evitar compartir referencia con la nave
        self.posicion = pygame.math.Vector2(posicion)
        # Calcula el vector velocidad rotando (1, 0) según el ángulo de la nave
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo) * VELOCIDAD_BALA_JUGADOR
        # Crea el rectángulo de colisión/dibujo centrado en la posición
        self.rect = self.image.get_rect(center=self.posicion)
        # Contador de fotogramas antes de autodestruirse (evita balas infinitas)
        self.tiempo_vida = 65

    def update(self) -> None:
        """Avanza el proyectil, envuelve bordes y descuenta su tiempo de vida."""
        # Suma el vector velocidad a la posición actual
        self.posicion += self.velocidad
        # Si cruza cualquier borde, aparece por el lado opuesto
        envolver_pantalla(self.posicion)
        # Actualiza el centro del rectángulo de colisión/dibujo
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

        # Resta un fotograma al tiempo de vida restante
        self.tiempo_vida -= 1
        # Si se agotó su vida útil, elimina el sprite de todos los grupos
        if self.tiempo_vida <= 0:
            self.kill()


class BalaEnemiga(pygame.sprite.Sprite):
    """Proyectil enemigo que se dirige hacia un objetivo calculado al disparar."""

    def __init__(self, posicion: pygame.math.Vector2, objetivo: pygame.math.Vector2) -> None:
        """Crea una bala enemiga apuntando desde `posicion` hacia `objetivo`.

        Args:
            posicion: Coordenadas del invasor que dispara.
            objetivo: Punto hacia el que se normaliza la dirección de viaje.
        """
        # Inicializa la clase padre pygame.sprite.Sprite
        super().__init__()
        # Crea un lienzo transparente de 8x8 píxeles (ligeramente mayor que la bala aliada)
        self.image = pygame.Surface((8, 8), pygame.SRCALPHA)
        # Dibuja un círculo rojo sólido de radio 4 centrado en (4, 4)
        pygame.draw.circle(self.image, COLOR_BALA_ENEMIGA, (4, 4), 4)
        # Copia la posición inicial desde la que disparó el invasor
        self.posicion = pygame.math.Vector2(posicion)

        # Vector que apunta desde el invasor hacia la posición del objetivo
        direccion = objetivo - self.posicion
        # Normaliza la dirección (longitud 1); si coincide exactamente, usa (1, 0)
        direccion = direccion.normalize() if direccion.length() > 0 else pygame.math.Vector2(1, 0)

        # Escala la dirección unitaria por la velocidad configurada para balas enemigas
        self.velocidad = direccion * VELOCIDAD_BALA_ENEMIGA
        # Crea el rectángulo de colisión/dibujo centrado en la posición
        self.rect = self.image.get_rect(center=self.posicion)
        # Contador de fotogramas antes de desaparecer automáticamente
        self.tiempo_vida = 140

    def update(self) -> None:
        """Avanza el proyectil, envuelve bordes y lo elimina al agotarse su vida."""
        # Desplaza la bala según su vector velocidad
        self.posicion += self.velocidad
        # Si cruza un borde, reaparece por el opuesto
        envolver_pantalla(self.posicion)
        # Sincroniza el rectángulo de colisión/dibujo
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

        # Descuenta un fotograma de vida
        self.tiempo_vida -= 1
        # Elimina la bala cuando termina su tiempo de vida
        if self.tiempo_vida <= 0:
            self.kill()