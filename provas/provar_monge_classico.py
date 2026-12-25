#!/usr/bin/env python3
"""provar_monge_classico.py COPIA DESTINO --base SAVE - P98: o monge classico do BG1 (0x6402) serve a uma pessoa? O provar_aparencia.py da EET com mais este caso: troca, veste, grava e recarrega."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_aparencia as p  # noqa: E402

p.CASOS["monge"] = (0x6402, None, "CLCK15")
if __name__ == "__main__":
    sys.exit(p.main([*sys.argv[1:], "--casos", "monge"]))
