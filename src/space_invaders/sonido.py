import array
import math
import random

import pygame


class GestorSonido:
    """Sintetiza y reproduce efectos de sonido retro y música en bucle sin archivos externos."""

    FRECUENCIA_MUESTREO = 44100

    def __init__(self) -> None:
        self.activo = False
        self.silenciado = False
        self.musica_actual: str | None = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=self.FRECUENCIA_MUESTREO, size=-16, channels=1, buffer=512)
            pygame.mixer.set_num_channels(16)
            self.activo = True
        except pygame.error:
            self.activo = False
            return

        self.canal_musica = pygame.mixer.Channel(0)
        self.efectos: dict[str, pygame.mixer.Sound] = {}
        self.musicas: dict[str, pygame.mixer.Sound] = {}
        self._generar_catalogo()

    def _crear_sound_desde_muestras(self, muestras: list[float]) -> pygame.mixer.Sound:
        buffer = array.array("h")
        for muestra in muestras:
            valor = max(-32767, min(32767, int(muestra * 32767)))
            buffer.append(valor)
        return pygame.mixer.Sound(buffer=buffer.tobytes())

    def _sintetizar_barrido(
        self,
        freq_inicio: float,
        freq_fin: float,
        duracion: float,
        volumen: float = 0.25,
        tipo_onda: str = "square",
    ) -> pygame.mixer.Sound:
        total_muestras = int(self.FRECUENCIA_MUESTREO * duracion)
        muestras: list[float] = []
        fase = 0.0

        for i in range(total_muestras):
            progreso = i / max(1, total_muestras)
            freq = freq_inicio + (freq_fin - freq_inicio) * progreso
            fase += (2.0 * math.pi * freq) / self.FRECUENCIA_MUESTREO
            envolvente = 1.0 - progreso

            if tipo_onda == "square":
                valor = 1.0 if math.sin(fase) >= 0 else -1.0
            elif tipo_onda == "saw":
                valor = 2.0 * ((fase / (2.0 * math.pi)) % 1.0) - 1.0
            else:
                valor = math.sin(fase)

            muestras.append(valor * volumen * envolvente)

        return self._crear_sound_desde_muestras(muestras)

    def _sintetizar_explosion(
        self, duracion: float, volumen: float = 0.3, grave: bool = False
    ) -> pygame.mixer.Sound:
        total_muestras = int(self.FRECUENCIA_MUESTREO * duracion)
        muestras: list[float] = []
        ultimo_ruido = 0.0
        paso_filtro = 4 if grave else 2

        for i in range(total_muestras):
            progreso = i / max(1, total_muestras)
            envolvente = (1.0 - progreso) ** 1.5
            if i % paso_filtro == 0:
                ultimo_ruido = random.uniform(-1.0, 1.0)
            muestras.append(ultimo_ruido * volumen * envolvente)

        return self._crear_sound_desde_muestras(muestras)

    def _sintetizar_melodia(
        self, notas: list[tuple[float, float]], volumen: float = 0.12, onda: str = "sine"
    ) -> pygame.mixer.Sound:
        muestras: list[float] = []
        for freq, duracion in notas:
            total = int(self.FRECUENCIA_MUESTREO * duracion)
            for i in range(total):
                progreso = i / max(1, total)
                t = i / self.FRECUENCIA_MUESTREO
                # Suave ataque y caída por nota
                env = min(1.0, progreso * 12.0) * (1.0 - progreso * 0.45)
                if freq <= 0:
                    val = 0.0
                elif onda == "square":
                    val = 1.0 if math.sin(2.0 * math.pi * freq * t) >= 0 else -1.0
                else:
                    val = math.sin(2.0 * math.pi * freq * t)
                muestras.append(val * volumen * env)

        return self._crear_sound_desde_muestras(muestras)

    def _generar_catalogo(self) -> None:
        # Disparos y combates
        self.efectos["disparo_jugador"] = self._sintetizar_barrido(880, 220, 0.11, 0.22, "square")
        self.efectos["disparo_metralleta"] = self._sintetizar_barrido(1150, 340, 0.06, 0.16, "square")
        self.efectos["disparo_enemigo"] = self._sintetizar_barrido(360, 120, 0.16, 0.18, "saw")
        self.efectos["impacto_blindaje"] = self._sintetizar_barrido(240, 180, 0.08, 0.28, "square")
        self.efectos["impacto_roca"] = self._sintetizar_barrido(150, 75, 0.07, 0.18, "sine")
        self.efectos["explosion_invasor"] = self._sintetizar_explosion(0.24, 0.28, grave=False)
        self.efectos["dano_nave"] = self._sintetizar_explosion(0.45, 0.38, grave=True)
        self.efectos["escudo_bloquea"] = self._sintetizar_barrido(420, 860, 0.20, 0.25, "sine")

        # Frutas específicas
        self.efectos["fruta_metralleta"] = self._sintetizar_melodia(
            [(523, 0.05), (659, 0.05), (784, 0.05), (1046, 0.08)], 0.22, "square"
        )
        self.efectos["fruta_velocidad"] = self._sintetizar_barrido(300, 1200, 0.25, 0.24, "saw")
        self.efectos["fruta_invisibilidad"] = self._sintetizar_melodia(
            [(660, 0.09), (880, 0.09), (1320, 0.14)], 0.20, "sine"
        )
        self.efectos["fruta_escudo"] = self._sintetizar_melodia(
            [(440, 0.08), (554, 0.08), (659, 0.12)], 0.22, "sine"
        )
        self.efectos["fruta_triple"] = self._sintetizar_melodia(
            [(587, 0.06), (740, 0.06), (880, 0.10)], 0.22, "square"
        )
        self.efectos["fruta_bomba"] = self._sintetizar_barrido(600, 55, 0.55, 0.35, "saw")

        # Eventos de entorno y menús
        self.efectos["agujero_negro"] = self._sintetizar_barrido(95, 45, 0.65, 0.26, "sine")
        self.efectos["tienda_mejora"] = self._sintetizar_melodia(
            [(523, 0.08), (659, 0.08), (784, 0.08), (1046, 0.16)], 0.24, "sine"
        )
        self.efectos["oleada_superada"] = self._sintetizar_melodia(
            [(440, 0.1), (554, 0.1), (659, 0.1), (880, 0.22)], 0.22, "square"
        )
        self.efectos["game_over"] = self._sintetizar_melodia(
            [(392, 0.18), (349, 0.18), (311, 0.18), (261, 0.42)], 0.25, "saw"
        )

        # Música en bucle: Menú (espacial y atmosférica)
        notas_menu = [
            (220, 0.28), (261.6, 0.28), (329.6, 0.28), (392, 0.28),
            (329.6, 0.28), (261.6, 0.28), (196, 0.28), (246.9, 0.28),
            (293.7, 0.28), (349.2, 0.28), (293.7, 0.28), (246.9, 0.28),
        ]
        self.musicas["menu"] = self._sintetizar_melodia(notas_menu, 0.11, "sine")

        # Música en bucle: Partida (ritmo arcade dinámico)
        notas_partida = [
            (110, 0.16), (110, 0.16), (130.8, 0.16), (146.8, 0.16),
            (110, 0.16), (164.8, 0.16), (146.8, 0.16), (130.8, 0.16),
            (98, 0.16), (98, 0.16), (123.5, 0.16), (130.8, 0.16),
            (146.8, 0.16), (130.8, 0.16), (123.5, 0.16), (98, 0.16),
        ]
        self.musicas["partida"] = self._sintetizar_melodia(notas_partida, 0.10, "square")

    def reproducir_efecto(self, nombre: str) -> None:
        if not self.activo or self.silenciado:
            return
        sonido = self.efectos.get(nombre)
        if sonido is not None:
            sonido.play()

    def reproducir_musica(self, pista: str) -> None:
        if not self.activo:
            return
        if self.silenciado:
            self.canal_musica.stop()
            self.musica_actual = pista
            return
        if self.musica_actual == pista and self.canal_musica.get_busy():
            return

        melodia = self.musicas.get(pista)
        if melodia is not None:
            self.canal_musica.stop()
            self.canal_musica.play(melodia, loops=-1)
            self.musica_actual = pista

    def detener_musica(self) -> None:
        if self.activo:
            self.canal_musica.stop()
            self.musica_actual = None

    def alternar_silencio(self) -> bool:
        self.silenciado = not self.silenciado
        if self.silenciado:
            self.canal_musica.stop()
        elif self.musica_actual is not None:
            pista = self.musica_actual
            self.musica_actual = None
            self.reproducir_musica(pista)
        return self.silenciado