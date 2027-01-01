#!/usr/bin/env python3
"""entrega_esquecida.py JOGO - P89, componente 2850: todo botao que entra num save esquece o que ficou por entregar no jogo de antes? (so le; 01/01/2027)

Saida 0 = todos; 1 = falta algum, ou o lua da interface e velho; 2 = nao deu para ler. Em partida: provar_entrega_esquecida.py
"""
import re
import sys
from pathlib import Path

ENTRA = r"startEngine:OnContinueGame\(\)|loadScreen:LoadGame\("


def no_menu(menu):
    """[defeito] do ui.menu"""
    acha = list(re.finditer(ENTRA, menu))
    ruim = [f"linha {menu.count(chr(10), 0, x.start()) + 1}: {x[0]} sem uvAparCarregou antes" for x in acha if "uvAparCarregou(" not in menu[max(0, x.start() - 90):x.start()]]
    if sum(x[0].startswith("startEngine") for x in acha) != 1 or len(acha) < 5:
        ruim.append(f"{len(acha)} botoes que entram num save: esperava o Continuar e quatro ou mais Carregar")
    return ruim


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    ov = {x.name.lower(): x for x in (Path(argv[0]) / "override").glob("*") if x.suffix.lower() in (".menu", ".lua")}
    ler = lambda n: ov[n].read_text(encoding="utf-8", errors="replace")  # noqa: E731
    if falta := [n for n in ("ui.menu", "m_uvapar.lua", "m_uvtale.lua") if n not in ov]:
        print("falta no override:", *falta)
        return 2
    ruim = no_menu(ler("ui.menu"))
    ruim += [f"{n} velho, sem {x}" for n, x in (("m_uvapar.lua", "function uvAparCarregou("), ("m_uvtale.lua", "local era = uvTalLinha")) if x not in ler(n)]
    print(*ruim or ["todo botao que entra num save esquece a entrega do jogo de antes"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
