"""Jerarquía de clases de enemigos (invasores) y fábrica de oleadas.

Aplica Programación Orientada a Objetos (herencia y polimorfismo):
- `Invasor` define la estructura y comportamiento base común a todos.
- Cada subclase sobrescribe únicamente lo que la diferencia (color, tamaño,
  vida, movimiento, disparo o qué genera al morir).
- `crear_oleada_invasores` actúa como función fábrica para componer cada nivel.
"""

# Importa el módulo estándar para generar números y elecciones aleatorias
import random

# Importa la librería principal de videojuegos
import pygame
# Importa las constantes globales de pantalla, colores y física desde config.py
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
# Importa la clase de proyectil que disparan los enemigos
from proyectiles import BalaEnemiga
# Importa la función auxiliar que teletransporta sprites al cruzar un borde
from utils import envolver_pantalla


class Invasor(pygame.sprite.Sprite):
    """Clase base para todos los invasores del juego.

    Hereda de `pygame.sprite.Sprite` para poder agruparse en `pygame.sprite.Group`,
    actualizarse y detectar colisiones de forma integrada con Pygame.
    """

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
        """Inicializa un invasor con sus atributos físicos, visuales y de combate.

        Args:
            nivel: Número de oleada actual (escala la velocidad base).
            color: Tupla RGB del color principal del invasor.
            tamano: Ancho y alto en píxeles de su sprite `(ancho, alto)`.
            vida: Número de impactos que soporta antes de ser destruido.
            puntos: Puntuación otorgada al jugador al eliminarlo.
            factor_velocidad: Multiplicador relativo sobre la velocidad base.
            posicion_inicial: Coordenadas opcionales de aparición; si es `None`,
                aparece en un borde aleatorio de la pantalla.
        """
        # Inicializa la clase padre pygame.sprite.Sprite
        super().__init__()
        # Guarda las dimensiones del invasor para poder redibujarlo al recibir daño
        self.tamano = tamano
        # Guarda el color original RGB como referencia para oscurecerlo cuando se daña
        self.color_base = color
        # Genera y guarda el sprite con su apariencia normal
        self.imagen_normal = self._crear_sprite(color, tamano)
        # Genera y guarda la versión azul eléctrico usada cuando está paralizado (Bomba PEM)
        self.imagen_paralizada = self._crear_sprite(COLOR_INVASOR_PARALIZADO, tamano)
        # Asigna la imagen activa inicial que Pygame dibujará en pantalla
        self.image = self.imagen_normal

        # Puntos de vida actuales restantes
        self.vida = vida
        # Puntos que suma al marcador del jugador al morir
        self.puntos = puntos
        # Marca de tiempo (ms) hasta la que el invasor permanece paralizado (0 = libre)
        self.paralizado_hasta = 0

        # Si se indicó una posición exacta (ej. al dividirse), la copia en un Vector2
        if posicion_inicial is not None:
            self.posicion = pygame.math.Vector2(posicion_inicial)
        # En caso contrario, calcula una posición aleatoria en alguno de los 4 bordes
        else:
            self.posicion = self._generar_posicion_borde()

        # Elige un ángulo de dirección inicial al azar entre 0° y 360°
        angulo_aleatorio = random.uniform(0, 360)
        # Calcula la rapidez escalada según el nivel y el tipo de invasor
        self.velocidad_magnitud = (VELOCIDAD_INVASOR_BASE + (nivel - 1) * 0.22) * factor_velocidad
        # Crea el vector velocidad rotando el vector unitario (1, 0) y escalándolo
        self.velocidad = pygame.math.Vector2(1, 0).rotate(angulo_aleatorio) * self.velocidad_magnitud
        # Crea el rectángulo de colisión y dibujado centrado en la posición redondeada
        self.rect = self.image.get_rect(center=(round(self.posicion.x), round(self.posicion.y)))

    @staticmethod
    def _generar_posicion_borde() -> pygame.math.Vector2:
        """Calcula una coordenada aleatoria pegada a uno de los cuatro bordes.

        Returns:
            Vector2 con la posición inicial de aparición.
        """
        # 50% de probabilidad: aparece en el borde izquierdo o derecho
        if random.choice([True, False]):
            return pygame.math.Vector2(random.choice([25, ANCHO - 25]), random.uniform(0, ALTO))
        # 50% restante: aparece en el borde superior o inferior
        return pygame.math.Vector2(random.uniform(0, ANCHO), random.choice([25, ALTO - 25]))

    @staticmethod
    def _crear_sprite(color: tuple[int, int, int], tamano: tuple[int, int]) -> pygame.Surface:
        """Dibuja proceduralmente el sprite pixel-art del invasor con proporciones relativas.

        Args:
            color: Tupla RGB del cuerpo del invasor.
            tamano: Tupla `(ancho, alto)` en píxeles.

        Returns:
            Superficie de Pygame con canal alfa (fondo transparente).
        """
        # Desempaqueta ancho y alto de la tupla recibida
        ancho, alto = tamano
        # Crea un lienzo transparente del tamaño exacto del invasor
        superficie = pygame.Surface(tamano, pygame.SRCALPHA)
        # Dibuja el cuerpo/cabeza redondeada central proporcional al tamaño
        pygame.draw.rect(
            superficie,
            color,
            (int(ancho * 0.12), int(alto * 0.15), int(ancho * 0.76), int(alto * 0.54)),
            border_radius=4,
        )
        # Dibuja los brazos/franja horizontal que sobresalen por ambos laterales
        pygame.draw.rect(superficie, color, (0, int(alto * 0.45), ancho, int(alto * 0.3)))
        # Calcula el ancho de cada ojo garantizando al menos 3 píxeles
        ojo_w = max(3, int(ancho * 0.14))
        # Calcula el alto de cada ojo garantizando al menos 3 píxeles
        ojo_h = max(3, int(alto * 0.18))
        # Dibuja el ojo izquierdo del color oscuro del fondo
        pygame.draw.rect(
            superficie, (10, 10, 25), (int(ancho * 0.24), int(alto * 0.3), ojo_w, ojo_h)
        )
        # Dibuja el ojo derecho simétrico al izquierdo
        pygame.draw.rect(
            superficie, (10, 10, 25), (int(ancho * 0.62), int(alto * 0.3), ojo_w, ojo_h)
        )
        # Devuelve la superficie terminada
        return superficie

    def paralizar(self) -> None:
        """Activa el estado de parálisis temporal (efecto de la fruta Limón / Bomba PEM)."""
        # Fija el instante futuro en ms en el que volverá a moverse y disparar
        self.paralizado_hasta = pygame.time.get_ticks() + DURACION_PARALISIS_MS

    def esta_paralizado(self) -> bool:
        """Comprueba si el invasor sigue bajo el efecto de parálisis.

        Returns:
            `True` si el tiempo actual es menor que `self.paralizado_hasta`.
        """
        return pygame.time.get_ticks() < self.paralizado_hasta

    def recibir_dano(self, cantidad: int = 1) -> bool:
        """Descuenta vida al invasor y oscurece su sprite si sobrevive al impacto.

        Args:
            cantidad: Puntos de vida a restar (por defecto 1).

        Returns:
            `True` si el invasor ha muerto (`vida <= 0`); `False` si sigue vivo.
        """
        # Resta la cantidad de daño a la vida actual
        self.vida -= cantidad
        # Si todavía le queda vida tras el impacto
        if self.vida > 0:
            # Calcula un factor de brillo entre 0.45 y según la vida restante
            factor = max(0.45, self.vida / 3)
            # Oscurece cada componente RGB multiplicándolo por dicho factor
            nuevo_color = (
                int(self.color_base[0] * factor),
                int(self.color_base[1] * factor),
                int(self.color_base[2] * factor),
            )
            # Regenera la imagen normal con el nuevo color oscurecido (feedback visual)
            self.imagen_normal = self._crear_sprite(nuevo_color, self.tamano)
            # Indica que el invasor NO ha muerto todavía
            return False
        # Si la vida llegó a 0 o menos, confirma que ha sido destruido
        return True

    def al_morir(self, nivel: int) -> list["Invasor"]:
        """Hook polimórfico que devuelve nuevos invasores creados al morir.

        Args:
            nivel: Nivel actual de la partida.

        Returns:
            Lista de nuevos sprites invasores (vacía en la clase base).
        """
        return []

    def actualizar_comportamiento(
        self, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> None:
        """Actualiza la imagen y desplaza al invasor por la pantalla cada fotograma.

        Args:
            posicion_nave: Posición actual de la nave objetivo más cercana.
            nave_invisible: `True` si todas las naves jugadoras están invisibles.
        """
        # Si está paralizado, muestra el sprite azul eléctrico y no se mueve
        if self.esta_paralizado():
            self.image = self.imagen_paralizada
            return

        # Restaura su sprite normal (por si acaba de salir de la parálisis)
        self.image = self.imagen_normal
        # Suma el vector velocidad a la posición actual
        self.posicion += self.velocidad
        # Si cruza cualquier borde, lo teletransporta al borde opuesto
        envolver_pantalla(self.posicion)
        # Sincroniza el centro del rectángulo de colisión/dibujo con la posición real
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))

    def intentar_disparar(
        self, nivel: int, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> list[BalaEnemiga]:
        """Decide probabilísticamente si el invasor dispara una bala en este fotograma.

        Args:
            nivel: Nivel actual (aumenta ligeramente la cadencia de tiro enemiga).
            posicion_nave: Coordenadas de la nave objetivo.
            nave_invisible: Si es `True`, dispara hacia un punto aleatorio del mapa.

        Returns:
            Lista con una `BalaEnemiga` si dispara, o lista vacía si no lo hace.
        """
        # Un invasor paralizado no puede disparar
        if self.esta_paralizado():
            return []
        # Probabilidad por fotograma escalada por nivel, con tope máximo de 1.8%
        probabilidad = min(0.002 + (nivel - 1) * 0.002, 0.018)
        # Lanza un número aleatorio entre 0.0 y 1.0 y compara con la probabilidad
        if random.random() < probabilidad:
            # Si el jugador es invisible, elige un objetivo al azar; si no, apunta a su nave
            objetivo = (
                pygame.math.Vector2(random.uniform(0, ANCHO), random.uniform(0, ALTO))
                if nave_invisible
                else posicion_nave
            )
            # Devuelve una lista con la nueva bala enemiga
            return [BalaEnemiga(self.posicion, objetivo)]
        # Si no se cumplió la probabilidad, no dispara
        return []


class InvasorKamikaze(Invasor):
    """Subclase agresiva: no dispara, pero persigue activamente a la nave del jugador."""

    def __init__(self, nivel: int) -> None:
        """Inicializa un invasor kamikaze naranja, más rápido y de 150 puntos."""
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
        """Redirige gradualmente su vector velocidad hacia la nave si es visible."""
        # Si está paralizado, cambia su imagen a azul eléctrico y se detiene
        if self.esta_paralizado():
            self.image = self.imagen_paralizada
            return

        # Solo persigue si hay al menos una nave jugadora visible
        if not nave_invisible:
            # Calcula el vector que apunta desde este invasor hasta la nave
            direccion = posicion_nave - self.posicion
            # Evita normalizar un vector de longitud cero
            if direccion.length() > 0:
                # Convierte el vector en unitario (longitud 1)
                direccion = direccion.normalize()
                # Interpola suavemente (5% por frame) hacia la dirección objetivo
                self.velocidad = self.velocidad.lerp(direccion * self.velocidad_magnitud, 0.05)

        # Llama a la lógica base para moverse, envolver bordes y actualizar rect
        super().actualizar_comportamiento(posicion_nave, nave_invisible)

    def intentar_disparar(
        self, nivel: int, posicion_nave: pygame.math.Vector2, nave_invisible: bool
    ) -> list[BalaEnemiga]:
        """El kamikaze nunca dispara proyectiles."""
        return []


class InvasorTanque(Invasor):
    """Subclase blindada: más grande, lenta y resiste 3 impactos antes de morir."""

    def __init__(self, nivel: int) -> None:
        """Inicializa un invasor tanque gris con 3 HP y 300 puntos de recompensa."""
        super().__init__(
            nivel=nivel,
            color=COLOR_INVASOR_TANQUE,
            tamano=(48, 36),
            vida=3,
            puntos=300,
            factor_velocidad=0.65,
        )


class MiniInvasor(Invasor):
    """Cría pequeña y muy rápida generada al destruir un `InvasorDivisor`."""

    def __init__(self, nivel: int, posicion: pygame.math.Vector2) -> None:
        """Inicializa el mini-invasor en la misma posición donde murió su padre."""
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
        """Los mini-invasores no disparan; su peligro es su velocidad y número."""
        return []


class InvasorDivisor(Invasor):
    """Subclase estilo Asteroids: al morir se divide en dos `MiniInvasor`."""

    def __init__(self, nivel: int) -> None:
        """Inicializa un invasor divisor verde neón de 1 HP y 150 puntos."""
        super().__init__(
            nivel=nivel,
            color=COLOR_INVASOR_DIVISOR,
            tamano=(38, 28),
            vida=1,
            puntos=150,
            factor_velocidad=0.95,
        )

    def al_morir(self, nivel: int) -> list[Invasor]:
        """Sobrescribe el hook de muerte para generar 2 crías en su posición."""
        return [MiniInvasor(nivel, self.posicion), MiniInvasor(nivel, self.posicion)]


class JefeFinal(Invasor):
    """Enemigo gigante que aparece cada 5 oleadas con mucha vida y disparo triple."""

    def __init__(self, nivel: int) -> None:
        """Inicializa al jefe con vida escalada (`15 + nivel`) y 1500 puntos."""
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
        """Dispara en abanico 3 balas simultáneas (-20°, 0°, +20°) hacia el objetivo."""
        # No dispara si está paralizado por una Bomba PEM
        if self.esta_paralizado():
            return []
        # Probabilidad fija de 2.5% por fotograma
        if random.random() < 0.025:
            # Si las naves son invisibles, apunta al centro de la pantalla
            objetivo_base = (
                pygame.math.Vector2(ANCHO / 2, ALTO / 2) if nave_invisible else posicion_nave
            )
            # Vector dirección desde el jefe hasta el objetivo base
            vector_dir = objetivo_base - self.posicion
            # Si coincide exactamente con el jefe, asigna un vector por defecto
            if vector_dir.length() == 0:
                vector_dir = pygame.math.Vector2(1, 0)

            # Crea una lista vacía para almacenar las 3 balas del abanico
            balas = []
            # Rota el vector dirección en -20°, 0° y +20°
            for angulo in (-20, 0, 20):
                # Calcula un punto objetivo rotado relativo a la posición del jefe
                objetivo_rotado = self.posicion + vector_dir.rotate(angulo)
                # Añade la nueva bala enemiga a la lista de disparo
                balas.append(BalaEnemiga(self.posicion, objetivo_rotado))
            # Devuelve las 3 balas generadas
            return balas
        # Si no toca disparar este fotograma, devuelve lista vacía
        return []


def crear_oleada_invasores(nivel: int) -> list[Invasor]:
    """Función fábrica que construye la composición de invasores para un nivel dado.

    Reglas de aparición progresiva:
    - Cada 5 niveles (5, 10, 15...): añade un `JefeFinal`.
    - Desde nivel 1: invasores estándar.
    - Desde nivel 2: pueden aparecer `InvasorKamikaze` y `InvasorDivisor`.
    - Desde nivel 3: pueden aparecer `InvasorTanque`.

    Args:
        nivel: Número de oleada que va a comenzar.

    Returns:
        Lista con todas las instancias de invasores listas para añadir al juego.
    """
    # Lista acumuladora de los invasores que formarán la oleada
    oleada: list[Invasor] = []

    # Si el nivel es múltiplo de 5, añade un Jefe Final a la oleada
    if nivel % 5 == 0:
        oleada.append(JefeFinal(nivel))

    # Fórmula de cantidad de enemigos: 4 en nivel 1, sumando 2 por cada nivel extra
    cantidad = 4 + (nivel - 1) * 2
    # Bucle para instanciar cada invasor común según probabilidades
    for _ in range(cantidad):
        # Número aleatorio en [0.0, 1.0) para decidir el tipo de invasor
        tirada = random.random()
        # A partir de nivel 2: 25% de probabilidad de Kamikaze
        if nivel >= 2 and tirada < 0.25:
            oleada.append(InvasorKamikaze(nivel))
        # A partir de nivel 2: siguiente 20% (0.25 a 0.45) de probabilidad de Divisor
        elif nivel >= 2 and tirada < 0.45:
            oleada.append(InvasorDivisor(nivel))
        # A partir de nivel 3: siguiente 20% (0.45 a 0.65) de probabilidad de Tanque
        elif nivel >= 3 and tirada < 0.65:
            oleada.append(InvasorTanque(nivel))
        # Resto de casos: invasor estándar
        else:
            oleada.append(Invasor(nivel))

    # Devuelve la oleada completa lista para registrarse en los grupos de sprites
    return oleada