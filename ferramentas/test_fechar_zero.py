"""fechar_zero.sh: a marca so nasce com tudo em 0 (copia e mods de mentira, ferramentas trocadas por recibos)"""
import os
import re
import subprocess
import time
from pathlib import Path

S = Path(__file__).with_name("fechar_zero.sh")
POR = 'C=$1; echo por >> "$(dirname "$0")/chamadas"; mkdir -p "$1/override"; cp "$(dirname "$0")/../mods/univo_eet/lib/m_uvtale.lua" "$1/override/"; cp "$(dirname "$0")/../mods/univo_eet/lib/m_uvtale.lua" "$1/univo_eet/lib/"; shift; for n in "$@"; do echo "~UNIVO_EET/UNIVO_EET.TP2~ #0 #$n // x" >> "$C/WeiDU.log"; done\n'
PY = "import sys, pathlib\np = pathlib.Path(__file__)\nopen(p.with_name('chamadas'), 'a').write(p.stem + ' ' + ' '.join(a for a in sys.argv[1:] if a[0] != '/') + '\\n')\nsys.exit(%d)\n"

TP2 = "".join(f"BEGIN @1 DESIGNATED {n} LABEL ~x~\n" for n in re.search(r'(?m)^POR_CIMA="([\d ]+)"', S.read_text())[1].split())


def cena(t, montagem="FIM saida 0", menu=0, textos=0, grafia=0, velho=False, apar="a"):
    f, m, c = t / "f", t / "mods", t / "Jogos/_prova-x"
    for d in (f, m / "univo_eet/lib", m / "univo_aparencia", c / "override", c / "univo_eet/lib"):
        d.mkdir(parents=True)
    (m / "univo_eet/univo_eet.tp2").write_text(TP2)
    (c / "univo_eet/univo_eet.tp2").write_text(TP2)
    (m / "univo_eet/lib/m_uvtale.lua").write_text("novo")
    (c / "univo_eet/lib/m_uvtale.lua").write_text("antigo")
    (m / "univo_aparencia/m_uvapar.lua").write_text("a")
    (c / "override/M_UVAPAR.lua").write_text(apar)
    if velho:
        (m / "univo_eet/lib/outro.tph").write_text("1")
        (c / "univo_eet/lib/outro.tph").write_text("2")
    (c / "WeiDU.log").write_text("")
    (t / "tudo.txt").write_text(montagem + "\n")
    (f / "por_por_cima.sh").write_text(POR)
    (f / "iwd2_ui.py").write_text(PY % menu)
    (f / "corrigir_textos.py").write_text(PY % textos)
    (f / "grafia.py").write_text(PY % grafia)
    return f, m, c


def roda(t, **k):
    f, m, c = cena(t, **k)
    amb = dict(os.environ, FECHAR_FERRAMENTAS=str(f), FECHAR_MODS=str(m), FECHAR_GRAFIA=str(f / "grafia.py"), FECHAR_MARCA=str(t / "marca"), FECHAR_PAUSA="0.1")
    faz = lambda: subprocess.run(["bash", str(S), str(c), str(t / "tudo.txt")], env=amb, capture_output=True, text=True, timeout=20)
    r = faz()
    return r, (t / "marca").exists(), (f / "chamadas").read_text().split("\n")[:-1] if (f / "chamadas").exists() else [], faz


def test_tudo_certo_cria_a_marca_e_rodar_de_novo_nao_repete_o_2850(tmp_path):
    r, marca, ch, faz = roda(tmp_path)
    assert (r.returncode, marca) == (0, True), r.stdout + r.stderr
    assert ch == ["por", "iwd2_ui conferir", "corrigir_textos --aplicar", "corrigir_textos --conferir", "grafia --aplicar"]
    assert (tmp_path / "marca").read_text() == "FIM saida 0\n"   # regras_depois_da_leva.sh le esta linha
    assert faz().returncode == 0
    assert (tmp_path / "f/chamadas").read_text().count("por\n") == 1


def test_so_poe_o_que_falta_e_espera_todos_na_main(tmp_path):
    f, m, c = cena(tmp_path)
    (c / "WeiDU.log").write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #2850 // x\n")
    (c / "univo_eet/lib/m_uvtale.lua").write_text("novo")
    tp2 = (m / "univo_eet/univo_eet.tp2").read_text()
    (m / "univo_eet/univo_eet.tp2").write_text(tp2.splitlines()[0] + "\n")
    amb = dict(os.environ, FECHAR_FERRAMENTAS=str(f), FECHAR_MODS=str(m), FECHAR_GRAFIA=str(f / "grafia.py"), FECHAR_MARCA=str(tmp_path / "marca"), FECHAR_PAUSA="0.1")
    p = subprocess.Popen(["bash", str(S), str(c), str(tmp_path / "tudo.txt")], env=amb, stdout=subprocess.DEVNULL)
    time.sleep(1)
    assert p.poll() is None and not (f / "chamadas").exists()  # o 2860 ainda nao esta na main
    (m / "univo_eet/univo_eet.tp2").write_text(tp2)
    assert p.wait(20) == 0
    assert (c / "WeiDU.log").read_text().count("#2850 ") == 1 and "#2860 " in (c / "WeiDU.log").read_text()


def test_montagem_parada_sai_3_sem_tocar_na_copia(tmp_path):
    for i, x in enumerate(("PAROU: falta disco", "montagem saida 1", "FIM saida 2")):
        r, marca, ch, _ = roda(tmp_path / str(i), montagem=x)
        assert (r.returncode, marca, ch) == (3, False, []), x


def test_o_fim_com_a_hora_na_frente_tambem_vale(tmp_path):
    """01/01/2027: a passada_por_cima.sh escreve "21:53:37 FIM saida 0", e o fechamento esperava para sempre"""
    r, marca, *_ = roda(tmp_path, montagem="21:53:37 FIM saida 0")
    assert (r.returncode, marca) == (0, True), r.stdout + r.stderr
    (tmp_path / "x").mkdir()
    r, marca, ch, _ = roda(tmp_path / "x", montagem="21:53:37 FIM saida 1")
    assert (r.returncode, marca, ch) == (3, False, [])


def test_cada_reprova_segura_a_marca(tmp_path):
    for i, k in enumerate((dict(menu=1), dict(textos=1), dict(grafia=2), dict(velho=True), dict(apar="b"))):
        r, marca, _, _ = roda(tmp_path / str(i), **k)
        assert (r.returncode, marca) == (1, False), (k, r.stdout)
        assert "PAROU" in r.stdout
