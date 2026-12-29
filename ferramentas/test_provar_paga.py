"""test_provar_paga.py - as pecas da prova em partida das pagas, do furto em loja e da doacao: a acao instalada fica intacta; o juiz reprova cada falha"""
import collections
import copy
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_paga as p  # noqa: E402
from cores_da_fala import grafo  # noqa: E402
from crash_eet import tem_marca  # noqa: E402
from lojas_itens import Leitor, ler_sto  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-virtude"
LOG = "".join(f"UVREF conta {k} {v}\n" for k, v in dict(comeco=11, loja=9, compra=9, furto=8, doou=8).items()) + \
    "".join(f"UVREF ouro {k} {v}\n" for k, v in dict(loja=500, compra=490, furto=490, templo=30490, doou=10490).items()) + "UVREF fim\n"
BIB = "entrou 0 0\nloja -1 8\n"


def saves():
    um = {"xp": [100, 200, 300, 400, 500], "ouro": 50, "rep": 11.0, "itens": collections.Counter()}
    out = {"antes": um}
    for n, (_, _, _, cada, equipe, ouro) in p.PAGAS.items():
        um = {**um, "xp": [x + cada + equipe // 5 for x in um["xp"]], "ouro": um["ouro"] + ouro}
        out[n] = um
    out["fim"] = {**um, "rep": 12.0, "itens": collections.Counter({p.COMPRA: 1, p.FURTO: 1})}
    return copy.deepcopy(out)


@pytest.mark.skipif(not tem_marca(COPIA, "uvmaupag.2da"), reason="sem a copia com o 2220")
def test_a_fala_abre_com_a_acao_instalada():
    l = Leitor(COPIA)
    novos = p.arquivos(l)
    for n, (d, f, r, *_) in p.PAGAS.items():
        era, g = grafo({d: l.ler(d, "dlg")}), grafo({n: novos[f"{n}.dlg"]})
        assert [k for k, v in g.items() if v[0]] == [(n, f)]
        (um,) = g[n, f][2]
        assert um[1:3] == era[d, f][2][r][1:3] and um[3] is None and not um[0]
    assert all(p.nomes(l)) and {p.COMPRA, p.FURTO} <= {i for i, *_ in ler_sto(l.ler(p.LOJA, "sto"))[2]}
    assert l.ler(p.LOJA, "sto")[0x10] & 8 and l.ler(p.TEMPLO, "sto")[0x10] & 16


def test_roteiro_espera_o_que_a_partida_escreve():
    texto = p.lua("A", "B")
    for x in p.roteiro():
        if x.startswith("log:UVREF"):
            assert re.search(r"uvLog\('" + x[len("log:UVREF."):] + r"\b", texto), x
    na_loja = [x for _, x, dentro in p.fases("A", "B") if dentro]
    assert len(na_loja) == 8 and not any("SaveGame" in x or "StartStore" in x for x in na_loja)


def test_juiz():
    assert p.julgar(LOG, BIB, saves())[0] == 0, p.julgar(LOG, BIB, saves())
    for velho, novo in (("conta compra 9", "conta compra 8"), ("conta furto 8", "conta furto 9"), ("conta doou 8", "conta doou 9"), ("ouro compra 490", "ouro compra 500"),
                        ("ouro furto 490", "ouro furto 480"), ("ouro doou 10490", "ouro doou 30490"), ("conta comeco 11", "conta comeco 0"), ("UVREF fim", "(o jogo morreu)")):
        assert velho in LOG and p.julgar(LOG.replace(velho, novo), BIB, saves())[0] == 1, velho
    assert p.julgar(LOG, "", saves())[0] == 1 and p.julgar(LOG, BIB + "loja -1 7\n", saves())[0] == 1
    for muda in [lambda s, n=n: s[n]["xp"].__setitem__(4, s[n]["xp"][4] + 1) for n in p.PAGAS] + [
            lambda s: s["uvptre"].update(ouro=50), lambda s: s["fim"].update(rep=11.0), lambda s: s["fim"]["itens"].pop(p.FURTO), lambda s: s["fim"]["itens"].pop(p.COMPRA)]:
        s = saves()
        muda(s)
        assert p.julgar(LOG, BIB, s)[0] == 1
    for log in (LOG.replace("UVREF fim", ""), LOG + "UVREF NAO ACHOU x em 3", LOG + "UVREF ERRO x", LOG + "UVREF botao false", LOG.replace("UVREF ouro templo 30490\n", "")):
        assert p.julgar(log, BIB, saves())[0] == 2
    assert p.julgar(LOG, BIB, saves() | {"uvpnal": None})[0] == 2
