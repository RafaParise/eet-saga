"""por_nas_gemeas.sh: simula por padrao, para na primeira falha e sempre devolve a grafia."""
import os, subprocess
from pathlib import Path

SCRIPT = Path(__file__).with_name('por_nas_gemeas.sh')


def roda(tmp, *args, poe=True, saida=0, **extra):
    for c in ('a', 'b'):
        (tmp / c).mkdir(exist_ok=True)
        (tmp / c / 'WeiDU.log').touch()
    inst = tmp / 'inst.sh'
    linha = 'for n in "${@:2}"; do echo "~UNIVO_EET/UNIVO_EET.TP2~ #0 #$n // x" >> "$1/WeiDU.log"; done\n' if poe else ''
    inst.write_text(f'echo "$1" >> "{tmp}/chamadas"\n{linha}exit {saida}\n')
    graf = tmp / 'graf.py'
    graf.write_text(f'import sys; open({str(tmp / "grafias")!r}, "a").write(sys.argv[1] + "\\n")\n')
    amb = dict(os.environ, JOGOS=str(tmp), GEMEAS='a b', INSTALA=str(inst), GRAFIA=str(graf), MINIMO_KB='0', **extra)
    r = subprocess.run(['bash', str(SCRIPT), *args], env=amb, capture_output=True, text=True)
    conta = lambda n: len((tmp / n).read_text().split()) if (tmp / n).exists() else 0
    return r, conta('chamadas'), conta('grafias')


def test_simula_por_padrao(tmp_path):
    r, inst, graf = roda(tmp_path, '3010')
    assert r.returncode == 0 and 'poria 3010' in r.stdout and 'FIM' not in r.stdout and (inst, graf) == (0, 0)


def test_poe_nas_duas_e_devolve_a_grafia(tmp_path):
    r, inst, graf = roda(tmp_path, '--aplicar', '3000', '3010')
    assert r.returncode == 0, r.stdout
    assert (inst, graf) == (2, 2) and 'FIM gemeas: 0' in r.stdout


def test_falha_na_primeira_nao_toca_na_segunda_mas_devolve_a_grafia(tmp_path):
    r, inst, graf = roda(tmp_path, '--aplicar', '3010', saida=1)
    assert r.returncode == 1 and (inst, graf) == (1, 1) and 'FIM' not in r.stdout


def test_componente_que_nao_ficou_no_registro_reprova(tmp_path):
    r, inst, _ = roda(tmp_path, '--aplicar', '3010', poe=False)
    assert r.returncode == 1 and inst == 1 and 'nao ficou' in r.stdout


def test_sem_espaco_nao_comeca(tmp_path):
    r, inst, _ = roda(tmp_path, '--aplicar', '3010')
    r2 = subprocess.run(['bash', str(SCRIPT), '--aplicar', '3010'], capture_output=True, text=True,
                        env=dict(os.environ, JOGOS=str(tmp_path), GEMEAS='a', MINIMO_KB='999999999999'))
    assert r2.returncode == 1 and 'livres' in r2.stdout
