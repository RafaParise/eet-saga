"""a retirada sai numa chamada so do WeiDU: cada chamada remonta tudo o que veio por cima"""
import shutil
import subprocess
from pathlib import Path

L = "~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #{} // x\n"
FALSO = '#!/bin/bash\necho "$*" >> chamadas\n[ -e teimoso ] || sed -i /APARENCIA/d WeiDU.log\n'


M = "~UNIVO_MODELOS/UNIVO_MODELOS.TP2~ #0 #0 // z\n"
# como o de verdade: tirar a aparencia leva os modelos junto; instalar os devolve
COM_MODELOS = '#!/bin/bash\necho "$*" >> chamadas\nif [[ $* == *force-install* ]]; then [ -e quebrado ] || echo "~UNIVO_MODELOS/UNIVO_MODELOS.TP2~ #0 #0 // z" >> WeiDU.log; else sed -i "/APARENCIA/d;/MODELOS/d" WeiDU.log; fi\n'


def roda(tmp_path, postos, teimoso=False, modelos=False, quebrado=False):
    f, c = tmp_path / "f", tmp_path / "_prova-x"
    f.mkdir()
    c.mkdir()
    shutil.copy(Path(__file__).with_name("refazer_aparencia.sh"), f)
    for x in "aparencias tintas racas corpo_fica corpos".split():
        (f / f"gerar_{x}.py").write_text(f"import sys; open('{tmp_path}/passos', 'a').write('{x} ' + sys.argv[1] + '\\n')")
    (c / "WeiDU.log").write_text("".join(L.format(n) for n in postos) + "~UNIVO_EET/UNIVO_EET.TP2~ #0 #10 // y\n" + M * modelos)
    (c / "weidu").write_text(COM_MODELOS if modelos else FALSO)
    (c / "weidu").chmod(0o755)
    if teimoso:
        (c / "teimoso").touch()
    if quebrado:
        (c / "quebrado").touch()
    r = subprocess.run(["bash", str(f / "refazer_aparencia.sh"), str(c)], capture_output=True, text=True)
    ler = lambda p: p.read_text().splitlines() if p.exists() else []  # noqa: E731
    return r.returncode, ler(c / "chamadas"), ler(tmp_path / "passos")


def test_uma_chamada_so_tira_os_que_estao_postos(tmp_path):
    s, chamadas, passos = roda(tmp_path, (0, 1, 2))
    assert s == 0 and len(chamadas) == 1 and chamadas[0].endswith("--force-uninstall 2 --force-uninstall 1 --force-uninstall 0")
    assert passos == ["corpos montar"] + [f"{x} {a}" for a in ("instalar", "conferir") for x in ("aparencias", "tintas", "racas", "corpo_fica")]


def test_nada_posto_nao_chama_e_retirada_que_falha_para(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    assert roda(tmp_path / "a", ())[:2] == (0, [])
    s, _, passos = roda(tmp_path / "b", (0, 3), teimoso=True)
    assert s == 1 and passos == []


def test_os_modelos_voltam_por_ultimo_e_se_nao_voltarem_reprova(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    s, chamadas, _ = roda(tmp_path / "a", (0, 1, 2, 3), modelos=True)
    assert s == 0 and len(chamadas) == 2 and "univo_modelos.tp2" in chamadas[1] and chamadas[1].endswith("--force-install 0")
    assert roda(tmp_path / "b", (3,), modelos=True, quebrado=True)[0] == 1
