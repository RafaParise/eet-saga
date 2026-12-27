import struct
import zlib

import so_acrescenta as s


def spl(efeitos, nome=1):
    cab = bytearray(0x72)
    struct.pack_into("<I", cab, 8, nome)
    struct.pack_into("<IHI", cab, 0x64, 0x72, 1, 0x72 + 40)
    struct.pack_into("<H", cab, 0x70, len(efeitos))
    hab = bytearray(40)
    struct.pack_into("<HH", hab, 0x1E, len(efeitos), 0)
    return bytes(cab) + bytes(hab) + b"".join(bytes([e]) * 48 for e in efeitos)


def comparar(nome, a, b):
    return s.sobra(s.partes(nome, a), s.partes(nome, b))


def test_magia_com_efeito_a_mais_passa():
    assert comparar("x.spl", spl([1, 2]), spl([1, 9, 2])) is None


def test_magia_com_efeito_trocado_ou_outro_nome_reprova():
    assert comparar("x.spl", spl([1, 2]), spl([1, 3, 4])) is not None
    assert comparar("x.spl", spl([1, 2]), spl([2, 1])) is not None
    assert comparar("x.spl", spl([1]), spl([1, 2], nome=7)) is not None


def test_lua_e_ids():
    assert comparar("a.lua", b"t = { 1, 2 }", b"t = { 1, 5, 2 }") is None
    assert comparar("a.lua", b"t = { 1, 2 }", b"t = { 1, 5 }") is not None
    assert comparar("a.ids", b"IDS\n0x1 UM\n", b"IDS\r\n0x1  UM\r\n0x2 DOIS\r\n") is None
    assert comparar("a.ids", b"0x1 UM\n", b"0x1 OUTRO\n") is not None


def test_saidas(tmp_path):
    for n, t in (("a", "1 x"), ("b", "1 x\n2 y")):
        (tmp_path / n / "override").mkdir(parents=True)
        (tmp_path / n / "override/Q.IDS").write_text(t)
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    assert s.main([a, b, "q.ids"]) == 0
    assert s.main([b, a, "q.ids"]) == 1
    assert s.main([a, b, "nada.ids"]) == 2


def bam(quadros, pal=b"\0" * 1024, comprimido=False):
    """um ciclo so; cada quadro = 1 ponto de largura n"""
    nf, of = len(quadros), 24
    op = of + 12 * nf + 4
    ol = op + 1024
    od = ol + 2 * nf
    q, d = b"", b""
    for x in quadros:
        q += struct.pack("<HHhhI", len(x), 1, 0, 0, (od + len(d)) | 1 << 31)
        d += x
    b = b"BAM V1  " + struct.pack("<HBB3I", nf, 1, 0, of, op, ol) + q + struct.pack("<HH", nf, 0) + pal + struct.pack(f"<{nf}H", *range(nf)) + d
    return b"BAMCV1  " + struct.pack("<I", len(b)) + zlib.compress(b) if comprimido else b


def test_figura_a_mais_so_no_fim():
    a = bam([b"ab", b"c"])
    assert comparar("x.bam", a, bam([b"ab", b"c", b"nova"], comprimido=True)) is None
    assert comparar("x.bam", a, bam([b"nova", b"ab", b"c"])) is not None
    assert comparar("x.bam", a, bam([b"ab", b"X", b"nova"])) is not None
    assert comparar("x.bam", a, bam([b"ab", b"c"], pal=b"\1" * 1024)) is not None


def test_varios_por_asterisco(tmp_path, capsys):
    for n, t in (("a", [b"q"]), ("b", [b"q", b"r"])):
        (tmp_path / n / "override").mkdir(parents=True)
        for k in "12":
            (tmp_path / n / f"override/UVF0{k}.BAM").write_bytes(bam(t))
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    assert s.main([a, b, "uvf*.bam"]) == 0 and "mais 2 arquivo(s)" in capsys.readouterr().out
    assert s.main([b, a, "uvf*.bam"]) == 1
    assert s.main([a, b, "nada*.bam"]) == 2
