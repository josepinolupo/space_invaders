"""Efectos visuales y de atmósfera: fondo estelar, partículas y sacudida de cámara."""

# Importa math para el parpadeo senoidal de las estrellas
import math
# Importa random para dispersar estrellas, nebulosas, partículas y sacudida
import random

# Importa la librería principal de videojuegos
import pygame
# Importa las dimensiones de pantalla y el color base del fondo
from config import ALTO, ANCHO, COLOR_FONDO


class CampoEstrellas:
    """Fondo espacial animado con estrellas en 3 capas (parallax lento), parpadeo y nebulosa."""

    def __init__(self, cantidad: int = 100) -> None:
        """Genera las estrellas iniciales y pre-renderiza la capa de nebulosa.

        Args:
            cantidad: Número total de estrellas en el fondo.
        """
        # Construye una lista de diccionarios, uno por cada estrella
        self.estrellas = [
            {
                # Posición inicial aleatoria en toda la ventana
                "pos": pygame.math.Vector2(random.uniform(0, ANCHO), random.uniform(0, ALTO)),
                # Profundidad: 1 (lejana/lenta), 2 (media) o 3 (cercana/rápida y más grande)
                "capa": random.choice((1, 1, 2, 3)),
                # Fase inicial aleatoria en radianes [0, 2*pi] para desincronizar el parpadeo
                "fase": random.uniform(0, math.tau),
            }
            for _ in range(cantidad)
        ]
        # Pre-renderiza una sola vez la nebulosa para no penalizar el rendimiento cada frame
        self.nebulosa = self._crear_nebulosa()

    @staticmethod
    def _crear_nebulosa() -> pygame.Surface:
        """Crea una superficie semitransparente con nubes de color degradadas.

        Returns:
            Superficie del tamaño de la ventana con la nebulosa lista para blitear.
        """
        # Crea una superficie transparente del mismo tamaño que la pantalla
        superficie = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        # Tres colores suaves (morado, azul profundo y magenta oscuro) para las nubes
        colores = [(90, 40, 160), (30, 70, 160), (150, 40, 110)]
        for color in colores:
            # Elige un centro aleatorio para cada nube con margen de 100 px
            cx = random.randint(100, ANCHO - 100)
            cy = random.randint(100, ALTO - 100)
            # Superpone círculos concéntricos cada vez más pequeños y opacos (degradado)
            for radio in range(220, 40, -20):
                alpha = int(14 * (1 - radio / 260)) + 2
                pygame.draw.circle(superficie, (*color, alpha), (cx, cy), radio)
        # Devuelve la capa de nebulosa lista para reutilizar en cada fotograma
        return superficie

    def update(self) -> None:
        """Desplaza verticalmente las estrellas y avanza su ciclo de parpadeo."""
        for estrella in self.estrellas:
            # Baja la estrella proporcionalmente a su capa y la devuelve arriba con módulo (%)
            estrella["pos"].y = (estrella["pos"].y + 0.12 * estrella["capa"]) % ALTO
            # Avanza la fase del seno para que las estrellas más cercanas parpadeen algo más rápido
            estrella["fase"] += 0.04 * estrella["capa"]

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """Renderiza el color base, la nebulosa y todas las estrellas en pantalla.

        Args:
            pantalla: Superficie principal donde se dibuja el fotograma.
        """
        # Rellena toda la pantalla con el color base del espacio
        pantalla.fill(COLOR_FONDO)
        # Superpone la nebulosa semitransparente desde la esquina (0, 0)
        pantalla.blit(self.nebulosa, (0, 0))
        for estrella in self.estrellas:
            # Calcula el brillo instantáneo (acotado entre 60 y 255) usando la onda seno
            brillo = max(60, min(255, 150 + int(90 * math.sin(estrella["fase"]))))
            # Añade un ligero tinte azulado (+30 en el canal azul)
            color = (brillo, brillo, min(255, brillo + 30))
            # Convierte las coordenadas flotantes a enteros para dibujar píxeles
            x, y = int(estrella["pos"].x), int(estrella["pos"].y)
            # Las estrellas más cercanas (capa 3) se dibujan como círculos de radio 2
            if estrella["capa"] == 3:
                pygame.draw.circle(pantalla, color, (x, y), 2)
            # Las más lejanas (capas 1 y 2) se dibujan como un único píxel
            else:
                pantalla.set_at((x, y), color)


