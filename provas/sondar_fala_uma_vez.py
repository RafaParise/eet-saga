#!/usr/bin/env python3
"""sondar_fala_uma_vez.py - o desenho do P306 funciona no motor? Uma variavel GLOBAL por fala, dividida por quem usa a mesma conversa, e a frase final por ultimo. (parise-linux, 30/12/2026)

Conversas de mentira, postas so durante a prova (a copia volta como estava): UVFIM (tres falas e a final) e UVSOR (sorteio de 1 a 4, completo).
Partida 1: o Minsc fala 4 vezes (as tres falas, cada uma uma vez, e a final); a Dynaheir, com a MESMA conversa, vai direto para a final; 12 falas sorteadas, para ver se com o
sorteio completo alguem fica calado; grava. Uma conversa sem nenhuma abertura valida fica na foto 'calada'. Partida 2: abre o save e o Minsc continua na final.
Por que nao bits: em 30/12 o BitSet da conversa gravou o bit (BIT1 a BIT32; BIT0 nao existe e nao marca nada), mas o BitCheck da conversa nao o viu e a primeira fala saiu 5 vezes.
Uso: ~/.cache/eet-vaga.sh python3 sondar_fala_uma_vez.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = tudo isso; 1 = alguma fala repetiu, faltou ou voltou; 2 = sem prova
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

FALAS = (1, 2, 3)
SORTE = 12


def fonte(texto=1):
    """o .d das duas conversas; texto = numero de uma fala que ja existe"""
    fala = lambda nome, quando, faz: f'IF ~{quando}~ THEN BEGIN {nome} SAY #{texto} IF ~~ THEN DO ~{faz}~ EXIT END\n'  # noqa: E731
    conta = lambda v: f'IncrementGlobal("{v}","GLOBAL",1)'  # noqa: E731
    return {"uvfim": "BEGIN ~UVFIM~\n" + "".join(fala(f"f{b}", f'Global("UVFIM{b}","GLOBAL",0)', f'SetGlobal("UVFIM{b}","GLOBAL",1) {conta(f"UVFC{b}")}') for b in FALAS) + fala("fim", "True()", conta("UVFCF")),
            "uvsor": "BEGIN ~UVSOR~\n" + "".join(fala(f"s{k}", f"RandomNum(4,{k})", conta(f"UVSC{k}")) for k in range(1, 5)),
            "uvcal": "BEGIN ~UVCAL~\n" + fala("nunca", "False()", conta("UVNUNCA"))}


def compilar(copia):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        for n, d in fonte().items():
            (Path(pasta) / f"{n}.d").write_text(d)
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{pasta}/w.log", "--use-lang", "pt_BR", "--out", pasta, *(f"{pasta}/{n}.d" for n in fonte())], cwd=copia, capture_output=True, text=True, timeout=110)
        feitos = {p.name.lower(): p.read_bytes() for p in Path(pasta).iterdir() if p.suffix.lower() == ".dlg"}
    if len(feitos) != len(fonte()):
        sys.exit("as conversas nao compilaram:\n" + s.stdout[-800:])
    return feitos


def fala(E, quem, conversa):
    return [(1500, E(f'ActionOverride("{quem}",StartDialogOverride("{conversa}",Player1))')), (900, "worldScreen:StepDialog()")]


def cenas(E):
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreature("{f}",[{x}.{y}],0))') for f, x, y in (("MINSC4", 1010, 730), ("DYNAHE4", 1050, 700)))
    calada = " ".join(E(f'ActionOverride("{n}",{a})') for n in ("MINSC", "DYNAHEIR") for a in ("SetNumTimesTalkedTo(1)", "MakeGlobalOverride()", *(f'ChangeAIScript("",{k})' for k in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))))
    um = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (2500, cria), (1500, calada),
          *(x for _ in range(4) for x in fala(E, "MINSC", "UVFIM")), *fala(E, "DYNAHEIR", "UVFIM"), *(x for _ in range(SORTE) for x in fala(E, "MINSC", "UVSOR")),
          (2500, E("SaveGame(1)")), (4500, "uvLog('salvou.')"), (1500, E('ActionOverride("MINSC",StartDialogOverride("UVCAL",Player1))')), (2500, "uvLog('calada.')"), (400, "uvLog('fim')")]
    dois = [(1500, "uvLog('comeca')"), *fala(E, "MINSC", "UVFIM"), (2500, E("SaveGame(1)")), (4500, "uvLog('salvou.')"), (400, "uvLog('fim')")]
    return um, dois


def julgar(um, dois):
    """([linhas], saida) das variaveis dos dois saves"""
    v = lambda g, n: g.get(n.lower(), 0)  # noqa: E731
    if not v(um, f"UVFC{FALAS[0]}"):
        return ["SEM PROVA: a primeira fala nao saiu"], 2
    casos = [("cada fala uma vez so", [v(um, f"UVFC{b}") for b in FALAS], [1] * len(FALAS)),
             ("a frase final: o Minsc na 4a vez e a Dynaheir na 1a", v(um, "UVFCF"), 2),
             ("as marcas no save", [v(um, f"UVFIM{b}") for b in FALAS], [1] * len(FALAS)),
             (f"sorteio completo responde sempre ({SORTE} vezes)", sum(v(um, f"UVSC{k}") for k in range(1, 5)), SORTE),
             ("depois de gravar e abrir em outra partida, so a final", ([v(dois, f"UVFC{b}") for b in FALAS], v(dois, "UVFCF")), ([1] * len(FALAS), 3))]
    return [f"{'certo    ' if tem == quer else 'DIFERENTE'} {nome}: {tem} (devia {quer})" for nome, tem, quer in casos], int(any(t != q for _, t, q in casos))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d
    import provar_familiar as pf
    from sondar_arma_de_longe import no_override, t
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        um, dois = cenas(d.E)
        arq = compilar(a.copia)
        t.por_base(d, a.destino / "base")
        salva = "log:UVREF.salvou[.] " * 3 + "espera:2 saves:depois,1 "  # cada passo espera 40 s; repetido, soma: sao 17 conversas em fila
        d.p.rodar(a.copia, a.destino, {"um": um}, {"um": salva + "log:UVREF.calada[.] foto:calada log:UVREF.fim"}, base=a.destino / "base", juntos=1, postos=lambda: no_override(a.copia, arq), prazo=300)
        s = d.v.ultimo(a.destino / "um/depois")
        if not s:
            print("SEM PROVA: a primeira partida nao gravou o save")
            return 2
        d.p.rodar(a.copia, a.destino, {"dois": dois}, {"dois": "foto:comeca " + salva + "log:UVREF.fim"}, base=Path(s), juntos=1, postos=lambda: no_override(a.copia, arq), prazo=300)
    saves = [d.v.ultimo(a.destino / f"{n}/depois") for n in ("um", "dois")]
    if not all(saves):
        print("SEM PROVA: falta um dos saves")
        return 2
    linhas, saida = julgar(*(pf.ler(s)["globais"] for s in saves))
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
