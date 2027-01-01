import re

import pytest

import nucleo_na_final as n


@pytest.fixture
def mesa(tmp_path, monkeypatch):
    """cópia de mentira e uma "fila" que devolve a saída pedida em saida.txt"""
    copia = tmp_path / "_prova-x"
    (copia / "override").mkdir(parents=True)
    (copia / "override/ui.menu").write_text("menu")
    (copia / "override/UVBAU1.STO").write_text("bau")
    vaga = tmp_path / "vaga.sh"
    vaga.write_text(f'#!/bin/bash\necho "$@" >> {tmp_path}/chamadas\n[ -f {tmp_path}/suja ] && echo x > {copia}/override/novo.itm\nexit $(cat {tmp_path}/saida.txt)\n')
    # sem permissao de execucao de proposito: em 30/12 a junção de um ramo a tirou e a serie caiu
    vaga.chmod(0o644)
    (tmp_path / "saida.txt").write_text("0")
    monkeypatch.setattr(n, "VAGA", str(vaga))
    monkeypatch.setattr(n, "SAIDAS", tmp_path / "saidas")
    monkeypatch.setattr(n, "PROVAS", {k: v for k, v in n.PROVAS.items() if v[1]})
    return tmp_path, copia


def test_programas_e_opcoes_existem():
    for nome, (pedidos, _m, _l, programa, args) in n.PROVAS.items():
        t = (n.AQUI / programa).read_text(encoding="utf-8")
        assert re.fullmatch(r"P\d+( P\d+)*", pedidos), nome
        for a in (x for x in args if x.startswith("--")):
            assert a in t, f"{nome}: {programa} não conhece {a}"


def test_passa_e_nao_repete(mesa, capsys):
    t, copia = mesa
    assert n.main(["rodar", str(copia)]) == 0
    feitas = len((t / "chamadas").read_text().splitlines())
    assert feitas == len(n.PROVAS)
    assert n.main(["rodar", str(copia)]) == 0
    assert len((t / "chamadas").read_text().splitlines()) == feitas


def test_reprovado_vence_sem_prova(mesa, capsys):
    t, copia = mesa
    (t / "saida.txt").write_text("1")
    assert n.main(["rodar", str(copia), "bau"]) == 1
    s = capsys.readouterr().out
    assert "P60: REPROVADO" in s and "P59: SEM PROVA" in s


def test_partida_sem_prova_nao_vira_certo(mesa):
    t, copia = mesa
    (t / "saida.txt").write_text("2")
    assert n.main(["rodar", str(copia)]) == 2


def test_sem_o_mod_do_luth_e_falta_e_nao_acerto(mesa, capsys):
    t, copia = mesa
    (copia / "override/UVBAU1.STO").unlink()
    assert n.main(["rodar", str(copia)]) == 2
    assert "P179: CERTO" in capsys.readouterr().out
    assert len((t / "chamadas").read_text().splitlines()) == sum(not v[2] for v in n.PROVAS.values())


def test_a_que_so_le_nao_entra_na_fila(mesa, monkeypatch, capsys):
    t, copia = mesa
    (t / "le.py").write_text("import sys; sys.exit(len(sys.argv) != 3 or sys.argv[2] != 'ficha')")
    monkeypatch.setattr(n, "PROVAS", {"le": ("P1", 0, False, t / "le.py", ["ficha"])})
    assert n.main(["rodar", str(copia)]) == 0
    assert not (t / "chamadas").exists()


def test_copia_que_muda_para_a_fila_e_nao_vale(mesa, capsys):
    t, copia = mesa
    (t / "suja").touch()
    assert n.main(["rodar", str(copia)]) == 2
    assert len((t / "chamadas").read_text().splitlines()) == 1
    assert "a cópia mudou" in capsys.readouterr().out


def test_prova_velha_nao_vale_para_jogo_novo(mesa):
    t, copia = mesa
    assert n.main(["rodar", str(copia)]) == 0
    (copia / "override/ui.menu").write_text("outro")
    assert n.main(["placar", str(copia)]) == 2


def test_nunca_no_jogo_instalado(tmp_path):
    (tmp_path / "eet/override").mkdir(parents=True)
    assert n.main(["rodar", str(tmp_path / "eet")]) == 2


def test_disco_baixo_para_antes_da_prova_e_nao_da_por_feita(mesa, monkeypatch, capsys):
    t, copia = mesa
    real = n.shutil.disk_usage
    monkeypatch.setattr(n, "LIVRE_MINIMO", real(t).total * 2)
    assert n.main(["rodar", str(copia)]) == 2
    assert not (t / "chamadas").exists() and "parei antes dela" in capsys.readouterr().out


def test_prazo_da_prova_cobre_a_espera_da_fila(mesa, monkeypatch):
    """31/12: a fila passou de 50 min para 3 h e o limite de 55 min daqui mataria a prova no meio da partida"""
    _t, copia = mesa
    vistos, roda = [], n.subprocess.run
    monkeypatch.setattr(n.subprocess, "run", lambda cmd, **k: (vistos.append((k["timeout"], k["env"]["EET_VAGA_ESPERA"])), roda(cmd, **k))[1])
    nome = next(iter(n.PROVAS))
    n.main(["rodar", str(copia), nome])
    [(prazo, espera)] = vistos
    assert int(espera) == n.ESPERA >= 10800
    assert prazo >= n.ESPERA + n.PROVAS[nome][1] * 60
