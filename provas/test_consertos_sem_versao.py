"""instala o consertos_sem_versao.tph duas vezes num jogo minimo de rascunho (BIFs so de leitura): o medidor acusa antes, da zero depois, e a segunda vez nao muda byte nenhum"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import fixpack_vale as f
import sem_versao as s

JOGO = Path.home() / "Jogos/_prova-p165"
AQUI = Path(__file__).parent


def test_ferreiro_e_efeitos():
    d = 'IF ~~ THEN BEGIN 8\n  SAY #10\n  IF ~~ THEN DO ~GiveGoldForce(500)~ EXIT\nEND\nIF ~~ THEN BEGIN 9\n  SAY #11\n  IF ~~ THEN EXIT\nEND\nIF ~~ THEN BEGIN 10\n  SAY #12\n  IF ~~ THEN DO ~GiveGoldForce(500)~ EXIT\nEND\n'
    assert s.ferreiro(d) == [10, 12]
    assert [x[0] for x in s.medir(lambda n, t: None, {}, d)] == ["taerom.dlg"]
    assert not list(s.medir(lambda n, t: None, {}, d.replace("#12", "#10")))


@pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")
def test_instala_duas_vezes(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "lang/en_US").mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", tmp_path)
    shutil.copy(JOGO / "lang/en_US/dialog.tlk", tmp_path / "lang/en_US")
    (tmp_path / "data").symlink_to(JOGO / "data")
    quer = {f"{n}.bcs" for n in (*s.ROTEIROS, *s.SEGUE, *s.SEGUE2)} | {f"{n}.cre" for n in ("negob01", "negob02", "negob03", "neguard01", "neguard02", "rsgob", "ohnlanne", "ohnwarwi", "ohnellis")} | {"archstun.eff", "taerom.dlg", "ohnlanne.bcs", "ad3sklm.cre", "bajant.dlg"} | {f"cdax2h{i}.itm" for i in range(1, 7)}
    for p in (JOGO / "override").iterdir():
        if p.suffix.lower() == ".ids" or p.name.lower() in quer:
            shutil.copy(p, tmp_path / "override")
    w = ["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view"]
    fotos = []
    for mod in ("um", "dois"):
        (tmp_path / mod).mkdir()
        shutil.copy(AQUI / "consertos_sem_versao.tph", tmp_path / mod)
        shutil.copy(AQUI / "consertos_sem_versao_2.tph", tmp_path / mod)
        shutil.copy(AQUI / "consertos_perseguicao_iwd2.tph", tmp_path / mod)
        (tmp_path / mod / f"{mod}.tp2").write_text(f"BACKUP ~{mod}/backup~\nAUTHOR ~univo~\nBEGIN ~{mod}~\nINCLUDE ~{mod}/consertos_sem_versao.tph~\nINCLUDE ~{mod}/consertos_sem_versao_2.tph~\nINCLUDE ~{mod}/consertos_perseguicao_iwd2.tph~\n")
        r = subprocess.run([*w, f"{mod}/{mod}.tp2", "--force-install", "0"], cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=110)
        assert "SUCCESSFULLY INSTALLED" in r.stdout and "SEMV:" not in r.stdout, r.stdout[-2500:]
        fotos.append({p.name.lower(): p.read_bytes() for p in (tmp_path / "override").iterdir()})
    assert {n for n in fotos[1] if fotos[0].get(n) != fotos[1][n]} == set()
    t = f.desmontar(tmp_path, ["ohngncap", "ohnmeret", "ohnlanne", "uvneerac", "edwin", "bcteam1", "gnt1move", "mazzyx", "gpmage1", "mage10d", "31abra2m"])
    assert t["ohngncap"].count("UV_SEM_CENA") == 1 and '!Dead("OHNETTIN")' not in t["ohngncap"]
    assert t["ohnmeret"].count("UV_NEERA_CENA") == 1 and t["ohnlanne"].count('SetGlobal("UV_NEERA_CENA"') == 1
    for n in ("ohnwarwi", "ohnellis"):
        assert fotos[1][n + ".cre"][0x248:0x250] == b"uvneerac"
    assert fotos[1]["ohnlanne.cre"][0x248:0x250].lower() == b"ohnlanne"
    for n in ("bcteam1", "gnt1move", "31abra2m"):
        assert re.findall(r"MoveToObject\(Player(\d)\)", t[n])[:6] == list("123456"), t[n][:2000]
        assert not s.CORRE.search(t[n])
        for bloco in re.findall(r"^IF$.*?^END$", t[n], re.S | re.M):
            if m := re.search(r"MoveToObject\(Player(\d)\)", bloco):
                assert bloco.count(f"Player{m[1]}") == 3, bloco  # as duas perguntas e a ordem falam da mesma pessoa
    assert t["edwin"].count("ChangeStat(Myself,SEX") == 2
    assert t["mazzyx"].count("INNATE_HORROR") == t["gpmage1"].count("INNATE_HORROR") == t["mage10d"].count("INNATE_DRAW_UPON_HOLY_MIGHT") == 1
    assert fotos[1]["negob01.cre"][0x272] == 161
    fala = next(iter(f.desmontar(tmp_path, ["taerom"], ext="dlg").values()))
    assert len(s.ferreiro(fala)) == 2 and len(set(s.ferreiro(fala))) == 1
    ler = lambda n, e: fotos[1].get(f"{n}.{e}")
    tinha = {p.name.lower(): p for p in (JOGO / "override").iterdir()}
    antes = lambda n, e: tinha[f"{n}.{e}"].read_bytes() if f"{n}.{e}" in tinha else None
    segunda = {"ad3sklm.cre", "bajant.dlg", *(f"cdax2h{i}.itm" for i in range(1, 7))}
    assert not {n for n, _ in (*s.medir(ler, t, fala), *s.medir2(ler))}
    assert segunda == {n for n, _ in s.medir2(antes)}
    d = next(iter(f.desmontar(tmp_path, ["bajant"], ext="dlg").values()))
    assert "MASK_EVIL])\n~ EXIT" not in d and "AJANT31" in d  # o ataque saiu e a fala ficou
    assert len(list(s.medir3(f.desmontar(JOGO, s.SEGUE2)))) == len(s.SEGUE2)
    assert not list(s.medir3(f.desmontar(tmp_path, s.SEGUE2)))
