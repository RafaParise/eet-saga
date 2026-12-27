#!/usr/bin/env python3
"""guardas_das_fadas.py - componente 1870: acha antes, em segundos, as magias, itens e criaturas que citam os tres encantos das fadas

O encanto_das_fadas.tph (parise-linux) procurava nos 30.520 arquivos dentro do WeiDU, uns 11 por segundo: ~45 min por montagem (medido em 27/12/2026). A regra e a mesma dele:
o arquivo cita SPWI316, SPPR405 ou SPIN553 em qualquer ponto. Aqui sai a lista, e o WeiDU so abre os que importam.
Uso: python3 guardas_das_fadas.py JOGO TPH_ORIGINAL SAIDA.tph      o .tph com a lista no lugar da varredura
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

ENCANTOS = re.compile(rb"spwi316|sppr405|spin553", re.I)
FORA = re.compile(r"(spwi316|sppr405|spin553|uvfada[123])$")
VARRE = "COPY_EXISTING_REGEXP GLOB ~^.+\\.\\(spl\\|itm\\|cre\\)$~ ~override~"


def achar(l):
    return [f"{n}.{e}" for e in ("spl", "itm", "cre") for n in l.nomes(e) if not FORA.match(n) and len(b := l.ler(n, e)) > 0x71 and ENCANTOS.search(b)]


def trocar(tph, nomes):
    if tph.count(VARRE) != 1 or not nomes:
        raise SystemExit("o encanto_das_fadas.tph mudou de forma, ou ninguem cita os encantos: conferir antes de montar")
    return tph.replace(VARRE, "COPY_EXISTING\n" + "\n".join(f"  ~{n}~ ~override~" for n in nomes))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    nomes = achar(Leitor(Path(sys.argv[1])))
    Path(sys.argv[3]).write_text(trocar(Path(sys.argv[2]).read_text(encoding="utf-8"), nomes), encoding="utf-8")
    print(len(nomes), "arquivos citam os encantos das fadas")
