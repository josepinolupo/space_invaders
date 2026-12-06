import sys

import pygame
from config import (
    ALTO,
    ANCHO,
    COLOR_FONDO,
    COLOR_TEXTO,
    FPS,
    INTERVALO_APARICION_FRUTA_MS,
    INVASORES_INICIALES,
)
from entidades import BalaJugador, Fruta, Invasor, Nave


class Juego:
    def __init__(self) -> None:
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Space Asteroids Invaders")
        self.reloj = pygame.time.Clock()
        self.fuente = pygame.font.SysFont("consolas", 20)
        self.ejecutando = True
        self._reiniciar_partida()

    def _reiniciar_partida(self) -> None:
        self.todos_sprites = pygame.sprite.Group()
        self.balas_jugador = pygame.sprite.Group()
        self.balas_enemigas = pygame.sprite.Group()
        self.invasores = pygame.sprite.Group()
        self.frutas = pygame.sprite.Group()

        self.nave = Nave()
        self.todos_sprites.add(self.nave)

        self.nivel = 1
        self.puntos = 0
        self.vidas = 3
        self.game_over = False
        self.ultimo_disparo_ms = 0
        self.proxima_fruta_ms = pygame.time.get_ticks() + 3500
        self.mensaje_evento = ""
        self.mensaje_hasta = 0
        self._generar_oleada()

    def _mostrar_aviso(self, texto: str, duracion_ms: int = 2500) -> None:
        self.mensaje_evento = texto
        self.mensaje_hasta = pygame.time.get_ticks() + duracion_ms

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

        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_SPACE] and not self.game_over and self.nave.tiene_habilidad("metralleta"):
            self._disparar_jugador()

    def _disparar_jugador(self) -> None:
        ahora = pygame.time.get_ticks()
        es_metralleta = self.nave.tiene_habilidad("metralleta")
        es_triple = self.nave.tiene_habilidad("triple")

        cadencia_ms = 90 if es_metralleta else 220
        limite_balas = 45 if (es_metralleta and es_triple) else (25 if es_metralleta else 9)

        if ahora - self.ultimo_disparo_ms >= cadencia_ms and len(self.balas_jugador) < limite_balas:
            punta = self.nave.posicion + pygame.math.Vector2(18, 0).rotate(self.nave.angulo)
            angulos = (self.nave.angulo - 15, self.nave.angulo, self.nave.angulo + 15) if es_triple else (self.nave.angulo,)

            for ang in angulos:
                bala = BalaJugador(punta, ang)
                self.balas_jugador.add(bala)
                self.todos_sprites.add(bala)

            self.ultimo_disparo_ms = ahora

    def _gestionar_frutas(self) -> None:
        ahora = pygame.time.get_ticks()
        if ahora >= self.proxima_fruta_ms and len(self.frutas) < 3:
            fruta = Fruta()
            self.frutas.add(fruta)
            self.todos_sprites.add(fruta)
            self.proxima_fruta_ms = ahora + INTERVALO_APARICION_FRUTA_MS

        frutas_recogidas = pygame.sprite.spritecollide(self.nave, self.frutas, True)
        for fruta in frutas_recogidas:
            self.puntos += 50
            if fruta.tipo == "bomba":
                for invasor in self.invasores:
                    invasor.paralizar()
                self.balas_enemigas.empty()
                self._mostrar_aviso("¡BOMBA PEM! Invasores paralizados")
            else:
                self.nave.activar_habilidad(fruta.tipo)
                self._mostrar_aviso(f"¡Habilidad activada: {fruta.tipo.upper()}!")

    def _actualizar_logica(self) -> None:
        if self.game_over:
            return

        self.todos_sprites.update()
        self._gestionar_frutas()

        for invasor in self.invasores:
            objetivo = (
                pygame.math.Vector2(ANCHO / 2, ALTO / 2)
                if self.nave.tiene_habilidad("invisibilidad")
                else self.nave.posicion
            )
            bala_enemiga = invasor.intentar_disparar(self.nivel, objetivo)
            if bala_enemiga is not None:
                self.balas_enemigas.add(bala_enemiga)
                self.todos_sprites.add(bala_enemiga)

        impactos = pygame.sprite.groupcollide(self.balas_jugador, self.invasores, True, True)
        if impactos:
            self.puntos += sum(len(lista) for lista in impactos.values()) * 100

        if not self.nave.tiene_habilidad("invisibilidad"):
            golpe_bala = pygame.sprite.spritecollide(self.nave, self.balas_enemigas, True)
            golpe_invasor = pygame.sprite.spritecollide(self.nave, self.invasores, True)
            if golpe_bala or golpe_invasor:
                if self.nave.consumir_escudo():
                    self._mostrar_aviso("¡El escudo absorbió el impacto!")
                else:
                    self.vidas -= 1
                    self.nave.posicion = pygame.math.Vector2(ANCHO / 2, ALTO / 2)
                    self.nave.velocidad = pygame.math.Vector2(0, 0)
                    if self.vidas <= 0:
                        self.game_over = True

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

        activas = self.nave.obtener_habilidades_activas()
        if activas:
            etiquetas = " | ".join(f"{nombre}: {seg:.1f}s" for nombre, seg in activas)
            texto_poderes = self.fuente.render(etiquetas, True, (120, 255, 180))
            self.pantalla.blit(texto_poderes, (16, 42))

        if pygame.time.get_ticks() < self.mensaje_hasta:
            texto_aviso = self.fuente.render(self.mensaje_evento, True, (255, 235, 110))
            rect_aviso = texto_aviso.get_rect(center=(ANCHO // 2, ALTO - 28))
            self.pantalla.blit(texto_aviso, rect_aviso)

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