import sys

import pygame
from config import (
    ALTO,
    ANCHO,
    COLOR_FONDO,
    FPS,
    INTERVALO_AGUJERO_MS,
    INTERVALO_APARICION_FRUTA_MS,
)
from entorno import AgujeroNegro, Meteorito
from fruta import Fruta
from hud import HUD
from invasor import crear_oleada_invasores
from nave import Nave
from proyectiles import BalaJugador


class Juego:
    def __init__(self) -> None:
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Space Asteroids Invaders")
        self.reloj = pygame.time.Clock()
        self.hud = HUD()
        self.ejecutando = True
        self._reiniciar_partida()

    def _reiniciar_partida(self) -> None:
        self.todos_sprites = pygame.sprite.Group()
        self.balas_jugador = pygame.sprite.Group()
        self.balas_enemigas = pygame.sprite.Group()
        self.invasores = pygame.sprite.Group()
        self.frutas = pygame.sprite.Group()
        self.meteoritos = pygame.sprite.Group()
        self.agujeros = pygame.sprite.Group()

        self.nave = Nave()
        self.todos_sprites.add(self.nave)

        self.nivel = 1
        self.puntos = 0
        self.vidas = 3
        self.game_over = False
        self.ultimo_disparo_ms = 0
        self.proxima_fruta_ms = pygame.time.get_ticks() + 3500
        self.proximo_agujero_ms = pygame.time.get_ticks() + 7000
        self._generar_oleada()

    def _generar_oleada(self) -> None:
        nuevos_invasores = crear_oleada_invasores(self.nivel)
        for invasor in nuevos_invasores:
            self.invasores.add(invasor)
            self.todos_sprites.add(invasor)

        # Regenerar 3 meteoritos de cobertura al iniciar cada oleada
        for meteorito in self.meteoritos:
            meteorito.kill()
        for _ in range(3):
            meteorito = Meteorito()
            self.meteoritos.add(meteorito)
            self.todos_sprites.add(meteorito)

        if self.nivel % 5 == 0:
            self.hud.mostrar_aviso("¡ALERTA! JEFE FINAL EN CAMINO", 3500)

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
            angulos = (
                (self.nave.angulo - 15, self.nave.angulo, self.nave.angulo + 15)
                if es_triple
                else (self.nave.angulo,)
            )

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
                self.hud.mostrar_aviso("¡BOMBA PEM! Invasores paralizados")
            else:
                self.nave.activar_habilidad(fruta.tipo)
                self.hud.mostrar_aviso(f"¡Habilidad activada: {fruta.tipo.upper()}!")

    def _gestionar_entorno(self) -> None:
        ahora = pygame.time.get_ticks()
        if ahora >= self.proximo_agujero_ms and not self.agujeros:
            agujero = AgujeroNegro()
            self.agujeros.add(agujero)
            self.todos_sprites.add(agujero)
            self.proximo_agujero_ms = ahora + INTERVALO_AGUJERO_MS
            self.hud.mostrar_aviso("¡Anomalía gravitatoria detectada!")

        # Aplicar atracción gravitatoria del agujero negro activo
        for agujero in self.agujeros:
            agujero.aplicar_gravedad(self.nave, factor=1.1)
            for invasor in self.invasores:
                if not invasor.esta_paralizado():
                    agujero.aplicar_gravedad(invasor, factor=0.6)
            for bala in self.balas_jugador:
                agujero.aplicar_gravedad(bala, factor=1.4)
            for bala in self.balas_enemigas:
                agujero.aplicar_gravedad(bala, factor=1.4)

        # Los meteoritos bloquean tanto balas del jugador como enemigas
        pygame.sprite.groupcollide(self.balas_jugador, self.meteoritos, True, False)
        pygame.sprite.groupcollide(self.balas_enemigas, self.meteoritos, True, False)

        # Rebote físico suave si la nave choca contra un meteorito
        choques_meteorito = pygame.sprite.spritecollide(self.nave, self.meteoritos, False)
        for meteorito in choques_meteorito:
            empuje = self.nave.posicion - meteorito.posicion
            if empuje.length() > 0:
                self.nave.velocidad = empuje.normalize() * 3.5

    def _actualizar_logica(self) -> None:
        if self.game_over:
            return

        self.nave.update()
        self.balas_jugador.update()
        self.balas_enemigas.update()
        self.frutas.update()
        self.meteoritos.update()
        self.agujeros.update()

        self._gestionar_frutas()
        self._gestionar_entorno()

        nave_invisible = self.nave.tiene_habilidad("invisibilidad")

        for invasor in self.invasores:
            invasor.actualizar_comportamiento(self.nave.posicion, nave_invisible)
            nuevas_balas = invasor.intentar_disparar(
                self.nivel, self.nave.posicion, nave_invisible
            )
            for bala in nuevas_balas:
                self.balas_enemigas.add(bala)
                self.todos_sprites.add(bala)

        impactos = pygame.sprite.groupcollide(self.balas_jugador, self.invasores, True, False)
        for lista_invasores in impactos.values():
            for invasor in lista_invasores:
                if invasor.alive() and invasor.recibir_dano():
                    self.puntos += invasor.puntos
                    for hijo in invasor.al_morir(self.nivel):
                        self.invasores.add(hijo)
                        self.todos_sprites.add(hijo)
                    invasor.kill()

        if not nave_invisible:
            golpe_bala = pygame.sprite.spritecollide(self.nave, self.balas_enemigas, True)
            golpe_invasor = pygame.sprite.spritecollide(self.nave, self.invasores, False)
            if golpe_bala or golpe_invasor:
                for invasor in golpe_invasor:
                    if invasor.recibir_dano():
                        invasor.kill()

                if self.nave.consumir_escudo():
                    self.hud.mostrar_aviso("¡El escudo absorbió el impacto!")
                else:
                    self.vidas -= 1
                    self.nave.posicion = pygame.math.Vector2(ANCHO / 2, ALTO / 2)
                    self.nave.velocidad = pygame.math.Vector2(0, 0)
                    if self.vidas <= 0:
                        self.game_over = True

        if not self.invasores:
            self.nivel += 1
            self._generar_oleada()

    def _dibujar(self) -> None:
        self.pantalla.fill(COLOR_FONDO)
        self.todos_sprites.draw(self.pantalla)
        self.hud.dibujar(
            self.pantalla,
            self.puntos,
            self.nivel,
            self.vidas,
            self.nave.obtener_habilidades_activas(),
            self.game_over,
        )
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