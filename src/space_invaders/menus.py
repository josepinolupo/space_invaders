import math

import pygame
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
from fruta import Fruta


class GestorMenus:
    """Dibuja las pantallas de Inicio, Pausa, Tienda entre oleadas y Game Over."""

    OPCIONES_PRINCIPAL = ("Jugar", "Controles", "Info", "Puntuación", "Salir")
    OPCIONES_JUGAR = ("1 Jugador", "2 Jugadores (Coop)", "Volver")

    # Pygame usa la primera fuente que encuentre instalada; si no hay ninguna, usa la por defecto
    FUENTES_ESPACIALES = "orbitron,bahnschrift,agencyfb,eurostile,consolas"

    def __init__(self) -> None:
        self.fuente_titulo = pygame.font.SysFont("consolas", 36, bold=True)
        self.fuente_subtitulo = pygame.font.SysFont("consolas", 22, bold=True)
        self.fuente_texto = pygame.font.SysFont("consolas", 17)
        self.fuente_logo = pygame.font.SysFont(self.FUENTES_ESPACIALES, 54, bold=True)
        self.fuente_opcion = pygame.font.SysFont(self.FUENTES_ESPACIALES, 30, bold=True)

    def _dibujar_centrado(
        self,
        pantalla: pygame.Surface,
        texto: str,
        fuente: pygame.font.Font,
        color: tuple[int, int, int],
        y: int,
    ) -> None:
        render = fuente.render(texto, True, color)
        rect = render.get_rect(center=(ANCHO // 2, y))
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
        """El fondo lo dibuja main.py antes de llamar a este método."""
        pie = "ESC o ENTER: volver"

        if submenu == "principal":
            self._dibujar_logo(pantalla)
            self._dibujar_lista(pantalla, self.OPCIONES_PRINCIPAL, opcion, 320)
            pie = "W/S o flechas: mover   |   ENTER: elegir"
        elif submenu == "jugar":
            self._dibujar_logo(pantalla)
            self._dibujar_centrado(pantalla, "Elige modo", self.fuente_subtitulo, (180, 230, 255), 275)
            self._dibujar_lista(pantalla, self.OPCIONES_JUGAR, opcion, 340)
            pie = "W/S o flechas: mover   |   ENTER: elegir   |   ESC: volver"
        elif submenu == "controles":
            self._dibujar_controles(pantalla)
        elif submenu == "info":
            self._dibujar_info(pantalla)
        elif submenu == "puntuacion":
            self._dibujar_puntuacion(pantalla, records)

        self._dibujar_centrado(pantalla, pie, self.fuente_texto, (150, 150, 180), ALTO - 28)

    def _dibujar_logo(self, pantalla: pygame.Surface) -> None:
        # El color del título oscila suavemente entre verde y cian
        t = (math.sin(pygame.time.get_ticks() / 600) + 1) / 2
        color = (int(90 - 30 * t), int(240 - 20 * t), int(150 + 90 * t))
        sombra = (70, 30, 140)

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
        for i, texto in enumerate(opciones):
            y = y_inicial + i * 55
            if i == seleccionada:
                self._dibujar_centrado(pantalla, f">  {texto}  <", self.fuente_opcion, (255, 230, 90), y)
            else:
                self._dibujar_centrado(pantalla, texto, self.fuente_opcion, (170, 175, 205), y)

    def _dibujar_controles(self, pantalla: pygame.Surface) -> None:
        self._dibujar_centrado(pantalla, "CONTROLES", self.fuente_logo, (90, 240, 150), 70)
        bloques = [
            ("JUGADOR 1 (Verde)", (90, 240, 150), ["Mover: W A S D  o  Flechas", "Disparar: ESPACIO"]),
            ("JUGADOR 2 (Azul)", (70, 190, 255), ["Mover: I J K L", "Disparar: ENTER"]),
            ("GENERAL", (255, 230, 90), ["La nave apunta hacia donde te mueves", "P: Pausa   |   N: Audio"]),
        ]
        y = 160
        for titulo, color, lineas in bloques:
            self._dibujar_centrado(pantalla, titulo, self.fuente_subtitulo, color, y)
            for i, linea in enumerate(lineas):
                self._dibujar_centrado(pantalla, linea, self.fuente_texto, COLOR_TEXTO, y + 32 + i * 26)
            y += 130

    def _dibujar_info(self, pantalla: pygame.Surface) -> None:
        self._dibujar_centrado(pantalla, "INFO", self.fuente_logo, (90, 240, 150), 55)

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
            pantalla.blit(Fruta._dibujar_fruta(tipo), (70, y - 14))
            render = self.fuente_texto.render(texto, True, COLOR_TEXTO)
            pantalla.blit(render, (110, y - render.get_height() // 2))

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
            pygame.draw.rect(pantalla, color, (78, y - 8, 20, 16), border_radius=3)
            render = self.fuente_texto.render(texto, True, COLOR_TEXTO)
            pantalla.blit(render, (110, y - render.get_height() // 2))

    def _dibujar_puntuacion(
        self, pantalla: pygame.Surface, records: list[dict[str, int | str]]
    ) -> None:
        self._dibujar_centrado(pantalla, "PUNTUACIÓN", self.fuente_logo, (90, 240, 150), 70)
        self._dibujar_centrado(pantalla, "TOP 5", self.fuente_subtitulo, (255, 170, 80), 150)
        if not records:
            self._dibujar_centrado(
                pantalla, "Aún no hay récords guardados. ¡Sé el primero!", self.fuente_texto, COLOR_TEXTO, 260
            )
            return
        for idx, rec in enumerate(records, start=1):
            linea = f"#{idx}   {rec['puntos']} pts   -   Nivel {rec['nivel']}   ({rec['modo']})"
            color = (255, 230, 90) if idx == 1 else COLOR_TEXTO
            self._dibujar_centrado(pantalla, linea, self.fuente_subtitulo, color, 205 + idx * 45)

    # ------------------------------------------------------------------
    # Pausa, tienda y game over (sin cambios)
    # ------------------------------------------------------------------
    def dibujar_pausa(self, pantalla: pygame.Surface) -> None:
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 160))
        pantalla.blit(velo, (0, 0))
        self._dibujar_centrado(pantalla, "JUEGO EN PAUSA", self.fuente_titulo, (255, 230, 90), 250)
        self._dibujar_centrado(
            pantalla, "Pulsa [P] para continuar o [ESC] para volver al menú", self.fuente_texto, COLOR_TEXTO, 310
        )

    def dibujar_tienda(self, pantalla: pygame.Surface, nivel_completado: int, vidas: int) -> None:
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