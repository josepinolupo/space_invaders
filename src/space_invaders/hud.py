"""Interfaz superpuesta en pantalla (HUD) durante la partida activa."""

# Importa la librería principal de videojuegos
import pygame
# Importa las dimensiones de ventana y el color del texto
from config import ALTO, ANCHO, COLOR_TEXTO


class HUD:
    """Gestiona el marcador superior, habilidades activas y avisos temporales."""

    def __init__(self) -> None:
        """Inicializa la fuente del HUD y el estado de los mensajes temporales."""
        # Carga la fuente monoespaciada Consolas a tamaño 18
        self.fuente = pygame.font.SysFont("consolas", 18)
        # Cadena del aviso temporal actualmente programado (vacía si no hay)
        self.mensaje_evento = ""
        # Marca de tiempo (ms) hasta la que el aviso debe permanecer visible
        self.mensaje_hasta = 0

    def mostrar_aviso(self, texto: str, duracion_ms: int = 2500) -> None:
        """Programa un aviso centrado en la parte inferior de la pantalla.

        Args:
            texto: Mensaje que se mostrará al jugador.
            duracion_ms: Tiempo de visibilidad en milisegundos.
        """
        # Guarda el texto que se mostrará
        self.mensaje_evento = texto
        # Calcula el instante futuro en ms en el que desaparecerá el mensaje
        self.mensaje_hasta = pygame.time.get_ticks() + duracion_ms

    def dibujar(
        self,
        pantalla: pygame.Surface,
        puntos: int,
        nivel: int,
        vidas: int,
        habilidades_activas: list[tuple[str, float]],
        silenciado: bool = False,
    ) -> None:
        """Renderiza el marcador, los temporizadores de poder y avisos activos.

        Args:
            pantalla: Superficie principal de renderizado.
            puntos: Puntuación acumulada en la partida actual.
            nivel: Número de oleada actual.
            vidas: Vidas restantes compartidas.
            habilidades_activas: Lista de tuplas `(etiqueta, segundos_restantes)`.
            silenciado: Indica si el audio global está silenciado.
        """
        # Convierte el booleano de silencio a texto corto para mostrar en pantalla
        estado_audio = "OFF" if silenciado else "ON"
        # Renderiza la línea principal del marcador en la esquina superior izquierda
        texto_hud = self.fuente.render(
            f"Puntos: {puntos}  Nivel: {nivel}  Vidas: {vidas}  [P: Pausa | N: Audio {estado_audio}]",
            True,
            COLOR_TEXTO,
        )
        # Dibuja el marcador en las coordenadas (16, 14)
        pantalla.blit(texto_hud, (16, 14))

        # Si hay al menos una fruta/habilidad activa, las lista justo debajo del marcador
        if habilidades_activas:
            # Une todas las etiquetas separándolas con ' | ' y mostrando 1 decimal de segundo
            etiquetas = " | ".join(f"{nombre}: {seg:.1f}s" for nombre, seg in habilidades_activas)
            # Renderiza el texto de poderes en color verde agua brillante
            texto_poderes = self.fuente.render(etiquetas, True, (120, 255, 180))
            # Dibuja la barra de habilidades en (16, 42)
            pantalla.blit(texto_poderes, (16, 42))

        # Si todavía no ha expirado el aviso temporal, lo dibuja abajo centrado
        if pygame.time.get_ticks() < self.mensaje_hasta:
            # Renderiza el aviso en color amarillo suave
            texto_aviso = self.fuente.render(self.mensaje_evento, True, (255, 235, 110))
            # Obtiene un rectángulo centrado horizontalmente cerca del borde inferior
            rect_aviso = texto_aviso.get_rect(center=(ANCHO // 2, ALTO - 28))
            # Dibuja el aviso sobre la pantalla
            pantalla.blit(texto_aviso, rect_aviso)