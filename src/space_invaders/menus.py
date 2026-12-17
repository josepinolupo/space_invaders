"""Pantallas de menú y superposiciones de interfaz del juego.

Incluye el menú principal navegable por teclado con sus submenús (Jugar,
Controles, Info y Puntuación), así como las pantallas de Pausa, Tienda de
mejoras entre oleadas y Game Over.
"""

# Importa math para calcular la animación senoidal del color del logotipo
import math

# Importa la librería principal de videojuegos
import pygame
# Importa dimensiones de pantalla y colores de invasores/texto desde config.py
from config import (
    ALTO,
    ANCHO,
    COLOR_INVASOR,
    COLOR_INVASOR_DIVISOR,
    COLOR_INVASOR_JEFE,
    COLOR_INVASOR_KAMIKAZE,
    COLOR_INVASOR_TANQUE,
    COLOR_TEXTO,
)
# Importa la clase Fruta para reutilizar su dibujado en la pantalla de Info
from fruta import Fruta


class GestorMenus:
    """Dibuja las pantallas de Inicio, Pausa, Tienda entre oleadas y Game Over."""

    # Tupla con las opciones del menú principal en orden vertical
    OPCIONES_PRINCIPAL = ("Jugar", "Controles", "Info", "Puntuación", "Salir")
    # Tupla con las opciones del submenú de selección de modo
    OPCIONES_JUGAR = ("1 Jugador", "2 Jugadores (Coop)", "Volver")

    # Lista de fuentes por prioridad; Pygame usa la primera instalada en el sistema
    FUENTES_ESPACIALES = "orbitron,bahnschrift,agencyfb,eurostile,consolas"

    def __init__(self) -> None:
        """Inicializa las fuentes tipográficas utilizadas en todos los menús."""
        # Fuente grande y en negrita para títulos de Pausa, Tienda y Game Over
        self.fuente_titulo = pygame.font.SysFont("consolas", 36, bold=True)
        # Fuente intermedia en negrita para subtítulos y encabezados
        self.fuente_subtitulo = pygame.font.SysFont("consolas", 22, bold=True)
        # Fuente estándar para descripciones, controles y pies de página
        self.fuente_texto = pygame.font.SysFont("consolas", 17)
        # Fuente principal estilo futurista para el logotipo y títulos de submenús
        self.fuente_logo = pygame.font.SysFont(self.FUENTES_ESPACIALES, 54, bold=True)
        # Fuente para las opciones seleccionables de la lista de menú
        self.fuente_opcion = pygame.font.SysFont(self.FUENTES_ESPACIALES, 30, bold=True)

    def _dibujar_centrado(
        self,
        pantalla: pygame.Surface,
        texto: str,
        fuente: pygame.font.Font,
        color: tuple[int, int, int],
        y: int,
    ) -> None:
        """Renderiza y centra horizontalmente una línea de texto en la coordenada Y.

        Args:
            pantalla: Superficie destino donde se dibuja el texto.
            texto: Cadena de texto a mostrar.
            fuente: Objeto `pygame.font.Font` con el que se renderiza.
            color: Tupla RGB del color del texto.
            y: Posición vertical central en píxeles.
        """
        # Convierte la cadena en una superficie de imagen con antialiasing (True)
        render = fuente.render(texto, True, color)
        # Obtiene el rectángulo contenedor centrado horizontalmente en ANCHO // 2
        rect = render.get_rect(center=(ANCHO // 2, y))
        # Dibuja la imagen del texto sobre la pantalla principal
        pantalla.blit(render, rect)

    # ------------------------------------------------------------------
    # Menú de inicio
    # ------------------------------------------------------------------
    def dibujar_inicio(
        self,
        pantalla: pygame.Surface,
        submenu: str,
        opcion: int,
        records: list[dict[str, int | str]],
    ) -> None:
        """Dibuja el submenú activo de la pantalla de inicio sobre el fondo estelar.

        Args:
            pantalla: Superficie principal de renderizado.
            submenu: Clave del submenú actual (`'principal'`, `'jugar'`,
                `'controles'`, `'info'` o `'puntuacion'`).
            opcion: Índice de la opción resaltada en listas navegables.
            records: Lista del Top 5 de puntuaciones guardadas.
        """
        # Texto de ayuda inferior por defecto para pantallas informativas
        pie = "ESC o ENTER: volver"

        # Menú principal con logotipo animado y lista de 5 opciones
        if submenu == "principal":
            self._dibujar_logo(pantalla)
            self._dibujar_lista(pantalla, self.OPCIONES_PRINCIPAL, opcion, 320)
            pie = "W/S o flechas: mover   |   ENTER: elegir"
        # Submenú para elegir entre 1 jugador o 2 jugadores cooperativos
        elif submenu == "jugar":
            self._dibujar_logo(pantalla)
            self._dibujar_centrado(
                pantalla, "Elige modo", self.fuente_subtitulo, (180, 230, 255), 275
            )
            self._dibujar_lista(pantalla, self.OPCIONES_JUGAR, opcion, 340)
            pie = "W/S o flechas: mover   |   ENTER: elegir   |   ESC: volver"
        # Pantalla con el resumen de teclas para ambos jugadores
        elif submenu == "controles":
            self._dibujar_controles(pantalla)
        # Pantalla visual con la leyenda de frutas e invasores
        elif submenu == "info":
            self._dibujar_info(pantalla)
        # Pantalla con el Top 5 histórico
        elif submenu == "puntuacion":
            self._dibujar_puntuacion(pantalla, records)

        # Dibuja la línea de ayuda en la parte inferior de la ventana
        self._dibujar_centrado(pantalla, pie, self.fuente_texto, (150, 150, 180), ALTO - 28)

    def _dibujar_logo(self, pantalla: pygame.Surface) -> None:
        """Dibuja el título en dos líneas con sombra desplazada y color oscilante."""
        # Calcula un valor suave `t` entre 0.0 y 1.0 usando la función seno y el tiempo
        t = (math.sin(pygame.time.get_ticks() / 600) + 1) / 2
        # Interpola el color RGB entre verde neón y cian brillante
        color = (int(90 - 30 * t), int(240 - 20 * t), int(150 + 90 * t))
        # Color morado oscuro usado para el efecto de sombra proyectada
        sombra = (70, 30, 140)

        # Dibuja ambas líneas del título con su sombra desplazada 4 píxeles
        for texto, y in (("SPACE ASTEROIDS", 85), ("INVADERS", 150)):
            render_sombra = self.fuente_logo.render(texto, True, sombra)
            render = self.fuente_logo.render(texto, True, color)
            pantalla.blit(render_sombra, render_sombra.get_rect(center=(ANCHO // 2 + 4, y + 4)))
            pantalla.blit(render, render.get_rect(center=(ANCHO // 2, y)))

    def _dibujar_lista(
        self,
        pantalla: pygame.Surface,
        opciones: tuple[str, ...],
        seleccionada: int,
        y_inicial: int,
    ) -> None:
        """Dibuja verticalmente una lista de opciones resaltando la seleccionada.

        Args:
            pantalla: Superficie destino.
            opciones: Tupla con las etiquetas de texto de cada opción.
            seleccionada: Índice de la opción actualmente activa.
            y_inicial: Coordenada Y donde se coloca la primera opción.
        """
        # Recorre cada opción junto con su índice numérico
        for i, texto in enumerate(opciones):
            # Calcula la altura de esta opción separándolas 55 píxeles entre sí
            y = y_inicial + i * 55
            # Si es la opción elegida, la muestra en amarillo con flechas laterales
            if i == seleccionada:
                self._dibujar_centrado(
                    pantalla, f">  {texto}  <", self.fuente_opcion, (255, 230, 90), y
                )
            # Si no está seleccionada, la muestra en gris azulado más discreto
            else:
                self._dibujar_centrado(pantalla, texto, self.fuente_opcion, (170, 175, 205), y)

    def _dibujar_controles(self, pantalla: pygame.Surface) -> None:
        """Dibuja la guía de controles dividida en Jugador 1, Jugador 2 y General."""
        self._dibujar_centrado(pantalla, "CONTROLES", self.fuente_logo, (90, 240, 150), 70)
        # Lista de bloques: (título, color_RGB, lista_de_líneas)
        bloques = [
            (
                "JUGADOR 1 (Verde)",
                (90, 240, 150),
                ["Mover: W A S D  o  Flechas", "Disparar: ESPACIO"],
            ),
            ("JUGADOR 2 (Azul)", (70, 190, 255), ["Mover: I J K L", "Disparar: ENTER"]),
            (
                "GENERAL",
                (255, 230, 90),
                ["La nave apunta hacia donde te mueves", "P: Pausa   |   N: Audio"],
            ),
        ]
        # Posición vertical inicial para el primer bloque
        y = 160
        for titulo, color, lineas in bloques:
            # Dibuja el encabezado de color del bloque
            self._dibujar_centrado(pantalla, titulo, self.fuente_subtitulo, color, y)
            # Dibuja cada línea descriptiva debajo del encabezado
            for i, linea in enumerate(lineas):
                self._dibujar_centrado(
                    pantalla, linea, self.fuente_texto, COLOR_TEXTO, y + 32 + i * 26
                )
            # Avanza hacia abajo para dejar espacio al siguiente bloque
            y += 130

    def _dibujar_info(self, pantalla: pygame.Surface) -> None:
        """Dibuja la leyenda visual de todas las frutas y tipos de invasores."""
        self._dibujar_centrado(pantalla, "INFO", self.fuente_logo, (90, 240, 150), 55)

        # Catálogo de frutas con su clave de sprite y descripción corta
        frutas = [
            ("metralleta", "Cereza - Metralleta: ráfagas al mantener disparo"),
            ("velocidad", "Plátano - Velocidad: más rápido y ágil"),
            ("invisibilidad", "Arándano - Invisible: inmune y sin ser objetivo"),
            ("escudo", "Sandía - Escudo: absorbe un golpe"),
            ("triple", "Uvas - Triple: disparo en abanico"),
            ("bomba", "Limón - Bomba PEM: borra balas y paraliza"),
        ]
        self._dibujar_centrado(pantalla, "FRUTAS", self.fuente_subtitulo, (255, 170, 80), 115)
        for i, (tipo, texto) in enumerate(frutas):
            y = 150 + i * 32
            # Reutiliza el método estático de Fruta para dibujar el icono real
            pantalla.blit(Fruta._dibujar_fruta(tipo), (70, y - 14))
            render = self.fuente_texto.render(texto, True, COLOR_TEXTO)
            pantalla.blit(render, (110, y - render.get_height() // 2))

        # Catálogo de invasores con su color representativo y comportamiento
        invasores = [
            (COLOR_INVASOR, "Normal: dispara hacia ti"),
            (COLOR_INVASOR_KAMIKAZE, "Kamikaze: te persigue, no dispara"),
            (COLOR_INVASOR_TANQUE, "Tanque: aguanta 3 impactos"),
            (COLOR_INVASOR_DIVISOR, "Divisor: se parte en dos minis"),
            (COLOR_INVASOR_JEFE, "Jefe: cada 5 niveles, disparo triple"),
        ]
        self._dibujar_centrado(pantalla, "INVASORES", self.fuente_subtitulo, (255, 170, 80), 365)
        for i, (color, texto) in enumerate(invasores):
            y = 400 + i * 30
            # Dibuja una muestra rectangular redondeada del color del invasor
            pygame.draw.rect(pantalla, color, (78, y - 8, 20, 16), border_radius=3)
            render = self.fuente_texto.render(texto, True, COLOR_TEXTO)
            pantalla.blit(render, (110, y - render.get_height() // 2))

    def _dibujar_puntuacion(
        self, pantalla: pygame.Surface, records: list[dict[str, int | str]]
    ) -> None:
        """Dibuja la tabla con el Top 5 histórico de puntuaciones guardadas."""
        self._dibujar_centrado(pantalla, "PUNTUACIÓN", self.fuente_logo, (90, 240, 150), 70)
        self._dibujar_centrado(pantalla, "TOP 5", self.fuente_subtitulo, (255, 170, 80), 150)
        # Mensaje amigable si todavía no existe ningún récord guardado
        if not records:
            self._dibujar_centrado(
                pantalla,
                "Aún no hay récords guardados. ¡Sé el primero!",
                self.fuente_texto,
                COLOR_TEXTO,
                260,
            )
            return
        # Recorre el Top 5 numerando desde el 1; resalta el primer puesto en dorado
        for idx, rec in enumerate(records, start=1):
            linea = f"#{idx}   {rec['puntos']} pts   -   Nivel {rec['nivel']}   ({rec['modo']})"
            color = (255, 230, 90) if idx == 1 else COLOR_TEXTO
            self._dibujar_centrado(pantalla, linea, self.fuente_subtitulo, color, 205 + idx * 45)

    # ------------------------------------------------------------------
    # Pausa, tienda y game over
    # ------------------------------------------------------------------
    def dibujar_pausa(self, pantalla: pygame.Surface) -> None:
        """Superpone un velo oscuro translúcido y las opciones de pausa."""
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 160))
        pantalla.blit(velo, (0, 0))
        self._dibujar_centrado(pantalla, "JUEGO EN PAUSA", self.fuente_titulo, (255, 230, 90), 250)
        self._dibujar_centrado(
            pantalla,
            "Pulsa [P] para continuar o [ESC] para volver al menú",
            self.fuente_texto,
            COLOR_TEXTO,
            310,
        )

    def dibujar_tienda(self, pantalla: pygame.Surface, nivel_completado: int, vidas: int) -> None:
        """Muestra las 3 mejoras gratuitas disponibles al superar una oleada.

        Args:
            pantalla: Superficie principal.
            nivel_completado: Número de la oleada recién superada.
            vidas: Cantidad actual de vidas compartidas.
        """
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((10, 12, 30, 210))
        pantalla.blit(velo, (0, 0))

        self._dibujar_centrado(
            pantalla,
            f"¡OLEADA {nivel_completado} SUPERADA!",
            self.fuente_titulo,
            (90, 240, 150),
            140,
        )
        self._dibujar_centrado(
            pantalla,
            "Elige una mejora gratuita antes de la siguiente oleada:",
            self.fuente_subtitulo,
            COLOR_TEXTO,
            200,
        )

        opciones = [
            "[1] Propulsores mejorados (+15% velocidad y aceleración permanente)",
            "[2] Cañones refrigerados (+20% cadencia de disparo permanente)",
            f"[3] Reparar casco (+1 Vida extra - Vidas actuales: {vidas})",
        ]
        for i, opcion in enumerate(opciones):
            self._dibujar_centrado(pantalla, opcion, self.fuente_texto, (255, 230, 110), 270 + i * 45)

    def dibujar_game_over(
        self, pantalla: pygame.Surface, puntos: int, nivel: int, es_nuevo_record: bool
    ) -> None:
        """Muestra la pantalla final de derrota con resumen y aviso de récord.

        Args:
            pantalla: Superficie principal.
            puntos: Puntuación total lograda en la partida.
            nivel: Nivel máximo alcanzado.
            es_nuevo_record: `True` si se superó el récord histórico #1.
        """
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((20, 0, 0, 175))
        pantalla.blit(velo, (0, 0))

        self._dibujar_centrado(pantalla, "GAME OVER", self.fuente_titulo, (255, 85, 85), 200)
        if es_nuevo_record:
            self._dibujar_centrado(
                pantalla, "¡NUEVO RÉCORD HISTÓRICO!", self.fuente_subtitulo, (255, 230, 70), 255
            )
        self._dibujar_centrado(
            pantalla,
            f"Puntuación final: {puntos}   |   Nivel alcanzado: {nivel}",
            self.fuente_subtitulo,
            COLOR_TEXTO,
            305,
        )
        self._dibujar_centrado(
            pantalla,
            "Pulsa [R] para reintentar   |   Pulsa [M] para volver al menú",
            self.fuente_texto,
            (180, 230, 255),
            365,
        )