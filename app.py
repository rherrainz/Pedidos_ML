from pathlib import Path
import sys

# Aseguramos que src/ esté en el path para importar módulos
BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from src.ui.app import run  # noqa: E402

if __name__ == "__main__":
    run()
