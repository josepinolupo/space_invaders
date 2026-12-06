import pygame
from config import ALTO, ANCHO, COLOR_TEXTO


class HUD:
    """Gestiona toda la interfaz en pantalla: marcador, habilidades, avisos y Game Over."""

    def __init__(self) -> None:
        self.fuente = pygame.font.SysFont("consolas", 20)
        self.mensaje_evento = ""
        self.mensaje_hasta = 0

    def mostrar_aviso(self, texto: str, duracion_ms: int = 2500) -> None:
        self.mensaje_evento = texto
        self.mensaje_hasta = pygame.time.get_ticks() + duracion_ms

    def dibujar(
        self,
        pantalla: pygame.Surface,
        puntos: int,
        nivel: int,
        vidas: int,
        habilidades_activas: list[tuple[str, float]],
        game_over: bool,
    ) -> None:
        texto_hud = self.fuente.render(
            f"Puntos: {puntos}   Nivel: {nivel}   Vidas: {vidas}",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(texto_hud, (16, 14))

        if habilidades_activas:
            etiquetas = " | ".join(f"{nombre}: {seg:.1f}s" for nombre, seg in habilidades_activas)
            texto_poderes = self.fuente.render(etiquetas, True, (120, 255, 180))
            pantalla.blit(texto_poderes, (16, 42))

        if pygame.time.get_ticks() < self.mensaje_hasta:
            texto_aviso = self.fuente.render(self.mensaje_evento, True, (255, 235, 110))
            rect_aviso = texto_aviso.get_rect(center=(ANCHO // 2, ALTO - 28))
            pantalla.blit(texto_aviso, rect_aviso)

        if game_over:
            texto_fin = self.fuente.render(
                "GAME OVER - Pulsa R para reiniciar",
                True,
                (255, 90, 90),
            )
            rect_fin = texto_fin.get_rect(center=(ANCHO // 2, ALTO // 2))
            pantalla.blit(texto_fin, rect_fin)