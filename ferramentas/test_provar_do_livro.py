"""provar_do_livro: o juiz da partida, com saves de mentira."""
import struct

import pytest

import provar_do_livro as p


def ficha(perda, efs=(), nivel=20):
    f = bytearray(0x2D4)
    struct.pack_into("<h", f, 0x24, p.VIDA - perda)
    f[0x234] = nivel
    struct.pack_into("<II", f, 0x2C4, len(f), len(efs))
    for o, fim, r in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, o), struct.pack_into("<I", e, 0x20, fim * 15)
        e[0x28:0x30] = r.encode().ljust(8, b"\0")
        f += e
    return bytes(f)


def saves(**troca):
    perdas = {n: [(a + b) // 2 for a, b in v] for n, v in p.PERDA.items()} | {"inci1": [10, 20], "inci2": [10, 10]} | troca
    out, t0 = [], 0
    for t in p.ALVOS:
        for k in range(2 if t == "a" else 1):
            t0 += 40
            g = {f"uvq{n}": ficha(perdas[n][k], [(24, t0 + 130, "")] if n == troca.get("foge", "toq1") else ()) for n in p.ALVOS[t]}
            if t == "c":
                g["uvqct1"] = ficha(0, [(112, t0 + 38, "chillt")])
            out.append((t0, g, ficha(0, [(112, t0 + 115, "chillt")])))
    return out


def test_tudo_certo():
    assert all(x is True for x, _ in p.julgar(saves()))


@pytest.mark.parametrize("troca", [{"muro1": [26, 108]}, {"muro1": [1824, 3000]}, {"muro3": [0, 5]}, {"inci1": [10, 10]}, {"inci2": [10, 20]}, {"jato2": [40]}, {"feri1": [7]}, {"bra1": [2]}, {"bra4": [6]}, {"lam3": [8]}, {"foge": "toq2"}])
def test_cada_defeito_reprova(troca):
    assert any(x is False for x, _ in p.julgar(saves(**troca)))


def test_sem_save_nao_e_certo():
    assert not any(x is True for x, _ in p.julgar([]))


def test_nome_de_criatura_cabe_em_oito_letras():
    """uvqbrasa1 derrubou o jogo (29/12/2026)"""
    assert all(len(f"uvq{n}") <= 8 for t in p.ALVOS for n in (*p.ALVOS[t], *p.QUEM[t]))
