"""P384: o leitor das biografias do save, a regua da prova e os enderecos da biblioteca"""
import re
import struct
import zlib
from pathlib import Path

import biografias_do_save as b
import provar_biografia as p

GENTE = [("Ana", 0xF0000D), ("Bia", 0xF4BC5A), ("Imoen", 10171)]


def save(t, textos, gente=GENTE):
    """um save de mentira com o que o leitor olha"""
    t.mkdir(parents=True, exist_ok=True)
    corpo, pares, o = b"", b"", 20 + 8 * len(textos)
    for n, x in textos.items():
        pares += struct.pack("<II", n, 8 * len(textos) + len(corpo))  # conta a partir da tabela, como nos saves dele
        corpo += x.encode() + b"\0"
    toh = struct.pack("<4sIIII", b"TLK ", 2, 0, len(textos), 20) + pares + corpo
    z = zlib.compress(toh)
    (t / "BALDUR.SAV").write_bytes(b"SAV V1.0" + struct.pack("<I", 12) + b"DEFAULT.toh\0" + struct.pack("<II", len(toh), len(z)) + z)
    gam = bytearray(b"GAMEV2.0" + bytes(0x100 - 8))
    struct.pack_into("<II", gam, 0x20, 0x100, len(gente))
    fichas = 0x100 + 0x160 * len(gente)
    for i, (nome, r) in enumerate(gente):
        k = bytearray(0x160)
        struct.pack_into("<I", k, 4, fichas + 0x300 * i)
        k[0xC0:0xC0 + len(nome)] = nome.encode()
        gam += k
    for _, r in gente:
        c = bytearray(0x300)
        struct.pack_into("<i", c, b.BIO, r)
        gam += c
    (t / "BALDUR.gam").write_bytes(gam)
    return t


def test_le_cada_um(tmp_path):
    s = save(tmp_path / "s", {0xF4BC5A: "a da Bia, com ç", 0xF0000D: "a da Ana"})
    assert b.ler(s) == [("Ana", 0xF0000D, "a da Ana"), ("Bia", 0xF4BC5A, "a da Bia, com ç"), ("Imoen", 10171, None)]
    assert b.erros(b.ler(s)) == [] and b.main([str(tmp_path)]) == 0


def test_texto_repetido_ou_perdido_reprova(tmp_path):
    assert "a mesma biografia de Ana" in b.erros(b.ler(save(tmp_path / "r", {0xF0000D: "igual", 0xF4BC5A: "igual"})))[0]
    assert "nao tem texto" in b.erros(b.ler(save(tmp_path / "v", {0xF0000D: "so a da Ana"})))[0]
    assert b.main([str(tmp_path)]) == 1


def test_quase_igual_tambem_reprova(tmp_path):
    """o save dele de 22/07/2025: o Rafael com uma versao anterior da biografia da Bodil"""
    longo = "Bodil nasceu nos picos gelados do norte, em uma tribo de orcs. " * 20
    assert b.erros(b.ler(save(tmp_path / "q", {0xF0000D: longo, 0xF4BC5A: longo.replace("Bodil", "Boddil", 1)})))


def test_regua_da_prova():
    assert p.julgar(["Ana", "Bia"], [("Bia", 1, "BIOGRAFIA 1"), ("Ana", 2, "BIOGRAFIA 0")]) == []
    assert len(p.julgar(["Ana", "Bia"], [("Bia", 1, "BIOGRAFIA 1"), ("Ana", 2, "BIOGRAFIA 1")])) == 1
    assert len(p.julgar(["Ana", "Bia"], [("Bia", 1, "BIOGRAFIA 1")])) == 1


def test_numero_novo_fica_na_faixa_do_usuario():
    t = p.biografia.FONTE.read_text()
    ini, faixa = (int(x, 16) for x in re.search(r"n = (0x\w+?)u \+ n % (0x\w+?)u;", t).groups())
    assert ini > b.DO_USUARIO + 0x3B0 and ini + faixa <= 0x1000000  # acima das falas internas do motor e abaixo das marcas dos 8 bits de cima


def test_pasta_sem_save_nao_aprova(tmp_path, capsys):
    assert b.main([str(tmp_path)]) == 2 and "nada foi conferido" in capsys.readouterr().out
