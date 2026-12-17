"""Módulo principal y orquestador del videojuego Space Asteroids Invaders.

Implementa la clase `Juego`, encargada de:
- Inicializar Pygame, la ventana, el reloj y todos los gestores (HUD, menús,
  récords, audio, fondo estelar, partículas y sacudida de cámara).
- Gestionar la máquina de estados (`INICIO`, `JUGANDO`, `PAUSA`, `TIENDA`, `GAME_OVER`).
- Ejecutar el bucle principal a FPS constantes: eventos -> lógica -> dibujado.
"""

# Importa sys para cerrar limpiamente el proceso de Python al salir del juego
import sys

# Importa la librería principal de videojuegos
import pygame
# Importa las constantes globales de ventana, color, FPS e intervalos de tiempo
from config import (
    ALTO,
    ANCHO,
    COLOR_FONDO,
    FPS,
    INTERVALO_AGUJERO_MS,
    INTERVALO_APARICION_FRUTA_MS,
)
# Importa las clases de entorno: anomalías gravitatorias y rocas de cobertura
from entorno import AgujeroNegro, Meteorito
# Importa la clase de potenciadores temporales coleccionables
from fruta import Fruta
# Importa los efectos visuales: estrellas, partículas y sacudida de pantalla
from graficos import CampoEstrellas, SacudidaPantalla, SistemaParticulas
# Importa la interfaz en pantalla (marcador, habilidades y avisos)
from hud import HUD
# Importa la función fábrica que compone cada oleada según el nivel
from invasor import crear_oleada_invasores
# Importa el gestor de menús (Inicio, Pausa, Tienda y Game Over)
from menus import GestorMenus
# Importa la clase de la nave controlada por cada jugador
from nave import Nave
# Importa la clase de los proyectiles disparados por el jugador
from proyectiles import BalaJugador
# Importa el gestor de persistencia del Top 5 en highscore.json
from records import GestorRecords
# Importa el sintetizador de efectos de sonido y música polifónica
from sonido import GestorSonido


