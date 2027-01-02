#!/usr/bin/env python3
"""provar_saida_da_mao.py - P82, em partida: a saida de IW6201 para a Mao Decepada (IW6300) abre com o Saablic Tan morto uma vez, e tambem com ele morto nos dois Icewind Dale?

Leva a equipe ao lado da porta com a conta de mortes dele em 0, 1 e 2, e le IW6300_REVEALED, que o roteiro poe no mesmo bloco que abre a porta.
Uso: python3 ferramentas/provar_saida_da_mao.py COPIA DESTINO [--com-conserto] [--so-comparar]     ~3 min, tres partidas
--com-conserto: os roteiros como o mortos_de_outro_jogo.tph os deixa, so nesta prova (antes e depois na mesma copia)
Saida 0 = fechada com 0, aberta com 1 e com 2; 1 = nao; 2 = sem prova (a conta 1, que sempre abriu, e o controle).
"""
import argparse
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_bebida_histachii as pb  # noqa: E402
import provar_gatilhos_iwd as gi  # noqa: E402

E, CONTA = pb.E, "SPRITE_IS_DEADSaablic_Tan"
PORTA = (1730, 880)
CASOS = {"vivo": 0, "uma-vez": 1, "duas-vezes": 2}
ROTEIROS = ("iw6201", "62pexit")
LE = f"uvLog('conta ' .. uvLe('{CONTA}')) uvLog('aberta ' .. uvLe('IW6300_REVEALED'))"


def fases(n):
    """a conta antes de entrar, e quem esta la some sem morrer: a conversa dele pararia o mundo, e a morte mudaria a conta"""
    return [(1500, "uvLog('comeca')"), *gi.IMORTAL, (800, E(f'SetGlobal("{CONTA}","GLOBAL",{n})')),
            (7000, "if not uvC then uvC = C or CLUAConsole:new() end uvC:MoveToArea('IW6201')"), (800, E('ActionOverride("Saablic_Tan",DestroySelf())')),
            (4000, LE), (8000, pb.perto(PORTA)), (4000, LE), (500, "uvLog('fim')")]


def consertados(copia):
    from lojas_itens import Leitor
    from mini_weidu import instalar
    l = Leitor(copia)
    todos = ("k#telbgt", "id0000", "dorn_", "nalia", *ROTEIROS)
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        instalar(Path(t) / "jogo", "mortos_de_outro_jogo.tph", tipos=("ids",), prontos={f"{n}.bcs": l.ler(n, "bcs") for n in todos})
        novo = {n: (Path(t) / f"jogo/override/{n}.bcs").read_bytes() for n in ROTEIROS}
    return {l.over.get(f"{n}.bcs", copia / f"override/{n}.bcs"): b for n, b in novo.items()}


def julgar(linhas):
    """(conta, aberta) no fim; None se a partida nao chegou la"""
    v = {}
    for x in linhas:
        k, _, n = x.partition(" ")
        if n.isdigit():
            v[k] = int(n)
    return (v["conta"], v["aberta"]) if "fim" in linhas and {"conta", "aberta"} <= v.keys() else None


def veredito(r):
    """{caso: julgar()} -> (saida, texto)"""
    if any(r.get(n) is None or r[n][0] != k for n, k in CASOS.items()) or r["uma-vez"][1] != 1:
        return 2, f"SEM PROVA: {r}"
    if r["vivo"][1]:
        return 1, "a porta abriu com o Saablic Tan vivo"
    return (0, "fechada com ele vivo, aberta com ele morto uma vez e duas") if r["duas-vezes"][1] else (1, "morto nos dois Icewind Dale, a porta NAO abre: a saga para aqui")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--com-conserto", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    copia = a.copia.resolve()
    if not a.so_comparar:
        p.rodar(copia, a.destino, {n: fases(k) for n, k in CASOS.items()}, dict.fromkeys(CASOS, "log:UVREF.fim " * 3 + "foto:porta"), base=a.base, juntos=2,
                postos=(lambda: consertados(copia)) if a.com_conserto else None)
    r = {}
    for n in CASOS:
        log = a.destino / n / "jogo.log"
        r[n] = julgar([x.split("UVREF ", 1)[1].strip() for x in log.read_text(errors="replace").splitlines() if "UVREF " in x]) if log.is_file() else None
    s, texto = veredito(r)
    print(f"{texto}   {r}")
    return s


if __name__ == "__main__":
    sys.exit(main())
