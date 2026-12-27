"""testes do fila_da_telemetria.sh numa pasta de mentira: quando comeca, quando nao comeca e o que diz no fim"""
import os
import subprocess
from pathlib import Path

FILA = Path(__file__).with_name("fila_da_telemetria.sh")
FALSO = '''import sys
from pathlib import Path
c, q = sys.argv[2], sys.argv[1]
f = Path(c) / "feitas"
if q == "rodar":
    with f.open("a") as x:
        for n in sys.argv[3:]:
            print(n, 1 if n in "RUIM".split() else 0); x.write(n + "\\n")
else:
    for n in f.read_text().split():
        print(("FALHOU" if n in "RUIM".split() else "certa") + f"  {n} (P0)  x.log")
'''


def rodar(tmp, modelos, fecha, ruim=None):
    a, j = tmp / "audit", tmp / "Jogos"
    (j / "_prova-congelada").mkdir(parents=True), a.mkdir()
    (j / "_prova-congelada/WeiDU.log").write_text("montagem")
    (a / "modelos.log").write_text(modelos), (a / "fecha.log").write_text(fecha)
    (tmp / "p.py").write_text(FALSO.replace("RUIM", ruim or "nenhuma"))
    # cp falso: o disco do teste pode nao ter reflink; systemctl falso: as unidades ja pararam
    b = tmp / "bin"
    b.mkdir()
    (b / "cp").write_text('#!/bin/bash\n[ "$2" = --reflink=always ] || exit 9\nexec /usr/bin/cp -a "$3" "$4"\n'), (b / "systemctl").write_text("#!/bin/bash\nexit 3\n")
    (b / "df").write_text("#!/bin/bash\necho Avail; echo 20G\n")
    for x in b.iterdir():
        x.chmod(0o755)
    amb = {**os.environ, "PATH": f"{b}:{os.environ['PATH']}", "UVTEL_AUDIT": str(a), "UVTEL_JOGOS": str(j), "UVTEL_SAIDA": str(tmp / "s"), "UVTEL_PROVAS": str(tmp / "p.py"), "UVTEL_PAUSA": "0"}
    r = subprocess.run(["bash", str(FILA)], env=amb, timeout=30)
    return r.returncode, (tmp / "s/fila.txt").read_text(), sorted(x.name for x in j.iterdir())


def test_tudo_fechado_roda_as_duas_metades(tmp_path):
    s, t, copias = rodar(tmp_path, "x\n11:59:01 MODELOS saida 0\n", "FECHA saida 0\n")
    assert s == 0 and t.splitlines()[-1] == "saida 0" and copias == ["_prova-cong-tel3", "_prova-cong-tel4", "_prova-congelada"]
    assert "gatilhos 0" in t and "telas-menu 0" in t


def test_montagem_que_falhou_nao_comeca_nada(tmp_path):
    s, t, copias = rodar(tmp_path, "MODELOS saida 1\n", "FECHA saida 0\n")
    assert s == 1 and t.splitlines()[-1] == "saida 1" and copias == ["_prova-congelada"] and "NAO COMECOU: MODELOS saida 1" in t


def test_unidade_que_morreu_calada_nao_comeca(tmp_path):
    s, t, copias = rodar(tmp_path, "copia identica\n", "")
    assert s == 1 and copias == ["_prova-congelada"] and "parou sem" in t


def test_fecho_ruim_segura_so_a_segunda_metade(tmp_path):
    s, t, copias = rodar(tmp_path, "MODELOS saida 0\n", "FECHA saida 1\n")
    assert s == 1 and copias == ["_prova-cong-tel3", "_prova-congelada"] and "NAO COMECOU: FECHA saida 1" in t


def test_prova_que_falha_aparece_e_a_saida_e_1(tmp_path):
    s, t, _ = rodar(tmp_path, "MODELOS saida 0\n", "FECHA saida 0\n", ruim="diario gatilhos")
    assert s == 1 and "NAO PASSOU: diario" in t and "NAO PASSOU: gatilhos" in t and t.splitlines()[-1] == "saida 1"
