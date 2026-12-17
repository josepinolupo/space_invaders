"""Clase `Nave`: entidad controlada por cada jugador en modo 1J o 2J Coop.

Gestiona su sprite procedural (alas, cabina y tobera), el movimiento directo
en 8 direcciones con rotación automática hacia la dirección de marcha, los
empujes externos (agujero negro, meteoritos), las mejoras permanentes de la
tienda y los temporizadores de habilidades temporales (frutas).
"""

# Importa la librería principal de videojuegos
import pygame
# Importa las constantes de ventana, color, velocidad y tiempos desde config.py
from config import (
    ALTO,
    ANCHO,
    COLOR_NAVE,
    DURACION_ESCUDO_MS,
    DURACION_HABILIDAD_MS,
    VELOCIDAD_NAVE,
)
# Importa la utilidad que envuelve las coordenadas al salir por un borde
from utils import envolver_pantalla


class Nave(pygame.sprite.Sprite):
    """Representa la nave espacial de un jugador (J1 verde o J2 azul cian)."""

    def __init__(self, jugador: int = 1) -> None:
        """Inicializa la nave con su color, posición inicial, mejoras y poderes.

        Args:
            jugador: Número identificador del jugador (`1` o `2`).
        """
        # Inicializa la clase padre pygame.sprite.Sprite
        super().__init__()
        # Guarda el identificador del jugador para seleccionar color y controles
        self.jugador = jugador
        # Asigna verde para el Jugador 1 y azul cian para el Jugador 2
        color = COLOR_NAVE if jugador == 1 else (70, 190, 255)

        # Genera el sprite base apuntando a la derecha (ángulo 0°)
        self.imagen_base = self._crear_sprite(color)
        # Imagen activa que se dibuja en pantalla (se rota y decora cada fotograma)
        self.image = self.imagen_base

        # Separa horizontalmente las posiciones iniciales para que no se solapen en coop
        offset_x = -60 if jugador == 1 else 60
        self.posicion_inicial = pygame.math.Vector2(ANCHO / 2 + offset_x, ALTO / 2)
        # Copia de trabajo de la posición actual en coordenadas flotantes
        self.posicion = pygame.math.Vector2(self.posicion_inicial)
        # Vector reservado solo para empujes externos (agujeros negros y meteoritos)
        self.velocidad = pygame.math.Vector2(0, 0)
        # Ángulo inicial en grados (-90° = apuntando hacia arriba)
        self.angulo = -90.0
        # Rectángulo de colisión y renderizado centrado en la posición
        self.rect = self.image.get_rect(center=self.posicion)

        # Multiplicadores permanentes acumulados en la tienda entre oleadas
        self.bonus_velocidad = 1.0
        self.bonus_cadencia = 1.0

        # Diccionario con el instante (ms) en que expira cada habilidad temporal
        self.habilidades_hasta: dict[str, int] = {
            "metralleta": 0,
            "velocidad": 0,
            "invisibilidad": 0,
            "escudo": 0,
            "triple": 0,
        }

    @staticmethod
    def _crear_sprite(color: tuple[int, int, int]) -> pygame.Surface:
        """Dibuja una nave con alas en flecha, tobera y cabina mirando a la derecha.

        Args:
            color: Tupla RGB del color principal del fuselaje.

        Returns:
            Superficie transparente de 36x36 píxeles con el dibujo base.
        """
        # Crea un lienzo transparente de 36x36 píxeles
        lienzo = pygame.Surface((36, 36), pygame.SRCALPHA)
        # Calcula una versión más oscura (55%) del color base para dar volumen a las alas
        oscuro = tuple(int(c * 0.55) for c in color)

        # Dibuja las alas traseras en flecha con el color oscuro
        pygame.draw.polygon(
            lienzo, oscuro, [(24, 14), (6, 1), (3, 5), (11, 14), (11, 22), (3, 31), (6, 35), (24, 22)]
        )
        # Dibuja la tobera naranja del motor en la parte trasera
        pygame.draw.rect(lienzo, (255, 170, 60), (1, 15, 4, 6))
        # Dibuja el fuselaje central apuntando hacia la derecha (x = 35)
        pygame.draw.polygon(
            lienzo, color, [(35, 18), (26, 13), (8, 13), (5, 18), (8, 23), (26, 23)]
        )
        # Dibuja la cabina ovalada en tono azul claro brillante
        pygame.draw.ellipse(lienzo, (200, 240, 255), (19, 15, 9, 6))
        # Devuelve el sprite terminado
        return lienzo

    def reaparecer_centro(self) -> None:
        """Devuelve la nave a su punto de aparición inicial y anula empujes previos."""
        self.posicion = pygame.math.Vector2(self.posicion_inicial)
        self.velocidad = pygame.math.Vector2(0, 0)

    def activar_habilidad(self, tipo: str) -> None:
        """Activa o renueva una habilidad temporal según su duración configurada.

        Args:
            tipo: Clave de la habilidad (ej. `'metralleta'`, `'escudo'`).
        """
        if tipo in self.habilidades_hasta:
            # El escudo dura más tiempo que el resto de habilidades
            duracion = DURACION_ESCUDO_MS if tipo == "escudo" else DURACION_HABILIDAD_MS
            # Calcula el instante futuro en ms en el que finalizará el efecto
            self.habilidades_hasta[tipo] = pygame.time.get_ticks() + duracion

    def consumir_escudo(self) -> bool:
        """Desactiva el escudo si está activo tras absorber un impacto.

        Returns:
            `True` si había un escudo activo y absorbió el golpe; `False` en caso contrario.
        """
        if self.tiene_habilidad("escudo"):
            self.habilidades_hasta["escudo"] = 0
            return True
        return False

    def tiene_habilidad(self, tipo: str) -> bool:
        """Indica si una habilidad temporal concreta sigue activa en este instante.

        Args:
            tipo: Nombre de la habilidad a consultar.

        Returns:
            `True` si aún no ha expirado; `False` si está inactiva.
        """
        return pygame.time.get_ticks() < self.habilidades_hasta.get(tipo, 0)

    def obtener_habilidades_activas(self) -> list[tuple[str, float]]:
        """Devuelve las habilidades vigentes junto con su tiempo restante en segundos.

        Returns:
            Lista de tuplas `(etiqueta_hud, segundos_restantes)`.
        """
        ahora = pygame.time.get_ticks()
        activas = []
        for nombre, fin in self.habilidades_hasta.items():
            if fin > ahora:
                segundos_restantes = (fin - ahora) / 1000.0
                activas.append((f"J{self.jugador}-{nombre.upper()}", segundos_restantes))
        return activas

    def _leer_controles(self, teclas: pygame.key.ScancodeWrapper) -> tuple[bool, bool, bool, bool]:
        """Lee el estado de las 4 teclas direccionales según el número de jugador.

        Args:
            teclas: Estado actual de todo el teclado obtenido con `pygame.key.get_pressed()`.

        Returns:
            Tupla booleana `(arriba, abajo, izquierda, derecha)`.
        """
        # Controles del Jugador 1: WASD o flechas de dirección
        if self.jugador == 1:
            arriba = bool(teclas[pygame.K_w] or teclas[pygame.K_UP])
            abajo = bool(teclas[pygame.K_s] or teclas[pygame.K_DOWN])
            izq = bool(teclas[pygame.K_a] or teclas[pygame.K_LEFT])
            der = bool(teclas[pygame.K_d] or teclas[pygame.K_RIGHT])
            return arriba, abajo, izq, der

        # Controles del Jugador 2: IJKL
        arriba = bool(teclas[pygame.K_i])
        abajo = bool(teclas[pygame.K_k])
        izq = bool(teclas[pygame.K_j])
        der = bool(teclas[pygame.K_l])
        return arriba, abajo, izq, der

    def esta_propulsando(self) -> bool:
        """Indica si el jugador está pulsando alguna tecla de movimiento.

        Returns:
            `True` si al menos una dirección está presionada (activa la llama del motor).
        """
        return any(self._leer_controles(pygame.key.get_pressed()))

    def update(self) -> None:
        """Actualiza posición, rotación, empujes externos, transparencia y escudo."""
        # Captura el estado actual de todas las teclas
        teclas = pygame.key.get_pressed()
        arriba, abajo, izq, der = self._leer_controles(teclas)

        # Combina el bonus temporal de la fruta 'velocidad' con la mejora permanente
        mult_fruta = 1.6 if self.tiene_habilidad("velocidad") else 1.0
        velocidad_actual = VELOCIDAD_NAVE * mult_fruta * self.bonus_velocidad

        # Calcula el vector de dirección combinando ambos ejes (-1, 0 o 1)
        direccion = pygame.math.Vector2(der - izq, abajo - arriba)
        movimiento = pygame.math.Vector2(0, 0)
        # Si hay entrada de movimiento
        if direccion.length() > 0:
            # Normaliza para que moverse en diagonal no sea más rápido
            direccion = direccion.normalize()
            # Orienta automáticamente el morro de la nave hacia el vector de dirección
            self.angulo = direccion.as_polar()[1]
            # Calcula el desplazamiento directo de este fotograma
            movimiento = direccion * velocidad_actual

        # `self.velocidad` solo acumula empujes externos (agujero negro, meteoritos)
        # y se amortigua rápidamente multiplicándola por 0.9 en cada fotograma
        self.velocidad *= 0.9
        # Suma el movimiento directo del jugador y el empuje externo residual
        self.posicion += movimiento + self.velocidad
        # Teletransporta la nave al borde opuesto si sale de la pantalla
        envolver_pantalla(self.posicion)

        # Rota el sprite base (se invierte el signo porque Pygame rota en sentido antihorario)
        nave_rotada = pygame.transform.rotate(self.imagen_base, -self.angulo)
        # Reduce la opacidad si tiene la fruta 'invisibilidad' activa
        nave_rotada.set_alpha(85 if self.tiene_habilidad("invisibilidad") else 255)

        # Si tiene el escudo activo, dibuja una burbuja protectora alrededor de la nave
        if self.tiene_habilidad("escudo"):
            lienzo = pygame.Surface((52, 52), pygame.SRCALPHA)
            pygame.draw.circle(lienzo, (60, 230, 140, 190), (26, 26), 24, 2)
            rect_nave = nave_rotada.get_rect(center=(26, 26))
            lienzo.blit(nave_rotada, rect_nave)
            self.image = lienzo
        else:
            self.image = nave_rotada

        # Actualiza el rectángulo de colisión y renderizado centrado en la nueva posición
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))