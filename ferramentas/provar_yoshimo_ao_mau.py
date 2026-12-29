#!/usr/bin/env python3
"""provar_yoshimo_ao_mau.py - P332, em partida, numa COPIA: o heroi mau leva o coracao de Yoshimo ao sacerdote de Ilmater, convence-o e RECEBE o que Yoshimo deixou (componente 2180).

O sacerdote de verdade (SLILMAT) e chamado para junto da equipe, e a conversa e a do jogo, escolhida pela tela: um caso por ramo (merito e percebe). Conta os itens na mochila do protagonista, no save, antes e depois.
Uso: ~/.cache/eet-vaga.sh python3 -u provar_yoshimo_ao_mau.py COPIA DESTINO --base SAVE_DO_VILAO [--conserto] [--so-comparar]      ~1 min por caso; o save vem do save_vilao.py
--conserto joga com o yoshimo_ao_mau.tph, posto e tirado do override (copia sem o 2180). Saida 0 = um livro e a wakizashi em cada caso; 1 = a conversa acabou e ele ficou sem; 2 = a conversa nao chegou ao fim.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import prova_rapida as p  # noqa: E402
import provar_convite as cv  # noqa: E402
import save_vilao as sv  # noqa: E402

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/yoshimo_ao_mau.tph"
COMUM = ["morreu desonrado", "um amigo que foi", "dar uma olhada no que ele deixou"]
CASOS = {"merito": "Que prova mais", "percebe": "julga r"}
E = p.r.eval_


def fases(caso):
    acha = "uvAcha = {" + ", ".join(f"'{x}'" for x in [*COMUM, CASOS[caso]]) + "}"
    return [(2500, acha + " " + E('ActionOverride(Player1,GiveItemCreate("miscbu",Player1,1,0,0))') + " " + E('CreateCreatureObject("slilmat",Player1,0,0,0)')), (3500, E("SaveGame(1)") + " uvLog('antes')"),
            (22000, E('ActionOverride("slilmat",StartDialogNoSet(Player1))')), (4000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def mochila(pasta):
    """os itens U!S* e o coracao na ficha do protagonista, no save mais novo de PASTA"""
    fs = sv.gams(pasta)
    if not fs:
        return None
    g = fs[-1].read_bytes()
    c = next(x for ordem, x in sv.fichas(g) if ordem == 0)
    cre = g[c:]
    o, n = (int.from_bytes(cre[k:k + 4], "little") for k in (0x2BC, 0x2C0))
    nomes = [cre[o + 20 * i:o + 20 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in range(n)]
    return sorted(x for x in nomes if x.startswith("U!S") or x == "MISCBU")


def julgar(antes, depois):
    """(saida, texto)"""
    if antes is None or depois is None or "MISCBU" not in antes or "MISCBU" in depois:
        return 2, f"SEM PROVA, o coracao nao foi entregue: antes {antes}, depois {depois}"
    livros = [x for x in depois if x.startswith("U!SBOOK")]
    ok = len(livros) == 1 and depois.count("U!SWAKIZ") == 1
    return int(not ok), f"{'ok' if ok else 'ERRO'}: recebeu {depois or 'nada'}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--conserto", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        alvo = next(x for x in (o.copia / "override").iterdir() if x.name.lower() == "slilmat.dlg")
        antes = alvo.read_bytes()
        try:
            if o.conserto:
                import roteiro_consertado as rc
                p.troca(alvo, rc.consertar(o.copia, TPH, [], dialogos=["slilmat"], juntos=["u!swakiz.itm"])["slilmat"][0])
            for linhas in p.rodar(o.copia, o.destino, {c: fases(c) for c in CASOS}, {c: "log:UVREF.antes[^a-z] saves:antes,0 log:UVREF.fim foto:fim saves:depois,0" for c in CASOS}, base=o.base,
                                  ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra="local uvDito = 0 uvAcha = {}\n" + cv.FALA.replace("uvAcha = {'como convidada', 'bito d'}", "").replace("uvD", "uvDito"), juntos=1, prazo=240).values():
                print(*(x for x in linhas if x.startswith(("responde", "ERRO", "nao"))), sep="\n")
        finally:
            p.troca(alvo, antes)
    pior = 0
    for c in CASOS:
        s, texto = julgar(mochila(o.destino / c / "antes"), mochila(o.destino / c / "depois"))
        pior = max(pior, s)
        print(f"{c}: {texto}")
    return pior


if __name__ == "__main__":
    sys.exit(main())
