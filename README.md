# Space Asteroids Invaders

Videojuego arcade desarrollado en **Python** con **Pygame** aplicando principios de **Programación Orientada a Objetos (POO)**. Combina la física vectorial en 360° e inercia espacial de *Asteroids* con oleadas progresivas de enemigos, jefes finales, potenciadores temporales y modo cooperativo local para dos jugadores.

---

## Tabla de Contenidos

1. [Requisitos e Instalación](#requisitos-e-instalación)
2. [Controles y Mecánicas de Juego](#controles-y-mecánicas-de-juego)
3. [Arquitectura del Proyecto](#arquitectura-del-proyecto)
4. [Documentación Técnica Detallada (Módulos, Clases y Funciones)](#documentación-técnica-detallada-módulos-clases-y-funciones)
5. [Flujo de Trabajo con Git](#flujo-de-trabajo-con-git)

---

## Requisitos e Instalación

El proyecto utiliza **Python 3.13** y el gestor de entornos y dependencias **`uv`** para garantizar un entorno reproducible.

### Clonar y reconstruir el entorno

```bash
git clone https://github.com/TU_USUARIO/space_invaders.git
cd space_invaders
uv sync
```

### Ejecutar el videojuego

```bash
uv run python src/space_invaders/main.py
```

### Verificar calidad y estilo del código (Ruff)

```bash
uv run ruff check src/
```

---

## Controles y Mecánicas de Juego

### Modos de juego (Pantalla de Inicio)
* **Tecla `1`**: Inicia una partida individual (3 vidas iniciales).
* **Tecla `2`**: Inicia una partida cooperativa local para 2 jugadores en el mismo teclado (5 vidas compartidas).

### Controles en partida

| Acción | Jugador 1 (Nave Verde) | Jugador 2 (Nave Azul Cian) |
| :--- | :--- | :--- |
| **Girar izquierda / derecha** | `A` / `D` o `Flecha Izq` / `Flecha Der` | `J` / `L` |
| **Propulsión (acelerar)** | `W` o `Flecha Arriba` | `I` |
| **Disparar** | `Espacio` | `Enter` |
| **Pausar / Reanudar** | `P` (desde pausa, `ESC` vuelve al menú) | `P` |

### Potenciadores (Frutas)
Aparecen aleatoriamente en el mapa y expiran a los 10 segundos si no se recogen:
* **Cereza (Metralleta)**: Permite mantener pulsada la tecla de disparo para emitir ráfagas rápidas durante 7 segundos.
* **Plátano (Velocidad)**: Incrementa un 60% la aceleración y velocidad máxima, y un 25% la velocidad de giro durante 7 segundos.
* **Arándano (Invisibilidad)**: Vuelve la nave semitransparente e inmune a impactos; los enemigos dejan de apuntarle durante 7 segundos.
* **Sandía (Escudo)**: Genera un campo de fuerza circular alrededor de la nave que absorbe el siguiente impacto enemigo (dura hasta 12 segundos).
* **Uvas (Disparo Triple)**: Dispara tres proyectiles simultáneos en abanico (`-15°`, `0°`, `+15°`) durante 7 segundos.
* **Limón (Bomba PEM)**: Efecto instantáneo que elimina las balas enemigas en pantalla y paraliza a todos los invasores durante 3,5 segundos.

---

## Arquitectura del Proyecto

El código fuente se encuentra encapsulado bajo `src/space_invaders/` y dividido en módulos pequeños con responsabilidad única para facilitar el mantenimiento y el desarrollo colaborativo sin conflictos:

```text
space_invaders/
├── .gitignore              # Exclusiones de Git (.venv, cachés y highscore.json)
├── pyproject.toml          # Metadatos y dependencias del proyecto (pygame, ruff, pytest)
├── uv.lock                 # Versiones exactas bloqueadas por uv
├── comprobar_entorno.py    # Script de verificación del entorno virtual e intérprete
├── highscore.json          # Persistencia local del Top 5 de puntuaciones (generado al jugar)
└── src/
    └── space_invaders/
        ├── __init__.py
        ├── config.py       # Constantes globales, colores, físicas y tiempos
        ├── utils.py        # Funciones matemáticas y espaciales auxiliares
        ├── nave.py         # Entidad del jugador (física 360°, controles, mejoras y poderes)
        ├── proyectiles.py  # Entidades de disparo (jugador y enemigos)
        ├── invasor.py      # Jerarquía de enemigos (herencia y polimorfismo) y fábrica de oleadas
        ├── fruta.py        # Entidad de potenciadores coleccionables
        ├── entorno.py      # Obstáculos y anomalías físicas (Meteorito y AgujeroNegro)
        ├── hud.py          # Interfaz superpuesta durante la partida activa
        ├── menus.py        # Pantallas de Inicio, Pausa, Tienda entre oleadas y Game Over
        ├── records.py      # Lectura y escritura persistente del Top 5 en JSON
        └── main.py         # Clase orquestadora Juego, máquina de estados y bucle principal
```

---

## Documentación Técnica Detallada (Módulos, Clases y Funciones)

### 1. `config.py`
Centraliza todos los parámetros ajustables del juego para evitar "números mágicos" dispersos en el código:
* **Ventana y rendimiento**: `ANCHO` (800), `ALTO` (600), `FPS` (60).
* **Paleta RGB**: Constantes `COLOR_*` para fondo, naves, proyectiles, cada subclase de invasor, cada tipo de fruta y elementos del entorno.
* **Física y equilibrio**: Velocidades de giro, aceleración, fricción espacial (`FRICCION_NAVE`), velocidades de balas, parámetros gravitatorios del agujero negro y duraciones en milisegundos (`DURACION_HABILIDAD_MS`, `DURACION_ESCUDO_MS`, `DURACION_PARALISIS_MS`).

---

### 2. `utils.py`
* **`envolver_pantalla(posicion: pygame.math.Vector2) -> None`**: Aplica aritmética modular (`%= ANCHO` y `%= ALTO`) sobre un vector de posición para implementar el efecto *wrap-around* clásico de *Asteroids*, haciendo que cualquier objeto que cruce un borde reaparezca por el lado opuesto.

---

### 3. `nave.py`
* **Clase `Nave(pygame.sprite.Sprite)`**: Representa la nave controlada por cada jugador.
  * `__init__(jugador: int = 1)`: Construye el sprite poligonal (verde para J1, azul cian para J2), inicializa su posición desplazada del centro, sus vectores de velocidad/ángulo, sus multiplicadores permanentes de tienda (`bonus_velocidad`, `bonus_cadencia`) y su diccionario de temporizadores de habilidades (`habilidades_hasta`).
  * `reaparecer_centro() -> None`: Restablece la nave a su posición inicial con velocidad nula tras perder una vida.
  * `activar_habilidad(tipo: str) -> None`: Registra el instante de expiración (`pygame.time.get_ticks() + duracion`) para la habilidad recogida.
  * `consumir_escudo() -> bool`: Si el escudo está activo, lo desactiva y devuelve `True` para evitar la pérdida de una vida.
  * `tiene_habilidad(tipo: str) -> bool`: Comprueba si el reloj actual sigue por debajo del límite de tiempo de la habilidad consultada.
  * `obtener_habilidades_activas() -> list[tuple[str, float]]`: Devuelve una lista con el nombre etiquetado y los segundos restantes de cada poder activo para mostrarlos en el HUD.
  * `_leer_controles(teclas) -> tuple[bool, bool, bool]`: Abstrae la lectura del teclado según si la instancia pertenece al Jugador 1 (`WASD`/Flechas) o al Jugador 2 (`IJKL`).
  * `update() -> None`: Calcula la rotación, aplica el vector de empuje en la dirección del ángulo, limita la velocidad máxima, aplica rozamiento espacial, envuelve la posición en pantalla, rota el sprite y dibuja la transparencia de invisibilidad o el aura circular del escudo.

---

### 4. `proyectiles.py`
* **Clase `BalaJugador(pygame.sprite.Sprite)`**:
  * `__init__(posicion, angulo)`: Crea un proyectil circular amarillo que avanza en línea recta según el ángulo de disparo de la nave.
  * `update() -> None`: Desplaza el proyectil aplicando `envolver_pantalla` y lo destruye (`self.kill()`) tras agotar su `tiempo_vida` (65 fotogramas).
* **Clase `BalaEnemiga(pygame.sprite.Sprite)`**:
  * `__init__(posicion, objetivo)`: Calcula el vector unitario normalizado desde el invasor hacia la posición del objetivo (`objetivo - posicion`) y crea un proyectil rojo en esa trayectoria.
  * `update() -> None`: Actualiza su posición con envoltura de bordes y se autodestruye tras 140 fotogramas.

---

### 5. `invasor.py`
Implementa una jerarquía completa de enemigos mediante **herencia y polimorfismo**:
* **Clase base `Invasor(pygame.sprite.Sprite)`**:
  * `__init__(...)`: Genera los sprites en estado normal y paralizado, configura su vida, puntuación y velocidad escalada según el nivel, y lo posiciona aleatoriamente en uno de los cuatro bordes de la pantalla (`_generar_posicion_borde`).
  * `paralizar() -> None` y `esta_paralizado() -> bool`: Gestionan el estado de aturdimiento causado por la bomba PEM.
  * `recibir_dano(cantidad: int = 1) -> bool`: Resta puntos de vida. Si el enemigo sobrevive, oscurece dinámicamente su sprite como indicador visual de daño y devuelve `False`; si su vida llega a 0, devuelve `True`.
  * `al_morir(nivel: int) -> list[Invasor]`: Método polimórfico que devuelve una lista de nuevas entidades generadas al ser destruido (vacía por defecto).
  * `actualizar_comportamiento(posicion_nave, nave_invisible) -> None`: Mueve el invasor y actualiza su apariencia según si está paralizado o activo.
  * `intentar_disparar(nivel, posicion_nave, nave_invisible) -> list[BalaEnemiga]`: Evalúa una probabilidad creciente con el nivel para disparar hacia el jugador (o hacia un punto aleatorio si el jugador es invisible).
* **Subclase `InvasorKamikaze(Invasor)`**: Sobrescribe `actualizar_comportamiento` para interpolar suavemente su vector de velocidad (`lerp`) hacia la nave del jugador, y sobrescribe `intentar_disparar` para no emitir proyectiles.
* **Subclase `InvasorTanque(Invasor)`**: Enemigo de mayor tamaño y menor velocidad con `vida=3` y recompensa de `300` puntos.
* **Subclase `InvasorDivisor(Invasor)`**: Sobrescribe `al_morir` para instanciar y devolver dos objetos **`MiniInvasor`** (pequeños, muy rápidos y sin capacidad de disparo) en su última posición conocida.
* **Subclase `JefeFinal(Invasor)`**: Aparece en niveles múltiplos de 5 con gran resistencia (`15 + nivel` puntos de vida) y sobrescribe `intentar_disparar` para lanzar ráfagas simultáneas de 3 balas en abanico (`-20°`, `0°`, `+20°`).
* **Función `crear_oleada_invasores(nivel: int) -> list[Invasor]`**: Función fábrica que compone la lista de enemigos de cada oleada combinando clases según la progresión del nivel.

---

### 6. `fruta.py`
* **Clase `Fruta(pygame.sprite.Sprite)`**:
  * `__init__()`: Selecciona aleatoriamente un tipo de entre `("metralleta", "velocidad", "invisibilidad", "escudo", "triple", "bomba")`, dibuja su icono vectorial mediante `_dibujar_fruta`, la sitúa dentro de los márgenes interiores de la pantalla y fija su caducidad en 10 segundos.
  * `update() -> None`: Elimina la fruta del juego si transcurre su tiempo de expiración sin haber sido recogida.

---

### 7. `entorno.py`
* **Clase `Meteorito(pygame.sprite.Sprite)`**:
  * `__init__()` y `_generar_roca(radio)`: Construye un polígono irregular de 9 vértices aleatorios, asegura que nazca lejos del centro inicial de las naves y le asigna una velocidad lineal y rotación lenta.
  * `update() -> None`: Desplaza y rota continuamente el meteorito envolviendo los bordes de pantalla.
* **Clase `AgujeroNegro(pygame.sprite.Sprite)`**:
  * `__init__()`: Crea una anomalía gravitatoria temporal (9 segundos de duración).
  * `aplicar_gravedad(entidad, factor: float = 1.0) -> None`: Calcula la distancia entre el agujero negro y cualquier sprite con `posicion` y `velocidad`. Si está dentro de `RADIO_ATRACCION_AGUJERO`, suma un vector de atracción inversamente proporcional a la distancia.
  * `update() -> None`: Anima los anillos concéntricos pulsantes mediante una función seno y elimina la anomalía al expirar.

---

### 8. `hud.py`
* **Clase `HUD`**:
  * `mostrar_aviso(texto: str, duracion_ms: int = 2500) -> None`: Programa un mensaje informativo temporal en la parte inferior de la pantalla (activación de habilidades, absorción de escudo o alertas de jefe).
  * `dibujar(pantalla, puntos, nivel, vidas, habilidades_activas) -> None`: Renderiza en la esquina superior izquierda la puntuación, el nivel, las vidas restantes y la cuenta atrás en segundos de cada habilidad activa.

---

### 9. `menus.py`
* **Clase `GestorMenus`**: Encapsula el renderizado de todas las pantallas modales del juego:
  * `dibujar_inicio(pantalla, records)`: Muestra el título, selección de 1 o 2 jugadores, controles, leyenda de frutas/invasores y el Top 5 histórico.
  * `dibujar_pausa(pantalla)`: Superpone un velo oscuro con las instrucciones para reanudar o salir al menú.
  * `dibujar_tienda(pantalla, nivel_completado, vidas)`: Muestra las 3 mejoras permanentes disponibles (`[1]` velocidad, `[2]` cadencia, `[3]` vida extra) al completar una oleada.
  * `dibujar_game_over(pantalla, puntos, nivel, es_nuevo_record)`: Muestra el resumen final de la partida, notifica si se ha batido el récord y permite reiniciar o volver al inicio.

---

### 10. `records.py`
* **Clase `GestorRecords`**:
  * `__init__(ruta_archivo: str = "highscore.json")`: Carga el historial guardado desde disco mediante `_cargar()`.
  * `registrar_puntuacion(puntos: int, nivel: int, modo: str) -> bool`: Inserta la nueva marca, ordena de mayor a menor, conserva los 5 mejores resultados, persiste el JSON en disco y devuelve `True` si se ha alcanzado el primer puesto.

---

### 11. `main.py`
* **Clase `Juego`**: Controlador principal que coordina todos los módulos mediante una máquina de estados (`INICIO`, `JUGANDO`, `PAUSA`, `TIENDA`, `GAME_OVER`):
  * `_iniciar_partida(num_jugadores)`: Inicializa los grupos de sprites (`pygame.sprite.Group`), instancia una o dos naves y reinicia marcadores.
  * `_generar_oleada()` y `_aplicar_mejora_tienda(opcion)`: Gestionan la transición entre oleadas, regenerando 3 meteoritos de cobertura e invocando a `crear_oleada_invasores`.
  * `_procesar_eventos()` y `_manejar_tecla(tecla)`: Enrutan las pulsaciones del teclado según el estado activo del juego.
  * `_disparar_jugador(nave)`: Controla la cadencia individual de cada nave, el límite de proyectiles simultáneos y el abanico de disparo triple.
  * `_gestionar_frutas()` y `_gestionar_entorno()`: Controlan la aparición periódica de potenciadores y agujeros negros, aplican fuerzas gravitatorias y resuelven colisiones con meteoritos.
  * `_nave_mas_cercana_visible(posicion)`: Determina a qué jugador visible debe apuntar o perseguir cada invasor en modo cooperativo.
  * `_actualizar_logica()`, `_dibujar()` y `ejecutar()`: Ejecutan el bucle principal a 60 FPS resolviendo colisiones entre balas, invasores, meteoritos y naves.

---

## Flujo de Trabajo con Git

Para mantener el repositorio sincronizado entre colaboradores:

```bash
# 1. Actualizar la rama principal antes de trabajar
git switch main
git pull --ff-only

# 2. Crear o cambiar a tu rama de trabajo
git switch -c feature/nombre-funcionalidad

# 3. Validar código, confirmar cambios y subir a GitHub
uv run ruff check src/
git add .
git commit -m "Descripción clara del cambio"
git push -u origin feature/nombre-funcionalidad
```