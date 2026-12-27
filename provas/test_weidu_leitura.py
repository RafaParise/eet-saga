"""weidu_leitura: a pasta de atalhos"""
import weidu_leitura as w


def copia(tmp_path):
    (tmp_path / "override").mkdir()
    for nome, texto in {"TRIGGER.ids": "x", "bg1.BCS": 'AC "uvz019" 0OB', "UVZ019.cre": "c", "OUTRO.cre": "o"}.items():
        (tmp_path / "override" / nome).write_text(texto)
    (tmp_path / "chitin.key").write_text("k")
    (tmp_path / "WeiDU.log").write_text("l")
    return tmp_path


def finge_leitor(monkeypatch, tmp_path):
    import lojas_itens

    class L:
        def __init__(self, pasta):
            self.o = {p.name.lower(): p for p in (tmp_path / "override").iterdir()}

        def ler(self, nome, ext):
            return self.o[f"{nome}.{ext}"].read_bytes()
    monkeypatch.setattr(lojas_itens, "Leitor", L)


def test_so_os_ids_o_recurso_e_o_que_ele_cita(tmp_path, monkeypatch):
    c = copia(tmp_path)
    finge_leitor(monkeypatch, c)
    antes = sorted(x.name for x in c.rglob("*"))
    with w.jogo(c, ["BG1.bcs"]) as j:
        assert sorted(x.name for x in (j / "override").iterdir()) == ["BG1.BCS", "TRIGGER.IDS", "UVZ019.CRE"]
        assert (j / "override" / "UVZ019.CRE").read_text() == "c" and (j / "chitin.key").read_text() == "k"
        assert not (j / "WeiDU.log").exists()  # o que o WeiDU escrevesse no log cairia no do jogo
        (j / "novo.txt").write_text("fica na RAM")
    assert not j.exists() and sorted(x.name for x in c.rglob("*")) == antes


def test_texto_a_compilar_traz_o_que_cita(tmp_path):
    c = copia(tmp_path / "x") if (tmp_path / "x").mkdir() is None else None
    baf = tmp_path / "novo.baf"
    baf.write_text('CreateCreature("OUTRO",[1.2],S)')
    with w.jogo(c, [str(baf)]) as j:
        assert sorted(x.name for x in (j / "override").iterdir()) == ["OUTRO.CRE", "TRIGGER.IDS"]
