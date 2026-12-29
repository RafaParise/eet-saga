"""a conta do provar_furtividade.py, com partidas inventadas: motor de fabrica, regra do livro e os casos em que a prova nao vale"""
import random
import shutil
import subprocess
from pathlib import Path

import provar_furtividade as f


def partida(regra, n=1500, claridade=10, troca=None, parado=False, sorte=0):
    """o log de um jogo que segue `regra`"""
    r, linhas = random.Random(7), ["entrou"]
    for nome, (s, e, anda) in f.CASOS.items():
        s, e = (troca or {}).get(nome, (s, e))
        modo = 0
        for k in range(n):
            tipo = "confere" if modo == 3 else "ato"
            v, w, claro = s, e, claridade
            if regra == "livro":  # como a pericias.so: o valor da hora nas duas pericias, e sem claridade para quem andou
                v = w = s if tipo == "confere" and anda else e
                claro = 0 if tipo == "confere" and anda else claridade
            j = {"tipo": tipo, "silencio": v, "sombras": w, "claridade": claro}
            dado, x = r.randint(1, 100), 1000 + (k if anda and not parado else 0)
            linhas.append(f"{j['tipo']} {nome.upper()} {x} 600 {claro} {v} {w} {sorte} {modo} {dado} {k}")
            modo = 3 if dado < 100 and f.chance(j, anda, regra) >= dado else 0
    return "\n".join(linhas) + "\nconfere UV"  # a ultima linha cortada pelo kill


def pior(texto, regra, quantas=200):
    return {ok for ok, _ in f.julgar(texto, regra, quantas)}


def test_motor_e_livro_se_reconhecem_e_nao_se_confundem():
    assert pior(partida("motor"), "motor") == {True}
    assert pior(partida("livro"), "livro") == {True}
    assert pior(partida("livro"), "motor") - {True}  # as fichas nao batem: sem prova, nunca certo
    assert False in pior(partida("motor"), "livro")


def test_a_chance_e_a_do_executavel():
    j = {"tipo": "ato", "silencio": 80, "sombras": 21, "claridade": 33}
    assert f.chance(j, False, "motor") == 33  # 50 * 67 / 100, sem arredondar para cima
    assert f.chance(j, True, "livro") == 14 and f.chance({"tipo": "confere", "silencio": 80, "sombras": 80, "claridade": 0}, True, "livro") == 80


def test_sem_prova_nao_e_certo():
    assert pior("", "motor") == {None}
    assert None in pior(partida("motor", n=100), "motor")
    assert None in pior(partida("motor", troca={"uvt0": (85, 20)}), "motor")
    assert None in pior(partida("motor", sorte=1), "motor")
    assert None in pior(partida("motor", parado=True), "motor")


def test_ficha_do_ladrao():
    b = bytearray(0x2D4 + 80)
    b[0x2B8:0x2BC] = (0x2D4).to_bytes(4, "little")
    n = f.ladrao(bytes(b), 80, 30)
    assert (n[0x68], n[0x45], n[0x273], n[0x23D]) == (55, 10, 4, 15) and n[0x2D4:0x2D4 + 76] == b"\xff" * 76


def test_toda_ficha_cabe_no_byte_e_a_conferencia_pede_menos():
    assert all(0 <= s - f.RACA[0] < 256 and 0 <= e - f.RACA[1] < 256 for s, e, _ in f.CASOS.values())
    assert f.pede_confere(200) == 60 and f.pede_confere(1) == 1


def test_o_vigia_so_acusa_quando_o_registro_para(tmp_path, capsys):
    import threading
    log, fim = tmp_path / "dados.txt", threading.Event()
    log.write_text("entrou\n")
    f.vigia(log, fim, parado=0.05, passo=0.02)
    assert "PAROU" in capsys.readouterr().out
    fim.set()
    f.vigia(log, fim, parado=0, passo=0.01)
    assert capsys.readouterr().out == ""


def test_roteiro_esconde_todos_e_anda_so_dois():
    t = f.roteiro(lambda g, a: "\n".join([*g, *a]) + "\n")
    assert t.count("Hide()") == 5 and t.count("MoveToPoint(") == 4


def test_a_biblioteca_compila(tmp_path):
    if shutil.which("gcc"):
        subprocess.run(["gcc", "-O2", "-fPIC", "-shared", "-Wall", "-Wextra", "-Werror", "-o", tmp_path / "x.so", Path(f.__file__).with_name("contar_furtividade.c")], check=True)


def test_regra_do_livro_cobra_a_pericia_de_cada_hora():
    j = lambda tipo, v, claro, sil=None: {"tipo": tipo, "silencio": sil or v, "sombras": v, "sorte": 0, "claridade": claro}  # noqa: E731
    certos = [j("ato", 30, 50), j("confere", 30, 50), j("confere", 80, 0)]
    assert f.ficha_errada(certos, 80, 30, "livro") == [] and [f.chance(x, True, "livro") for x in certos] == [15, 15, 80]
    assert f.ficha_errada([j("confere", 30, 0)], 80, 30, "livro") == [(30, 30, 0)]  # andou e valeu Esconder-se: errado
    assert f.ficha_errada([j("ato", 30, 50, 80)], 80, 30, "livro") == [(80, 30, 0)]  # sem a biblioteca
    assert f.ficha_errada([j("ato", 30, 50, 80)], 80, 30, "motor") == []


def test_quem_passou_no_dado_e_apareceu_depois_sai_a_parte():
    passou = {"tipo": "confere", "relogio": 1000, "modo": 3, "dado": 15, "claridade": 50, "silencio": 30, "sombras": 30, "x": 1, "y": 1}
    solto = {**passou, "tipo": "ato", "relogio": 1228, "modo": 0, "dado": 99}
    m = f.medir([passou, solto], False, "livro")["confere"]
    assert (m["passou"], m["revelados"], m["fora_da_conta"]) == (1, 1, 0)
    m = f.medir([passou, {**solto, "relogio": 1016}], False, "livro")["confere"]  # apareceu na hora: o jogo nao seguiu a conta
    assert (m["passou"], m["revelados"], m["fora_da_conta"]) == (0, 0, 1)
    m = f.medir([{**passou, "dado": 94}, solto], False, "livro")["confere"]  # falhou no dado: nada a explicar
    assert (m["passou"], m["revelados"], m["fora_da_conta"]) == (0, 0, 0)
