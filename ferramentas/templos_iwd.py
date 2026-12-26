#!/usr/bin/env python3
"""templos_iwd.py - P174: os templos do Icewind Dale 1 e 2 vendem o mesmo que nos jogos comprados, com o texto certo? E as magias iw* tem descricao de magia? (so le; ~10 s)

  python3 ferramentas/templos_iwd.py JOGO      0 = tudo igual; 1 = diz loja por loja (componente 1600 conserta)
Original = loja de mesmo nome no Icewind Dale EE ou no Icewind Dale 2. O numero da magia muda de um jogo para o outro: TROCA1 e TROCA2, conferidos pelo nome em ingles.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from magias_iwd2 import JogoIwd2  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402

PROJETO = Path(__file__).resolve().parent.parent
TROCA1 = {"sppr217": "sppr215", "sppr214": "sppr215", "sppr314": "sppr317"}  # 214 e 314: a rikasha do IWDEE traz o numero de 2000
TROCA2 = {"sppr214": "sppr215", "sppr314": "sppr317", "sppr426": "sppr417", "sppr725": "sppr713", "sppr424": "sppr409", "spwi223": "iwwi223", "spwi426": "spwi403",
          "spwi427": "spwi418", "spwi522": "spwi517", "spwi614": "spwi625"}
A_MAIS = {"sppr215", "sppr315"}  # o iwdification poe as duas curas que a saga tem e o jogo original nao tinha
TEXTO = re.compile(r"(?i)personagem|feiti[çc]o|curad[oa]|n[íi]vel")
IW = re.compile(r"iw(?:wi|pr|in)\d{3}|idwi511[xy]$|effsc$|effv1$")


def curas(d):
    o, n = struct.unpack_from("<II", d, 0x70)
    return {d[o + 12 * i:o + 12 * i + 8].split(b"\0")[0].decode("latin-1").lower(): struct.unpack_from("<I", d, o + 12 * i + 8)[0] for i in range(n)}


def comparar(temos, original, troca):
    """[(magia, preco original ou None, preco nosso ou None)] do que difere"""
    q = {troca.get(m, m): p for m, p in original.items()}
    return [(m, q.get(m), temos.get(m)) for m in sorted(q.keys() | temos.keys())
            if q.get(m) != temos.get(m) and not (m in A_MAIS and m not in q)]


def ruins_na_descricao(textos):
    """{magia: descricao} -> as que mostram outra coisa que nao a descricao de uma magia; sem descricao nenhuma vale"""
    return sorted(m for m, t in textos.items() if t and not (len(t) > 60 and re.search(r"(?i)n[íi]vel|alcance|dura[çc]|tempo de|este ato invoca", t[:400])))


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    li, um, dois = Leitor(argv[0]), Jogo(PROJETO / "Icewind Dale Enhanced Edition"), JogoIwd2(PROJETO / "Icewind Dale 2")
    por_cima = {p.name.lower(): p for p in (PROJETO / "Icewind Dale 2" / "Override").iterdir()}
    ruim, lojas, vendidas = [], 0, set()
    for n in li.nomes("sto"):
        temos = curas(li.ler(n, "sto"))
        vendidas |= temos.keys()
        orig, troca = um.conteudo(n, TIPOS["sto"]), TROCA1
        if orig is None:
            p = por_cima.get(n + ".sto")
            orig, troca = p.read_bytes() if p else dois.conteudo(n, TIPOS["sto"]), TROCA2
        if orig is None or not (temos or curas(orig)):
            continue
        lojas += 1
        ruim += [f"{n}: {m} custava {a}, aqui {b} (None = nao vende)" for m, a, b in comparar(temos, curas(orig), troca)]
    tab = {x.split()[0].lower(): int(x.split()[1]) for x in li.ler("speldesc", "2da").decode("latin-1").splitlines()[3:] if len(x.split()) > 1}
    for m in sorted(vendidas):
        if not TEXTO.search(t := li.txt(tab.get(m, -1))):
            ruim.append(f"texto do templo para {m}: {t[:70]!r}")
    desc = {}
    for n in li.nomes("spl"):
        if IW.match(n) and len(d := li.ler(n, "spl")) > 0x72:
            desc[n] = li.txt(struct.unpack_from("<i", d, 0x50)[0])
    ruim += [f"descricao de {m}: {desc[m][:70]!r}" for m in ruins_na_descricao(desc)]
    print(*ruim, sep="\n")
    print(f"{lojas} templos dos Icewind Dale, {len(vendidas)} servicos, {len(desc)} magias iw*: {len(ruim)} diferenca(s)")
    return int(bool(ruim) or not lojas)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
