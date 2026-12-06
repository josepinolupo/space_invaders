import pygame
from config import ALTO, ANCHO, COLOR_FONDO, COLOR_TEXTO


class GestorMenus:
    """Dibuja las pantallas de Inicio, Pausa, Tienda entre oleadas y Game Over."""

    def __init__(self) -> None:
        self.fuente_titulo = pygame.font.SysFont("consolas", 36, bold=True)
        self.fuente_subtitulo = pygame.font.SysFont("consolas", 22, bold=True)
        self.fuente_texto = pygame.font.SysFont("consolas", 17)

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

    def dibujar_inicio(
        self, pantalla: pygame.Surface, records: list[dict[str, int | str]]
    ) -> None:
        pantalla.fill(COLOR_FONDO)
        self._dibujar_centrado(
            pantalla, "SPACE ASTEROIDS INVADERS", self.fuente_titulo, (90, 240, 150), 55
        )
        self._dibujar_centrado(
            pantalla,
            "Pulsa [1] para 1 Jugador   |   Pulsa [2] para 2 Jugadores (Coop)",
            self.fuente_subtitulo,
            (255, 230, 90),
            115,
        )

        # Controles
        self._dibujar_centrado(
            pantalla,
            "J1 (Verde): WASD / Flechas + ESPACIO   |   J2 (Azul): IJKL + ENTER",
            self.fuente_texto,
            COLOR_TEXTO,
            165,
        )
        self._dibujar_centrado(
            pantalla,
            "Pausa durante la partida: tecla [P]",
            self.fuente_texto,
            (180, 180, 200),
            190,
        )

        # Leyenda rápida de frutas e invasores
        leyenda = [
            "FRUTAS: Cereza=Metralleta | Plátano=Velocidad | Arándano=Invisible",
            "Sandía=Escudo | Uvas=Disparo Triple | Limón=Bomba PEM paralizante",
            "INVASORES: Morado=Normal | Naranja=Kamikaze | Gris=Tanque (3HP) | Verde=Divisor",
        ]
        for i, linea in enumerate(leyenda):
            self._dibujar_centrado(pantalla, linea, self.fuente_texto, (160, 220, 255), 235 + i * 24)

        # Top 5 Récords
        self._dibujar_centrado(
            pantalla, "--- TOP 5 MEJORES PUNTUACIONES ---", self.fuente_subtitulo, (255, 170, 80), 340
        )
        if not records:
            self._dibujar_centrado(
                pantalla, "Aún no hay récords guardados. ¡Sé el primero!", self.fuente_texto, COLOR_TEXTO, 380
            )
        else:
            for idx, rec in enumerate(records, start=1):
                linea_rec = f"#{idx}  {rec['puntos']} pts  -  Nivel {rec['nivel']}  ({rec['modo']})"
                self._dibujar_centrado(
                    pantalla, linea_rec, self.fuente_texto, COLOR_TEXTO, 345 + idx * 28
                )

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