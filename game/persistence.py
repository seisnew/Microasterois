import os


GAME_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_RECORD = os.path.join(GAME_DIR, "record.txt")


def cargar_record(ruta: str = ARCHIVO_RECORD) -> int:
    if not os.path.exists(ruta):
        return 0
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return int(archivo.read().strip())
    except (OSError, ValueError):
        return 0


def guardar_record(puntos: int, ruta: str = ARCHIVO_RECORD) -> bool:
    record_actual = cargar_record(ruta)
    if puntos <= record_actual:
        return False
    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(str(puntos))
        return True
    except OSError:
        return False