class Juego:
    """Clase principal que coordina el ciclo de vida completo del videojuego."""

    def __init__(self) -> None:
        """Inicializa Pygame, subsistemas auxiliares y el estado inicial de menú."""
        # Inicializa todos los módulos internos de Pygame (vídeo, fuentes, eventos, etc.)
        pygame.init()
        # Crea la ventana principal con el ancho y alto definidos en config.py
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        # Establece el título visible en la barra superior de la ventana
        pygame.display.set_caption("Space Asteroids Invaders")
        # Crea un reloj para limitar y estabilizar la tasa de fotogramas por segundo
        self.reloj = pygame.time.Clock()
        # Instancia el HUD encargado de pintar puntos, nivel, vidas y avisos
        self.hud = HUD()
        # Instancia el gestor de pantallas de menú, pausa, tienda y game over
        self.menus = GestorMenus()
        # Instancia el gestor de récords y carga el Top 5 guardado en disco
        self.records = GestorRecords()
        # Instancia el sintetizador de audio y genera todos los efectos y melodías
        self.sonido = GestorSonido()
        # Instancia el fondo estelar animado con nebulosa y parallax lento
        self.fondo = CampoEstrellas()
        # Instancia el sistema de partículas para explosiones y propulsores
        self.particulas = SistemaParticulas()
        # Instancia el efecto de vibración de cámara para impactos fuertes
        self.sacudida = SacudidaPantalla()

        # Bandera booleana que mantiene activo el bucle principal
        self.ejecutando = True
        # Estado inicial de la máquina de estados del juego
        self.estado = "INICIO"
        # Submenú activo dentro de la pantalla de inicio
        self.submenu = "principal"
        # Índice de la opción actualmente seleccionada en el menú activo
        self.opcion_menu = 0
        # Número de jugadores por defecto (1 = individual, 2 = cooperativo local)
        self.num_jugadores = 1
        # Indica si la última partida superó el récord histórico número 1
        self.es_nuevo_record = False
        # Comienza reproduciendo la música ambiental del menú en bucle
        self.sonido.reproducir_musica("menu")

    def _pista_oleada_actual(self) -> str:
        """Devuelve la clave de la música correspondiente al nivel actual.

        Returns:
            `'jefe'` en oleadas múltiplo de 5; `'partida'` en el resto.
        """
        return "jefe" if self.nivel % 5 == 0 else "partida"

    def _iniciar_partida(self, num_jugadores: int) -> None:
        """Reinicia todos los grupos de sprites, contadores y genera la oleada 1.

        Args:
            num_jugadores: Cantidad de naves jugadoras (1 o 2).
        """
        # Elimina cualquier partícula residual de una partida anterior
        self.particulas.limpiar()
        # Almacena el modo de juego seleccionado
        self.num_jugadores = num_jugadores
        # Grupo maestro que contiene todos los sprites a dibujar en pantalla
        self.todos_sprites = pygame.sprite.Group()
        # Grupo específico para las naves de los jugadores
        self.naves = pygame.sprite.Group()
        # Grupo para los proyectiles disparados por los jugadores
        self.balas_jugador = pygame.sprite.Group()
        # Grupo para los proyectiles disparados por los invasores
        self.balas_enemigas = pygame.sprite.Group()
        # Grupo para todos los enemigos activos en la oleada
        self.invasores = pygame.sprite.Group()
        # Grupo para las frutas (potenciadores) presentes en el mapa
        self.frutas = pygame.sprite.Group()
        # Grupo para los meteoritos de cobertura
        self.meteoritos = pygame.sprite.Group()
        # Grupo para los agujeros negros activos
        self.agujeros = pygame.sprite.Group()

        # Lista ordenada con referencias directas a cada instancia de Nave
        self.naves_lista: list[Nave] = []
        # Diccionario que guarda el instante (ms) del último disparo de cada jugador
        self.ultimo_disparo: dict[int, int] = {}

        # Crea una Nave por cada jugador (1 o 2) y la registra en sus grupos
        for num in range(1, num_jugadores + 1):
            nave = Nave(jugador=num)
            self.naves.add(nave)
            self.todos_sprites.add(nave)
            self.naves_lista.append(nave)
            self.ultimo_disparo[num] = 0

        # Reinicia nivel, puntuación y vidas (3 en solitario, 5 compartidas en coop)
        self.nivel = 1
        self.puntos = 0
        self.vidas = 3 if num_jugadores == 1 else 5
        self.es_nuevo_record = False
        # Programa la aparición de la primera fruta en 3.5 segundos
        self.proxima_fruta_ms = pygame.time.get_ticks() + 3500
        # Programa la aparición del primer agujero negro en 7 segundos
        self.proximo_agujero_ms = pygame.time.get_ticks() + 7000
        # Cambia el estado de la máquina a partida activa
        self.estado = "JUGANDO"
        # Genera los invasores y meteoritos de la oleada 1
        self._generar_oleada()

    def _generar_oleada(self) -> None:
        """Crea los invasores del nivel actual, regenera meteoritos y ajusta la música."""
        # Solicita a la fábrica la lista de invasores adecuada para este nivel
        nuevos_invasores = crear_oleada_invasores(self.nivel)
        # Añade cada invasor al grupo lógico y al grupo maestro de dibujado
        for invasor in nuevos_invasores:
            self.invasores.add(invasor)
            self.todos_sprites.add(invasor)

        # Elimina los meteoritos sobrantes de la oleada anterior
        for meteorito in self.meteoritos:
            meteorito.kill()
        # Genera 3 meteoritos nuevos en posiciones seguras
        for _ in range(3):
            meteorito = Meteorito()
            self.meteoritos.add(meteorito)
            self.todos_sprites.add(meteorito)

        # Cambia la pista musical (normal o épica si es oleada de Jefe Final)
        self.sonido.reproducir_musica(self._pista_oleada_actual())
        # Si es múltiplo de 5, muestra un aviso especial en el HUD
        if self.nivel % 5 == 0:
            self.hud.mostrar_aviso("¡ALERTA! JEFE FINAL EN CAMINO", 3500)

    def _aplicar_mejora_tienda(self, opcion: int) -> None:
        """Aplica la mejora gratuita elegida entre oleadas y avanza al siguiente nivel.

        Args:
            opcion: `1` (+15% velocidad), `2` (+20% cadencia) o `3` (+1 vida extra).
        """
        if opcion == 1:
            for nave in self.naves_lista:
                nave.bonus_velocidad += 0.15
        elif opcion == 2:
            for nave in self.naves_lista:
                nave.bonus_cadencia += 0.20
        elif opcion == 3:
            self.vidas += 1

        # Reproduce el sonido de confirmación de mejora
        self.sonido.reproducir_efecto("tienda_mejora")
        # Incrementa el número de oleada
        self.nivel += 1
        # Genera los enemigos y meteoritos del nuevo nivel
        self._generar_oleada()
        # Reanuda la partida activa
        self.estado = "JUGANDO"

    def _procesar_eventos(self) -> None:
        """Recoge todos los eventos de Pygame (cierre, pulsaciones de tecla) y ráfagas."""
        # Recorre la cola de eventos pendientes de este fotograma
        for evento in pygame.event.get():
            # Si el usuario pulsa la X de la ventana, termina el bucle principal
            if evento.type == pygame.QUIT:
                self.ejecutando = False
            # Si se pulsa una tecla puntualmente, delega en _manejar_tecla
            elif evento.type == pygame.KEYDOWN:
                self._manejar_tecla(evento.key)

        # Permite mantener pulsado el botón de disparo si el jugador tiene metralleta
        if self.estado == "JUGANDO":
            teclas = pygame.key.get_pressed()
            for nave in self.naves_lista:
                tecla_disparo = pygame.K_SPACE if nave.jugador == 1 else pygame.K_RETURN
                if teclas[tecla_disparo] and nave.tiene_habilidad("metralleta"):
                    self._disparar_jugador(nave)

    def _ir_a_menu(self) -> None:
        """Restablece el estado al menú principal y activa la música del menú."""
        self.estado = "INICIO"
        self.submenu = "principal"
        self.opcion_menu = 0
        self.sonido.reproducir_musica("menu")

    def _manejar_tecla_menu(self, tecla: int) -> None:
        """Gestiona la navegación por teclado dentro de los submenús de inicio.

        Args:
            tecla: Código de tecla de Pygame pulsado.
        """
        # Si el submenú tiene lista navegable de opciones
        if self.submenu in ("principal", "jugar"):
            opciones = (
                self.menus.OPCIONES_PRINCIPAL
                if self.submenu == "principal"
                else self.menus.OPCIONES_JUGAR
            )
            # Subir en la lista (circular con módulo)
            if tecla in (pygame.K_UP, pygame.K_w):
                self.opcion_menu = (self.opcion_menu - 1) % len(opciones)
            # Bajar en la lista (circular con módulo)
            elif tecla in (pygame.K_DOWN, pygame.K_s):
                self.opcion_menu = (self.opcion_menu + 1) % len(opciones)
            # Confirmar la opción resaltada
            elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._elegir_opcion_menu()
            # Volver del submenú 'jugar' al menú principal
            elif tecla == pygame.K_ESCAPE and self.submenu == "jugar":
                self.submenu = "principal"
                self.opcion_menu = 0
        # En pantallas informativas (controles, info, puntuación), vuelve con ESC/ENTER/BACKSPACE
        elif tecla in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_BACKSPACE):
            self.submenu = "principal"
            self.opcion_menu = 0

    def _elegir_opcion_menu(self) -> None:
        """Ejecuta la acción asociada a la opción seleccionada en el menú actual."""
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
        """Enruta las pulsaciones de tecla según el estado actual de la aplicación.

        Args:
            tecla: Código de tecla de Pygame pulsado.
        """
        # La tecla N alterna el silencio global en cualquier pantalla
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
        """Crea uno o tres proyectiles desde la punta de la nave respetando la cadencia.

        Args:
            nave: Instancia de la nave que realiza el disparo.
        """
        ahora = pygame.time.get_ticks()
        es_metralleta = nave.tiene_habilidad("metralleta")
        es_triple = nave.tiene_habilidad("triple")

        # Cadencia base menor con metralleta, ajustada por la mejora permanente de tienda
        cadencia_base = 90 if es_metralleta else 220
        cadencia_ms = cadencia_base / nave.bonus_cadencia
        # Límite simultáneo de balas para evitar saturar la pantalla
        limite_balas = (
            45 if (es_metralleta and es_triple) else (25 if es_metralleta else 9)
        ) * self.num_jugadores

        # Comprueba si ya ha pasado el tiempo mínimo y no se supera el límite de balas
        if (
            ahora - self.ultimo_disparo[nave.jugador] >= cadencia_ms
            and len(self.balas_jugador) < limite_balas
        ):
            # Calcula la coordenada frontal de la nave donde nace la bala
            punta = nave.posicion + pygame.math.Vector2(18, 0).rotate(nave.angulo)
            # Define 3 ángulos en abanico si tiene 'triple', o solo el ángulo actual
            angulos = (
                (nave.angulo - 15, nave.angulo, nave.angulo + 15) if es_triple else (nave.angulo,)
            )

            # Crea cada proyectil y lo registra en sus grupos
            for ang in angulos:
                bala = BalaJugador(punta, ang)
                self.balas_jugador.add(bala)
                self.todos_sprites.add(bala)

            # Reproduce el sonido correspondiente al tipo de disparo
            self.sonido.reproducir_efecto(
                "disparo_metralleta" if es_metralleta else "disparo_jugador"
            )
            # Actualiza el timestamp del último disparo de este jugador
            self.ultimo_disparo[nave.jugador] = ahora

    def _gestionar_frutas(self) -> None:
        """Controla la aparición periódica de frutas y aplica su efecto al recogerlas."""
        ahora = pygame.time.get_ticks()
        # Si toca aparecer otra fruta y hay menos de 3 activas en el mapa
        if ahora >= self.proxima_fruta_ms and len(self.frutas) < 3:
            fruta = Fruta()
            self.frutas.add(fruta)
            self.todos_sprites.add(fruta)
            self.proxima_fruta_ms = ahora + INTERVALO_APARICION_FRUTA_MS

        # Detecta colisiones entre cualquier nave y las frutas (eliminando solo la fruta)
        colisiones = pygame.sprite.groupcollide(self.naves, self.frutas, False, True)
        for nave, frutas_recogidas in colisiones.items():
            for fruta in frutas_recogidas:
                # Cada fruta suma 50 puntos y reproduce su efecto sonoro propio
                self.puntos += 50
                self.sonido.reproducir_efecto(f"fruta_{fruta.tipo}")
                # La fruta 'bomba' (Limón) paraliza invasores y borra balas enemigas
                if fruta.tipo == "bomba":
                    for invasor in self.invasores:
                        invasor.paralizar()
                    self.balas_enemigas.empty()
                    self.hud.mostrar_aviso("¡BOMBA PEM! Invasores paralizados")
                # El resto activan una habilidad temporal en la nave que la recogió
                else:
                    nave.activar_habilidad(fruta.tipo)
                    self.hud.mostrar_aviso(f"¡J{nave.jugador} activó {fruta.tipo.upper()}!")

    def _gestionar_entorno(self) -> None:
        """Gestiona la aparición y física de agujeros negros y meteoritos."""
        ahora = pygame.time.get_ticks()
        # Genera un agujero negro si toca por tiempo y no hay ninguno activo
        if ahora >= self.proximo_agujero_ms and not self.agujeros:
            agujero = AgujeroNegro()
            self.agujeros.add(agujero)
            self.todos_sprites.add(agujero)
            self.proximo_agujero_ms = ahora + INTERVALO_AGUJERO_MS
            self.sonido.reproducir_efecto("agujero_negro")
            self.hud.mostrar_aviso("¡Anomalía gravitatoria detectada!")

        # Aplica atracción gravitatoria del agujero negro a naves, invasores y balas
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

        # Los meteoritos destruyen cualquier bala (propia o enemiga) que choque con ellos
        balas_j_roca = pygame.sprite.groupcollide(self.balas_jugador, self.meteoritos, True, False)
        balas_e_roca = pygame.sprite.groupcollide(self.balas_enemigas, self.meteoritos, True, False)
        if balas_j_roca or balas_e_roca:
            self.sonido.reproducir_efecto("impacto_roca")

        # Si una nave choca contra un meteorito, recibe un empuje elástico sin perder vida
        choques_meteorito = pygame.sprite.groupcollide(self.naves, self.meteoritos, False, False)
        for nave, lista_meteoritos in choques_meteorito.items():
            for meteorito in lista_meteoritos:
                empuje = nave.posicion - meteorito.posicion
                if empuje.length() > 0:
                    nave.velocidad = empuje.normalize() * 3.5

    def _nave_mas_cercana_visible(
        self, posicion: pygame.math.Vector2
    ) -> tuple[pygame.math.Vector2, bool]:
        """Encuentra la nave visible más próxima a un punto dado.

        Args:
            posicion: Coordenadas del invasor que busca objetivo.

        Returns:
            Tupla `(posicion_objetivo, todas_invisibles)`.
        """
        visibles = [n for n in self.naves_lista if not n.tiene_habilidad("invisibilidad")]
        if not visibles:
            return pygame.math.Vector2(ANCHO / 2, ALTO / 2), True
        mas_cercana = min(visibles, key=lambda n: posicion.distance_to(n.posicion))
        return mas_cercana.posicion, False

    def _actualizar_logica(self) -> None:
        """Actualiza el estado de todas las entidades, colisiones y transiciones."""
        # En el menú de inicio solo se anima el fondo estelar
        if self.estado == "INICIO":
            self.fondo.update()
        # Si no se está jugando activamente, detiene el resto de la simulación
        if self.estado != "JUGANDO":
            return

        # Actualiza efectos visuales globales (estrellas, partículas y cámara)
        self.fondo.update()
        self.particulas.update()
        self.sacudida.update()
        # Emite partículas de fuego por la cola de cada nave que esté acelerando
        for nave in self.naves_lista:
            if nave.esta_propulsando():
                cola = nave.posicion - pygame.math.Vector2(16, 0).rotate(nave.angulo)
                self.particulas.llama_propulsor(cola, nave.angulo)

        # Actualiza la física de cada grupo de sprites
        self.naves.update()
        self.balas_jugador.update()
        self.balas_enemigas.update()
        self.frutas.update()
        self.meteoritos.update()
        self.agujeros.update()

        # Ejecuta las reglas de aparición e interacción de frutas y entorno
        self._gestionar_frutas()
        self._gestionar_entorno()

        # Actualiza el comportamiento de cada invasor y recoge si alguno disparó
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

        # Reproduce una sola vez el sonido de disparo enemigo por fotograma
        if disparo_enemigo_producido:
            self.sonido.reproducir_efecto("disparo_enemigo")

        # Detecta impactos de balas del jugador sobre invasores
        impactos = pygame.sprite.groupcollide(self.balas_jugador, self.invasores, True, False)
        for lista_invasores in impactos.values():
            for invasor in lista_invasores:
                if invasor.alive():
                    if invasor.recibir_dano():
                        self.sonido.reproducir_efecto("explosion_invasor")
                        self.puntos += invasor.puntos
                        # Añade posibles crías (ej. MiniInvasor si era InvasorDivisor)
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

        # Comprueba colisiones enemigas contra cada nave que no sea invisible
        for nave in self.naves_lista:
            if nave.tiene_habilidad("invisibilidad"):
                continue
            golpe_bala = pygame.sprite.spritecollide(nave, self.balas_enemigas, True)
            golpe_invasor = pygame.sprite.spritecollide(nave, self.invasores, False)
            if golpe_bala or golpe_invasor:
                for invasor in golpe_invasor:
                    if invasor.recibir_dano():
                        invasor.kill()

                # Si la nave tiene escudo activo, absorbe el golpe sin perder vida
                if nave.consumir_escudo():
                    self.sonido.reproducir_efecto("escudo_bloquea")
                    self.hud.mostrar_aviso(f"¡Escudo de J{nave.jugador} absorbió el golpe!")
                else:
                    self.sonido.reproducir_efecto("dano_nave")
                    self.vidas -= 1
                    self.particulas.explosion(nave.posicion, (255, 120, 60), cantidad=35, velocidad=5.0)
                    nave.reaparecer_centro()
                    # Si no quedan vidas, registra récord y cambia a GAME_OVER
                    if self.vidas <= 0:
                        self.sonido.detener_musica()
                        self.sonido.reproducir_efecto("game_over")
                        modo_str = "1J" if self.num_jugadores == 1 else "2J Coop"
                        self.es_nuevo_record = self.records.registrar_puntuacion(
                            self.puntos, self.nivel, modo_str
                        )
                        self.estado = "GAME_OVER"
                        break

        # Si se eliminaron todos los invasores de la oleada, pasa a la tienda de mejoras
        if self.estado == "JUGANDO" and not self.invasores:
            self.sonido.detener_musica()
            self.sonido.reproducir_efecto("oleada_superada")
            self.estado = "TIENDA"

    def _dibujar(self) -> None:
        """Renderiza la capa correspondiente al estado actual y actualiza la pantalla."""
        if self.estado == "INICIO":
            self.fondo.dibujar(self.pantalla)
            self.menus.dibujar_inicio(
                self.pantalla, self.submenu, self.opcion_menu, self.records.records
            )
        else:
            self.fondo.dibujar(self.pantalla)
            self.particulas.dibujar(self.pantalla)
            self.todos_sprites.draw(self.pantalla)

            # Reúne todas las habilidades activas de ambas naves para mostrarlas en el HUD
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

            # Superpone el menú correspondiente si el juego está en pausa, tienda o game over
            if self.estado == "PAUSA":
                self.menus.dibujar_pausa(self.pantalla)
            elif self.estado == "TIENDA":
                self.menus.dibujar_tienda(self.pantalla, self.nivel, self.vidas)
            elif self.estado == "GAME_OVER":
                self.menus.dibujar_game_over(
                    self.pantalla, self.puntos, self.nivel, self.es_nuevo_record
                )

        # Aplica el temblor de cámara antes de volcar el fotograma a la pantalla
        self.sacudida.aplicar(self.pantalla)
        pygame.display.flip()

    def ejecutar(self) -> None:
        """Bucle principal del videojuego: eventos, lógica, renderizado y control de FPS."""
        while self.ejecutando:
            self._procesar_eventos()
            self._actualizar_logica()
            self._dibujar()
            # Mantiene la velocidad estable en 60 FPS
            self.reloj.tick(FPS)

        # Libera recursos de Pygame y finaliza el programa
        pygame.quit()
        sys.exit()


# Punto de entrada: solo ejecuta el juego si este archivo se corre directamente
if __name__ == "__main__":
    juego = Juego()
    juego.ejecutar()