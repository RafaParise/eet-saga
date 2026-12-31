import json
import struct
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import criaturas_originais as c


class Tab:
    classe = {2: "fighter", 7: "fighter_mage", 101: "ankheg", 5: "skeleton"}
    tac0 = {"fighter": {n: 21 - n for n in range(1, 51)}, "mage": {n: 20 for n in range(1, 51)}}
    salva = {q: [{n: max(v - n, 2) for n in range(1, 51)}] * 5 for q, v in (("war", 17), ("wiz", 14))}
    SALVA = c.Tabelas.SALVA


def cre(vida=10, classe=101, niveis=(1, 0, 0), itens=(), mao={}, **n):
    """CRE minimo: cabecalho, itens, lugares e, no fim, 4 bytes de efeito para ver se a secao anda"""
    b = bytearray(0x2D4 + 20 * len(itens))
    b[:8] = b"CRE V1.0"
    struct.pack_into("<HH", b, 0x24, vida, vida)
    b[0x52], b[0x54:0x59], b[0x273], b[0x234:0x237] = 20, bytes([20] * 5), classe, bytes(niveis)
    for i, r in enumerate(itens):
        b[0x2D4 + 20 * i:0x2D4 + 20 * i + 8] = r.encode().ljust(8, b"\0")
    fim = len(b)
    struct.pack_into("<3I", b, 0x2B8, fim, 0x2D4, len(itens))
    struct.pack_into("<I", b, 0x2C4, fim + 80)
    b += struct.pack("<40h", *[mao.get(q, -1) for q in range(40)]) + b"FXFX"
    for o, v in n.values():
        b[o] = v
    return bytes(b)


def itm(dado=(1, 8), magia=0, efeitos=0, nome=7):
    b = bytearray(0x72 + 56)
    struct.pack_into("<i", b, 8, nome)
    struct.pack_into("<I", b, 0x60, magia)
    struct.pack_into("<IH", b, 0x64, 0x72, 1)
    b[0x72 + 0x18], b[0x72 + 0x16] = dado
    struct.pack_into("<H", b, 0x72 + 0x1E, efeitos)
    return bytes(b)


def test_vida_maxima_so_sobe_e_segue_a_classe():
    assert c.vida_maxima(cre(10, 2, (12, 1, 1))) == (99, 99)            # 9d10 + 3x3
    assert c.vida_maxima(cre(200, 2, (12, 1, 1))) == (200, 200)
    assert c.vida_maxima(cre(10, 7, (6, 6, 1))) == (42, 42)             # (60 + 24) / 2
    assert c.vida_maxima(cre(10, 101, (6, 30, 0))) == (48, 48)          # monstro: d8, so o primeiro nivel
    assert c.vida_maxima(cre(10, 2, (12, 1, 1), morto=(0x21, 8))) == (10, 10)
    assert c.vida_maxima(cre(10, 2, (12, 1, 1)), "riftcr04") == (10, 10)


def test_classe_dupla_desconta_o_nivel_antigo():
    assert c.vida_maxima(cre(10, 7, (5, 8, 1), dupla=(0x10, 8)))[1] == 5 * 10 + 3 * 4
    assert c.vida_maxima(cre(10, 7, (8, 5, 1), dupla=(0x10, 16)))[1] == 5 * 4 + 3 * 10


def test_scs_nunca_piora():
    b = c.scs(cre(classe=2, niveis=(7, 1, 1)), Tab)
    assert b[0x52] == 14 and list(b[0x54:0x59]) == [10] * 5
    b = c.scs(cre(classe=2, niveis=(7, 1, 1), t=(0x52, 3), s=(0x54, 1)), Tab)
    assert b[0x52] == 3 and list(b[0x54:0x59]) == [1, 10, 10, 10, 10]
    assert c.scs(cre(classe=101, niveis=(6, 30, 0)), Tab)[0x235] == 1
    assert c.scs(cre(classe=0, niveis=(21, 1, 1)), Tab)[0x52] == 0      # classe sem simbolo


