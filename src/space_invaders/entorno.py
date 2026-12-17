"""Elementos dinámicos del entorno espacial: meteoritos y agujeros negros.

Los meteoritos actúan como cobertura móvil que bloquea proyectiles y empuja
a las naves al chocar. Los agujeros negros generan un campo gravitatorio
temporal que atrae naves, invasores y balas cercanas.
"""

# Importa math para calcular senos y cosenos (vértices del polígono y pulso)
import math
# Importa random para generar radios, formas, posiciones y direcciones aleatorias
import random

# Importa la librería principal de videojuegos
import pygame
# Importa las constantes globales de pantalla, colores y física gravitatoria
from config import (
    ALTO,
    ANCHO,
    COLOR_AGUJERO_HALO,
    COLOR_AGUJERO_NUCLEO,
    COLOR_METEORITO,
    COLOR_METEORITO_BORDE,
    DURACION_AGUJERO_MS,
    FUERZA_GRAVEDAD_AGUJERO,
    RADIO_ATRACCION_AGUJERO,
)
# Importa la función auxiliar que teletransporta sprites al cruzar un borde
from utils import envolver_pantalla


class Meteorito(pygame.sprite.Sprite):
    """Roca espacial poligonal que flota, rota y bloquea proyectiles."""

    def __init__(self) -> None:
        """Inicializa el meteorito con forma, rotación y velocidad aleatorias."""
        # Inicializa la clase padre pygame.sprite.Sprite
        super().__init__()
        # Asigna un radio aleatorio entre 22 y 34 píxeles
        self.radio = random.randint(22, 34)
        # Genera el sprite irregular de la roca sin rotar
        self.imagen_base = self._generar_roca(self.radio)
        # Asigna la imagen activa inicial que Pygame dibujará
        self.image = self.imagen_base
        # Ángulo inicial de rotación visual en grados
        self.angulo = random.uniform(0, 360)
        # Rapidez y sentido de giro (negativo = horario, positivo = antihorario)
        self.velocidad_rotacion = random.uniform(-1.2, 1.2)

        # Bucle que garantiza que el meteorito aparezca a más de 140 px del centro
        # para evitar colisiones injustas con las naves al comenzar la oleada.
        while True:
            # Genera una coordenada X aleatoria con margen de 40 px respecto al borde
            x = random.uniform(40, ANCHO - 40)
            # Genera una coordenada Y aleatoria con margen de 40 px respecto al borde
            y = random.uniform(40, ALTO - 40)
            # Crea el vector posición candidato
            pos = pygame.math.Vector2(x, y)
            # Si la distancia al centro de la pantalla supera 140 px, la acepta
            if pos.distance_to(pygame.math.Vector2(ANCHO / 2, ALTO / 2)) > 140:
                self.posicion = pos
                break

        # Elige una dirección aleatoria de desplazamiento en grados
        angulo_mov = random.uniform(0, 360)
        # Calcula el vector velocidad rotando (1, 0) y escalando entre 0.4 y 0.9 px/frame
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo_mov) * random.uniform(0.4, 0.9)
        # Crea el rectángulo de colisión y dibujado centrado en la posición redondeada
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))

    @staticmethod
    def _generar_roca(radio: int) -> pygame.Surface:
        """Dibuja un polígono irregular de 9 vértices para representar la roca.

        Args:
            radio: Radio aproximado en píxeles del meteorito.

        Returns:
            Superficie de Pygame con transparencia que contiene el sprite base.
        """
        # Tamaño del lienzo cuadrado con un margen extra de 6 px para el borde
        tamano = radio * 2 + 6
        # Coordenada del centro exacto del lienzo
        centro = tamano // 2
        # Crea una superficie transparente con canal alfa
        superficie = pygame.Surface((tamano, tamano), pygame.SRCALPHA)

        # Lista que almacenará las coordenadas (x, y) de cada vértice
        vertices = []
        # Número total de lados del polígono irregular
        num_lados = 9
        for i in range(num_lados):
            # Ángulo uniforme en radianes para repartir los 9 vértices alrededor del círculo
            ang = (2 * math.pi * i) / num_lados
            # Distancia variable (75% a 100% del radio) para crear una forma rocosa irregular
            dist = radio * random.uniform(0.75, 1.0)
            # Convierte coordenadas polares (dist, ang) a cartesianas (px, py)
            px = centro + math.cos(ang) * dist
            py = centro + math.sin(ang) * dist
            # Guarda el vértice en la lista
            vertices.append((px, py))

        # Dibuja el interior relleno del meteorito
        pygame.draw.polygon(superficie, COLOR_METEORITO, vertices)
        # Dibuja el contorno exterior de 2 px de grosor
        pygame.draw.polygon(superficie, COLOR_METEORITO_BORDE, vertices, 2)
        # Devuelve el sprite terminado
        return superficie

    def update(self) -> None:
        """Desplaza, envuelve en pantalla y rota visualmente el meteorito."""
        # Suma el vector velocidad a la posición actual
        self.posicion += self.velocidad
        # Si cruza cualquier borde, lo teletransporta al borde opuesto
        envolver_pantalla(self.posicion)

        # Incrementa el ángulo de rotación manteniéndolo entre 0 y 360 grados
        self.angulo = (self.angulo + self.velocidad_rotacion) % 360
        # Rota la imagen base original (evita degradación por rotaciones sucesivas)
        self.image = pygame.transform.rotate(self.imagen_base, self.angulo)
        # Recalcula el rectángulo para mantener el sprite centrado en su posición real
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))


