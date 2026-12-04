import sys

import pygame
from config import ALTO, ANCHO, COLOR_FONDO, COLOR_TEXTO, FPS, INVASORES_INICIALES
from entidades import BalaJugador, Invasor, Nave


class Juego:
    def __init__(self) -> None:
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Space Asteroids Invaders")
        self.reloj = pygame.time.Clock()
        self.fuente = pygame.font.SysFont("consolas", 22)
        self.ejecutando = True
        self._reiniciar_partida()

    def _reiniciar_partida(self) -> None:
        self.todos_sprites = pygame.sprite.Group()
        self.balas_jugador = pygame.sprite.Group()
        self.balas_enemigas = pygame.sprite.Group()
        self.invasores = pygame.sprite.Group()

        self.nave = Nave()
        self.todos_sprites.add(self.nave)

        self.nivel = 1
        self.puntos = 0
        self.vidas = 3
        self.game_over = False
        self._generar_oleada()

    def _generar_oleada(self) -> None:
        cantidad = INVASORES_INICIALES + (self.nivel - 1) * 2
        for _ in range(cantidad):
            invasor = Invasor(self.nivel)
            self.invasores.add(invasor)
            self.todos_sprites.add(invasor)

    def _procesar_eventos(self) -> None:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE and not self.game_over:
                    self._disparar_jugador()
                elif evento.key == pygame.K_r and self.game_over:
                    self._reiniciar_partida()

    def _disparar_jugador(self) -> None:
        if len(self.balas_jugador) < 5:
            punta = self.nave.posicion + pygame.math.Vector2(18, 0).rotate(self.nave.angulo)
            bala = BalaJugador(punta, self.nave.angulo)
            self.balas_jugador.add(bala)
            self.todos_sprites.add(bala)

    def _actualizar_logica(self) -> None:
        if self.game_over:
            return

        self.todos_sprites.update()

        # Disparos de los invasores según el avance del juego
        for invasor in self.invasores:
            bala_enemiga = invasor.intentar_disparar(self.nivel, self.nave.posicion)
            if bala_enemiga is not None:
                self.balas_enemigas.add(bala_enemiga)
                self.todos_sprites.add(bala_enemiga)

        # Colisiones: balas del jugador contra invasores
        impactos = pygame.sprite.groupcollide(self.balas_jugador, self.invasores, True, True)
        if impactos:
            self.puntos += sum(len(lista) for lista in impactos.values()) * 100

        # Colisiones: balas enemigas o invasores contra la nave
        golpe_bala = pygame.sprite.spritecollide(self.nave, self.balas_enemigas, True)
        golpe_invasor = pygame.sprite.spritecollide(self.nave, self.invasores, True)
        if golpe_bala or golpe_invasor:
            self.vidas -= 1
            self.nave.posicion = pygame.math.Vector2(ANCHO / 2, ALTO / 2)
            self.nave.velocidad = pygame.math.Vector2(0, 0)
            if self.vidas <= 0:
                self.game_over = True

        # Siguiente oleada al eliminar a todos los invasores
        if not self.invasores:
            self.nivel += 1
            self._generar_oleada()

    def _dibujar_hud(self) -> None:
        texto_hud = self.fuente.render(
            f"Puntos: {self.puntos}   Nivel: {self.nivel}   Vidas: {self.vidas}",
            True,
            COLOR_TEXTO,
        )
        self.pantalla.blit(texto_hud, (16, 14))

        if self.game_over:
            texto_fin = self.fuente.render(
                "GAME OVER - Pulsa R para reiniciar",
                True,
                (255, 90, 90),
            )
            rect_fin = texto_fin.get_rect(center=(ANCHO // 2, ALTO // 2))
            self.pantalla.blit(texto_fin, rect_fin)

    def _dibujar(self) -> None:
        self.pantalla.fill(COLOR_FONDO)
        self.todos_sprites.draw(self.pantalla)
        self._dibujar_hud()
        pygame.display.flip()

    def ejecutar(self) -> None:
        while self.ejecutando:
            self._procesar_eventos()
            self._actualizar_logica()
            self._dibujar()
            self.reloj.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    juego = Juego()
    juego.ejecutar()