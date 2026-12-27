"""o pacote dos 16 corpos: so acrescenta, as marcas velhas nao mudam de numero, e o tp2 nao repete linha do ANIMATE.IDS"""
import re

import modelos_por_cima as m
import pytest


def test_as_marcas_velhas_ficam(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/M_UVMARC.lua").write_text("uvMarca = { [24576] = 1, [22050] = 2 }")
    x = m.marcas(tmp_path)
    assert (x[24576], x[22050]) == (1, 2) and [x[i] for i in m.FAIXA] == list(range(3, 19))
    assert {int(a): int(b) for a, b in re.findall(r"\[(\d+)\] = (\d+)", m.lua_marcas(x))} == x


@pytest.mark.skipif(not (m.MOD / "univo_modelos.tp2").exists(), reason="falta montar o pacote")
def test_o_pacote():
    t = (m.MOD / "univo_modelos.tp2").read_text(encoding="utf-8")
    assert t.count("APPEND ~animate.ids~") == 16 == t.count("UNLESS") and "COPY_EXISTING" not in t
    soltos = {p.name.upper() for p in (m.MOD / "dados/solto").iterdir()}
    assert {n for n in soltos if not n.startswith(("UVF", "UVB2", "UVC2", "61"))} == {"M_UVAPAD.LUA", "M_UVMARC.LUA", "UVCORPO.SPL"} | {n for n in soltos if n.startswith("UVAM")}
    assert all(p.name.startswith("Y") for d in ("bam0", "bam1") for p in (m.MOD / "dados" / d).iterdir())
