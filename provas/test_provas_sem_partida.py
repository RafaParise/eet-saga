"""Prova rodada com --so-comparar numa pasta vazia sai 2 e diz SEM PROVA. Ate 27/12 dezesseis caiam com erro do Python: saida 1, que quer dizer "defeito no jogo".
  python3 test_provas_sem_partida.py    diz FALTAM e quais (sai 1), ou "nenhuma: acabou" (sai 0)
Nao ha lista de feitas: cada prova e medida na hora (a lista a mao foi regravada por engano, e uma prova entrou nela antes do conserto)."""
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
TODAS = [f"provar_{n}.py" for n in
         ("bau_luth cais captura_morto convidado_luta desarme divida_interface ida_ao_vale interface_conversa invento_jan loja_convidado luth_1281 morte_convidado morto_na_viagem neera_sai "
          "prisao_candlekeep sequencia").split()]
SO_A_SAIDA = [f"provar_{n}.py" for n in "descanso mapa_no_save p174 telas_iwd2".split()]  # a guarda delas tem outra forma: vale o que o programa faz
CASO_ERRADO = [f"provar_{n}.py" for n in "escolha dissipar_clerigo telas_iwd2".split()]  # caso que nao existe passava calado (escolha) ou caia


def na_fonte(fonte):
    """O que falta na fonte, ou ''. Em 27/12 quatro provas so guardavam o --so-comparar: a partida que abria e caia sem registro seguia dando erro do Python."""
    if re.search(r"so.comparar.*jogo\.log.*is_file", fonte):
        return "a guarda vale so com --so-comparar; ela vai logo antes da leitura, sem condicao"
    if re.search(r"jogo\.log\"\)\.read_text", fonte):
        return "le o jogo.log sem passar pela guarda"
    return ""


def base(prova, pasta):
    return ["--base", str(Path(pasta) / "sem-base")] if re.search(r'"--base",.*required=True', (AQUI / prova).read_text(encoding="utf-8")) else []


def ultima(r, pasta):
    """A ultima linha, sem a pasta temporaria: o abre-univo.sh compara a saida de duas voltas para saber se andou"""
    return ((r.stderr or r.stdout).strip().splitlines() or ["nada na tela"])[-1].replace(str(pasta), "")[:120]


def recusa(prova, pasta):
    """'' se o caso que nao existe e recusado com saida 2; senao, o motivo"""
    copia, destino = Path(pasta) / "caso" / prova / "_prova-vazia", Path(pasta) / "caso" / prova / "destino"
    copia.mkdir(parents=True)
    destino.mkdir()
    r = subprocess.run([sys.executable, prova, str(copia), str(destino), "--so-comparar", "--casos", "nada", *base(prova, pasta)], cwd=AQUI, capture_output=True, text=True, timeout=60)
    if r.returncode != 2 or "caso que nao existe" not in r.stdout + r.stderr or "Traceback" in r.stderr:
        return f"com --casos nada sai {r.returncode}: " + ultima(r, pasta)
    return ""


def falta(prova, pasta):
    """'' se a prova esta pronta; senao, o motivo"""
    copia, destino = Path(pasta) / prova / "_prova-vazia", Path(pasta) / prova / "destino"
    copia.mkdir(parents=True)
    destino.mkdir()
    r = subprocess.run([sys.executable, prova, str(copia), str(destino), "--so-comparar", *base(prova, pasta)], cwd=AQUI, capture_output=True, text=True, timeout=60)
    if r.returncode != 2 or "SEM PROVA" not in r.stdout or "Traceback" in r.stderr:
        return f"sem partida sai {r.returncode}: " + ultima(r, pasta)
    return "" if prova in SO_A_SAIDA else na_fonte((AQUI / prova).read_text(encoding="utf-8"))


@pytest.mark.parametrize("prova", TODAS + SO_A_SAIDA)
def test_sem_partida_sai_2(prova, tmp_path):
    assert falta(prova, tmp_path) == ""


@pytest.mark.parametrize("prova", CASO_ERRADO)
def test_caso_que_nao_existe_e_recusado(prova, tmp_path):
    assert recusa(prova, tmp_path) == ""


@pytest.mark.parametrize("fonte, acusa", [
    ('if a.so_comparar and not (a.destino / "partida" / "jogo.log").is_file():', True), ('log = (d / "partida/jogo.log").read_text(encoding="utf-8")', True),
    ('registro = d / "partida/jogo.log"\nif not registro.is_file():\n    return 2\nlog = registro.read_text()', False)])
def test_a_regua_acusa_a_guarda_pela_metade(fonte, acusa):
    assert bool(na_fonte(fonte)) is acusa


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(3) as ex:
        todas = TODAS + SO_A_SAIDA
        faltam = [(p, m) for p, m in zip(todas, ex.map(lambda p: falta(p, t), todas)) if m]
        faltam += [(p, m) for p, m in zip(CASO_ERRADO, ex.map(lambda p: recusa(p, t), CASO_ERRADO)) if m]
    print(f"FALTAM {len(faltam)}:" if faltam else "nenhuma: acabou", *(f"{p}   {m}" for p, m in faltam), sep="\n")
    sys.exit(bool(faltam))
