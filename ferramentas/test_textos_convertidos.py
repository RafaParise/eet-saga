"""O UNINSTALL perde as linhas dos textos convertidos, e a conferencia acusa texto sumido ou vazio"""
import textos_convertidos as t


def monta(tmp_path):
    c = tmp_path / "_prova-x"
    b = c / "mod/Backup/0"
    b.mkdir(parents=True)
    (c / "mod/pt_br").mkdir()
    (c / "mod/pt_br/fala.tra").write_text("@1 = ~a~")
    (b / "UNINSTALL.0").write_text("override/x.dlg\nWorldmap/junto_trans.tra\nMOD/PT_BR/fl#utf8_FALA.TRA\nMOD/PT_BR/FALA.TRA\nmod/pt_br/fl#utf8.mrk\n")
    outro = c / "limpo/backup/1"
    outro.mkdir(parents=True)
    (outro / "UNINSTALL.1").write_text("limpo/a.tra\n")
    return c, b / "UNINSTALL.0", outro / "UNINSTALL.1"


def test_tira_so_os_textos_e_repete(tmp_path):
    c, u, o = monta(tmp_path)
    for _ in range(2):
        assert t.main([str(c)]) == 0
        assert u.read_text() == "override/x.dlg\nWorldmap/junto_trans.tra\n" and o.read_text() == "limpo/a.tra\n"
        assert t.main([str(c), "--conferir"]) == 0


def test_acusa_sumido_e_vazio(tmp_path):
    c, _, _ = monta(tmp_path)
    t.main([str(c)])
    f = c / "mod/pt_br/fala.tra"
    f.write_text("")
    assert t.main([str(c), "--conferir"]) == 1
    f.unlink()
    assert t.main([str(c), "--conferir"]) == 1


def test_so_em_copia(tmp_path):
    assert t.main([str(tmp_path)]) == 2
