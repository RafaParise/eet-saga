"""num jogo que ja tem o mod, nada se instala por cima: o rascunho usa atalhos, e o WeiDU gravaria atraves deles (28/12/2026)"""
import pytest
import instalar


def jogo(p, log):
    (p / "override").mkdir(parents=True)
    (p / "override/UVBAU1.sto").write_bytes(b"do jogo")
    (p / "WeiDU.log").write_text(log)
    return p


COM = "// Log\n~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0 // vidente\n"


def test_recusa_instalar_por_cima(tmp_path):
    j = jogo(tmp_path / "_prova-x", COM)
    with pytest.raises(RuntimeError, match="ja tem"), instalar.instalado(j, tmp_path / "t"):
        pass
    assert not (tmp_path / "t").exists() and (j / "override/UVBAU1.sto").read_bytes() == b"do jogo"


def test_na_copia_usa_o_que_esta_instalado(tmp_path):
    j = jogo(tmp_path / "_prova-x", COM)
    antes = {p: p.stat().st_mtime_ns for p in j.rglob("*")}
    with instalar.na_copia(j, tmp_path / "t") as novos:
        assert novos == set()
    assert {p: p.stat().st_mtime_ns for p in j.rglob("*")} == antes


def test_sem_o_mod(tmp_path):
    assert not instalar.ja_tem(jogo(tmp_path / "_prova-x", "~UNIVO_EET/UNIVO_EET.TP2~ #0 #1970\n"))
    assert not instalar.ja_tem(tmp_path / "nada")
