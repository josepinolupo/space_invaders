import pygame
from config import ALTO, ANCHO


def envolver_pantalla(posicion: pygame.math.Vector2) -> None:
    """Hace que cualquier entidad que salga por un borde aparezca por el opuesto."""
    posicion.x %= ANCHO
    posicion.y %= ALTO