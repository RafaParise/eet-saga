#!/usr/bin/env python3
"""provar_lista_vazia.py - P50, numa COPIA: na volta do Icewind Dale, o que tira da equipe TUDO o que ela trouxe de la?

  python3 provar_lista_vazia.py COPIA DESTINO [--so-comparar]     ~1 min

A volta (ID0000) chama DestroyAllFragileEquipment(0) e TakeItemListParty com as listas iwdcrti1 e 2, que o univo_continuidade esvaziou para nada ser tomado.
Uma partida, um suspeito por vez e um save depois de cada um: uma lista com um item que ninguem tem (controle), a lista vazia e o fragil.
Saida 0 = nenhum tira nada; 1 = algum tirou; 2 = sem prova.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_passagem as pas  # noqa: E402

E = p.r.eval_
CAB = "2DA V1.0\n*\n      ITEMS\n"
LISTAS = {"uvlnada": CAB + "0     UVNADA9\n", "uvlvazi": CAB}
PASSOS = (("antes", ""), ("nada", 'TakeItemListParty("uvlnada")'), ("vazia", 'TakeItemListParty("uvlvazi")'), ("fragil", "DestroyAllFragileEquipment(0)"))  # o fragil por ultimo: na 1a rodada levou tudo e os outros ficaram sem prova
ITENS = ("STAF01", "SW1H04", "RING06", "POTN52")


def fases():
    fs = [(3000, " ".join(E(f'ActionOverride(Player1,CreateItem("{i}",1,0,0))') for i in ITENS)), (3000, "")]
    for nome, acao in PASSOS:
        fs += [(1000, E(f"ActionOverride(Player1,{acao})") if acao else ""), (4000, E("SaveGame(1)")), (1000, f"uvLog('{nome}')")]
    return [(ms, pe.SOLTA + x) for ms, x in [*fs, (3000, "uvLog('fim')")]]


def julgar(lidas):
    """(sem prova?, [quem tirou o que]); lidas = {passo: Counter dos itens da equipe}"""
    if any(n not in lidas for n, _ in PASSOS) or not all(lidas["antes"][i] for i in ITENS):
        return True, ["falta save, ou os itens da prova nao entraram na mochila"]
    nomes = [n for n, _ in PASSOS]
    return False, [f"{b}: tirou {dict(lidas[a] - lidas[b])}" for a, b in zip(nomes, nomes[1:]) if lidas[a] - lidas[b]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        listas = {o.copia / "override" / f"{n}.2da": t for n, t in LISTAS.items()}
        try:
            for x, t in listas.items():
                x.write_text(t)
            passos = " ".join(f"log:UVREF.{n} saves:{n},{k}" for k, (n, _) in enumerate(PASSOS, 1)) + " log:UVREF.fim"
            print(*(x for x in p.rodar(o.copia, o.destino, {"lista": fases()}, {"lista": passos}, juntos=1, prazo=240)["lista"] if "ERRO" in x or "nao veio" in x))
        finally:
            for x in listas:
                x.unlink(missing_ok=True)
    lidas, antes = {}, None
    for n, _ in PASSOS:
        d = o.destino / "lista" / n
        s = pe.novo_em(d, antes) if d.is_dir() else None
        if s:
            lidas[n], antes = pas.ler(s)["itens"], d
            print(n, sum(lidas[n].values()), "itens")
    sem, ruim = julgar(lidas)
    print("SEM PROVA" if sem else "TIROU" if ruim else "nada foi tirado", *ruim, sep="\n  ")
    return 2 if sem else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
