"""As pastas dos testes ficam no disco, em ~/.cache/pytest: /tmp mora na memoria, e em 29/12/2026 as sobras deixaram o PC com 1,3 GB livres. So a de teste que falhou fica (pytest.ini)."""
import os
from pathlib import Path

RAIZ = Path.home() / ".cache/pytest"
RAIZ.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("PYTEST_DEBUG_TEMPROOT", str(RAIZ))

