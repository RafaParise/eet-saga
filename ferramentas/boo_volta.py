#!/usr/bin/env python3
"""boo_volta.py - P35: no Sequestro do Boo (Unfinished Business), toda saida do Minsc e da Aerie tem volta, e nenhuma acao de conversa ficou malformada (so le; componente 1440).

Uso: python3 boo_volta.py JOGO      0 = certo; 1 = lista o que falta; 2 = o jogo nao tem a missao
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
FALAS = {"minscj": "Minsc", "minscp": "Minsc", "aeriej": "Aerie", "korganj": "Korgan", "mazzyj": "Mazzy"}
SAI = re.compile(r'EscapeArea(?:Destroy)?\(\d*\)')


def acoes(b):
    """[texto] da tabela de acoes de um .dlg"""
    o, n = struct.unpack_from("<II", b, 0x28)
    return [b[a:a + t].decode("latin1") for a, t in (struct.unpack_from("<II", b, o + 8 * i) for i in range(n))]


def malformada(t):
    """parenteses que nao fecham, ou acao que comeca dentro de outra"""
    fora = re.sub(r'"[^"]*"', '""', t)
    return any(x.count("(") != x.count(")") for x in fora.splitlines())


def julgar(falas):
    """falas = {dialogo: [acoes]}; devolve [defeito]"""
    ruim = []
    for dlg, dono in FALAS.items():
        for t in falas.get(dlg, ()):
            missao = re.search(r'"WWBooGone",(?:"GLOBAL",)?[45]\)', t) or dono == "Minsc" and "GivePartyAllEquipment()" in t
            if not missao:
                continue
            resumo = f"{dlg}: {' '.join(t.split())[:140]}"
            if malformada(t):
                ruim.append("acao malformada, " + resumo)
            if SAI.search(t):
                ruim.append("some para sempre, " + resumo)
            if re.search(r'EscapeAreaMove\("AR0(?!406|607)', t):
                ruim.append("vai para o lugar errado, " + resumo)
            if re.search(r"Escape|MoveBetween", t) and '"KickedOut"' not in t:
                ruim.append("sai sem poder ser chamado de volta, " + resumo)
    return ruim


def main(argv):
    pasta = Path(argv[0]) / "override"
    nomes = {x.name.lower(): x for x in pasta.iterdir()}
    if "wweboo.itm" not in nomes:
        print("sem o Sequestro do Boo neste jogo")
        return 2
    falas = {d: acoes(nomes[d + ".dlg"].read_bytes()) for d in FALAS if d + ".dlg" in nomes}
    ruim = julgar(falas)
    bcs = nomes["minsc.bcs"].read_bytes().decode("latin1").lower()
    if '"wweboo"' not in bcs.split("en\n")[0]:
        ruim.append("minsc.bcs: o bloco que tira o 'Restos de Boo' nao e o primeiro")
    print(*ruim or [f"{len(falas)} conversas: nenhuma saida sem volta no Sequestro do Boo"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
