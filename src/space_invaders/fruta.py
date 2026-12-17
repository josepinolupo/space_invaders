"""Potenciadores temporales (frutas) que aparecen aleatoriamente en el mapa."""

# Importa random para elegir el tipo y la posición de aparición de cada fruta
import random

# Importa la librería principal de videojuegos
import pygame
# Importa las dimensiones de pantalla y los colores de cada fruta desde config.py
from config import (
    ALTO,
    ANCHO,
    COLOR_FRUTA_BOMBA,
    COLOR_FRUTA_ESCUDO,
    COLOR_FRUTA_INVISIBILIDAD,
    COLOR_FRUTA_METRALLETA,
    COLOR_FRUTA_TRIPLE,
    COLOR_FRUTA_VELOCIDAD,
)


class Fruta(pygame.sprite.Sprite):
    """Sprite coleccionable que otorga una habilidad temporal o efecto instantáneo."""

    # Tupla con el catálogo completo de tipos válidos de frutas
    TIPOS = ("metralleta", "velocidad", "invisibilidad", "escudo", "triple", "bomba")

    def __init__(self) -> None:
        """Genera una fruta de tipo aleatorio con vida útil de 10 segundos."""
        # Inicializa la clase padre pygame.sprite.Sprite
        super().__init__()
        # Selecciona al azar uno de los 6 tipos de fruta disponibles
        self.tipo = random.choice(self.TIPOS)
        # Genera el sprite vectorial correspondiente al tipo elegido
        self.image = self._dibujar_fruta(self.tipo)

        # Margen en píxeles para evitar que la fruta aparezca pegada a los bordes
        margen = 50
        # Coordenada aleatoria dentro del área interior segura
        self.posicion = pygame.math.Vector2(
            random.uniform(margen, ANCHO - margen),
            random.uniform(margen, ALTO - margen),
        )
        # Rectángulo de colisión y dibujado centrado en la posición redondeada
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))
        # Marca de tiempo (ms) tras la cual la fruta desaparece (10 segundos de vida)
        self.expira_en = pygame.time.get_ticks() + 10000

    @staticmethod
    def _dibujar_fruta(tipo: str) -> pygame.Surface:
        """Genera el sprite vectorial correspondiente al tipo de fruta.

        Args:
            tipo: Identificador de la fruta (ej. 'metralleta', 'escudo', 'bomba').

        Returns:
            Superficie de 28x28 píxeles con fondo transparente.
        """
        # Crea un lienzo transparente de 28x28 píxeles
        lienzo = pygame.Surface((28, 28), pygame.SRCALPHA)

        if tipo == "metralleta":
            # Dibuja los dos tallos verdes que se unen arriba
            pygame.draw.line(lienzo, (80, 200, 80), (9, 14), (14, 4), 2)
            pygame.draw.line(lienzo, (80, 200, 80), (19, 16), (14, 4), 2)
            # Dibuja las dos cerezas rojas en la parte inferior
            pygame.draw.circle(lienzo, COLOR_FRUTA_METRALLETA, (8, 18), 6)
            pygame.draw.circle(lienzo, COLOR_FRUTA_METRALLETA, (19, 19), 6)
        elif tipo == "velocidad":
            # Dibuja un arco amarillo grueso con forma de plátano
            pygame.draw.arc(lienzo, COLOR_FRUTA_VELOCIDAD, (4, 4, 20, 20), 0.3, 2.8, 6)
        elif tipo == "invisibilidad":
            # Dibuja el cuerpo circular cian del arándano
            pygame.draw.circle(lienzo, COLOR_FRUTA_INVISIBILIDAD, (14, 15), 9)
            # Dibuja la pequeña corona triangular superior
            pygame.draw.polygon(lienzo, (150, 255, 255), [(10, 7), (14, 2), (18, 7)])
        elif tipo == "escudo":
            # Dibuja la corteza verde exterior de la sandía
            pygame.draw.circle(lienzo, COLOR_FRUTA_ESCUDO, (14, 14), 11)
            # Dibuja la pulpa roja interior
            pygame.draw.circle(lienzo, (235, 70, 90), (14, 14), 8)
            # Dibuja 3 semillas negras puntuales dentro de la pulpa
            for semilla in [(11, 13), (17, 13), (14, 17)]:
                pygame.draw.circle(lienzo, (20, 20, 20), semilla, 1)
        elif tipo == "triple":
            # Dibuja el tallo verde superior del racimo de uvas
            pygame.draw.line(lienzo, (80, 200, 80), (14, 2), (14, 7), 2)
            # Dibuja 6 círculos morados dispuestos en forma triangular de racimo
            for pos in [(10, 10), (18, 10), (8, 16), (14, 16), (20, 16), (14, 22)]:
                pygame.draw.circle(lienzo, COLOR_FRUTA_TRIPLE, pos, 4)
        else:
            # Dibuja el cuerpo ovalado del limón amarillo brillante (Bomba PEM)
            pygame.draw.ellipse(lienzo, COLOR_FRUTA_BOMBA, (4, 7, 20, 14))
            # Dibuja los dos pequeños extremos del limón a izquierda y derecha
            pygame.draw.circle(lienzo, COLOR_FRUTA_BOMBA, (4, 14), 2)
            pygame.draw.circle(lienzo, COLOR_FRUTA_BOMBA, (24, 14), 2)

        # Devuelve la superficie con la fruta dibujada
        return lienzo

    def update(self) -> None:
        """Elimina la fruta del juego si ha superado su tiempo de expiración."""
        # Compara el tiempo actual en milisegundos con el límite de vida
        if pygame.time.get_ticks() >= self.expira_en:
            self.kill()