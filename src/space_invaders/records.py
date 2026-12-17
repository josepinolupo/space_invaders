"""Módulo de persistencia para las mejores puntuaciones históricas.

Gestiona la lectura, ordenación y escritura del Top 5 de puntuaciones en un
archivo JSON local (`highscore.json` por defecto), tolerando que el archivo
no exista todavía o esté corrupto.
"""

# Importa el módulo estándar json para serializar y deserializar datos en formato JSON
import json
# Importa Path para manejar rutas de archivo de forma limpia y multiplataforma
from pathlib import Path


class GestorRecords:
    """Gestiona la lectura y escritura del Top 5 de puntuaciones en JSON."""

    def __init__(self, ruta_archivo: str = "highscore.json") -> None:
        """Inicializa el gestor y carga los récords existentes desde disco.

        Args:
            ruta_archivo: Nombre o ruta del archivo JSON donde se guardan los récords.
        """
        # Convierte la cadena de ruta en un objeto Path
        self.ruta = Path(ruta_archivo)
        # Carga la lista de hasta 5 diccionarios con {'puntos', 'nivel', 'modo'}
        self.records: list[dict[str, int | str]] = self._cargar()

    def _cargar(self) -> list[dict[str, int | str]]:
        """Lee el archivo JSON si existe y devuelve una lista de máximo 5 entradas.

        Returns:
            Lista de récords cargados, o lista vacía si el archivo no existe o falla.
        """
        # Si todavía no se ha creado el archivo de récords, devuelve una lista vacía
        if not self.ruta.exists():
            return []
        try:
            # Lee el contenido completo del archivo como texto UTF-8 y lo convierte a Python
            datos = json.loads(self.ruta.read_text(encoding="utf-8"))
            # Verifica que el JSON contenga una lista válida antes de recortarla a 5
            if isinstance(datos, list):
                return datos[:5]
        # Si hay error de lectura/permisos o el JSON está corrupto, no rompe el juego
        except (OSError, json.JSONDecodeError):
            pass
        # En caso de error o formato inesperado, devuelve una lista vacía
        return []

    def registrar_puntuacion(self, puntos: int, nivel: int, modo: str) -> bool:
        """Guarda la puntuación si entra en el Top 5 y devuelve True si es nuevo récord.

        Args:
            puntos: Puntuación total obtenida en la partida.
            nivel: Nivel máximo alcanzado.
            modo: Texto descriptivo del modo jugado (ej. '1J' o '2J Coop').

        Returns:
            `True` si la puntuación supera el primer puesto histórico; `False` si no.
        """
        # Ignora partidas con 0 puntos (o negativos) para no llenar la tabla
        if puntos <= 0:
            return False

        # Comprueba si no había récords previos o si supera al actual número 1
        es_top_1 = not self.records or puntos > int(self.records[0]["puntos"])
        # Añade la nueva entrada como diccionario a la lista en memoria
        self.records.append({"puntos": puntos, "nivel": nivel, "modo": modo})
        # Ordena la lista de mayor a menor puntuación
        self.records.sort(key=lambda item: int(item["puntos"]), reverse=True)
        # Conserva únicamente los 5 mejores registros
        self.records = self.records[:5]

        try:
            # Escribe la lista actualizada en disco con formato legible (indent=2)
            self.ruta.write_text(
                json.dumps(self.records, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        # Si no hay permisos de escritura o disco lleno, evita que el programa falle
        except OSError:
            pass
        # Devuelve si la partida logró batir el récord histórico #1
        return es_top_1