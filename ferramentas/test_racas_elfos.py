"""racas_sem_dominada + racas_elfos (componente 2460, P191) no WeiDU de verdade, em miniatura: numero do livro, texto igual ao efeito, repetir nao soma, desinstalar devolve."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import auditar_subracas as aud
from lojas_itens import Leitor
from test_racas_numeros import EET, JOGO

MAGIAS = ("sr_emoon", "uvs_sol", "uvs_bosq", "uvs_avar", "uvs_mdro", "uvs_leve", "sr_hlgho", "uvs_mlua", "uvs_mbos", "sr_drow", "sr_svirf", "srsvshd", "spwi305", "uvdluz")
# sub-raca: o que a magia soma, fora icone e poderes. O elfo do jogo ja da Destreza +1 e Constituicao -1
LIVRO = {11: {}, 12: {19: 1, 15: -1}, 13: {44: 1, 19: -1, 6: -1, 59: 5, 275: 5}, 14: {15: 1, 19: 1, 49: 1, 104: 85}, 20: {104: 95}}
PODERES = {11: ["UVDLUZ"], 12: [], 13: [], 14: [], 20: ["SRFFIRE", "UVDESC", "UVDLUZ"]}


@pytest.mark.skipif(not JOGO or not (JOGO / "weidu").exists(), reason="sem copia de prova")
def test_numeros_do_livro(tmp_path):
    l = Leitor(JOGO)
    for x in ("override", "pr", "lang/pt_BR", "lang/en_US"):
        (tmp_path / x).mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (tmp_path / x).symlink_to(JOGO / x)
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
        if (JOGO / x).exists():
            shutil.copy(JOGO / x, tmp_path / x)
    shutil.copy(JOGO / "lang/pt_BR/dialog.tlk", tmp_path / "lang/en_US/dialog.tlk")
    for n in [*(m + ".spl" for m in MAGIAS), "srsvshd.eff", "splprot.2da", "m_zzsubr.lua"]:
        b = l.ler(*n.split("."))
        assert b, n
        (tmp_path / "override" / n).write_bytes(b)
    tph = "\n".join((EET / f"mods/univo_eet/lib/{x}.tph").read_text(encoding="utf-8") for x in ("racas_sem_dominada", "racas_elfos"))
    (tmp_path / "pr/pr.tp2").write_text(f"BACKUP ~pr/backup~\nAUTHOR ~univo~\nBEGIN ~um~\n{tph}\nBEGIN ~dois~\n{tph}", encoding="utf-8")
    tudo = lambda: {p.name.lower(): p.read_bytes() for p in (tmp_path / "override").iterdir()}  # noqa: E731

    def weidu(modo, n, certo):
        r = subprocess.run([str(JOGO / "weidu"), "pr/pr.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, n],
                           cwd=tmp_path, capture_output=True, text=True, errors="replace", timeout=120, stdin=subprocess.DEVNULL)
        assert certo in r.stdout, r.stdout[-1800:]
        return tudo()
    antes = tudo()
    um = weidu("--force-install", "0", "SUCCESSFULLY INSTALLED")
    fala = _falas(tmp_path)
    tabela = {int(a): int(b) for a, b in re.findall(r"'\] = \{(\d+), (\d+)\}", um["m_zzsubr.lua"].decode("utf-8", "replace"))}
    for n, quer in LIVRO.items():
        efs = list(aud.efeitos(um[("sr_" if n < 12 else "uvs_") + aud.ARQ[n] + ".spl"]))
        assert {op: p1 for op, p1, *_ in efs if op not in (142, 171)} == quer, (n, efs)
        assert sorted(r for op, _, _, r, _ in efs if op == 171) == PODERES[n], n
        assert aud.comparar(efs, fala(tabela[n])) == [], (n, fala(tabela[n]))
    assert weidu("--force-install", "1", "SUCCESSFULLY INSTALLED") == um
    weidu("--force-uninstall", "1", "SUCCESSFULLY REMOVED")
    assert weidu("--force-uninstall", "0", "SUCCESSFULLY REMOVED") == antes


def _falas(pasta):
    t = (pasta / "lang/pt_BR/dialog.tlk").read_bytes()
    base, = struct.unpack_from("<I", t, 14)

    def fala(r):
        a, n = struct.unpack_from("<II", t, 18 + 26 * r + 18)
        return t[base + a:base + a + n].decode("utf-8", "replace")
    return fala
