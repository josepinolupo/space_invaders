import json
from pathlib import Path


class GestorRecords:
    """Gestiona la lectura y escritura del Top 5 de puntuaciones en JSON."""

    def __init__(self, ruta_archivo: str = "highscore.json") -> None:
        self.ruta = Path(ruta_archivo)
        self.records: list[dict[str, int | str]] = self._cargar()

    def _cargar(self) -> list[dict[str, int | str]]:
        if not self.ruta.exists():
            return []
        try:
            datos = json.loads(self.ruta.read_text(encoding="utf-8"))
            if isinstance(datos, list):
                return datos[:5]
        except (OSError, json.JSONDecodeError):
            pass
        return []

    def registrar_puntuacion(self, puntos: int, nivel: int, modo: str) -> bool:
        """Guarda la puntuación si entra en el Top 5 y devuelve True si es nuevo récord."""
        if puntos <= 0:
            return False

        es_top_1 = not self.records or puntos > int(self.records[0]["puntos"])
        self.records.append({"puntos": puntos, "nivel": nivel, "modo": modo})
        self.records.sort(key=lambda item: int(item["puntos"]), reverse=True)
        self.records = self.records[:5]

        try:
            self.ruta.write_text(
                json.dumps(self.records, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError:
            pass
        return es_top_1