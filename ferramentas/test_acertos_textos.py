"""acertos_textos.tpa com o WeiDU de verdade: texto de sub-raca que ja veio certo nao ganha linha repetida (01/01/2027: drow e anao cinzento com a Reputacao dobrada na montagem do zero)"""
import collections
import re
import struct

import mini_weidu
import pytest
from mini_weidu import COPIA, MOD, instalar

TPA = (MOD / "lib/acertos_textos.tpa").read_text(encoding="utf-8")


def textos(tlk, lua):
    b = tlk.read_bytes()
    o = struct.unpack_from("<I", b, 14)[0]
    def um(i):
        a, n = struct.unpack_from("<II", b, 18 + 26 * i + 18)
        return b[o + a:o + a + n].decode("utf-8")
    return {int(m[1]): um(int(m[2])) for m in re.finditer(r"\] = \{(\d+), *(\d+)", lua)}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_texto_que_ja_esta_certo_fica_como_esta(tmp_path):
    lua = next(p for p in (COPIA / "override").iterdir() if p.name.lower() == "m_zzsubr.lua").read_bytes()
    troca = (MOD / "lib/textos_certos.tph").read_text(encoding="utf-8")
    funcao = troca[troca.index("DEFINE_PATCH_FUNCTION uv_troca"):troca.index("DEFINE_PATCH_FUNCTION uv_junta")]
    corpo = TPA[TPA.index("DEFINE_ACTION_FUNCTION uv_texto_sub"):]
    velho = mini_weidu.MOD
    (tmp_path / "mod/lib").mkdir(parents=True)
    (tmp_path / "mod/lib/a.tph").write_text(funcao + corpo, encoding="utf-8")
    mini_weidu.MOD = tmp_path / "mod"
    try:
        instalar(tmp_path / "jogo", "a.tph", prontos={"m_zzsubr.lua": lua})
    finally:
        mini_weidu.MOD = velho
    antes, depois = (textos(p / "lang/pt_BR/dialog.tlk", lua.decode("latin-1")) for p in (COPIA, tmp_path / "jogo"))
    assert {3, 5, 6, 9} <= set(depois)
    for n, t in depois.items():
        linhas = collections.Counter(x.strip() for x in t.splitlines() if x.strip())
        assert not [x for x, q in linhas.items() if q > 1], (n, t)
    assert depois[3] == antes[3]
