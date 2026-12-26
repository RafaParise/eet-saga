"""provar_casas.py: o que ele le do bau e o que conclui, sem abrir o jogo"""
import re
import struct

import provar_casas as c


def area(bau, *itens):
    a = bytearray(0x100)
    struct.pack_into("<IHxxI", a, 0x70, 0x100, 1, 0x100 + 0xC0)
    cont = bytearray(0xC0)
    cont[:len(bau)] = bau.encode()
    struct.pack_into("<II", cont, 0x40, 0, len(itens))
    return bytes(a + cont) + b"".join(i.encode().ljust(20, b"\0") for i in itens)


def test_no_bau():
    a = area("Container 2", "MISC07", "MISC42")
    assert c.no_bau(a, "container 2") == ["misc07", "misc42"] and c.no_bau(a, "Container 1") == []


def test_julgar():
    assert c.julgar((True, 8.0)) is True and c.julgar((True, 0.0)) is False and c.julgar((False, 8.0)) is False and c.julgar(None) is None and c.julgar((None, 8)) is None


def test_todo_passo_e_escrito_e_na_ordem():
    for k in c.CASAS:
        espera = re.findall(r"log:UVREF\.(\w+)", c.passos(k))
        assert espera == re.findall(r"uvLog\('(\w+)", " ".join(x for _, x in c.fases(k)))
        trecho = 0
        for t, x in c.fases(k)[2:]:  # entre duas marcas, menos que os 40 s que o foto_jogo.py espera
            trecho = t if "uvLog('" in x else trecho + t
            assert trecho < 40000, (k, x)
        assert sum(t for t, _ in c.fases(k)) < 300000
