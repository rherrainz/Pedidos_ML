from pathlib import Path

# Ruta de la base de datos
DB_PATH = str(Path(__file__).resolve().parent.parent / "orders.db")

# STORAGE_SECRET se dejó de usar (estado en memoria). Mantén aquí por si deseas reactivarlo.
# STORAGE_SECRET = "cambia-esta-clave"
