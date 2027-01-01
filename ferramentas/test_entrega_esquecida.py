from pathlib import Path

import entrega_esquecida as e

CERTO = "if uvAparCarregou then uvAparCarregou() end\nstartEngine:OnContinueGame()\n" + "x\n" * 99 + ("if uvAparCarregou then uvAparCarregou(1) end\nloadScreen:LoadGame(a)\n" + "x\n" * 99) * 4


def test_cada_botao_conta():
    assert e.no_menu(CERTO) == []
    assert len(e.no_menu(CERTO.replace("if uvAparCarregou then uvAparCarregou() end\n", ""))) == 1  # so o Continuar: o que ficou de fora em 01/01
    assert len(e.no_menu(CERTO.replace("if uvAparCarregou then uvAparCarregou(1) end\n", "", 1))) == 1
    assert e.no_menu("")  # menu sem botao nenhum nao e certo


def test_o_lua_velho_reprova(tmp_path):
    ov, mods = tmp_path / "override", Path(__file__).resolve().parent.parent / "mods"
    ov.mkdir()
    (ov / "ui.menu").write_text(CERTO)
    (ov / "M_UVAPAR.lua").write_bytes((mods / "univo_aparencia/m_uvapar.lua").read_bytes())
    assert e.main([str(tmp_path)]) == 2
    (ov / "m_uvtale.lua").write_bytes((mods / "univo_eet/lib/m_uvtale.lua").read_bytes())
    assert e.main([str(tmp_path)]) == 0
    (ov / "M_UVAPAR.lua").write_text("velho")
    assert e.main([str(tmp_path)]) == 1
