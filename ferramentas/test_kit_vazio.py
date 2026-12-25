"""P142: kit_vazio.tph no WeiDU, num jogo em miniatura: so o kit zerado de recrutavel mago ou feiticeiro muda, repetir nao muda nada e desinstalar devolve o byte."""
import shutil
import struct
import subprocess
from pathlib import Path

import medir_recrutaveis as m
import pytest
from lojas_itens import Leitor

RAIZ = Path(__file__).resolve().parent.parent
JOGO = next((p for p in (Path.home() / "Jogos/_prova-e", Path.home() / "Jogos/_prova-iwd2ui") if (p / "weidu").is_file()), None)
CLASSES = (19,)
pytestmark = pytest.mark.skipif(not JOGO, reason="sem a copia do jogo")


def zerado(b):
    b = bytearray(b)
    b[0x244:0x248] = bytes(4)
    return bytes(b)


def test_instala_repete_e_desinstala(tmp_path):
    l, t = Leitor(JOGO), tmp_path
    for x in ("override", "kv", "lang/pt_BR", "lang/en_US"):
        (t / x).mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (t / x).symlink_to(JOGO / x)
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
        shutil.copyfile(JOGO / x, t / x)
    shutil.copyfile(JOGO / "dialog.tlk", t / "lang/en_US/dialog.tlk")
    # os recrutaveis magos com o kit zerado de proposito (tenha o jogo o conserto ou nao), outros recrutaveis e um mago qualquer
    gente = {a: l.ler(a, "cre") for _, a, _, _ in m.fichas(l)}
    muda = {a: zerado(b) for a, b in gente.items() if b[0x273] in CLASSES and a in ("baeloth", "baelot7")}
    fica = {a: gente[a] for a in ("edwin", "kagain", "aerie6", "imoen")}
    fica["uvninguem"] = zerado(gente["edwin"])[:0x280] + b"UVNINGUEM".ljust(32, b"\0") + gente["edwin"][0x2A0:]
    fica["xzar_"] = zerado(gente["xzar_"])  # mago: o zero pode ser escola perdida, nao se mexe
    fica["uvguerr"] = zerado(gente["kagain"])
    assert len(muda) == 2 and fica["edwin"][0x244:0x248] != bytes(4)
    for a, b in {**muda, **fica}.items():
        (t / f"override/{a}.cre").write_bytes(b)
    (t / "override/pdialog.2da").write_bytes(l.ler("pdialog", "2da"))
    antes = {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()}
    shutil.copyfile(RAIZ / "mods/univo_eet/lib/kit_vazio.tph", t / "kv/kit_vazio.tph")
    (t / "kv/kv.tp2").write_text("BACKUP ~kv/backup~\nAUTHOR ~univo~\nBEGIN ~kit vazio~\nINCLUDE ~kv/kit_vazio.tph~\n", encoding="utf-8")

    def weidu(modo, certo):
        r = subprocess.run([str(JOGO / "weidu"), "kv/kv.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                           cwd=t, capture_output=True, text=True, errors="replace", timeout=90, stdin=subprocess.DEVNULL)
        assert certo in r.stdout, r.stdout[-1500:]  # ele devolve 0 ate em erro fatal
        return {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()}
    um = weidu("--force-install", "SUCCESSFULLY INSTALLED")
    for a, b in muda.items():
        n = um[f"{a}.cre"]
        assert struct.unpack_from("<I", n, 0x244)[0] == 0x40000000 and zerado(n) == b, a
    for a, b in fica.items():
        assert um[f"{a}.cre"] == b, a
    novos = set(um) - set(antes)  # fichas que so existem nos .bif: so entra quem e recrutavel mago ou feiticeiro
    assert all(p[:-4] in gente and gente[p[:-4]][0x273] in CLASSES for p in novos), novos
    assert weidu("--force-install", "SUCCESSFULLY INSTALLED") == um
    assert weidu("--force-uninstall", "SUCCESSFULLY REMOVED") == antes
