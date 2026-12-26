#!/usr/bin/env python3
"""provar_arsenal.py - P7: comeca o Black Pits, clica no monte ao lado da equipe e fotografa (componente 730). So abre o jogo: roda no instalado.

Uso: python3 ferramentas/provar_arsenal.py JOGO DESTINO   (~1,5 min)
Saida 0 = o monte esta inteiro nos arquivos E a partida chegou a arena com as fotos; o que so olho ve fica em DESTINO/{perto,abriu}.png.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_arsenal  # noqa: E402
import foto_jogo as f  # noqa: E402
import prova_rapida as rapida  # noqa: E402
import provar_campanhas as p  # noqa: E402

MONTE = "519,472"  # na tela 1280x720, com a camera do comeco


def main(jogo, destino):
    if conferir_arsenal.main([jogo]):
        return 1
    passos = [x for x in p.passos(p.CAMPANHAS["bp1"][0]) if not x.startswith("saves:")]
    r = rapida.jogar([sys.executable, str(Path(f.__file__)), jogo, destino, "--sem-depuracao", *passos,
                        "foto:perto", f"clique:{MONTE}", "espera:5", "foto:abriu"], 280, stdout=None, stderr=None)
    log = Path(destino, "jogo.log").read_text(errors="replace")
    ok = not r and p.julgar("bp1", [], log)
    print("arsenal: arena aberta, ver abriu.png" if ok else "arsenal: a partida nao chegou a arena")
    return int(not ok)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
