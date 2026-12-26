"""compila o consertos_iwd_conversas.d num jogo minimo de rascunho e confere que SO mudou o que devia"""
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import ler_conversa

JOGO = Path.home() / "Jogos/_prova-p165"
AQUI = Path(__file__).parent
DLGS = sorted(set(re.findall(r"(?m)^(?:REPLACE_TRIGGER_TEXT|REPLACE_ACTION_TEXT|ADD_TRANS_\w+|ALTER_TRANS|EXTEND_BOTTOM|SET_WEIGHT) (\w+)", (AQUI / "consertos_iwd_conversas.d").read_text())))
B, H = 'Global("cd_asked_baldemar_camp","GLOBAL",1)', 'Global("Hjollder_Quest","GLOBAL",'
# {(conversa, estado, saida): (campo que muda, pedaco que tem de estar la depois)}; campo 0 = condicao, 2 = acao, 3 = destino
MUDA = {("dbaldemr", "4", 0): (2, "camp"), ("dbaldemr", "4", 1): (2, "camp"), ("dbaldemr", "7", 1): (0, B), ("dbaldemr", "8", 0): (0, B), ("dbaldemr", "8", 1): (2, 'Know_Threat","GLOBAL",2'),
        ("dbaldemr", "9", 0): (2, 'camp","GLOBAL",2'), ("dbaldemr", "9", 1): (2, 'camp","GLOBAL",2'), ("dplanar", "21", 0): (2, ""), ("dplanar", "31", 0): (2, ""), ("dplanar", "32", 0): (2, ""),
        ("dplanar", "57", 7): (0, "ID1100_Visited"), ("dhjollde", "53", 2): (2, ""), ("dhjollde", "53", 3): (2, ""), ("dogre", "1", 4): (0, "PALADIN_ALL"), ("dogre", "2", 2): (0, "PALADIN_ALL"),
        ("ddenaini", "12", 2): (3, "GOTO 19"), ("dvalesti", "8", 1): (2, "ArborQuestGiveN"), ("dharald", "10", 0): (2, "Harald_Story"), ("ddavin", "7", 0): (2, "ID1EX12H")}
SOME = ("Know_Barb_Camp", 'GlobalGT("Kill_Innocent","GLOBAL",2)', 'GlobalLT("Hjollder_Quest","GLOBAL",4)')


def emendas(texto):
    """acoes ou condicoes com duas chamadas na mesma linha: o motor so le a primeira (visto em jogo, 26/12); o ler_conversa junta as linhas e nao mostra isto"""
    return [z.strip() for bloco in re.findall(r"~([^~]*)~", re.sub(r"/\*.*?\*/", "", texto, flags=re.S)) for z in bloco.splitlines() if re.search(r"\)[ \t]*!?[A-Za-z]\w*\(", z) and not re.search(r"(?i)ActionOverride|TriggerOverride", z)]


def desmonta(pasta, para):
    (pasta / para).mkdir()
    subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--out", para, *[f"{n}.dlg" for n in DLGS]], cwd=pasta, capture_output=True, stdin=subprocess.DEVNULL, timeout=100)
    return {p.stem.lower(): p.read_text(encoding="utf-8", errors="replace") for p in (pasta / para).iterdir() if p.suffix.lower() == ".d"}


@pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")
def test_so_muda_o_que_devia(tmp_path):
    for p in ("override", "lang/en_US", "m"):
        (tmp_path / p).mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", tmp_path)
    shutil.copy(JOGO / "lang/pt_BR/dialog.tlk", tmp_path / "lang/en_US")
    (tmp_path / "data").symlink_to(JOGO / "data")
    for p in (JOGO / "override").iterdir():
        if p.suffix.lower() == ".ids" or p.suffix.lower() == ".dlg" and p.stem.lower() in DLGS:
            shutil.copy(p, tmp_path / "override")
    antes = desmonta(tmp_path, "antes")
    assert sorted(antes) == DLGS
    for f in ("consertos_iwd_conversas.d", "consertos_iwd_conversas.tra"):
        shutil.copy(AQUI / f, tmp_path / "m")
    (tmp_path / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~univo~\nBEGIN ~m~\nCOMPILE ~m/consertos_iwd_conversas.d~ USING ~m/consertos_iwd_conversas.tra~\n")
    r = subprocess.run(["weidu", "m/m.tp2", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--force-install", "0"], cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    assert "SUCCESSFULLY INSTALLED" in r.stdout and "WARNING" not in r.stdout.replace("WARNING: parsing log", ""), r.stdout[-2500:]
    depois = desmonta(tmp_path, "depois")
    if os.environ.get("UV_GUARDA"):  # leva as conversas consertadas para a prova em partida (provar_conversas_iwd.py --novos)
        for p in (tmp_path / "override").glob("*.[dD][lL][gG]"):
            shutil.copy(p, os.environ["UV_GUARDA"])
    assert not [(n, z) for n, t in depois.items() for z in SOME if z in t]
    novas = {n: sorted(set(emendas(depois[n])) - set(emendas(antes[n]))) for n in DLGS}
    assert not {n: z for n, z in novas.items() if z}
    mudou = {}
    for n in DLGS:
        a, d = ler_conversa.ler(antes[n]), ler_conversa.ler(depois[n])
        assert list(a) == list(d) and len(a) > 1
        for e in a:
            if (n, e) == ("dtarnelm", "4"):
                assert d[e][:-1] == a[e] and d[e][-1][0] == "" and d[e][-1][3] == "EXIT"
                continue
            assert len(a[e]) == len(d[e])
            for i, (x, y) in enumerate(zip(a[e], d[e])):
                x = (x[0].replace("Know_Barb_Camp", "ID9200_revealed").replace('GlobalGT("Kill_Innocent","GLOBAL",2)', 'GlobalGT("Kill_Innocent","GLOBAL",0)').replace('GlobalLT("Hjollder_Quest","GLOBAL",4)', 'GlobalLT("Hjollder_Quest","GLOBAL",5)'), *x[1:])
                if x != y:
                    mudou[n, e, i] = [k for k in range(4) if x[k] != y[k]], y
    assert {k: v[0] for k, v in mudou.items()} == {k: [c] for k, (c, _) in MUDA.items()}
    assert not [k for k, (c, quer) in MUDA.items() if quer not in mudou[k][1][c] or not quer and mudou[k][1][c]]


def test_emenda_e_vista():
    assert emendas('DO ~SetGlobal("A","GLOBAL",1) AddJournalEntry(5,QUEST)~') and emendas('IF ~Global("A","GLOBAL",1) !Dead("b")~')
    assert not emendas('DO ~SetGlobal("A","GLOBAL",1)\nAddJournalEntry(5,QUEST)~ /* ~Fala (assim) mesmo(x)~ */ DO ~ActionOverride("a",Dialog(Player1))~')
