"""test_provar_virtude.py - as pecas da prova em partida do 2200, 2210 e 2220: a conversa aberta na fala certa fica com a acao instalada; o juiz reprova cada falha"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_virtude as p  # noqa: E402
from cores_da_fala import grafo  # noqa: E402
from crash_eet import tem_marca  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

CONG = Path.home() / "Jogos/_prova-congelada"
LOG = "".join(f"UVREF conta {k} {v}\n" for k, v in dict(comeco=11, paga1=11, paga2=11, bom=12, solta=13, chantagem=12, cena=12, mau=11, furto=10, vale=10, uvpcon=10, uvpmor=5).items()).replace("UVREF conta cena", "UVREF responde x\nUVREF conta cena") + "UVREF morto uvpcon 1\nUVREF morto uvpmor 1\nUVREF fim\n"
BIB = "carteira -1 10\nmorte -5 5\n"
SAVES = {"antes": (11.0, 100, {}), "pagos": (11.0, 100 + p.PAGA, {}), "controle": (11.0, 9, {}), "fim": (6.0, 9, {})}


@pytest.mark.skipif(not tem_marca(CONG, "uvvirtud.2da"), reason="sem a congelada com o 2200")
def test_a_fala_abre_com_a_acao_instalada():
    l = Leitor(CONG)
    novos = p.arquivos(l)
    for n, (d, f, r) in p.FALAS.items():
        era, g = grafo({d: l.ler(d, "dlg")}), grafo({n: novos[f"{n}.dlg"]})
        abre = [k for k, v in g.items() if v[0]]
        assert abre == [(n, f)] and g[n, f][0] == "True()" and g[n, f][1] == era[d, f][1]
        (um,) = g[n, f][2]
        assert um[1:3] == era[d, f][2][r][1:3] and um[3] is None and not um[0]
    for n, marca in (("uvpsol", "UVA_B_palern"), ("uvpcha", "UVA_M_bdmaxwel"), ("uvpcen", "UVA_M_bdmaxwel")):
        assert marca in grafo({n: novos[f"{n}.dlg"]})[n, p.FALAS[n][1]][2][0][2], n
    assert "25750" in grafo({"uvpleh": novos["uvpleh.dlg"]})["uvpleh", 23][2][0][2] and "UVVIRT" in grafo({"uvpmau": novos["uvpmau.dlg"]})["uvpmau", 3][2][0][2]
    assert novos["uvpmor.cre"][0x273] == 155 and novos["uvpcon.cre"][0x273] == 2 and struct.unpack_from("<H", novos["uvpdedo.spl"], 0x9A)[0] == 91


def test_juiz():
    assert p.julgar(LOG, BIB, SAVES)[0] == 0, p.julgar(LOG, BIB, SAVES)
    for velho, novo in (("bom 12", "bom 11"), ("mau 11", "mau 12"), ("solta 13", "solta 12"), ("chantagem 12", "chantagem 13"), ("cena 12", "cena 11"), ("furto 10", "furto 11"), ("uvpcon 10", "uvpcon 9"), ("conta uvpmor 5", "conta uvpmor 10")):
        assert p.julgar(LOG.replace("conta " + velho if "conta" not in velho else velho, "conta " + novo if "conta" not in novo else novo), BIB, SAVES)[0] == 1, velho
    assert p.julgar(LOG.replace("UVREF responde x\n", ""), BIB, SAVES)[0] == 1  # a segunda conversa nao abriu
    assert p.julgar(LOG, "", SAVES)[0] == 1 and p.julgar(LOG, BIB, SAVES | {"pagos": SAVES["antes"]})[0] == 1 and p.julgar(LOG, BIB, SAVES | {"fim": SAVES["antes"]})[0] == 1
    assert p.julgar(LOG.replace("uvpmor 1", "uvpmor 0"), BIB, SAVES)[0] == 2 and p.julgar(LOG.replace("UVREF fim", ""), BIB, SAVES)[0] == 2 and p.julgar(LOG, BIB, SAVES | {"fim": None})[0] == 2


def test_alvo_leva_so_o_objeto():
    cre = bytearray(0x2D4 + 80)
    cre[:8] = b"CRE V1.0"
    struct.pack_into("<III", cre, 0x2B8, 0x2D4, 0x2D4, 0)
    d = p.com_objeto(bytes(cre), "RING01")
    casas, itens, n = struct.unpack_from("<III", d, 0x2B8)
    v = struct.unpack_from("<40h", d, casas)
    assert n == 1 and d[itens:itens + 6] == b"RING01" and len(d) == itens + 20 and v[21] == 0 and v[38] == 1000 and set(v) == {0, -1, 1000}
