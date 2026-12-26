"""decidir_itens.py com item inventado: nada do jogo aqui"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decidir_itens as g  # noqa: E402


def efeito(op, p1=0, p2=0, pa=100, rr=b""):
    return struct.pack("<HBBiiBBIBB8sIIII4x", op, 1, 0, p1, p2, 2, 0, 0, pa, 0, rr, 0, 0, 0, 0)


def item(cat=25, pericia=92, marcas=4, efeitos=(), dano=8, icone=b"IAX", marca_ataque=1):
    d = bytearray(0x72)
    d[:8] = b"ITM V1  "
    struct.pack_into("<IH", d, 0x18, marcas, cat)
    d[0x31] = pericia
    struct.pack_into("<IHIHH", d, 0x64, 0x72, 1, 0x72 + 56, 0, len(efeitos))
    a = bytearray(56)
    a[0], a[4:4 + len(icone)] = 1, icone
    struct.pack_into("<h", a, 0x16, dano)
    struct.pack_into("<I", a, 0x26, marca_ataque)
    return bytes(d + a + b"".join(efeitos))


def ficha(nome="Machado", texto="um machado", **k):
    return {"d": item(**k), "nome": nome, "texto": texto}


def acusa(itens, chega=None):
    return [(c, i) for c, i, _ in g.acusar(itens, set(itens) if chega is None else chega, {"iax"})]


def test_arma_sem_pericia_so_conta_se_chega_e_se_move():
    assert acusa({"a": ficha(pericia=0)}) == [("SEM PERICIA", ("a",))]
    assert acusa({"a": ficha(pericia=0)}, set()) == []
    assert acusa({"a": ficha(pericia=0, marcas=0)}) == []
    assert acusa({"a": ficha(cat=5, pericia=0)}) == []  # municao nao tem pericia


def test_icone_que_nao_existe_e_falta_de_texto():
    assert acusa({"a": ficha(icone=b"NAOHA")}) == [("ICONE", ("a",))]
    assert acusa({"a": ficha(texto="")}) == [("SEM TEXTO", ("a",))]


def test_repetido_so_quando_muda_o_jogo():
    cor, quebra = efeito(7, 3, 4), efeito(146, 1, 1, pa=1, rr=b"AX1H01")
    assert acusa({"a": ficha(), "b": ficha(efeitos=[cor, quebra], marca_ataque=3)}) == []
    assert acusa({"a": ficha(), "b": ficha(dano=10)}) == [("REPETIDO", ("a", "b"))]
    assert acusa({"a": ficha(), "b": ficha(efeitos=[efeito(102, 0, 2)])}) == [("REPETIDO", ("a", "b"))]
    assert acusa({"a": ficha(), "b": ficha(dano=10, texto="outro texto")}) == []  # o jogador le a diferenca


def test_decisao_cobre_todos_e_motivo_de_repetido_deixa_um_de_fora():
    itens = {"a": ficha(), "b": ficha(dano=10), "c": ficha(pericia=0, nome="x"), "garra": ficha(nome="y")}
    chega = {"a", "b", "c"}
    m = [{"classe": "REPETIDO", "item": "b", "motivo": "original"}]
    dec, ruins = g.decidir(itens, chega, g.acusar(itens, chega, {"iax"}), m)
    assert {k: v[0] for k, v in dec.items()} == {"a": "MOTIVO", "b": "MOTIVO", "c": "DEFEITO", "garra": "INTERNO"}
    assert [r[0] for r in ruins] == ["SEM PERICIA"]
    assert g.motivo("REPETIDO", ("a", "b", "d"), m) is None
    assert g.motivo("SEM PERICIA", ("a",), [{"classe": "SEM PERICIA", "item": "b", "motivo": "z"}]) is None
