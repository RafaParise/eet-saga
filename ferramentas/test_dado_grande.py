import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dado_grande as m  # noqa: E402


def item(pericia=90, duas=False, tipo=20, golpe=1):
    b = bytearray(0x72 + 0x38 + 2 * 0x30)
    b[:4] = b"ITM "
    struct.pack_into("<IH", b, 0x18, 2 if duas else 0, tipo)
    b[0x31] = pericia
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x38, 0, 1)
    b[0x72] = golpe
    struct.pack_into("<HH", b, 0x72 + 0x1E, 1, 1)
    struct.pack_into("<H", b, 0x72 + 0x38, 7)
    struct.pack_into("<H", b, 0x72 + 0x38 + 0x30, 9)
    return bytes(b)


def test_ganho_do_livro():
    certo = {(90, False): 2, (89, False): 2, (89, True): 4, (93, True): 5, (94, False): 1, (91, False): 1, (98, True): 2, (99, True): 2, (97, True): 1}
    assert {k: m.ganho(item(*k)) for k in m.TABELA} == certo
    assert m.ganho(item(100, tipo=23)) == 1 and m.ganho(item(100, tipo=22)) == 0
    assert m.ganho(item(101)) == m.ganho(item(115)) == m.ganho(item(97)) == 0  # maca, clava e martelo nao perdem
    assert m.ganho(item(98, True, golpe=2)) == 0


def test_marcar():
    ms = [(128, m.CLASSE, False), (113, m.RACA, True)]
    b = m.marcar(item(), 2, ms)
    assert m.tem(b) == [(128, 5, 0), (113, 4, 2)]
    oe, = struct.unpack_from("<I", b, 0x6A)
    assert struct.unpack_from("<H", b, oe + 0x30 * struct.unpack_from("<H", b, 0x72 + 0x20)[0])[0] == 9


def test_marcas():
    ms = m.marcas()
    d = {(i, ids): g for i, ids, g in ms}
    assert len(d) == len(ms)
    assert d[113, 4] and d[142, 4] and d[146, 4] and d[110, 4] and d[128, 5] is False  # ogro, gigante, dragao e gnoll; o ogrillon nao
    assert (1, 4) not in d and (124, 4) not in d and (123, 4) not in d and (121, 4) not in d  # humano, devorador, observador e demonio
    ordem = [ids for _, ids, _ in ms]
    assert ordem == sorted(ordem, reverse=True)  # classe antes de raca


def test_texto():
    t = "ESTATÍSTICAS:\n\nPACA0: +1\nDano: 1d8+1 (corte)\nFator de Velocidade: 4\nTipo de Dano: Corte"
    n = m.texto(t, 2)
    assert "Dano: 1d8+1 (corte)\nDano contra criaturas grandes: +2\nFator" in n and n.count(m.LINHA) == 1
    assert m.texto(n, 2) == n and m.texto("Só história.", 2) == "Só história."