class SistemaParticulas:
    """Gestiona partículas temporales para explosiones, impactos y propulsores."""

    def __init__(self) -> None:
        """Inicializa la lista vacía de partículas activas."""
        self.particulas: list[dict] = []

    def explosion(
        self,
        posicion: pygame.math.Vector2,
        color: tuple[int, int, int],
        cantidad: int = 18,
        velocidad: float = 3.5,
    ) -> None:
        """Genera una ráfaga radial de partículas desde un punto de impacto.

        Args:
            posicion: Centro de la explosión.
            color: Color predominante de la entidad destruida.
            cantidad: Número de partículas a emitir.
            velocidad: Velocidad máxima inicial de dispersión.
        """
        for _ in range(cantidad):
            # Vector unitario apuntando en un ángulo aleatorio de 0° a 360°
            direccion = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
            # Duración aleatoria de la partícula entre 22 y 42 fotogramas
            vida = random.randint(22, 42)
            self.particulas.append(
                {
                    # Copia de la posición para que no se mueva junto con el sprite origen
                    "pos": pygame.math.Vector2(posicion),
                    # Velocidad aleatoria en esa dirección
                    "vel": direccion * random.uniform(0.5, velocidad),
                    # Fotogramas de vida restantes
                    "vida": vida,
                    # Vida inicial total (usada para calcular el desvanecimiento)
                    "vida_max": vida,
                    # Mezcla el color del enemigo con chispas blancas y amarillas
                    "color": random.choice((color, (255, 255, 255), (255, 200, 90))),
                    # Radio inicial en píxeles
                    "radio": random.choice((1, 2, 2, 3)),
                }
            )

    def llama_propulsor(self, posicion: pygame.math.Vector2, angulo: float) -> None:
        """Emite 2 partículas hacia la parte trasera de una nave en movimiento.

        Args:
            posicion: Coordenadas de la tobera de la nave.
            angulo: Ángulo actual hacia el que apunta la nave en grados.
        """
        for _ in range(2):
            # Parte de (-1, 0) para ir en sentido opuesto al morro, con pequeña dispersión
            direccion = pygame.math.Vector2(-1, 0).rotate(angulo + random.uniform(-14, 14))
            # Vida corta (8 a 16 fotogramas) para que la estela sea compacta
            vida = random.randint(8, 16)
            self.particulas.append(
                {
                    "pos": pygame.math.Vector2(posicion),
                    "vel": direccion * random.uniform(1.5, 3.0),
                    "vida": vida,
                    "vida_max": vida,
                    # Tonos cálidos de fuego (naranja, rojo y amarillo)
                    "color": random.choice(((255, 160, 40), (255, 90, 30), (255, 230, 120))),
                    "radio": 2,
                }
            )

    def update(self) -> None:
        """Actualiza posición, fricción y tiempo de vida, descartando las agotadas."""
        for p in self.particulas:
            # Desplaza la partícula según su velocidad actual
            p["pos"] += p["vel"]
            # Aplica una ligera frenada (fricción del 4% por frame)
            p["vel"] *= 0.96
            # Descuenta un fotograma de vida
            p["vida"] -= 1
        # Filtra la lista conservando únicamente las partículas con vida > 0
        self.particulas = [p for p in self.particulas if p["vida"] > 0]

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """Dibuja cada partícula atenuando su color y tamaño según su vida restante.

        Args:
            pantalla: Superficie principal de renderizado.
        """
        for p in self.particulas:
            # Proporción de vida restante entre 1.0 (recién creada) y 0.0 (extinta)
            factor = p["vida"] / p["vida_max"]
            # Oscurece progresivamente cada componente RGB multiplicándolo por factor
            color = tuple(int(c * factor) for c in p["color"])
            # Reduce gradualmente el radio manteniendo un mínimo de 1 píxel
            radio = max(1, int(p["radio"] * (0.5 + factor / 2)))
            pygame.draw.circle(pantalla, color, (int(p["pos"].x), int(p["pos"].y)), radio)

    def limpiar(self) -> None:
        """Elimina todas las partículas activas (útil al reiniciar partida)."""
        self.particulas.clear()


class SacudidaPantalla:
    """Efecto de temblor de cámara al recibir daño o destruir un jefe."""

    def __init__(self) -> None:
        """Inicializa el efecto inactivo."""
        # Contador de fotogramas restantes de vibración (0 = sin sacudida)
        self.frames = 0
        # Desplazamiento máximo en píxeles
        self.intensidad = 0

    def iniciar(self, intensidad: int = 6, frames: int = 14) -> None:
        """Activa una sacudida de cámara durante un número determinado de fotogramas.

        Args:
            intensidad: Desplazamiento máximo inicial en píxeles.
            frames: Duración de la vibración en fotogramas.
        """
        self.intensidad = intensidad
        self.frames = frames

    def update(self) -> None:
        """Decrementa el contador de fotogramas restantes de la sacudida."""
        if self.frames > 0:
            self.frames -= 1

    def aplicar(self, pantalla: pygame.Surface) -> None:
        """Desplaza aleatoriamente la imagen ya dibujada si la sacudida está activa.

        Args:
            pantalla: Superficie final del fotograma antes de `pygame.display.flip()`.
        """
        # Si no hay sacudida activa, no hace nada
        if self.frames <= 0:
            return
        # Atenúa progresivamente la amplitud del temblor conforme se acaban los frames
        fuerza = max(1, int(self.intensidad * self.frames / 14))
        # Elige un desplazamiento aleatorio (dx, dy) en píxeles
        desplazamiento = (random.randint(-fuerza, fuerza), random.randint(-fuerza, fuerza))
        # Copia el fotograma ya renderizado
        copia = pantalla.copy()
        # Rellena el fondo para cubrir la franja que queda al desplazar la copia
        pantalla.fill(COLOR_FONDO)
        # Pega la copia desplazada simulando el temblor de cámara
        pantalla.blit(copia, desplazamiento)