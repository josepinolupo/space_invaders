"""Sintetizador de audio retro arcade y cargador de archivos de sonido opcionales.

Genera matemáticamente efectos de sonido y música polifónica de varias secciones
en memoria usando `pygame.mixer` y ondas básicas (senoidal, cuadrada, pulso,
triangular y sierra). Además, si existen archivos `.wav` o `.ogg` en
`assets/sonidos/`, los carga para sustituir a los sintetizados.
"""

# Importa array para empaquetar muestras de audio de 16 bits en un buffer binario
import array
# Importa math para funciones trigonométricas (seno, pi) de las formas de onda
import math
# Importa random para generar ruido blanco en explosiones
import random
# Importa Path para localizar la carpeta opcional assets/sonidos
from pathlib import Path

# Importa la librería principal de videojuegos
import pygame

# Ruta absoluta hacia la carpeta opcional donde se pueden colocar archivos .wav/.ogg
CARPETA_AUDIO = Path(__file__).parent / "assets" / "sonidos"


class GestorSonido:
    """Sintetiza efectos de sonido retro y música polifónica de varias secciones."""

    # Frecuencia estándar de muestreo en hercios (calidad CD)
    FRECUENCIA_MUESTREO = 44100

    def __init__(self) -> None:
        """Inicializa el mezclador de audio, los canales y el catálogo de sonidos."""
        # Indica si el sistema de audio se pudo inicializar correctamente
        self.activo = False
        # Indica si el usuario ha silenciado globalmente la música y efectos
        self.silenciado = False
        # Guarda el nombre de la pista musical actual ('menu', 'partida', 'jefe' o None)
        self.musica_actual: str | None = None

        try:
            # Inicializa pygame.mixer solo si no estaba ya inicializado
            if not pygame.mixer.get_init():
                pygame.mixer.init(
                    frequency=self.FRECUENCIA_MUESTREO, size=-16, channels=1, buffer=512
                )
            # Reserva 16 canales simultáneos para evitar que se corten efectos
            pygame.mixer.set_num_channels(16)
            self.activo = True
        # Si el equipo no tiene tarjeta de sonido o falla el driver, desactiva audio sin crashear
        except pygame.error:
            self.activo = False
            return

        # Reserva el canal 0 en exclusiva para la música de fondo en bucle
        self.canal_musica = pygame.mixer.Channel(0)
        # Diccionario de efectos cortos (disparos, explosiones, frutas, etc.)
        self.efectos: dict[str, pygame.mixer.Sound] = {}
        # Diccionario de pistas musicales largas
        self.musicas: dict[str, pygame.mixer.Sound] = {}
        # Sintetiza todos los sonidos y carga posibles archivos externos
        self._generar_catalogo()

    def _crear_sound_desde_muestras(self, muestras: list[float]) -> pygame.mixer.Sound:
        """Convierte una lista de floats (-1.0 a 1.0) en un `pygame.mixer.Sound`.

        Args:
            muestras: Lista de amplitudes normalizadas.

        Returns:
            Objeto de sonido listo para reproducirse con Pygame.
        """
        # Crea un array de enteros con signo de 16 bits ('h')
        buffer = array.array("h")
        for muestra in muestras:
            # Recorta al rango [-32767, 32767] para evitar saturación/distorsión
            valor = max(-32767, min(32767, int(muestra * 32767)))
            buffer.append(valor)
        # Construye el Sound directamente a partir de los bytes en memoria
        return pygame.mixer.Sound(buffer=buffer.tobytes())

    @staticmethod
    def _forma_onda(fase: float, tipo: str) -> float:
        """Calcula el valor instantáneo (-1.0 a 1.0) de una forma de onda.

        Args:
            fase: Fase angular en radianes.
            tipo: `'square'`, `'pulse25'`, `'triangle'`, `'saw'` o `'sine'`.

        Returns:
            Valor de amplitud en el instante dado.
        """
        if tipo == "square":
            # Onda cuadrada clásica: +1 en la mitad positiva del seno, -1 en la negativa
            return 1.0 if math.sin(fase) >= 0 else -1.0
        if tipo == "pulse25":
            # Onda de pulso al 25%: timbre nasal típico de consolas de 8 bits
            ciclo = (fase / (2.0 * math.pi)) % 1.0
            return 1.0 if ciclo < 0.25 else -0.6
        if tipo == "triangle":
            # Onda triangular suave, ideal para bajos chiptune
            ciclo = (fase / (2.0 * math.pi)) % 1.0
            return 4.0 * abs(ciclo - 0.5) - 1.0
        if tipo == "saw":
            # Onda diente de sierra, rica en armónicos (láseres agresivos)
            return 2.0 * ((fase / (2.0 * math.pi)) % 1.0) - 1.0
        # Por defecto, onda senoidal pura
        return math.sin(fase)

    def _sintetizar_barrido(
        self,
        freq_inicio: float,
        freq_fin: float,
        duracion: float,
        volumen: float = 0.25,
        tipo_onda: str = "square",
    ) -> pygame.mixer.Sound:
        """Genera un efecto de barrido de frecuencia (láseres, turbos, alertas)."""
        total_muestras = int(self.FRECUENCIA_MUESTREO * duracion)
        muestras: list[float] = []
        fase = 0.0

        for i in range(total_muestras):
            # Progreso normalizado de 0.0 a 1.0 a lo largo del sonido
            progreso = i / max(1, total_muestras)
            # Interpola linealmente la frecuencia desde freq_inicio hasta freq_fin
            freq = freq_inicio + (freq_fin - freq_inicio) * progreso
            # Acumula la fase según la frecuencia instantánea
            fase += (2.0 * math.pi * freq) / self.FRECUENCIA_MUESTREO
            # Envolvente de decaimiento lineal para evitar clics al final
            envolvente = 1.0 - progreso
            valor = self._forma_onda(fase, tipo_onda)
            muestras.append(valor * volumen * envolvente)

        return self._crear_sound_desde_muestras(muestras)

    def _sintetizar_explosion(
        self, duracion: float, volumen: float = 0.3, grave: bool = False
    ) -> pygame.mixer.Sound:
        """Genera una explosión mediante ruido blanco filtrado y caída exponencial."""
        total_muestras = int(self.FRECUENCIA_MUESTREO * duracion)
        muestras: list[float] = []
        ultimo_ruido = 0.0
        # Mantener la muestra varios pasos actúa como filtro paso-bajo (más grave)
        paso_filtro = 4 if grave else 2

        for i in range(total_muestras):
            progreso = i / max(1, total_muestras)
            # Decaimiento exponencial suave
            envolvente = (1.0 - progreso) ** 1.5
            if i % paso_filtro == 0:
                ultimo_ruido = random.uniform(-1.0, 1.0)
            muestras.append(ultimo_ruido * volumen * envolvente)

        return self._crear_sound_desde_muestras(muestras)

    def _sintetizar_melodia(
        self, notas: list[tuple[float, float]], volumen: float = 0.12, onda: str = "sine"
    ) -> pygame.mixer.Sound:
        """Sintetiza una secuencia monofónica de tuplas `(frecuencia_Hz, duracion_s)`."""
        muestras: list[float] = []
        for freq, duracion in notas:
            total = int(self.FRECUENCIA_MUESTREO * duracion)
            for i in range(total):
                progreso = i / max(1, total)
                t = i / self.FRECUENCIA_MUESTREO
                # Ataque rápido (evita clics) y caída progresiva de la nota
                env = min(1.0, progreso * 12.0) * (1.0 - progreso * 0.45)
                val = 0.0 if freq <= 0 else self._forma_onda(2.0 * math.pi * freq * t, onda)
                muestras.append(val * volumen * env)

        return self._crear_sound_desde_muestras(muestras)

    def _sintetizar_pista_polifonica(
        self,
        compases: list[tuple[float, float, float]],
        duracion_paso: float,
        vol_melodia: float = 0.09,
        vol_bajo: float = 0.08,
        onda_melodia: str = "pulse25",
    ) -> pygame.mixer.Sound:
        """Mezcla simultáneamente melodía principal, contrapunto/armonía y línea de bajo."""
        muestras: list[float] = []
        muestras_por_paso = int(self.FRECUENCIA_MUESTREO * duracion_paso)

        for freq_mel, freq_arm, freq_bajo in compases:
            for i in range(muestras_por_paso):
                progreso = i / max(1, muestras_por_paso)
                t = i / self.FRECUENCIA_MUESTREO

                env_mel = min(1.0, progreso * 14.0) * (1.0 - progreso * 0.35)
                env_bajo = min(1.0, progreso * 20.0) * (1.0 - progreso * 0.65)

                senal = 0.0
                if freq_mel > 0:
                    # Ligero vibrato expresivo de 5.5 Hz en la voz principal
                    vibrato = 1.0 + 0.004 * math.sin(2.0 * math.pi * 5.5 * t)
                    fase_m = 2.0 * math.pi * (freq_mel * vibrato) * t
                    senal += self._forma_onda(fase_m, onda_melodia) * vol_melodia * env_mel

                if freq_arm > 0:
                    # Armonía suave senoidal para dar cuerpo al acorde
                    fase_a = 2.0 * math.pi * freq_arm * t
                    senal += self._forma_onda(fase_a, "sine") * (vol_melodia * 0.65) * env_mel

                if freq_bajo > 0:
                    # Bajo triangular para dar pegada rítmica en graves
                    fase_b = 2.0 * math.pi * freq_bajo * t
                    senal += self._forma_onda(fase_b, "triangle") * vol_bajo * env_bajo

                muestras.append(senal)

        return self._crear_sound_desde_muestras(muestras)

    def _construir_musica_menu(self) -> pygame.mixer.Sound:
        """Compone la música ambiental del menú (estructura A - B - A - C en La menor)."""
        # Cada tupla representa: (frecuencia_melodía, frecuencia_armonía, frecuencia_bajo)
        seccion_a = [
            (440.0, 220.0, 110.0), (0.0, 261.6, 110.0), (523.3, 329.6, 110.0), (659.3, 329.6, 164.8),
            (587.3, 293.7, 87.3), (0.0, 349.2, 87.3), (523.3, 440.0, 87.3), (493.9, 349.2, 130.8),
            (392.0, 246.9, 98.0), (0.0, 293.7, 98.0), (493.9, 392.0, 98.0), (587.3, 392.0, 146.8),
            (523.3, 261.6, 130.8), (493.9, 329.6, 130.8), (440.0, 329.6, 110.0), (329.6, 220.0, 98.0),
        ]
        seccion_b = [
            (659.3, 329.6, 110.0), (784.0, 392.0, 110.0), (880.0, 440.0, 164.8), (784.0, 392.0, 110.0),
            (698.5, 349.2, 87.3), (659.3, 329.6, 87.3), (587.3, 293.7, 130.8), (523.3, 261.6, 87.3),
            (587.3, 293.7, 98.0), (659.3, 329.6, 98.0), (784.0, 392.0, 146.8), (659.3, 329.6, 98.0),
            (523.3, 261.6, 130.8), (0.0, 329.6, 130.8), (493.9, 246.9, 123.5), (392.0, 196.0, 98.0),
        ]
        seccion_c = [
            (440.0, 261.6, 87.3), (523.3, 349.2, 87.3), (659.3, 440.0, 130.8), (880.0, 440.0, 87.3),
            (784.0, 392.0, 98.0), (659.3, 329.6, 98.0), (587.3, 293.7, 146.8), (493.9, 246.9, 98.0),
            (523.3, 261.6, 130.8), (587.3, 293.7, 130.8), (659.3, 329.6, 164.8), (784.0, 392.0, 130.8),
            (659.3, 329.6, 164.8), (587.3, 293.7, 164.8), (493.9, 246.9, 123.5), (0.0, 220.0, 110.0),
        ]
        estructura_completa = seccion_a + seccion_b + seccion_a + seccion_c
        return self._sintetizar_pista_polifonica(
            estructura_completa, duracion_paso=0.23, vol_melodia=0.075, vol_bajo=0.085, onda_melodia="sine"
        )

    def _construir_musica_partida(self) -> pygame.mixer.Sound:
        """Compone la música arcade de partida (estructura A - B - C - B' de 64 pasos)."""
        tema_a = [
            (329.6, 0.0, 110.0), (0.0, 0.0, 110.0), (392.0, 0.0, 220.0), (440.0, 0.0, 110.0),
            (523.3, 261.6, 110.0), (493.9, 0.0, 110.0), (440.0, 0.0, 220.0), (392.0, 0.0, 110.0),
            (349.2, 174.6, 87.3), (0.0, 0.0, 87.3), (440.0, 0.0, 174.6), (523.3, 0.0, 87.3),
            (493.9, 246.9, 98.0), (440.0, 0.0, 98.0), (392.0, 0.0, 196.0), (329.6, 0.0, 98.0),
        ]
        tema_b = [
            (659.3, 329.6, 130.8), (587.3, 0.0, 130.8), (523.3, 261.6, 261.6), (587.3, 0.0, 130.8),
            (659.3, 329.6, 130.8), (0.0, 0.0, 130.8), (784.0, 392.0, 261.6), (659.3, 0.0, 130.8),
            (587.3, 293.7, 98.0), (523.3, 0.0, 98.0), (493.9, 246.9, 196.0), (523.3, 0.0, 98.0),
            (587.3, 293.7, 146.8), (659.3, 329.6, 146.8), (587.3, 0.0, 196.0), (493.9, 0.0, 123.5),
        ]
        puente_c = [
            (440.0, 220.0, 87.3), (523.3, 261.6, 87.3), (659.3, 329.6, 174.6), (523.3, 261.6, 87.3),
            (493.9, 246.9, 98.0), (587.3, 293.7, 98.0), (784.0, 392.0, 196.0), (587.3, 293.7, 98.0),
            (659.3, 329.6, 110.0), (784.0, 392.0, 110.0), (880.0, 440.0, 220.0), (784.0, 392.0, 110.0),
            (830.6, 415.3, 164.8), (659.3, 329.6, 164.8), (587.3, 293.7, 164.8), (493.9, 246.9, 164.8),
        ]
        variacion_final = [
            (659.3, 329.6, 110.0), (784.0, 392.0, 110.0), (880.0, 440.0, 220.0), (987.8, 493.9, 110.0),
            (880.0, 440.0, 130.8), (784.0, 392.0, 130.8), (659.3, 329.6, 261.6), (523.3, 261.6, 130.8),
            (587.3, 293.7, 146.8), (659.3, 329.6, 146.8), (523.3, 261.6, 146.8), (440.0, 220.0, 146.8),
            (493.9, 246.9, 164.8), (587.3, 293.7, 164.8), (440.0, 220.0, 110.0), (0.0, 0.0, 110.0),
        ]
        estructura_completa = tema_a + tema_b + puente_c + variacion_final
        return self._sintetizar_pista_polifonica(
            estructura_completa, duracion_paso=0.16, vol_melodia=0.075, vol_bajo=0.095, onda_melodia="pulse25"
        )

    def _construir_musica_jefe(self) -> pygame.mixer.Sound:
        """Compone el tema rápido en modo Mi frigio para oleadas de Jefe Final."""
        parte_1 = [
            (329.6, 164.8, 82.4), (349.2, 0.0, 82.4), (329.6, 164.8, 164.8), (246.9, 0.0, 82.4),
            (329.6, 164.8, 87.3), (392.0, 0.0, 87.3), (349.2, 174.6, 174.6), (329.6, 0.0, 87.3),
            (293.7, 146.8, 73.4), (329.6, 0.0, 73.4), (349.2, 174.6, 146.8), (392.0, 0.0, 73.4),
            (440.0, 220.0, 82.4), (392.0, 0.0, 82.4), (349.2, 174.6, 164.8), (329.6, 0.0, 82.4),
        ]
        parte_2 = [
            (659.3, 329.6, 82.4), (698.5, 349.2, 82.4), (659.3, 329.6, 164.8), (587.3, 293.7, 82.4),
            (523.3, 261.6, 87.3), (587.3, 293.7, 87.3), (659.3, 329.6, 174.6), (493.9, 246.9, 87.3),
            (523.3, 261.6, 98.0), (493.9, 246.9, 98.0), (440.0, 220.0, 196.0), (392.0, 196.0, 98.0),
            (349.2, 174.6, 87.3), (329.6, 164.8, 82.4), (246.9, 123.5, 82.4), (329.6, 164.8, 82.4),
        ]
        return self._sintetizar_pista_polifonica(
            parte_1 + parte_2, duracion_paso=0.135, vol_melodia=0.085, vol_bajo=0.10, onda_melodia="square"
        )

    def _generar_catalogo(self) -> None:
        """Registra todos los efectos sintetizados, las músicas y posibles archivos externos."""
        # Efectos de disparos y combates
        self.efectos["disparo_jugador"] = self._sintetizar_barrido(880, 220, 0.11, 0.22, "square")
        self.efectos["disparo_metralleta"] = self._sintetizar_barrido(1150, 340, 0.06, 0.16, "square")
        self.efectos["disparo_enemigo"] = self._sintetizar_barrido(360, 120, 0.16, 0.18, "saw")
        self.efectos["impacto_blindaje"] = self._sintetizar_barrido(240, 180, 0.08, 0.28, "square")
        self.efectos["impacto_roca"] = self._sintetizar_barrido(150, 75, 0.07, 0.18, "sine")
        self.efectos["explosion_invasor"] = self._sintetizar_explosion(0.24, 0.28, grave=False)
        self.efectos["dano_nave"] = self._sintetizar_explosion(0.45, 0.38, grave=True)
        self.efectos["escudo_bloquea"] = self._sintetizar_barrido(420, 860, 0.20, 0.25, "sine")

        # Efectos específicos para cada fruta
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

        # Efectos de entorno y menús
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

        # Pistas musicales elaboradas
        self.musicas["menu"] = self._construir_musica_menu()
        self.musicas["partida"] = self._construir_musica_partida()
        self.musicas["jefe"] = self._construir_musica_jefe()
        # Si hay archivos .wav/.ogg en assets/sonidos, sobrescriben los sintetizados
        self._cargar_archivos()

    def reproducir_efecto(self, nombre: str) -> None:
        """Reproduce una sola vez el efecto solicitado si el audio está activo."""
        if not self.activo or self.silenciado:
            return
        sonido = self.efectos.get(nombre)
        if sonido is not None:
            sonido.play()

    def reproducir_musica(self, pista: str) -> None:
        """Reproduce en bucle infinito la pista indicada si no está ya sonando."""
        if not self.activo:
            return
        if self.silenciado:
            self.canal_musica.stop()
            self.musica_actual = pista
            return
        # Evita reiniciar la música si ya se está reproduciendo esa misma pista
        if self.musica_actual == pista and self.canal_musica.get_busy():
            return

        melodia = self.musicas.get(pista)
        if melodia is not None:
            self.canal_musica.stop()
            self.canal_musica.play(melodia, loops=-1)
            self.musica_actual = pista

    def detener_musica(self) -> None:
        """Detiene la música de fondo actual y limpia el registro de pista activa."""
        if self.activo:
            self.canal_musica.stop()
            self.musica_actual = None

    def alternar_silencio(self) -> bool:
        """Alterna entre audio activo y silenciado, devolviendo el nuevo estado."""
        self.silenciado = not self.silenciado
        if self.silenciado:
            self.canal_musica.stop()
        elif self.musica_actual is not None:
            pista = self.musica_actual
            self.musica_actual = None
            self.reproducir_musica(pista)
        return self.silenciado

    def _cargar_archivos(self) -> None:
        """Sustituye sonidos sintetizados por archivos de assets/sonidos si existen."""
        # Si la carpeta opcional no existe, mantiene los sonidos sintetizados
        if not CARPETA_AUDIO.exists():
            return
        # Recorre cada archivo dentro de la carpeta assets/sonidos
        for ruta in CARPETA_AUDIO.iterdir():
            # Solo procesa archivos con extensión .wav o .ogg
            if ruta.suffix.lower() not in (".wav", ".ogg"):
                continue
            try:
                sonido = pygame.mixer.Sound(str(ruta))
            except pygame.error:
                continue
            # Si el nombre empieza por 'musica_', se registra como pista de fondo
            if ruta.stem.startswith("musica_"):
                self.musicas[ruta.stem.removeprefix("musica_")] = sonido
            # En caso contrario, se registra como efecto de sonido
            else:
                self.efectos[ruta.stem] = sonido