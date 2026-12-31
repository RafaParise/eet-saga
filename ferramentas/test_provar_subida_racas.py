import struct
from types import SimpleNamespace as N

import provar_subida_racas as s

LIM = [0, 1250, 2500, 5000, 10000, 20000, 40000, 70000, 110000, 160000, 220000]
TAB = {"XPLEVEL": N(v=lambda c, n: str(LIM[n]) if n < len(LIM) else "-1"), "THAC0": N(v=lambda c, n: str(20 - n // 2)),
       "SAVEROG": N(lin=[("x", [str(16 - k)] * 40) for k in range(5)])}
X = N(tab=TAB.__getitem__)


def ficha(xp, nivel, thac0=None):
    b = bytearray(0x300)
    struct.pack_into("<I", b, 0x18, xp)
    b[0x234], b[0x52] = nivel, 20 - (nivel - 1) // 2 if thac0 is None else thac0
    b[0x54:0x59] = bytes(16 - k for k in range(5))
    return bytes(b)


def test_pixie_recebe_o_dobro_para_chegar_ao_mesmo_nivel():
    pix, liz = "pixie:ladrao:f", "homem-lagarto:ladrao:f"
    assert s.dado(X, pix, 0) == 2 * s.dado(X, liz, 0) and s.dado(X, liz, 0) + s.dado(X, liz, 1) == s.g.limiar(X, "THIEF", 10) + 1


def test_juiz(monkeypatch):
    monkeypatch.setattr(s.cria, "conferir", lambda caso, b: [])
    c, lim = "homem-lagarto:ladrao:f", s.g.limiar(X, "THIEF", 5) + 1
    n = s.g.nivel_de(X, "THIEF", lim)
    assert s.conferir(X, c, 0, 0, ficha(lim, n)) == []
    pix = "pixie:ladrao:f"  # a ficha guarda o dobro e o nivel sai da metade (30/12, em partida)
    assert s.conferir(X, pix, 0, 0, ficha(2 * lim, n)) == []
    assert "nivel" in s.conferir(X, pix, 0, 0, ficha(2 * lim, s.g.nivel_de(X, "THIEF", 2 * lim)))[0]  # nao pagou o dobro
    assert "XP ganho" in s.conferir(X, pix, 0, 0, ficha(lim, n))[0]
    assert "nivel 1" in s.conferir(X, c, 0, 0, ficha(lim, 1))[0]  # o botao nao subiu
    assert "THAC0" in s.conferir(X, c, 0, 0, ficha(lim, n, 20))[0]


def test_quem_o_jogador_criou_continua_com_o_nome_none():
    """o roteiro dos recrutas (classes_do_livro.ROTEIRO) pula quem se chama None: rebatizada, a pessoa ganha de novo os poderes que ja tinha"""
    eu = struct.pack("<HHII", 0, 0, 0, 0) + bytes(340)
    base = bytearray(0x40) + eu
    struct.pack_into("<II", base, 0x20, 0x40, 1)
    f = bytearray(ficha(0, 1))
    f[0x280:0x284] = b"None"
    equipe = [(bytes(0xC0) + n.ljust(32, b"\0") + bytes(128), bytes(f)) for n in (b"pixie", b"minotauro")]
    gente = s.na_equipe(s.v.montar(bytes(base), equipe, marca=False))
    assert sorted(gente) == [0, 1] and all(g[0x280:0x285] == b"None\0" for g in gente.values())
    fala = " ".join(t for _, t in s.fases(X, ["homem-lagarto:ladrao:f", "homem-lagarto:ladrao:m"]))
    assert "AddXPObject(Player2," in fala and "AddXPObject(Player3," in fala and s.v.MARCA not in fala
