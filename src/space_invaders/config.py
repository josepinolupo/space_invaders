"""Configuración global de constantes del videojuego Space Asteroids Invaders.

Centraliza dimensiones de pantalla, tasa de refresco, paleta de colores RGB,
parámetros físicos, velocidades y duraciones de habilidades temporales para
facilitar el ajuste del balance sin modificar la lógica de las clases.
"""

# --- Dimensiones de la ventana y tasa de fotogramas ---
# Ancho total de la ventana del juego en píxeles
ANCHO = 800
# Alto total de la ventana del juego en píxeles
ALTO = 600
# Límite de fotogramas por segundo (cuadros de animación por segundo)
FPS = 60

# --- Paleta de colores base (formato RGB: Rojo, Verde, Azul de 0 a 255) ---
# Color azul oscuro espacial del fondo de la pantalla
COLOR_FONDO = (10, 10, 25)
# Color verde brillante por defecto para la nave del Jugador 1
COLOR_NAVE = (50, 220, 100)
# Color amarillo claro para los proyectiles disparados por los jugadores
COLOR_BALA_JUGADOR = (255, 230, 80)
# Color rojo claro para los proyectiles disparados por los enemigos
COLOR_BALA_ENEMIGA = (255, 90, 90)
# Color blanco suave para el texto de la interfaz (HUD y menús)
COLOR_TEXTO = (240, 240, 240)

# --- Colores de cada subclase de invasor ---
# Color magenta para el invasor estándar
COLOR_INVASOR = (210, 70, 220)
# Color naranja intenso para el invasor Kamikaze (perseguidor)
COLOR_INVASOR_KAMIKAZE = (255, 130, 40)
# Color gris metálico para el invasor Tanque (3 puntos de vida)
COLOR_INVASOR_TANQUE = (130, 145, 165)
# Color verde neón para el invasor Divisor y sus crías MiniInvasor
COLOR_INVASOR_DIVISOR = (70, 235, 150)
# Color rojo carmesí para el Jefe Final (cada 5 niveles)
COLOR_INVASOR_JEFE = (225, 45, 65)
# Color azul eléctrico que adoptan los invasores cuando están paralizados
COLOR_INVASOR_PARALIZADO = (90, 180, 255)

# --- Colores de frutas (potenciadores temporales) ---
# Rojo cereza para la fruta de Metralleta (ráfagas rápidas)
COLOR_FRUTA_METRALLETA = (255, 60, 80)
# Amarillo plátano para la fruta de Velocidad (movimiento extra)
COLOR_FRUTA_VELOCIDAD = (255, 220, 40)
# Cian arándano para la fruta de Invisibilidad (inmunidad temporal)
COLOR_FRUTA_INVISIBILIDAD = (70, 220, 255)
# Verde sandía para la fruta de Escudo (absorbe 1 golpe)
COLOR_FRUTA_ESCUDO = (60, 210, 110)
# Morado uva para la fruta de Disparo Triple (abanico de 3 balas)
COLOR_FRUTA_TRIPLE = (170, 80, 255)
# Amarillo lima brillante para la fruta de Bomba PEM (paraliza enemigos)
COLOR_FRUTA_BOMBA = (245, 255, 70)

# --- Colores y física de elementos de entorno ---
# Color marrón grisáceo del relleno de los meteoritos
COLOR_METEORITO = (105, 95, 88)
# Color más claro para el borde poligonal de los meteoritos
COLOR_METEORITO_BORDE = (155, 142, 132)
# Color casi negro del núcleo central del agujero negro
COLOR_AGUJERO_NUCLEO = (5, 5, 12)
# Color violeta brillante del anillo exterior (disco de acreción)
COLOR_AGUJERO_HALO = (140, 70, 255)

# Radio en píxeles dentro del cual el agujero negro ejerce atracción
RADIO_ATRACCION_AGUJERO = 210
# Fuerza base de aceleración hacia el centro del agujero negro
FUERZA_GRAVEDAD_AGUJERO = 0.28
# Duración activa de cada agujero negro en milisegundos (9 segundos)
DURACION_AGUJERO_MS = 9000
# Tiempo de espera entre la aparición de un agujero negro y el siguiente (16 segundos)
INTERVALO_AGUJERO_MS = 16000

# --- Física de la nave (estilo Asteroids / movimiento directo) ---
# Velocidad de giro (reservada para físicas clásicas tipo Asteroids)
VELOCIDAD_GIRO = 4.5
# Aceleración lineal (reservada para físicas con inercia)
ACELERACION_NAVE = 0.25
# Factor de fricción por fotograma (reservado para físicas con inercia)
FRICCION_NAVE = 0.985
# Velocidad máxima permitida (reservada para físicas con inercia)
VELOCIDAD_MAX_NAVE = 7.0
# Velocidad de desplazamiento directo de la nave en píxeles por fotograma
VELOCIDAD_NAVE = 4.0

# --- Velocidades de proyectiles ---
# Rapidez en píxeles por fotograma de las balas del jugador
VELOCIDAD_BALA_JUGADOR = 10.0
# Rapidez en píxeles por fotograma de las balas enemigas
VELOCIDAD_BALA_ENEMIGA = 4.5

# --- Progresión de oleadas ---
# Velocidad base inicial de los invasores en el nivel 1
VELOCIDAD_INVASOR_BASE = 1.6
# Cantidad inicial de invasores en la primera oleada
INVASORES_INICIALES = 4

# --- Duraciones e intervalos de habilidades temporales (en milisegundos) ---
# Duración estándar de frutas como Metralleta, Velocidad, Invisibilidad y Triple (7 s)
DURACION_HABILIDAD_MS = 7000
# Duración extendida de la fruta Escudo (12 s)
DURACION_ESCUDO_MS = 12000
# Tiempo que permanecen paralizados los invasores tras una Bomba PEM (3.5 s)
DURACION_PARALISIS_MS = 3500
# Intervalo de espera entre la aparición de nuevas frutas (8 s)
INTERVALO_APARICION_FRUTA_MS = 8000