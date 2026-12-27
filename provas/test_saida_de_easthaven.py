"""saida_de_easthaven.tph: duas ligacoes a mais no mapa do mundo, nada mais muda nele, e a vitoria revela Easthaven"""
import re
import struct
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import provar_mapa_no_save as m
import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_teste-limpo"
AQUI = Path(__file__).parent
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


def linhas(d):
    """{(de, lado): [linha inteira da ligacao, com o nome no lugar do numero do destino]}"""
    _m, na, oa, ol, _nl = m.tabela(d)
    nome = [m.txt(d[oa + m.AREA * i:oa + m.AREA * i + 8]) for i in range(na)]
    return {(nome[i], q): [(nome[struct.unpack_from("<I", d, x)[0]], d[x + 4:x + m.LIG]) for j in range(n) for x in [ol + m.LIG * (a + j)]]
            for i in range(na) for q in range(4) for a, n in [struct.unpack_from("<II", d, oa + m.AREA * i + 0x50 + 8 * q)]}


def test_so_duas_ligacoes_entram(tmp_path):
    (tmp_path / "vazio.tph").write_text("")
    (tmp_path / "so.tph").write_text((AQUI / "vitoria_no_hjollder.tph").read_text())
    (tmp_path / "os_dois.tph").write_text((AQUI / "vitoria_no_hjollder.tph").read_text() + (AQUI / "saida_de_easthaven.tph").read_text())
    quais = (["id1105", "id9603", "id2109"] + [f"id10{n:02d}" for n in range(17)] + ["id1100"],)
    with ThreadPoolExecutor(3) as p:
        so, uma, duas = p.map(lambda a: rc.consertar(JOGO, tmp_path / a[0], *quais, vezes=a[1], juntos=("idlu2109.bcs",), outros=("worldmap.wmp", *["id1000sr.bmp"] * (a[0] != "so.tph"))), (("so.tph", 1), ("os_dois.tph", 1), ("os_dois.tph", 2)))
    a, d = so["worldmap.wmp"][0], uma["worldmap.wmp"][0]
    la, ld = linhas(a), linhas(d)
    muda = {k: v for k, v in ld.items() if v != la[k]}
    # Easthaven nao tinha ligacao e ganha a mesma nas quatro bordas; Kuldahar guarda as do oeste e ganha uma no fim (a borda so abre o mapa se o lado dela tiver ligacao)
    assert d == duas["worldmap.wmp"][0] and len(d) == len(a) + (1 + 1 + len(la[("id2100", 1)])) * m.LIG
    assert set(muda) == {("id1000", q) for q in range(4)} | {("id2100", 1)}
    assert all(la[k] == v[:-1] for k, v in muda.items()) and all(la[("id1000", q)] == [] for q in range(4)) and la[("id2100", 1)]
    ponta = lambda v: (v[-1][0], m.txt(v[-1][1][:32]), struct.unpack_from("<I", v[-1][1], 32)[0])  # noqa: E731
    assert {(k[0], *ponta(v)) for k, v in muda.items()} == {("id1000", "id2100", "frwmapw", 10), ("id2100", "id1000", "fr1200", 10)}
    # desenho e marcas de cada lugar: iguais
    _m, na, oa, _ol, _nl = m.tabela(a)
    assert all(a[oa + m.AREA * i:oa + m.AREA * i + 0x50] == d[oa + m.AREA * i:oa + m.AREA * i + 0x50] for i in range(na))

    # o terreno: so 21 linhas da borda leste viram saida (cor 14)
    from lojas_itens import Leitor
    antes, depois = Leitor(JOGO).ler("id1000sr", "bmp"), uma["id1000sr.bmp"][0]
    muda = [(x, y) for i, (p, q) in enumerate(zip(antes, depois, strict=True)) if p != q for x, y in [((i - 118) % 120, 239 - (i - 118) // 120)] if (p, q) == (0x11, 0xEE)]
    assert sum(p != q for p, q in zip(antes, depois)) == len(muda) == 21 and {x for x, _ in muda} == {119} and [y for _, y in sorted(muda, key=lambda z: z[1])] == list(range(186, 207))
    assert depois == duas["id1000sr.bmp"][0]

    t = uma["id1105"][1]
    assert uma["id1105"][0] == duas["id1105"][0]
    assert t.count('RevealAreaOnMap("ID1000")') == 4 == t.count('SetGlobal("Move_To_HoW","GLOBAL",1)')
    assert t.count('AddWorldmapAreaFlag("ID1000",VISIBLE_EXPLORABLE)') == 4
    assert re.sub(r'\s*(RevealAreaOnMap\("ID1000"\)|AddWorldmapAreaFlag\("ID1000",VISIBLE_EXPLORABLE\))', "", t) == so["id1105"][1]
