import re

import armas_fracas as a


def test_as_listas_do_mod_sao_as_aprovadas():
    p, r = a.do_mod()
    assert {k: len(v) for k, v in p.items()} == {"taerum": 5, "ulgoth": 7, "bdwaizah": 6, "kusmith": 1, "53heggr": 1, "60sheemi": 1}
    assert {k: [i for _, i, _ in v] for k, v in r.items()} == {"bg1001": ["uvj746", "uvj175"], "bd3000": ["uvj211", "uvj209", "uvj303", "uvj302"], "iw5000": ["sw1id45", "sw1id51"]}
    assert "sw1h51" not in str(p) + str(r)  # a Furia Celestial fica no BG2


def test_toda_arma_comum_entra_na_lista_de_dentro_do_tph():
    t = (a.LIB / "armas_fracas.tph").read_text()
    dentro = set(re.search(r"PATCH_FOR_EACH uv_i IN (.*?) BEGIN", t).group(1).split())
    assert dentro == {i for v in a.comuns(t).values() for i in v}


def test_o_que_o_roteiro_poe_ele_tira_e_nunca_vende_a_quem_ja_teve():
    for p in a.LIB.glob("armas_fracas_*.baf"):
        blocos = p.read_text().split("END\n")
        for loja, item, marca in a.unicas(p.read_text()):
            meus = [b for b in blocos if f'"{marca}"' in b]
            poe = [b for b in meus if "AddStoreItem" in b]
            tira = [b for b in meus if f'RemoveStoreItem("{loja}","{item}",1)' in b]
            assert len(poe) == len(tira) == 1
            assert re.search(r'GlobalLT\("UVJ\d+","GLOBAL",98\)', poe[0]) and f'Global("{marca}","GLOBAL",0)' in poe[0]
            assert f'SetGlobal("{marca}","GLOBAL",2)' in tira[0]
        assert all("Continue()" in b for b in blocos if "THEN" in b)


class Jogo:
    def __init__(self, lojas, roteiros):
        self.a = {**{(k, "sto"): v for k, v in lojas.items()}, **{(k, "bcs"): v for k, v in roteiros.items()}, ("x1", "itm"): b"ITM "}

    def ler(self, n, e):
        return self.a.get((n, e))


def test_acusa_loja_sem_a_arma_e_roteiro_mudo(monkeypatch):
    monkeypatch.setattr(a, "ler_sto", lambda d: (0, 0, [(i, 1, False) for i in d]))
    r = {"ar": [("lj", "x1", "UVP309_1")]}
    certo = Jogo({"lj": ["A1"]}, {"ar": b'GLOBALUVP309_1 "lj" "x1"'})
    assert a.faltas(certo, {"lj": ["a1"]}, r) == []
    assert len(a.faltas(Jogo({"lj": []}, {}), {"lj": ["a1"]}, r)) == 2
