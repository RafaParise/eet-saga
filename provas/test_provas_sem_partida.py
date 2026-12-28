"""Prova rodada com --so-comparar numa pasta vazia sai 2 e diz SEM PROVA. Ate 27/12 dezesseis caiam com erro do Python: saida 1, que quer dizer "defeito no jogo".
As ja consertadas estao em provas_sem_partida.txt, uma por linha; quem conserta outra acrescenta o nome. FALTAM diz as que restam."""
import subprocess
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
TODAS = ("bau_luth cais captura_morto convidado_luta desarme divida_interface ida_ao_vale interface_conversa invento_jan loja_convidado luth_1281 morte_convidado morto_na_viagem neera_sai "
         "prisao_candlekeep sequencia").split()
FEITAS = (AQUI / "provas_sem_partida.txt").read_text(encoding="utf-8").split()
FALTAM = [f"provar_{n}.py" for n in TODAS if f"provar_{n}.py" not in FEITAS]


def test_a_lista_so_tem_provas_desta_conta():
    assert FEITAS and len(FEITAS) == len(set(FEITAS)) and set(FEITAS) <= {f"provar_{n}.py" for n in TODAS}


@pytest.mark.parametrize("prova", FEITAS)
def test_pasta_vazia_sai_2(prova, tmp_path):
    copia, destino = tmp_path / "_prova-vazia", tmp_path / "destino"
    copia.mkdir()
    destino.mkdir()
    r = subprocess.run([sys.executable, prova, str(copia), str(destino), "--so-comparar"], cwd=AQUI, capture_output=True, text=True, timeout=60)
    assert r.returncode == 2 and "SEM PROVA" in r.stdout and "Traceback" not in r.stderr, (r.returncode, r.stdout[-200:], r.stderr[-300:])


if __name__ == "__main__":
    print(f"FALTAM {len(FALTAM)}:" if FALTAM else "nenhuma: acabou", *FALTAM, sep="\n")
    sys.exit(bool(FALTAM))  # 27/12: o pytest passa com a lista incompleta, e o Univo leu isso como tarefa feita
