import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_passagem as p  # noqa: E402


def test_sav_e_bolsa():
    sto = p.encher(b"STORV1.0" + bytes(0x9C - 8), p.NA_BOLSA)
    lido = p.ler_sav(p.por_no_sav(b"SAV V1.0", "BAG01.STO", sto))
    assert p.itens_sto(lido["BAG01.STO"]) == collections.Counter(dict(p.NA_BOLSA))


def test_baus():
    are = bytearray(0x11C)
    struct.pack_into("<IHHI", are, 0x70, 0x11C, 1, 2, 0x11C + 0xC0)
    bau = bytearray(0xC0)
    bau[:5] = b"Cofre"
    struct.pack_into("<II", bau, 0x40, 0, 2)
    are += bau + b"SW1H16".ljust(20, b"\0") + b"BAG01".ljust(20, b"\0")
    assert p.baus(bytes(are)) == {"Cofre": ["SW1H16", "BAG01"]}


def parada(area, itens, baus=None, ouro=10):
    return {"area": area, "ouro": ouro, "fichas": {}, "itens": collections.Counter(itens), "baus": baus or {}, "bolsa": collections.Counter(A=1)}


def test_comparar_acusa_so_o_que_se_perdeu():
    t = ["SW1H16", "BAG01"]
    ok = {"bg1": parada("BG2600", t), "palacio": parada("BD0103", [], {("BD0103.ARE", "PlayerChest00"): t}), "pegou": parada("BD0103", t),
          "masmorra": parada("AR0602", [], ouro=0), "saida": parada("AR0700", [], {("AR0700.ARE", "UVESCOMB"): t})}
    assert p.comparar(ok) == []
    ok["saida"]["baus"] = {("AR0700.ARE", "UVESCOMB"): t[1:]}
    assert p.comparar(ok) == ["saida: sumiu {'SW1H16': 1}"]


def test_toda_viagem_seleciona_a_equipe():
    viagens = [x for _, x in p.fases() if "MoveToArea" in x]
    assert viagens and all(x.count("game:SelectAll() uvC:MoveToArea(") == x.count("MoveToArea(") for x in viagens)


def test_a_metade_da_furtividade_fora_da_mata_e_do_lugar():
    ficha = lambda *e: {"vida max": 1, "niveis": 1, "atributos": 1, "sabe": collections.Counter(), "memo": collections.Counter(), "efeitos": collections.Counter(e)}  # noqa: E731
    dif = lambda *e: p.c.diferencas(p.c.sem_terreno(ficha()), p.c.sem_terreno(ficha(*e)))  # noqa: E731
    assert dif((275, 50, "UVRN11B"), (59, 50, "UVRN11B"), (59, -10, "UVST09B")) == []
    assert dif((275, 50, "UVRN11A")) and dif((59, 25, "UVRN11B")) and dif((0, 50, "UVRN11B"))  # outro feitico, outro numero, outro efeito: acusa


def test_a_imoen_da_masmorra_entra_se_houver_vaga():
    x = {"vida max": 1, "niveis": 1, "atributos": 1, "sabe": collections.Counter(), "memo": collections.Counter(), "efeitos": collections.Counter(), "xp": 0, "feitos": 0}
    def ruins(antes, na_masmorra, no_palacio=None):
        l = {n: {**parada(a, []), "fichas": {q: x for q in antes}} for n, a in [("bg1", "BG2600"), *p.PARADAS] if n != "bg1"} | {"bg1": {**parada("BG2600", []), "fichas": {q: x for q in antes}}}
        l["masmorra"]["fichas"] = l["saida"]["fichas"] = {q: x for q in na_masmorra}
        l["palacio"]["fichas"] = {q: x for q in no_palacio or antes}
        return [r for r in p.comparar(l) if "equipe [" in r]
    assert ruins("AB", ["A", "B", "Imoen2"]) == []
    assert len(ruins("AB", ["A", "Imoen2"])) == 2 and len(ruins("AB", ["A", "B", "Outra"])) == 2  # sumiu alguem, ou entrou quem nao devia
    assert len(ruins("ABCDEF", [*"ABCDEF", "Imoen2"])) == 2 and len(ruins("AB", "AB", ["A", "B", "Imoen2"])) == 1  # sem vaga, ou cedo demais