def test_esqueleto_ganha_resistencia():
    b = c.scs(cre(classe=5), Tab)
    assert [b[o] for o in (0x59, 0x5A, 0x5B, 0x5F, 0x60, 0x62, 0x63)] == [0, 100, 100, 100, 100, 50, 50]


def test_numero_volta_com_a_camada_por_cima_e_rodar_de_novo_nao_muda():
    o, m = cre(144, niveis=(18, 0, 0), t=(0x52, 9)), cre(80, niveis=(18, 0, 0), t=(0x52, 11))
    hoje = c.camadas(m, Tab)
    assert struct.unpack_from("<H", hoje, 0x26)[0] == 144 and hoje[0x52] == 2     # a camada ja tinha igualado as duas pontas
    o, m = cre(350, niveis=(18, 0, 0), t=(0x48, 0xF4)), cre(220, niveis=(18, 0, 0), t=(0x48, 0xF9))
    novo, trocas, outra = c.numeros(o, m, c.camadas(m, Tab), Tab)
    assert struct.unpack_from("<H", novo, 0x26)[0] == 350 and novo[0x48] == 0xF4 and not outra
    assert {x[0] for x in trocas} == {"vida atual", "vida", "CA"}
    assert c.numeros(o, m, novo, Tab) == (novo, [], [])


def test_outra_mao_fica():
    o, m = cre(e=(0x14, 100)), cre(e=(0x14, 40))
    hoje = c.camadas(cre(e=(0x14, 0)), Tab)
    novo, trocas, outra = c.numeros(o, m, hoje, Tab)
    assert novo == hoje and trocas == [] and outra == [["experiencia", 0x14, 40, 0, 100]]


GOLPES = {"FORTE": 3, "FRACA": 1, "IGUAL": 3}


def troca(o, m, h):
    return c.armas(o, m, h, lambda r: r, lambda r: r, GOLPES.get, GOLPES.get)


def test_arma_volta_e_o_resto_fica():
    o = cre(itens=("ELMO", "FORTE"), mao={0: 0, 9: 1})
    m = cre(itens=("FRACA",), mao={9: 0})
    h = cre(itens=("POCAO", "FRACA"), mao={18: 0, 9: 1})
    novo, trocas, fica = troca(o, m, h)
    assert trocas == [["arma", 9, "FRACA", "FORTE"]] and not fica
    assert {q: r for q, (_, r) in c.lugares(novo).items()} == {18: "POCAO", 9: "FORTE"} and len(novo) == len(h)
    assert troca(o, m, novo) == (novo, [], [])


def test_arma_tirada_pelo_mod_volta_com_as_secoes_no_lugar():
    o, m = cre(itens=("FORTE",), mao={9: 0}), cre(itens=("POCAO",), mao={18: 0})
    novo, trocas, _ = troca(o, m, m)
    assert trocas and {q: r for q, (_, r) in c.lugares(novo).items()} == {18: "POCAO", 9: "FORTE"}
    fx = struct.unpack_from("<I", novo, 0x2C4)[0]
    assert novo[fx:] == b"FXFX" and struct.unpack_from("<I", novo, 0x2BC)[0] == 0x2D4


def test_armas_que_ficam_dizem_o_motivo():
    def motivo(u, v, w):
        f = [cre(itens=(x,) if x else (), mao={9: 0} if x else {}) for x in (u, v, w)]
        novo, trocas, fica = troca(*f)
        assert novo == f[2] and not trocas
        return fica[0][4].split(",")[0]
    assert motivo("RNDTRE40", "FRACA", "FRACA") == "tabela de sorteio"
    assert motivo("FORTE", "IGUAL", "IGUAL") == "mesmos numeros"
    assert motivo("", "FRACA", "FRACA") == "arma a mais que o mod deu"
    assert motivo("FORTE", "FRACA", "POCAO") == "outra mao trocou depois do mod"


