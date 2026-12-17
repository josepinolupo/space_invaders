"""Funciones auxiliares compartidas entre múltiples entidades del juego."""

# Importa la librería principal de videojuegos (se usa el tipo Vector2)
import pygame
# Importa las dimensiones globales de la ventana
from config import ALTO, ANCHO


def envolver_pantalla(posicion: pygame.math.Vector2) -> None:
    """Hace que cualquier entidad que salga por un borde aparezca por el opuesto.

    Modifica el vector `posicion` directamente en el sitio usando el operador
    módulo (`%`) para crear un espacio toroidal continuo estilo Asteroids.

    Args:
        posicion: Vector2 mutable con las coordenadas `(x, y)` de la entidad.
    """
    # Si x < 0 o x >= ANCHO, lo envuelve al rango [0, ANCHO)
    posicion.x %= ANCHO
    # Si y < 0 o y >= ALTO, lo envuelve al rango [0, ALTO)
    posicion.y %= ALTO