class AgujeroNegro(pygame.sprite.Sprite):
    """Anomalía gravitatoria temporal que atrae nave, invasores y balas cercanas."""

    def __init__(self) -> None:
        """Crea el agujero negro en una posición aleatoria con margen de seguridad."""
        # Inicializa la clase padre pygame.sprite.Sprite
        super().__init__()
        # Radio visual aproximado de referencia
        self.radio_visual = 26
        # Fase inicial en radianes para la animación pulsante de los anillos
        self.fase_animacion = 0.0
        # Crea un lienzo transparente de 76x76 píxeles donde se redibuja cada frame
        self.image = pygame.Surface((76, 76), pygame.SRCALPHA)

        # Margen de seguridad para que no aparezca pegado a los bordes de la pantalla
        margen = 120
        # Posición aleatoria dentro del área segura interior
        self.posicion = pygame.math.Vector2(
            random.uniform(margen, ANCHO - margen),
            random.uniform(margen, ALTO - margen),
        )
        # Rectángulo de colisión/dibujo centrado en la posición redondeada
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))
        # Marca de tiempo (ms) en la que el agujero negro desaparecerá automáticamente
        self.expira_en = pygame.time.get_ticks() + DURACION_AGUJERO_MS

    def aplicar_gravedad(self, entidad: pygame.sprite.Sprite, factor: float = 1.0) -> None:
        """Aplica una fuerza de atracción hacia el centro a cualquier entidad móvil.

        Args:
            entidad: Sprite que debe disponer de los atributos `posicion` y `velocidad`.
            factor: Multiplicador de intensidad según el tipo de entidad.
        """
        # Verifica por seguridad que la entidad tenga posición y velocidad
        if not hasattr(entidad, "posicion") or not hasattr(entidad, "velocidad"):
            return

        # Vector que apunta desde la entidad hacia el centro del agujero negro
        vector_hacia_centro = self.posicion - entidad.posicion
        # Distancia euclídea en píxeles entre ambos puntos
        distancia = vector_hacia_centro.length()

        # Solo atrae si está dentro del radio de acción y a más de 12 px del centro
        # (evita divisiones por cero o saltos bruscos si cruza exactamente el núcleo)
        if 12 < distancia < RADIO_ATRACCION_AGUJERO:
            # La fuerza es mayor cuanto más cerca se está del centro (interpolación lineal)
            intensidad = (1.0 - (distancia / RADIO_ATRACCION_AGUJERO)) * FUERZA_GRAVEDAD_AGUJERO
            # Normaliza la dirección y la escala por la intensidad y el factor de la entidad
            impulso = vector_hacia_centro.normalize() * (intensidad * factor)
            # Suma el impulso gravitatorio a la velocidad actual de la entidad
            entidad.velocidad += impulso

    def update(self) -> None:
        """Controla el tiempo de vida del agujero negro y anima sus anillos de acreción."""
        # Si ya superó su tiempo de duración, lo elimina de todos los grupos de sprites
        if pygame.time.get_ticks() >= self.expira_en:
            self.kill()
            return

        # Avanza la fase de la animación senoidal
        self.fase_animacion += 0.12
        # Limpia la superficie dejándola completamente transparente antes de redibujar
        self.image.fill((0, 0, 0, 0))
        # Coordenada central del lienzo de 76x76
        centro = (38, 38)

        # Calcula una oscilación entera entre -4 y +4 píxeles para el efecto de latido
        pulso = int(4 * math.sin(self.fase_animacion))
        # Dibuja el anillo exterior semitransparente que se expande y contrae
        pygame.draw.circle(self.image, (110, 50, 220, 70), centro, 32 + pulso, 2)
        # Dibuja el halo intermedio en contrafase respecto al anillo exterior
        pygame.draw.circle(self.image, COLOR_AGUJERO_HALO, centro, 22 - (pulso // 2), 3)
        # Dibuja el núcleo negro sólido en el centro
        pygame.draw.circle(self.image, COLOR_AGUJERO_NUCLEO, centro, 16)