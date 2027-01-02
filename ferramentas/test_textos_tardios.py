"""textos_tardios.py numa copia de mentira: troca so o que e texto, guarda o velho e volta"""
import textos_tardios as t


def cena(d):
    mod, c = d / "mod", d / "_prova-x"
    for p in (mod / "lib", mod / "biografias", c / "univo_eet/lib", c / "univo_eet/biografias", c / "characters", c / "override"):
        p.mkdir(parents=True)
    (c / "WeiDU.log").write_text("")
    for onde, x in ((mod, "novo"), (c / "univo_eet", "velho")):
        (onde / "lib/virtude.tph").write_text(x)
        (onde / "lib/outro.tph").write_text(x)
        (onde / "biografias/OGB.bio").write_text(x)
    (c / "characters/ogb.BIO").write_text("velho")
    (c / "override/M_UVDUPL.lua").write_text("[PATRULHEIRO] = 'patrulheiro'")
    (c / "override/ui.menu").write_text("Queda do Patrulheiro, Elfa patrulheira, Clérigo", "utf-8")
    return mod, c


def test_troca_so_o_texto_e_volta(tmp_path):
    mod, c = cena(tmp_path)
    antes = {p: p.read_bytes() for p in c.rglob("*") if p.is_file()}
    assert len(t.aplicar(c, mod)) == 5
    assert (c / "override/M_UVDUPL.lua").read_text() == "[PATRULHEIRO] = 'mateiro'"
    assert (c / "override/ui.menu").read_text("utf-8") == "Queda do Mateiro, Elfa mateira, Clérigo"
    assert (c / "characters/ogb.BIO").read_text() == (c / "univo_eet/lib/virtude.tph").read_text() == "novo"
    assert (c / "univo_eet/lib/outro.tph").read_text() == "velho"  # nao e so texto: pede reinstalar
    assert not t.mudancas(c, mod) and not t.aplicar(c, mod)
    assert len(t.desfazer(c)) == 5
    assert {p: p.read_bytes() for p in c.rglob("*") if p.is_file()} == antes


def test_recusa_jogo_instalado(tmp_path, capsys):
    jogo = tmp_path / "EET"
    (jogo / "univo_eet").mkdir(parents=True)
    (jogo / "WeiDU.log").write_text("")
    assert t.main([str(jogo), "--aplicar"]) == 2 and "so grava em copia" in capsys.readouterr().out
