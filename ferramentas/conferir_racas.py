#!/usr/bin/env python3
"""conferir_racas.py - P70: alguma raca ainda e proibida em alguma classe ou kit? So le as tabelas do jogo.

Olha a clsrcreq.2da (raca x classe e kit) e as listas de kit da kittable.2da: numa mesma classe, toda raca tem de oferecer os mesmos kits.
Uso: python3 ferramentas/conferir_racas.py JOGO      Saida 0 = nada proibido; 1 = lista o que esta.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def proibidas(clsrcreq):
    """[(classe ou kit, raca)] com 0 na tabela"""
    return [(k, r) for k, v in clsrcreq.items() for r, x in v.items() if x == "0"]


def desiguais(listas):
    """{classe: {raca: conjunto de kits}} > [(classe, raca, kits que so as outras oferecem)]. O gnomo mago sem escola nao conta quando a lista dele tem o ilusionista:
    o motor faz ilusionista de todo gnomo mago sem escola, e a linha a mais so repetia o nome na tela (componente 1350)"""
    out = []
    for classe, por_raca in listas.items():
        todos = set().union(*por_raca.values())
        for r, k in por_raca.items():
            falta = todos - k - ({"RESERVE"} if (classe, r) == ("MAGE", "GNOME") and "ILLUSIONIST" in k else set())
            out += [(classe, r, sorted(falta))] if falta else []
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        sys.exit(__doc__)
    from medir_classes import Medidor
    m = Medidor(argv[0])
    nomes = {str(k): v["ROWNAME"] for k, v in m.tab("kitlist").items()}
    listas = {}
    for classe, v in m.tab("kittable").items():
        for raca, tabela in v.items():
            d = m.l.ler(tabela.lower(), "2da")
            if d:  # as multiclasses nao tem lista: nao oferecem kit a ninguem
                kits = [x.split()[1] for x in d.decode("latin-1").splitlines()[3:] if len(x.split()) > 1]
                listas.setdefault(classe, {})[raca] = {nomes.get(k, k) for k in kits}
    ruim = [f"{k}: proibido para {r}" for k, r in proibidas(m.tab("clsrcreq"))] + [f"{c}: {r} nao pode {', '.join(k)}" for c, r, k in desiguais(listas)]
    print(*ruim or [f"nenhuma raca proibida: {len(m.tab('clsrcreq'))} classes e kits, {len(listas)} listas de kit"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
