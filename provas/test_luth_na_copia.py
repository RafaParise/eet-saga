"""o instalador da copia recusa o que nao deve tocar e nao toma aviso do WeiDU por instalado"""
import luth_na_copia as l


def jogo(p, log=""):
    (p / "override").mkdir(parents=True)
    (p / "WeiDU.log").write_text(log)
    return p


def test_recusa(tmp_path):
    bom = jogo(tmp_path / "eet")
    assert l.recusa(bom, tmp_path / "_prova-x") == ""
    assert "chamar" in l.recusa(bom, tmp_path / "eet2")
    assert "existe" in l.recusa(bom, jogo(tmp_path / "_prova-y"))
    assert "montado" in l.recusa(tmp_path / "nada", tmp_path / "_prova-x")
    assert "ja tem" in l.recusa(jogo(tmp_path / "com", "~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0\n"), tmp_path / "_prova-x")


def test_simular_nao_cria(tmp_path):
    assert l.main([str(jogo(tmp_path / "eet")), str(tmp_path / "_prova-x")]) == 0
    assert not (tmp_path / "_prova-x").exists()


def test_so_vale_sem_aviso_e_no_log():
    log = "~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0 // vidente\n"
    assert l.deu_certo("SUCCESSFULLY INSTALLED vidente", log)
    assert not l.deu_certo("SUCCESSFULLY INSTALLED vidente", "")
    assert not l.deu_certo("WARNING: x\nSUCCESSFULLY INSTALLED vidente", log)
    assert not l.deu_certo("INSTALLED WITH WARNINGS vidente", log)
