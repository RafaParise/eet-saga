import struct

import menus_e_icones as t


def spl(nome=5, desenho="SPCL907B", menu=""):
    b = bytearray(0x72)
    b[:8] = b"SPL V1  "
    struct.pack_into("<i", b, 8, nome)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 40)
    h = bytearray(40)
    h[4:12] = desenho.encode().ljust(8, b"\0")
    e = bytearray(48)
    struct.pack_into("<H", e, 0, 214 if menu else 0)
    e[20:28] = menu.encode().ljust(8, b"\0")
    return bytes(b + h + e)


def test_menu_e_desenho():
    ha = {("SPCL907B", "bam"): b"x", ("BOA", "spl"): spl(), ("MUDA", "spl"): spl(nome=-1), ("FEIA", "spl"): spl(desenho="SPCL907"),
          ("CERTO", "2da"): b"2DA V1.0\n****\n ResRef Type\n0 BOA 3\n", ("RUIM", "2da"): b"2DA V1.0\r\n****\r\n ResRef Type\r\n0 BOA 3\r\n1 BOA 3\r\n2 MUDA 3\r\n3 FEIA 3\r\n4 NADA 3\r\n"}
    ler = lambda n, x: ha.get((n, x), b"")  # noqa: E731
    assert list(t.defeitos("A", spl(menu="CERTO"), ler)) == []
    assert list(t.defeitos("A", spl(menu="FALTA"), ler)) == ["A: menu FALTA sem tabela ou vazio"]
    assert list(t.defeitos("A", spl(menu="RUIM"), ler)) == ["A: menu RUIM repete BOA", "A: menu RUIM oferece MUDA, sem nome", "FEIA: botao sem desenho (SPCL907)", "A: menu RUIM oferece NADA, que nao existe"]
    assert list(t.defeitos("A", spl(desenho="SPCL907"), ler)) == ["A: botao sem desenho (SPCL907)"]
    assert list(t.defeitos("A", spl(nome=-1, desenho="SPCL907"), ler)) == []


def folha(op, alvo, nome=5):
    b = bytearray(spl(nome))
    struct.pack_into("<H", b, len(b) - 48, op)
    b[-28:-20] = alvo.encode().ljust(8, b"\0")
    return bytes(b) + bytes(struct.pack("<H", 172)) + bytes(46)


def magia(nome, tipo, circulo):
    b = bytearray(spl(nome))
    struct.pack_into("<H", b, 0x1C, tipo)
    struct.pack_into("<I", b, 0x34, circulo)
    return bytes(b)


def test_escolha_leva_ao_feitico_do_nome_e_do_circulo():
    nomes = {5: "Adaga de Gelo", 6: "Assustar", 7: "Mago, 1\u00ba c\u00edrculo", 8: "Sacerdote, 1\u00ba c\u00edrculo", 9: "Mago, 2\u00ba c\u00edrculo", 10: "3\u00ba c\u00edrculo", 5 + 90: "Adaga de Gelo"}
    ha = {("SPCL907B", "bam"): b"x", ("SPWI122", "spl"): magia(5, 1, 1), ("SPWI125", "spl"): magia(6, 1, 1), ("UVCOPIA", "spl"): magia(95, 4, 1),
          ("UVBOA", "spl"): folha(206, "SPWI122"), ("UVTROCA", "spl"): folha(206, "SPWI125"), ("UVDA", "spl"): folha(171, "UVCOPIA"), ("UVNADA", "spl"): folha(206, "SPWI199")}
    ler = lambda n, x: ha.get((n, x), b"")  # noqa: E731

    def roda(titulo, *ops):
        ha["M", "2da"] = ("2DA V1.0\n****\n ResRef Type\n" + "".join(f"{i} {o} 3\n" for i, o in enumerate(ops))).encode()
        return list(t.escolhas("A", spl(titulo, menu="M"), ler, lambda i: nomes.get(i, "")))
    assert roda(7, "UVBOA", "UVDA") == [None, None]  # certo: o feitico do nome, e a copia nossa com o mesmo nome
    assert roda(10, "UVDA") == [None]  # copia nossa nao guarda o circulo
    assert roda(7, "UVTROCA") == ["A: UVTROCA diz Adaga de Gelo e mexe em SPWI125 (Assustar)"]
    assert roda(7, "UVNADA") == ["A: UVNADA diz Adaga de Gelo e mexe em SPWI199 (que nao existe)"]
    assert roda(9, "UVBOA") == ["A: UVBOA: SPWI122 e do circulo 1, o menu diz Mago, 2\u00ba c\u00edrculo"]
    assert roda(8, "UVBOA") == ["A: UVBOA: SPWI122 nao e de sacerdote"]
