import os
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import trocar_final as t


@pytest.fixture
def cena(tmp_path, monkeypatch):
    monkeypatch.delenv("COPIA", raising=False)
    raiz = tmp_path
    (raiz / "_prova-final-x").mkdir()
    tmp_path = raiz / "EET-iwd"
    tmp_path.mkdir()
    for n, extra in (("eet", "a.itm"), ("eet-candidata", "A.ITM")):
        (tmp_path / n / "override").mkdir(parents=True)
        (tmp_path / n / "WeiDU.log").write_text(n)
        (tmp_path / n / "override" / extra).write_text(n)
    (tmp_path / "proj/ferramentas").mkdir(parents=True)
    provas(tmp_path, "")
    return tmp_path


def provas(c, faltam, saida=0):
    (c / "proj/ferramentas/provar_final.sh").write_text(f'[ "$JOGO" = "{c}/eet-candidata" ] || exit 7\n[ -d "$COPIA" ] || exit 2\necho {faltam}\nexit {saida}\n')


def roda(c, *a):
    return t.main([*a, "--final", str(c / "eet"), "--projeto", str(c / "proj"), "--saves", str(c / "saves")])


def dono(c, n="eet"):
    return (c / n / "WeiDU.log").read_text()


def test_simula_troca_e_volta(cena):
    assert roda(cena, str(cena / "eet-candidata")) == 0 and dono(cena) == "eet"
    assert roda(cena, str(cena / "eet-candidata"), "--aplicar") == 0 and dono(cena) == "eet-candidata"
    antes = next(cena.glob("eet-ANTES-*"))
    assert dono(cena, antes.name) == "eet"
    assert roda(cena, "--desfazer", str(antes)) == 0 and dono(cena) == "eet-candidata"
    assert roda(cena, "--desfazer", str(antes), "--aplicar") == 0 and dono(cena) == "eet"
    assert dono(cena, next(cena.glob("eet-DESFEITA-*")).name) == "eet-candidata"   # nada se apaga


@pytest.mark.parametrize("estraga,frase", [
    (lambda c: provas(c, "hla mapa"), "2 prova(s)"),
    (lambda c: provas(c, "", 2), "nao respondeu"),
    (lambda c: (c / "eet/override/so_na_final.itm").write_text("x"), "1 arquivo(s) da final"),
    (lambda c: (c / "eet-candidata/WeiDU.log").unlink(), "falta a pasta"),
])
def test_recusa(cena, capsys, estraga, frase):
    estraga(cena)
    assert roda(cena, str(cena / "eet-candidata"), "--aplicar") == 2
    assert frase in capsys.readouterr().out and dono(cena) == "eet"


def test_copia_de_desinstalacao_nao_conta_mas_o_resto_do_mod_sim(cena, capsys):
    (cena / "eet/mod/backup/1050").mkdir(parents=True)
    (cena / "eet/mod/backup/1050/A.ITM").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 0
    (cena / "eet/mod/backup/leia.txt").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 2 and "1 arquivo(s) da final" in capsys.readouterr().out


def test_ficha_de_preparo_so_passa_se_a_do_jogo_existir(cena, capsys):
    (cena / "eet/univo_eet/salvaguarda").mkdir(parents=True)
    (cena / "eet/univo_eet/salvaguarda/a.itm").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 0
    (cena / "eet/univo_eet/salvaguarda/sumiu.cre").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 2 and "sumiu.cre" in capsys.readouterr().out


def test_recusa_com_jogo_aberto_e_pasta_de_outro_lugar(cena, tmp_path_factory, capsys):
    p = subprocess.Popen(["sleep", "30"], cwd=cena / "eet/override")
    try:
        assert roda(cena, str(cena / "eet-candidata"), "--aplicar") == 2 and "pasta em uso" in capsys.readouterr().out
    finally:
        p.kill()
        p.wait()
    longe = tmp_path_factory.mktemp("longe") / "x"
    os.rename(cena / "eet-candidata", longe)
    assert roda(cena, str(longe), "--aplicar") == 2 and dono(cena) == "eet"


def test_segunda_metade_falha_devolve_a_final(cena):
    with pytest.raises(OSError):
        t.trocar(cena / "eet", cena / "nao-existe", cena / "guarda")
    assert dono(cena) == "eet" and not (cena / "guarda").exists()


def test_a_lista_do_script_verdadeiro_so_tem_nome_de_prova(tmp_path, monkeypatch):
    j = tmp_path / "_prova-x"
    (j / "override").mkdir(parents=True)
    (j / "WeiDU.log").write_text("")
    (j / "override/ui.menu").write_text("")
    monkeypatch.setenv("COPIA", str(j))
    monkeypatch.setenv("Q", str(tmp_path / "q"))
    nomes = t.faltam_provas(j, Path(t.__file__).parent.parent)
    assert "convite" in nomes and not [n for n in nomes if ":" in n or "/" in n]


def test_figura_que_foi_para_o_pacote_passa_e_a_que_sumiu_nao(cena, capsys):
    (cena / "eet/univo_aparencia").mkdir()
    (cena / "eet/univo_aparencia/fig.bam").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 2
    key = b"KEY V1  " + struct.pack("<IIII", 0, 1, 24, 24) + b"FIG".ljust(8, b"\0") + struct.pack("<HI", 0x3e8, 0)
    (cena / "eet-candidata/CHITIN.KEY").write_bytes(key)
    assert roda(cena, str(cena / "eet-candidata")) == 0
    (cena / "eet/univo_aparencia/fig2.bam").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 2 and "fig2.bam" in capsys.readouterr().out
    (cena / "eet-candidata/override/FIG2.BAM").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 0


def test_copia_que_nos_tiramos_passa_menos_se_um_save_a_usa(cena, capsys):
    (cena / "eet/override/REPET.SPL").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 2
    (cena / "eet-candidata/univo_eet/backup/2750").mkdir(parents=True)
    (cena / "eet-candidata/univo_eet/backup/2750/repet.spl").write_text("x")
    assert roda(cena, str(cena / "eet-candidata")) == 0
    s = cena / "saves/000001-teste"
    s.mkdir(parents=True)
    def sav(dado):
        z = zlib.compress(dado)
        return b"SAV V1.0" + struct.pack("<I", 9) + b"ar01.are\0" + struct.pack("<II", len(dado), len(z)) + z
    (s / "BALDUR.SAV").write_bytes(sav(b"..REPETIR."))   # outro nome que so comeca igual
    assert roda(cena, str(cena / "eet-candidata")) == 0
    capsys.readouterr()
    (s / "BALDUR.SAV").write_bytes(sav(b"nada") + sav(b"..REPET\0\0\0.")[8:])
    assert roda(cena, str(cena / "eet-candidata")) == 2 and "000001-teste" in capsys.readouterr().out
