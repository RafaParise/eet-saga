"""P317: a leitura do save reprova poder que nao pegou, e o conserto entra so nos poderes da prova"""
import shutil
import struct
import tempfile
from pathlib import Path

import pytest

import provar_poderes_dados as d

JOGOS = Path.home() / "Jogos"
ANTES = [JOGOS / n for n in ("_prova-luth5", "_prova-luth4", "_prova-virtude")]  # cópias de ANTES do conserto: numa já consertada o teste não prova nada
COPIA = next((c for c in ANTES if c.is_dir()), ANTES[0])  # sumiram todas: falha, não pula (01/01/2027)


def ficha(vida, *efs):
    b = bytearray(0x2D4)
    struct.pack_into("<h", b, 0x24, vida)
    struct.pack_into("<II", b, 0x2C4, 0x2D4, len(efs))
    for op, de in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        e[0x8C:0x94] = de.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def test_julgar():
    cheio = {d.HEROI: ficha(400), d.ALVO: ficha(900)}
    assert d.julgar("IBODHI4", cheio, {**cheio, d.ALVO: ficha(890)}) is None and d.julgar("IBODHI4", cheio, cheio)
    assert d.julgar("BGWI930", cheio, {**cheio, d.ALVO: ficha(900, (5, "BGWI930"))}) is None
    assert d.julgar("BGWI930", cheio, {**cheio, d.ALVO: ficha(900, (5, "SPWI104"))}) and d.julgar("BGWI930", cheio, {**cheio, d.HEROI: ficha(400, (5, "BGWI930"))})
    assert d.julgar("UVPR801", {}, cheio)


def test_cada_poder_tem_passo_e_fase():
    t, f = d.passos(), " ".join(x for _, x in d.fases(lambda a: a, (0, 0)))
    for k, (p, (_, quem, _)) in enumerate(d.TODOS.items(), 1):
        assert f"salvo{k}[.]" in t and f"salvo{k}." in f and (f"foto:m{k} clique" in t) == (quem == d.ALVO)


def test_ficha_ganha_os_natos_e_guarda_o_que_tinha():
    b = bytearray(0x2D4)
    velho = b"SPWI101\0" + struct.pack("<HH", 0, 1)
    info = struct.pack("<HHHHII", 0, 1, 1, 1, 0, 1) + struct.pack("<HHHHII", 0, 0, 0, 2, 1, 0) + struct.pack("<HHHHII", 0, 1, 1, 0, 1, 1)
    pronto = b"SPWI101\0" + struct.pack("<I", 1) + b"SPPR101\0" + struct.pack("<I", 0)
    struct.pack_into("<6I", b, 0x2A0, 0x2D4, 1, 0x2D4 + 12, 3, 0x2D4 + 12 + 48, 2)
    gam = bytearray(0x40)
    struct.pack_into("<I", gam, 0x20, 0x30)
    cre = bytes(b + velho + info + pronto)
    struct.pack_into("<II", gam, 0x34, 0x40, len(cre))
    f = d.md.heroi(d.dar_ao_heroi(bytes(gam) + cre, ["IWPR801", "IBODHI4"]))
    assert d.t.natos(f) == {"IWPR801": 2, "IBODHI4": 2}
    ko, kn, io, ni, mo, mn = struct.unpack_from("<6I", f, 0x2A0)
    assert (kn, ni, mn) == (3, 3, 6) and f[ko:ko + 12] == velho
    linhas = [struct.unpack_from("<HHHHII", f, io + 16 * k) for k in range(3)]
    assert [f[mo + 12 * a:mo + 12 * a + 7] for *_, a, q in linhas if q] == [b"SPWI101", b"IWPR801", b"SPPR101"] and linhas[1][1:3] == (4, 4)


def test_ficha_sem_a_linha_dos_natos_ganha_uma():
    b = bytearray(0x2D4)
    struct.pack_into("<6I", b, 0x2A0, 0x2D4, 0, 0x2D4, 0, 0x2D4, 0)
    f = d.com_poderes(bytes(b), ["IWIN281"])
    assert d.t.natos(f) == {"IWIN281": 2} and struct.unpack_from("<I", f, 0x2AC)[0] == 1
    assert struct.unpack_from("<HHHHII", f, struct.unpack_from("<I", f, 0x2A8)[0]) == (0, 2, 2, 2, 0, 2)


@pytest.mark.skipif(not shutil.which("weidu") or not JOGOS.is_dir(), reason="precisa do WeiDU e do jogo")
def test_todos_os_da_prova_tinham_defeito():
    with tempfile.TemporaryDirectory(prefix="poderes-", dir=Path.home() / ".cache") as z:
        n = d.consertados(COPIA, z + "/j")
    assert {x.split("/")[1][:-4].upper() for x in n} == {*d.PODERES, "IWPR801"}
    assert all(struct.unpack_from("<H", b, 0x1C)[0] not in (1, 2) and struct.unpack_from("<I", b, 0x34)[0] > 0 for x, b in n.items() if "iwpr801" not in x)
    assert all(struct.unpack_from("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 2)[0] == 4 for b in n.values())


def test_quem_so_atinge_inimigo_tem_inimigo():
    f = [x for _, x in d.fases(lambda a: a, (0, 0))]
    assert d.SO_INIMIGO <= set(d.PODERES)
    for p in d.SO_INIMIGO:
        k = list(d.TODOS).index(p) + 1
        i = next(n for n, x in enumerate(f) if f"mira{k}." in x)
        assert "255" in f[i] and "128" not in f[i] and "128" in " ".join(f[i + 1:i + 5])


def test_gemeo_muda_um_campo_so():
    """cada cruzamento da Aura (30/12) tem de diferir do gemeo comum so no campo que diz, senao a partida nao prova nada"""
    spl = bytearray(0x72 + 40 + 48 * 2)
    struct.pack_into("<IH", spl, 0x64, 0x72, 1)
    struct.pack_into("<I", spl, 0x6A, 0x72 + 40)
    struct.pack_into("<H", spl, 0x72 + 40, 318)
    struct.pack_into("<H", spl, 0x72 + 88, 232)
    base = d.gemeo(spl, 4, 8)
    onde = lambda muda: {i for i, (a, b) in enumerate(zip(base, d.gemeo(spl, 4, 8, muda))) if a != b}
    assert onde({"alcance": 15}) == {0x72 + 0x0E}
    assert onde({"projetil": 473}) == {0x72 + 0x26, 0x72 + 0x27}
    assert onde({"tira": 232}) <= {0x72 + 88, 0x72 + 89, *range(0x72 + 88 + 0x14, 0x72 + 88 + 0x1C)}
    assert onde({"area": 232}) == {0x72 + 90}
    with pytest.raises(ValueError):
        d.gemeo(spl, 4, 8, {"tira": 7})
