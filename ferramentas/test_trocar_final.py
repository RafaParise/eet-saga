import os
import subprocess
import sys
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
    return t.main([*a, "--final", str(c / "eet"), "--projeto", str(c / "proj")])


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
