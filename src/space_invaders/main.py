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
from menus import GestorMenus
from nave import Nave
from proyectiles import BalaJugador
from records import GestorRecords
from sonido import GestorSonido
from graficos import CampoEstrellas, SacudidaPantalla, SistemaParticulas


class Juego:
    def __init__(self) -> None:
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Space Asteroids Invaders")
        self.reloj = pygame.time.Clock()
        self.hud = HUD()
        self.menus = GestorMenus()
        self.records = GestorRecords()
        self.sonido = GestorSonido()
        self.fondo = CampoEstrellas()
        self.particulas = SistemaParticulas()
        self.sacudida = SacudidaPantalla()

        self.ejecutando = True
        self.estado = "INICIO"
        self.submenu = "principal"
        self.opcion_menu = 0
        self.num_jugadores = 1
        self.es_nuevo_record = False
        self.sonido.reproducir_musica("menu")

    def _pista_oleada_actual(self) -> str:
        return "jefe" if self.nivel % 5 == 0 else "partida"

    def _iniciar_partida(self, num_jugadores: int) -> None:
        self.particulas.limpiar()
        self.num_jugadores = num_jugadores
        self.todos_sprites = pygame.sprite.Group()
        self.naves = pygame.sprite.Group()
        self.balas_jugador = pygame.sprite.Group()
        self.balas_enemigas = pygame.sprite.Group()
        self.invasores = pygame.sprite.Group()
        self.frutas = pygame.sprite.Group()
        self.meteoritos = pygame.sprite.Group()
        self.agujeros = pygame.sprite.Group()

        self.naves_lista: list[Nave] = []
        self.ultimo_disparo: dict[int, int] = {}

        for num in range(1, num_jugadores + 1):
            nave = Nave(jugador=num)
            self.naves.add(nave)
            self.todos_sprites.add(nave)
            self.naves_lista.append(nave)
            self.ultimo_disparo[num] = 0

        self.nivel = 1
        self.puntos = 0
        self.vidas = 3 if num_jugadores == 1 else 5
        self.es_nuevo_record = False
        self.proxima_fruta_ms = pygame.time.get_ticks() + 3500
        self.proximo_agujero_ms = pygame.time.get_ticks() + 7000
        self.estado = "JUGANDO"
        self._generar_oleada()

    def _generar_oleada(self) -> None:
        nuevos_invasores = crear_oleada_invasores(self.nivel)
        for invasor in nuevos_invasores:
            self.invasores.add(invasor)
            self.todos_sprites.add(invasor)

        for meteorito in self.meteoritos:
            meteorito.kill()
        for _ in range(3):
            meteorito = Meteorito()
            self.meteoritos.add(meteorito)
            self.todos_sprites.add(meteorito)

        self.sonido.reproducir_musica(self._pista_oleada_actual())
        if self.nivel % 5 == 0:
            self.hud.mostrar_aviso("¡ALERTA! JEFE FINAL EN CAMINO", 3500)

    def _aplicar_mejora_tienda(self, opcion: int) -> None:
        if opcion == 1:
            for nave in self.naves_lista:
                nave.bonus_velocidad += 0.15
        elif opcion == 2:
            for nave in self.naves_lista:
                nave.bonus_cadencia += 0.20
        elif opcion == 3:
            self.vidas += 1

        self.sonido.reproducir_efecto("tienda_mejora")
        self.nivel += 1
        self._generar_oleada()
        self.estado = "JUGANDO"

    def _procesar_eventos(self) -> None:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                self._manejar_tecla(evento.key)

        if self.estado == "JUGANDO":
            teclas = pygame.key.get_pressed()
            for nave in self.naves_lista:
                tecla_disparo = pygame.K_SPACE if nave.jugador == 1 else pygame.K_RETURN
                if teclas[tecla_disparo] and nave.tiene_habilidad("metralleta"):
                    self._disparar_jugador(nave)

    def _ir_a_menu(self) -> None:
        self.estado = "INICIO"
        self.submenu = "principal"
        self.opcion_menu = 0
        self.sonido.reproducir_musica("menu")

    def _manejar_tecla_menu(self, tecla: int) -> None:
        if self.submenu in ("principal", "jugar"):
            opciones = (
                self.menus.OPCIONES_PRINCIPAL
                if self.submenu == "principal"
                else self.menus.OPCIONES_JUGAR
            )
            if tecla in (pygame.K_UP, pygame.K_w):
                self.opcion_menu = (self.opcion_menu - 1) % len(opciones)
            elif tecla in (pygame.K_DOWN, pygame.K_s):
                self.opcion_menu = (self.opcion_menu + 1) % len(opciones)
            elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._elegir_opcion_menu()
            elif tecla == pygame.K_ESCAPE and self.submenu == "jugar":
                self.submenu = "principal"
                self.opcion_menu = 0
        elif tecla in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_BACKSPACE):
            self.submenu = "principal"
            self.opcion_menu = 0

    def _elegir_opcion_menu(self) -> None:
        if self.submenu == "principal":
            if self.opcion_menu == 0:
                self.submenu = "jugar"
                self.opcion_menu = 0
            elif self.opcion_menu == 1:
                self.submenu = "controles"
            elif self.opcion_menu == 2:
                self.submenu = "info"
            elif self.opcion_menu == 3:
                self.submenu = "puntuacion"
            else:
                self.ejecutando = False
        elif self.submenu == "jugar":
            if self.opcion_menu == 0:
                self._iniciar_partida(1)
            elif self.opcion_menu == 1:
                self._iniciar_partida(2)
            else:
                self.submenu = "principal"
                self.opcion_menu = 0

    def _manejar_tecla(self, tecla: int) -> None:
        if tecla == pygame.K_n:
            silenciado = self.sonido.alternar_silencio()
            if self.estado == "JUGANDO":
                self.hud.mostrar_aviso("Sonido silenciado" if silenciado else "Sonido activado", 1500)
            return

        if self.estado == "INICIO":
            self._manejar_tecla_menu(tecla)

        elif self.estado == "JUGANDO":
            if tecla == pygame.K_p:
                self.estado = "PAUSA"
                self.sonido.detener_musica()
            elif tecla == pygame.K_SPACE:
                self._disparar_jugador(self.naves_lista[0])
            elif tecla == pygame.K_RETURN and self.num_jugadores == 2:
                self._disparar_jugador(self.naves_lista[1])

        elif self.estado == "PAUSA":
            if tecla == pygame.K_p:
                self.estado = "JUGANDO"
                self.sonido.reproducir_musica(self._pista_oleada_actual())
            elif tecla == pygame.K_ESCAPE:
                self._ir_a_menu()

        elif self.estado == "TIENDA":
            if tecla in (pygame.K_1, pygame.K_KP1):
                self._aplicar_mejora_tienda(1)
            elif tecla in (pygame.K_2, pygame.K_KP2):
                self._aplicar_mejora_tienda(2)
            elif tecla in (pygame.K_3, pygame.K_KP3):
                self._aplicar_mejora_tienda(3)

        elif self.estado == "GAME_OVER":
            if tecla == pygame.K_r:
                self._iniciar_partida(self.num_jugadores)
            elif tecla == pygame.K_m:
                self._ir_a_menu()

    def _disparar_jugador(self, nave: Nave) -> None:
        ahora = pygame.time.get_ticks()
        es_metralleta = nave.tiene_habilidad("metralleta")
        es_triple = nave.tiene_habilidad("triple")

        cadencia_base = 90 if es_metralleta else 220
        cadencia_ms = cadencia_base / nave.bonus_cadencia
        limite_balas = (
            45 if (es_metralleta and es_triple) else (25 if es_metralleta else 9)
        ) * self.num_jugadores

        if (
            ahora - self.ultimo_disparo[nave.jugador] >= cadencia_ms
            and len(self.balas_jugador) < limite_balas
        ):
            punta = nave.posicion + pygame.math.Vector2(18, 0).rotate(nave.angulo)
            angulos = (
                (nave.angulo - 15, nave.angulo, nave.angulo + 15) if es_triple else (nave.angulo,)
            )

            for ang in angulos:
                bala = BalaJugador(punta, ang)
                self.balas_jugador.add(bala)
                self.todos_sprites.add(bala)

            self.sonido.reproducir_efecto(
                "disparo_metralleta" if es_metralleta else "disparo_jugador"
            )
            self.ultimo_disparo[nave.jugador] = ahora

    def _gestionar_frutas(self) -> None:
        ahora = pygame.time.get_ticks()
        if ahora >= self.proxima_fruta_ms and len(self.frutas) < 3:
            fruta = Fruta()
            self.frutas.add(fruta)
            self.todos_sprites.add(fruta)
            self.proxima_fruta_ms = ahora + INTERVALO_APARICION_FRUTA_MS

        colisiones = pygame.sprite.groupcollide(self.naves, self.frutas, False, True)
        for nave, frutas_recogidas in colisiones.items():
            for fruta in frutas_recogidas:
                self.puntos += 50
                self.sonido.reproducir_efecto(f"fruta_{fruta.tipo}")
                if fruta.tipo == "bomba":
                    for invasor in self.invasores:
                        invasor.paralizar()
                    self.balas_enemigas.empty()
                    self.hud.mostrar_aviso("¡BOMBA PEM! Invasores paralizados")
                else:
                    nave.activar_habilidad(fruta.tipo)
                    self.hud.mostrar_aviso(f"¡J{nave.jugador} activó {fruta.tipo.upper()}!")

    def _gestionar_entorno(self) -> None:
        ahora = pygame.time.get_ticks()
        if ahora >= self.proximo_agujero_ms and not self.agujeros:
            agujero = AgujeroNegro()
            self.agujeros.add(agujero)
            self.todos_sprites.add(agujero)
            self.proximo_agujero_ms = ahora + INTERVALO_AGUJERO_MS
            self.sonido.reproducir_efecto("agujero_negro")
            self.hud.mostrar_aviso("¡Anomalía gravitatoria detectada!")

        for agujero in self.agujeros:
            for nave in self.naves_lista:
                agujero.aplicar_gravedad(nave, factor=1.1)
            for invasor in self.invasores:
                if not invasor.esta_paralizado():
                    agujero.aplicar_gravedad(invasor, factor=0.6)
            for bala in self.balas_jugador:
                agujero.aplicar_gravedad(bala, factor=1.4)
            for bala in self.balas_enemigas:
                agujero.aplicar_gravedad(bala, factor=1.4)

        balas_j_roca = pygame.sprite.groupcollide(self.balas_jugador, self.meteoritos, True, False)
        balas_e_roca = pygame.sprite.groupcollide(self.balas_enemigas, self.meteoritos, True, False)
        if balas_j_roca or balas_e_roca:
            self.sonido.reproducir_efecto("impacto_roca")

        choques_meteorito = pygame.sprite.groupcollide(self.naves, self.meteoritos, False, False)
        for nave, lista_meteoritos in choques_meteorito.items():
            for meteorito in lista_meteoritos:
                empuje = nave.posicion - meteorito.posicion
                if empuje.length() > 0:
                    nave.velocidad = empuje.normalize() * 3.5

    def _nave_mas_cercana_visible(
        self, posicion: pygame.math.Vector2
    ) -> tuple[pygame.math.Vector2, bool]:
        visibles = [n for n in self.naves_lista if not n.tiene_habilidad("invisibilidad")]
        if not visibles:
            return pygame.math.Vector2(ANCHO / 2, ALTO / 2), True
        mas_cercana = min(visibles, key=lambda n: posicion.distance_to(n.posicion))
        return mas_cercana.posicion, False

    def _actualizar_logica(self) -> None:
        if self.estado == "INICIO":          # <-- NUEVO
            self.fondo.update()              # <-- NUEVO
        if self.estado != "JUGANDO":
            return
        
        self.fondo.update()
        self.particulas.update()
        self.sacudida.update()
        for nave in self.naves_lista:
            if nave.esta_propulsando():
                cola = nave.posicion - pygame.math.Vector2(16, 0).rotate(nave.angulo)
                self.particulas.llama_propulsor(cola, nave.angulo)
        self.naves.update()
        self.balas_jugador.update()
        self.balas_enemigas.update()
        self.frutas.update()
        self.meteoritos.update()
        self.agujeros.update()

        self._gestionar_frutas()
        self._gestionar_entorno()

        disparo_enemigo_producido = False
        for invasor in self.invasores:
            objetivo, todas_invisibles = self._nave_mas_cercana_visible(invasor.posicion)
            invasor.actualizar_comportamiento(objetivo, todas_invisibles)
            nuevas_balas = invasor.intentar_disparar(self.nivel, objetivo, todas_invisibles)
            if nuevas_balas:
                disparo_enemigo_producido = True
                for bala in nuevas_balas:
                    self.balas_enemigas.add(bala)
                    self.todos_sprites.add(bala)

        if disparo_enemigo_producido:
            self.sonido.reproducir_efecto("disparo_enemigo")

        impactos = pygame.sprite.groupcollide(self.balas_jugador, self.invasores, True, False)
        for lista_invasores in impactos.values():
            for invasor in lista_invasores:
                if invasor.alive():
                    if invasor.recibir_dano():
                        self.sonido.reproducir_efecto("explosion_invasor")
                        self.puntos += invasor.puntos
                        for hijo in invasor.al_morir(self.nivel):
                            self.invasores.add(hijo)
                            self.todos_sprites.add(hijo)
                            es_jefe = invasor.puntos >= 1500
                            self.particulas.explosion(
                            invasor.posicion,
                            invasor.color_base,
                            cantidad=60 if es_jefe else 18,
                            velocidad=6.0 if es_jefe else 3.5,
                            )
                            if es_jefe:
                                self.sacudida.iniciar(10, 24) 
                        invasor.kill()
                    else:
                        self.sonido.reproducir_efecto("impacto_blindaje")

        for nave in self.naves_lista:
            if nave.tiene_habilidad("invisibilidad"):
                continue
            golpe_bala = pygame.sprite.spritecollide(nave, self.balas_enemigas, True)
            golpe_invasor = pygame.sprite.spritecollide(nave, self.invasores, False)
            if golpe_bala or golpe_invasor:
                for invasor in golpe_invasor:
                    if invasor.recibir_dano():
                        invasor.kill()

                if nave.consumir_escudo():
                    self.sonido.reproducir_efecto("escudo_bloquea")
                    self.hud.mostrar_aviso(f"¡Escudo de J{nave.jugador} absorbió el golpe!")
                else:
                    self.sonido.reproducir_efecto("dano_nave")
                    self.vidas -= 1
                    self.particulas.explosion(nave.posicion, (255, 120, 60), cantidad=35, velocidad=5.0)
                    nave.reaparecer_centro()
                    if self.vidas <= 0:
                        self.sonido.detener_musica()
                        self.sonido.reproducir_efecto("game_over")
                        modo_str = "1J" if self.num_jugadores == 1 else "2J Coop"
                        self.es_nuevo_record = self.records.registrar_puntuacion(
                            self.puntos, self.nivel, modo_str
                        )
                        self.estado = "GAME_OVER"
                        break

        if self.estado == "JUGANDO" and not self.invasores:
            self.sonido.detener_musica()
            self.sonido.reproducir_efecto("oleada_superada")
            self.estado = "TIENDA"

    def _dibujar(self) -> None:
        if self.estado == "INICIO":
            self.fondo.dibujar(self.pantalla)
            self.menus.dibujar_inicio(
                self.pantalla, self.submenu, self.opcion_menu, self.records.records
            )
            
        else:
            self.fondo.dibujar(self.pantalla)
            self.particulas.dibujar(self.pantalla)
            self.todos_sprites.draw(self.pantalla)

            habilidades = []
            for nave in self.naves_lista:
                habilidades.extend(nave.obtener_habilidades_activas())

            self.hud.dibujar(
                self.pantalla,
                self.puntos,
                self.nivel,
                self.vidas,
                habilidades,
                self.sonido.silenciado,
            )

            if self.estado == "PAUSA":
                self.menus.dibujar_pausa(self.pantalla)
            elif self.estado == "TIENDA":
                self.menus.dibujar_tienda(self.pantalla, self.nivel, self.vidas)
            elif self.estado == "GAME_OVER":
                self.menus.dibujar_game_over(
                    self.pantalla, self.puntos, self.nivel, self.es_nuevo_record
                )
        self.sacudida.aplicar(self.pantalla)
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