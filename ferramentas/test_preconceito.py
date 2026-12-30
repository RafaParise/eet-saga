#!/usr/bin/env python3
"""O roteiro do preconceito (P301, P305) compila com o WeiDU de verdade, entra so em lugar vazio da ficha, nao toca em conversa, e toda fala tem fonte no jogo original."""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preconceito as p  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-congelada"
com_jogo = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


def test_tabela():
    onde, falas = p.tabela()
    assert len(falas) == len(set(falas)) and all(f and "~" not in f and "%" not in f for f in falas)
    for povos, vit, fontes, tons in p.FALAS:
        assert fontes and tons.get("comum"), vit  # sem fala do tom, a pessoa cai na comum
        assert set(povos) <= set(p.POVOS) and vit in p.VITIMAS and set(tons) <= set(p.TOM)
    assert {k[1] for k in onde} == set(p.VITIMAS)
    assert not any(a == b for a, b, _ in onde)  # ninguem estranha a propria raca


def test_quem_tem_sub_raca_nao_ouve_a_fala_da_raca_comum():
    blocos = p.baf().split("\nEND\n")
    for raca, sub in p.ESCONDE.items():
        meus = [b for b in blocos if f"Race(LastTalkedToBy(Myself),{raca})" in b]
        assert meus and all(f'!Global("SUBRACE","LOCALS",{sub})' in b for b in meus)
    for b in blocos:
        if "IF\n" in b:
            v = re.search(r'Global\("(uvprec\w+)","LOCALS",0\)', b)[1]
            assert b.count(f'SetGlobal("{v}","LOCALS",1)') == b.count("DisplayStringHead") > 0  # uma vez so por pessoa e raca
            assert not re.search(r"StartDialog|EscapeArea|Enemy|Attack|Journal|CloseStore", b)


@com_jogo
def test_fontes_existem():
    j, t = p.Jogo(str(COPIA)), p.tlk(COPIA / "lang/pt_BR/dialog.tlk")
    assert not [f for _, _, fs, _ in p.FALAS for f in fs if not (p.fala_original(j, t, *f) or ("", ""))[1]]


@com_jogo
def test_componente(tmp_path):
    t, j = tmp_path, p.Jogo(str(COPIA))
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in j.nomes("IDS"):
        (t / "override" / n.lower()).write_bytes(j.dado(n))
    entra, _, falas = p.gerar(j, t / "univo_eet/lib")
    assert len(entra) > 3000
    antes = {f: j.dado(f + ".CRE") for f, _, _ in entra[::40]}
    for f, b in antes.items():
        (t / f"override/{f.lower()}.cre").write_bytes(b)
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\n" + "".join(f"BEGIN ~{c}~\nINCLUDE ~univo_eet/lib/preconceito.tph~\n" for c in "ab"))
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout), r.stdout[-1500:]
        vistos.append({x.name: x.read_bytes() for x in (t / "override").iterdir() if x.suffix in (".cre", ".bcs")})
    assert {n: b for n, b in vistos[0].items() if n.endswith("cre")} == {n: b for n, b in vistos[1].items() if n.endswith("cre")}
    lugar = {f: dict(p.LUGARES)[k] for f, _, k in entra}
    for f, b in antes.items():
        d = bytearray(b)
        d[lugar[f]:lugar[f] + 8] = b"uvprec\0\0"
        assert vistos[0][f.lower() + ".cre"] == bytes(d), f  # so mudou o lugar vazio
    assert vistos[0]["uvprec.bcs"].count(b"RE\n") > len(falas)
