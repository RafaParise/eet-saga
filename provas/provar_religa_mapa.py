#!/usr/bin/env python3
"""provar_religa_mapa.py - lugar desligado no mapa do mundo volta sozinho ao sair do vizinho? numa CÓPIA (P82; univo-core, 26/12/2026)

Ao começar Dragonspear, BDCUT08 tira a marca 12 (alcançável + visitado) de dez lugares da cidade de Baldur's Gate e da fazenda (BG0400), e BD0120 tira a 4 da ponte (BG0900),
por onde se chega a todos eles; nenhum roteiro devolve. Eles guardam as marcas 1 e 2 (à vista; abre a partir do vizinho). Aqui o destino da prova do mapa da EET (BG2800)
perde a mesma marca 12 antes da viagem a pé. Com --sem-vizinho perde também a 2: é o controle, a viagem NÃO pode sair.
Uso: python3 provar_religa_mapa.py COPIA DESTINO --base SAVE_DO_EET [--sem-vizinho]     ~2 min
Saída 0 = como esperado (chegou; no controle, não chegou); 1 = o contrário; 2 = sem prova
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_mapa as m  # noqa: E402

FASES = m.fases


def fases(marca):
    """as da prova da EET, com as marcas tiradas do destino logo depois de revelar os lugares"""
    f = FASES()
    onde = next(i for i, (_, x) in enumerate(f) if "RevealAreaOnMap" not in x)
    return f[:onde] + [(600, m.r.eval_(f'RemoveWorldmapAreaFlag("{m.DESTINO}",{marca})'))] + f[onde:]


def mapa_preso(partida):
    """a prova clicou no destino e em Viajar, e o jogo não saiu mais do mapa (com ele aberto o tempo para e as fases não andam)"""
    log = partida / "jogo.log"
    texto = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    return (partida / "chegou.png").exists() and "UVREF BORDA" in texto and "UVREF fim" not in texto


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    controle = "--sem-vizinho" in argv
    m.fases = lambda: fases(14 if controle else 12)
    s = m.main([x for x in argv if x != "--sem-vizinho"] + ["--so-viagem"])
    if s == 2 and controle and mapa_preso(Path([x for x in argv if not x.startswith("--")][1]) / "partida"):
        s = 1  # o mapa ficou aberto com o destino inalcançável: a viagem não saiu
    if s == 2:
        return 2
    print("controle: " * controle + ("o lugar reabre a partir do vizinho" if s == 0 else "o lugar NÃO reabre a partir do vizinho"))
    return s ^ controle


if __name__ == "__main__":
    sys.exit(main())
