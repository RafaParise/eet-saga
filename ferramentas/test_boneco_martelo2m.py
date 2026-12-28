#!/usr/bin/env python3
"""test_boneco_martelo2m.py - o componente 2080 com o WeiDU de verdade: os numeros do livro, a loja, e a cabeca de martelo no lugar da lamina"""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boneco_martelo2m as b  # noqa: E402
import gerar_corpos as gc  # noqa: E402
from cobertura_bonecos import BAM, Jogo  # noqa: E402
from lojas_itens import Leitor, ler_sto  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
pytestmark = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


def test_quadros():
    qs = gc.le_quadros(Jogo(COPIA, str(Path(__file__).resolve().parent)).pega("WQLHBA2", BAM))[0]
    novos = [b.martelo(q, b.TAMANHO) for q in qs]
    assert sum(x is not q for x, q in zip(novos, qs, strict=True)) > len(qs) * 0.9
    for (m, _, _), q in zip(novos, qs, strict=True):
        if m is not q[0]:
            f = b.faixa(m)
            assert (f == b.METAL).sum() >= 40  # a cabeca aparece
            assert (m < 88).all() or (m >= 88).sum() <= (q[0] >= 88).sum()


def test_icone():
    r = b.tintas(Jogo(COPIA, str(Path(__file__).resolve().parent)))
    qs, cic, _, _ = gc.le_quadros(b.bam_do_icone(r, 27, 21))
    assert cic == [[1], [0]] and max(qs[0][0].shape) <= 32 and 55 <= max(qs[1][0].shape) <= 64
    o = b.icone(r, 27, 21)[..., 0] >= 0
    assert not (o[0].any() or o[-1].any() or o[:, 0].any() or o[:, -1].any())  # nada cortado na beira


def test_componente(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "univo_eet/martelo2m"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    l = Leitor(COPIA)
    (t / "override/hamm01.itm").write_bytes(l.ler("hamm01", "itm"))
    (t / "override/ribald.sto").write_bytes(l.ler("ribald", "sto"))
    antes = ler_sto(l.ler("ribald", "sto"))[2]
    shutil.copy(MOD / "lib/vender.tpa", t / "univo_eet/lib")
    (t / "univo_eet/martelo2m/UVMAL0.BAM").write_bytes(b"x")
    (t / "univo_eet/lib/martelo2m.tph").write_text(b.tph("VC", {"ribald": [0, 1, 2, 3]}), encoding="utf-8")
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~univo_eet/lib/martelo2m.tph~\n")
    (t / "WeiDU.log").touch()
    r = subprocess.run([str(COPIA / "weidu"), "univo_eet/univo_eet.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--force-install", "0"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert "SUCCESSFULLY INSTALLED" in r.stdout and "ERROR" not in r.stdout, r.stdout[-2500:]
    velho = l.ler("hamm01", "itm")
    for e, (preco, _, cor, haste) in b.DEGRAUS.items():
        d = (t / f"override/uvmal{e}.itm").read_bytes()
        h, n, o, _, ne = struct.unpack_from("<IHIHH", d, 0x64)
        assert d[0x22:0x24] == b"VC" and d[0x18] & 2 and not d[0x18] & 1 and bool(d[0x18] & 0x40) == bool(e) and d[0x31] == 97 and n == 1
        assert struct.unpack_from("<I", d, 0x34)[0] == preco and struct.unpack_from("<I", d, 0x4C)[0] == 10 and struct.unpack_from("<I", d, 0x60)[0] == e
        assert (d[h + 0x12], d[h + 0x16], d[h + 0x18], struct.unpack_from("<h", d, h + 0x1A)[0], d[h + 0x1C]) == (8 - e, 4, 2, e, 2)
        assert d[0x1E:0x22] == velho[0x1E:0x22]  # quem usa martelo usa o malho
        assert ne == 3 and {struct.unpack_from("<II", d, o + 48 * i + 4) for i in range(3)} == {(cor, 21), (haste, 20), (cor, 16)}
    assert (t / "override/hamm01.itm").read_bytes() == velho
    its = ler_sto((t / "override/ribald.sto").read_bytes())[2]
    assert [i[0].lower() for i in its] == [i[0].lower() for i in antes] + [f"uvmal{e}" for e in range(4)]
