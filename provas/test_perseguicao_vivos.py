"""perseguicao_vivos.tph: todo bloco "um por pessoa" do 1530 e do 1580 passa a perguntar se ela vive e esta na area; o resto do roteiro fica igual, e a 2a instalacao nao muda nada"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import fixpack_vale as f

JOGO = Path.home() / "Jogos/_teste-limpo"
TPH = Path(__file__).with_name("perseguicao_vivos.tph")
BLOCO = re.compile(r"CheckStat\(Player([1-6]),0,SANCTUARY\)\s+!CheckStat\(Myself,0,SEEINVISIBLE\)\s+THEN\s+RESPONSE #100\s+MoveToObject\(Player\1\)")
NOVO = re.compile(r"\n *!StateCheck\(Player([1-6]),STATE_REALLY_DEAD\)[^\n]*\n *InMyArea\(Player\1\)[^\n]*")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def feito(tmp_path_factory):
    t = tmp_path_factory.mktemp("jogo")
    (t / "override").mkdir()
    for x in ("pt_BR", "en_US"):
        (t / "lang" / x).mkdir(parents=True)
        shutil.copy(JOGO / "lang/pt_BR/dialog.tlk", t / "lang" / x)
    shutil.copy(JOGO / "chitin.key", t)
    (t / "data").symlink_to((JOGO / "data").resolve())
    lista = re.search(r"uv_persegue BEGIN(.*?)END", TPH.read_text(encoding="utf-8"), re.S)[1].split()
    for p in (JOGO / "override").iterdir():
        if p.suffix.lower() == ".ids" or p.name.lower() in {f"{n}.bcs" for n in lista}:
            shutil.copy(p, t / "override" / p.name.lower())
    tem = [n for n in lista if (t / "override" / f"{n}.bcs").exists()]
    voltas = [f.desmontar(t, tem)]
    for i in "ab":
        (t / i).mkdir()
        shutil.copy(TPH, t / i / "x.tph")
        (t / i / f"{i}.tp2").write_text(f"BACKUP ~{i}/backup~\nAUTHOR ~univo~\nBEGIN ~{i}~\nINCLUDE ~{i}/x.tph~\n")
        s = subprocess.run(["weidu", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view", f"{i}/{i}.tp2", "--force-install", "0"], cwd=t, capture_output=True, text=True).stdout
        assert "SUCCESSFULLY INSTALLED" in s and "WITH WARNINGS" not in s, s[-1500:]
        voltas.append(f.desmontar(t, tem))
    return tem, voltas


def test_todo_bloco_pergunta_se_vive(feito):
    tem, (antes, depois, _) = feito
    blocos = sum(len(BLOCO.findall(antes[n])) for n in tem)
    assert len(tem) > 90 and blocos >= 6 * len(tem), (len(tem), blocos)
    assert sum(len(NOVO.findall(depois[n])) for n in tem) == blocos
    assert not [n for n in tem if BLOCO.search(depois[n])]


def test_nada_mais_muda(feito):
    tem, (antes, depois, outra) = feito
    limpo = lambda t: re.sub(r"\s+", " ", t)  # noqa: E731
    assert [n for n in tem if limpo(NOVO.sub("", depois[n])) != limpo(antes[n])] == []
    assert outra == depois
