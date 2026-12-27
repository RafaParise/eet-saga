"""os seis textos ficam iguais aos .bio do Rafael, nenhum outro texto muda, e reinstalar nao muda nada"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import equipe_padrao as q  # noqa: E402

JOGO = Path.home() / "Jogos/_teste-limpo"
FICHAS = Path.home() / "Jogos/_prova-congelada/characters"
SEIS = dict(zip("OBBLADE OCTOTEMI ODSHADOW OEPRIEST OFSORCER OGBERSER".split(), range(301965, 301971)))


@pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not FICHAS.is_dir(), reason="precisa do jogo")
def test_as_seis_voltam_a_ser_dele(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "lang/en_US"):
        (t / d).mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", t)
    (t / "data").symlink_to((JOGO / "data").resolve())
    shutil.copytree(FICHAS, t / "characters")
    for x in ("pt_BR/dialog.tlk", "pt_BR/dialogf.tlk", "en_US/dialog.tlk"):
        shutil.copy(JOGO / "lang" / x, t / "lang" / x)
    for p in (JOGO / "override").iterdir():
        if p.suffix.lower() == ".ids" or p.name.lower() == "baldur.bcs":
            shutil.copy(p, t / "override" / p.name.lower())
    (t / "WeiDU.log").write_text("")  # sem ele o WeiDU avisa, e aviso reprova
    antes = {n: q.ler_tlk(t / "lang/pt_BR" / n)[1] for n in ("dialog.tlk", "dialogf.tlk")}
    fichas = {p.name: p.read_bytes() for p in (t / "characters").iterdir()}
    visto = []
    for i in range(2):
        (t / f"m{i}.tp2").write_text(f"BACKUP ~m{i}/backup~\nAUTHOR ~univo~\nBEGIN ~m{i}~\nINCLUDE ~x.tph~\n")
        shutil.copy(Path(__file__).with_name("biografias_da_equipe.tph"), t / "x.tph")
        r = subprocess.run(["weidu", f"m{i}.tp2", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--force-install", "0"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, errors="replace").stdout
        assert "SUCCESSFULLY INSTALLED" in r and "WARNING" not in r and "ERROR" not in r, "\n".join(x for x in r.splitlines() if "ERR" in x or "WARN" in x) + r[-1500:]
        visto.append({n: q.ler_tlk(t / "lang/pt_BR" / n)[1] for n in antes})
    assert visto[0] == visto[1] and {p.name: p.read_bytes() for p in (t / "characters").iterdir()} == fichas
    for n, velho in antes.items():
        novo = visto[0][n]
        assert len(novo) == len(velho)
        mudou = {i for i, (a, b) in enumerate(zip(velho, novo)) if a[1] != b[1]}
        assert mudou <= set(SEIS.values()), sorted(mudou)[:9]
        for quem, i in SEIS.items():
            assert novo[i][1] == q.texto_bio((FICHAS / f"{quem}.bio").read_bytes()), quem
    assert sum(antes["dialog.tlk"][i][1] != visto[0]["dialog.tlk"][i][1] for i in SEIS.values()) == 5