def test_arma_que_o_2770_juntou_vale_pela_que_ficou(monkeypatch):
    ficha = lambda r: cre(itens=(r,), mao={9: 0})  # noqa: E731
    itens = {("iwd", "WELEM"): itm((2, 8)), ("eet", "FICOU"): itm((2, 8)), ("eet", "FRACA"): itm((1, 4)), ("eet", "S1-8"): itm()}
    s = SimpleNamespace(jogo=None, tab=Tab, do_iwd={"WELEM"}, item=lambda k, r: itens.get((k, r)), criaturas=lambda: [("LOBO", ficha("WELEM"), ficha("FRACA"), ficha("FICOU"))])
    monkeypatch.setattr(c.t, "item", lambda r, _: r)
    monkeypatch.setattr(c.enxuga, "trocados", lambda *_: {"welem": "ficou"})
    assert c.planejar(s) == ({}, {})
    monkeypatch.setattr(c.enxuga, "trocados", lambda *_: {})
    assert "WELEM.ITM" in c.planejar(s)[0]


def test_escolher_arma():
    iwd = {"A": itm((2, 8), 2), "B": itm((1, 12)), "C": itm((3, 6)), "D": itm((1, 4), efeitos=2)}.get
    eet = {"S1-8": itm(nome=99), "IDA": itm((2, 8), 2), "B": itm((1, 12), 1)}.get
    novos = {}
    assert c.escolher("A", iwd, eet, novos) == "IDA" and not novos       # ja existe com ID na frente
    assert c.escolher("B", iwd, eet, novos) == "UOB"                     # homonimo com outro numero
    assert c.escolher("C", iwd, eet, novos) == "C"
    assert c.escolher("D", iwd, eet, novos) is None                      # efeito nao se leva as cegas
    assert set(novos) == {"UOB", "C"} and struct.unpack_from("<i", novos["C"], 8)[0] == 99 and c.golpe(novos["C"]) == c.golpe(iwd("C"))
    assert c.escolher("B", iwd, {**{"UOB": novos["UOB"]}, "B": itm((1, 12), 1)}.get, {}) == "UOB"   # segunda rodada


def test_gravar_e_desfazer(tmp_path):
    ov = tmp_path / "override"
    ov.mkdir()
    (ov / "orc.cre").write_bytes(b"velho")
    (ov / "lobo.CRE").write_bytes(b"lobo")
    c.gravar(tmp_path, {"ORC.CRE": b"novo", "ARMA.ITM": b"arma", "LOBO.CRE": b"lobo2"})
    c.gravar(tmp_path, {"ORC.CRE": b"novo2"})                            # a guarda continua sendo a primeira
    assert {p.name: p.read_bytes() for p in ov.iterdir()} == {"orc.cre": b"novo2", "ARMA.ITM": b"arma", "lobo.CRE": b"lobo2"}
    (ov / "lobo.CRE").write_bytes(b"de outro")
    assert c.desfazer(tmp_path) == [("LOBO.CRE", "alguem mexeu depois")]
    assert {p.name: p.read_bytes() for p in ov.iterdir()} == {"orc.cre": b"velho", "lobo.CRE": b"de outro"}
    assert list(json.loads((tmp_path / c.GUARDA / "registro.json").read_text())) == ["LOBO.CRE"]
    (ov / "lobo.CRE").write_bytes(b"lobo2")
    assert c.desfazer(tmp_path) == [] and not (tmp_path / c.GUARDA).exists()


def test_tabelas_do_jogo():
    assert c.ler_ids("IDS V1.0\n1 MAGE\n2 FIGHTER\n2 OUTRO\n0x7 FIGHTER_MAGE\n") == {1: "mage", 2: "fighter", 7: "fighter_mage"}
    d = c.ler_2da("2DA V1.0\n0\n 1 2 3\nFIGHTER 20 19 *\n")
    assert d == {"fighter": {"1": 20, "2": 19}} and c.Tabelas.cheia(d["fighter"], 20)[50] == 19
