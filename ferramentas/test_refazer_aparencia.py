"""a retirada sai numa chamada so do WeiDU: cada chamada remonta tudo o que veio por cima"""
import os
import shutil
import subprocess
from pathlib import Path

L = "~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #{} // x\n"
FALSO = '#!/bin/bash\necho "$*" >> chamadas\n[ -e teimoso ] || sed -i /APARENCIA/d WeiDU.log\n'


M = "~UNIVO_MODELOS/UNIVO_MODELOS.TP2~ #0 #0 // z\n"
B = "~UNIVO_EET/UNIVO_EET.TP2~ #0 #2320 // brilho\n"
# como o de verdade: tirar a aparencia leva junto quem depende dela; instalar devolve so o que se pediu
COM_QUEDA = """#!/bin/bash
echo "$*" >> chamadas
if [[ $* == *force-install* ]]; then [ -e quebrado ] || echo "~${1^^}~ #0 #${*: -1} // z" >> WeiDU.log; else sed -i "/APARENCIA/d;/MODELOS/d;/2320/d" WeiDU.log; fi
"""


def roda(tmp_path, postos, teimoso=False, cai="", quebrado=False, devolver="", cabe=True):
    f, c = tmp_path / "f", tmp_path / "_prova-x"
    f.mkdir(parents=True)
    c.mkdir()
    shutil.copy(Path(__file__).with_name("refazer_aparencia.sh"), f)
    for x in "aparencias tintas racas corpo_fica corpos".split():
        (f / f"gerar_{x}.py").write_text(f"import sys; open('{tmp_path}/passos', 'a').write('{x} ' + sys.argv[1] + '\\n'); sys.exit(sys.argv[1] == 'cabe' and not {cabe})")
    (f / "linhas_fixas.py").write_text(f"open('{tmp_path}/passos', 'a').write('linhas ' + __import__('sys').argv[1] + '\\n')")
    # o programa que refaz o pacote dos modelos: monta, instala e confere
    (f / "modelos.py").write_text(f"import sys; open('{tmp_path}/passos', 'a').write('modelos ' + sys.argv[1] + '\\n')\nif sys.argv[1] == 'instalar' and not {quebrado}: open(sys.argv[2] + '/WeiDU.log', 'a', encoding='latin1').write({M!r})")
    for m in ("univo_modelos", "univo_eet"):
        (c / m).mkdir()
        (c / m / f"{m}.tp2").touch()
    (c / "WeiDU.log").write_text("~UB/SETUP-UB.TP2~ #9 #3 // caça\n" + "".join(L.format(n) for n in postos) + "~UNIVO_EET/UNIVO_EET.TP2~ #0 #10 // y\n" + cai, encoding="latin1")  # o de verdade tem latin-1
    (c / "weidu").write_text(COM_QUEDA if cai or devolver else FALSO)
    (c / "weidu").chmod(0o755)
    if teimoso:
        (c / "teimoso").touch()
    if quebrado:
        (c / "quebrado").touch()
    r = subprocess.run(["bash", str(f / "refazer_aparencia.sh"), str(c)], capture_output=True, text=True, env={**os.environ, "DEVOLVER": devolver, "EET_MODELOS": str(f / "modelos.py")})
    ler = lambda p: p.read_text().splitlines() if p.exists() else []  # noqa: E731
    return r.returncode, ler(c / "chamadas"), ler(tmp_path / "passos")


def test_uma_chamada_so_tira_os_que_estao_postos(tmp_path):
    s, chamadas, passos = roda(tmp_path, (0, 1, 2))
    assert s == 0 and len(chamadas) == 1 and chamadas[0].endswith("--force-uninstall 2 --force-uninstall 1 --force-uninstall 0")
    assert passos == ["corpo_fica cabe", "linhas reservar", "corpos montar"] + [f"{x} {a}" for a in ("instalar", "conferir") for x in ("aparencias", "tintas", "racas", "corpo_fica")] + ["linhas conferir"]


def test_nada_posto_nao_chama_e_retirada_que_falha_para(tmp_path):
    assert roda(tmp_path / "a", ())[:2] == (0, [])
    s, _, passos = roda(tmp_path / "b", (0, 3), teimoso=True)
    assert s == 1 and passos == ["corpo_fica cabe", "linhas reservar"]


def test_quem_caiu_junto_volta_na_ordem_e_se_nao_voltar_reprova(tmp_path):
    s, chamadas, passos = roda(tmp_path / "a", (0, 1, 2, 3), cai=B + M)
    assert s == 0 and [x.split()[0] + " " + x.split()[-1] for x in chamadas[1:]] == ["univo_eet/univo_eet.tp2 2320"]
    assert passos[-4:] == ["modelos montar", "modelos instalar", "modelos conferir", "linhas conferir"]  # refeito, nunca o pacote velho
    assert roda(tmp_path / "b", (3,), cai=B + M, quebrado=True)[0] == 1


def test_o_que_caiu_numa_rodada_anterior_volta_se_for_dito(tmp_path):
    s, chamadas, _ = roda(tmp_path, (), devolver="univo_eet/univo_eet.tp2:2320 univo_modelos/univo_modelos.tp2:0")
    assert s == 0 and len(chamadas) == 1 and chamadas[0].endswith("--force-install 2320")


def test_sem_estado_livre_para_antes_de_tirar(tmp_path):
    s, chamadas, passos = roda(tmp_path, (0, 1, 2, 3), cabe=False)
    assert s == 1 and chamadas == [] and passos == ["corpo_fica cabe"]
