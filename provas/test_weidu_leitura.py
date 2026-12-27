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


def test_o_weidu_nao_regrava_o_conf_do_jogo(tmp_path, monkeypatch):
    c = copia(tmp_path)
    (c / "weidu.conf").write_text("lang_dir = pt_BR\n")
    finge_leitor(monkeypatch, c)
    with w.jogo(c, ["BG1.bcs"]) as j:
        assert (j / "weidu.conf").read_text() == "lang_dir = pt_BR\n"
        (j / "weidu.conf").write_text("lang_dir = en_US\n")
    assert (c / "weidu.conf").read_text() == "lang_dir = pt_BR\n"


def test_conferir_recusa_a_congelada_e_devolve_o_conf(tmp_path, monkeypatch, capsys):
    import contextlib

    import weidu_leitura as w
    for nome in ("_prova-congelada", "_prova-congelada-antes", "eet"):
        (tmp_path / nome).mkdir()
        assert w.main(["conferir", str(tmp_path / nome), "x"]) == 2 and "recusado" in capsys.readouterr().out
    c = tmp_path / "_prova-x"
    c.mkdir()
    (c / "weidu.conf").write_bytes(b"lang_dir = pt_BR\n")

    def suja(pasta, recursos, limite=100):
        if str(pasta) == str(c.resolve()):
            (c / "weidu.conf").write_bytes(b"lang_dir = en_US\n")
        return {"X.BAF": b"IF\n"}
    monkeypatch.setattr(w, "ler", suja)
    monkeypatch.setattr(w, "jogo", lambda *_: contextlib.nullcontext(tmp_path))
    assert w.main(["conferir", str(c), "x"]) == 0 and (c / "weidu.conf").read_bytes() == b"lang_dir = pt_BR\n"
