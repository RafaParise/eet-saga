#!/usr/bin/env python3
"""O componente 2500 (P315) com o WeiDU de verdade: cada poder da lista fica com a duracao e a resistencia novas, o texto troca junto, e rodar de novo nao muda nada. E a comparacao acusa o que deve."""
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import poderes_de_criaturas as p  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COPIA = next((c for n in ("_prova-virtude", "_prova-luth5", "_prova-luth4") if (c := Path.home() / "Jogos" / n).is_dir()), Path("/nada"))
MOD = Path(__file__).resolve().parents[1] / "mods/univo_eet"
TPH = (MOD / "lib/poderes_de_criaturas.tph").read_text(encoding="utf-8")
DURA = {n: (de, para) for n, de, para in [("bdpanic", 20, 18), ("bgdgbrht", 10, 12), ("bpgiaqke", 8, 6), ("iwin990", 45, 48), ("spin575", 45, 48), ("spin977", 45, 48), ("spin983", 45, 48), ("spin985", 45, 48),
        ("spin775", 25, 24), ("spin802", 9, 12), ("spin940", 9, 12), ("spwi004", 9, 12), ("spin929", 10, 12), ("spin931", 10, 12), ("spwi008", 17, 18), ("spin119", 100, 30), ("spin980", 100, 30), ("spin558", 120, 30), ("spin910", 120, 48),
        ("iwwi421", 30, 300)]}
RM = "idwi612 iwwi612 iwwi122 iwwi227 iwwi319 iwpr613 uvd022 iwpr719 spin542".split()


def ef(op, dur=0, salva=0, rm=0, res="", tempo=0, p1=1):
    return dict(op=op, alvo=2, p1=p1, p2=0, tempo=tempo, rm=rm, dur=dur, prob=(100, 0), res=res, dados=(0, 0), salva=salva, bonus=0)


def f(*e):
    return dict(alvo=1, alcance=1, tempo=1, projetil=1, efeitos=list(e))


def test_comparar():
    m = [f(ef(5, 30, 1, 1)), f(ef(5, 60, 1, 1))]
    assert p.comparar(f(ef(5, 45, 1, 1)), m) == []
    assert [x.split(":")[0] for x in p.comparar(f(ef(5, 200)), m)] == ["FORTE", "SEM SALVAMENTO", "SEM RM"]
    assert [x.split(":")[0] for x in p.comparar(f(ef(5, 6, 1, 1)), m)] == ["FRACO"]
    assert p.comparar(f(ef(24, 30, 1, 1)), m) == ["FALTA EFEITO"]
    assert p.comparar(f(ef(215)), m) == ["SEM EFEITO"]
    assert p.comparar(f(ef(146, res="outro")), m) == []  # manda o servico para outro .spl


def test_motivos():
    for k, v in json.loads((p.DOCS / "poderes-de-criaturas-motivos.json").read_text(encoding="utf-8")).items():
        re.compile(k)
        assert len(v) > 30


@pytest.mark.skipif(not COPIA.is_dir(), reason="precisa do jogo")
def test_componente(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    alvo = [n for n in {*DURA, *RM, *re.findall(r"~(\w+)\.spl~", TPH)} if l.ler(n, "spl")]
    if not any((struct.unpack_from("<I", l.ler("spin802", "spl"), o + 0xE)[0] == 9) for o in range(struct.unpack_from("<I", l.ler("spin802", "spl"), 0x6A)[0], len(l.ler("spin802", "spl")) - 47, 48)):
        pytest.skip("esta copia ja tem o conserto")
    for n in alvo:
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    shutil.copy(MOD / "lib/poderes_de_criaturas.tph", t / "m/lib")
    shutil.copy(MOD / "tra/pt_br/setup.tra", t / "m/setup.tra")
    inc = "INCLUDE ~m/lib/poderes_de_criaturas.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nLANGUAGE ~p~ ~p~ ~m/setup.tra~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout), r.stdout[-1500:]
        vistos.append({x.stem: x.read_bytes() for x in (t / "override").glob("*.spl")})
    assert vistos[0] == vistos[1]
    novo = Leitor(t)
    for n in alvo:
        a, b = l.ler(n, "spl"), vistos[0][n]
        assert len(a) == len(b), n
        fx, = struct.unpack_from("<I", b, 0x6A)
        durs = {struct.unpack_from("<I", b, o + 0xE)[0] for o in range(fx, len(b) - 47, 48) if b[o + 0xC] in (0, 3, 4)}
        texto = novo.txt(struct.unpack_from("<i", b, 0x50)[0]) or ""
        if n in DURA:
            de, para = DURA[n]
            assert para in durs and de not in durs, (n, durs)
            assert not re.search(rf"(?<!cada ){de} segundos", texto), (n, texto)
        if n in RM:
            assert not [o for o in range(fx, len(b) - 47, 48) if struct.unpack_from("<H", b, o)[0] in (12, 45, 238) and b[o + 0xD] == 0], n
    for n in ("idin971", "iwin971"):
        assert novo.txt(struct.unpack_from("<i", vistos[0][n], 8)[0]) == "Sopro Gélido"
    assert "10 rodadas" in novo.txt(struct.unpack_from("<i", vistos[0]["uvfada3"], 0x50)[0])


def test_encantar_pessoa_da_ninfa_lanca_na_mao_de_personagem(tmp_path):
    """leitura da leva 15: ganhou texto aqui, depois de o 2450 passar, e aparecia na barra sem lancar (P317)"""
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    velho = bytearray(l.ler("uvfada3", "spl"))
    o, = struct.unpack_from("<I", velho, 0x64)
    struct.pack_into("<H", velho, 0x1C, 1), struct.pack_into("<I", velho, 0x34, 0), struct.pack_into("<H", velho, o + 2, 2)
    (t / "override/uvfada3.spl").write_bytes(velho)
    parte = TPH[TPH.index("ACTION_IF FILE_EXISTS_IN_GAME ~uvfada3.spl~"):]
    (t / "m/lib/p.tph").write_text(parte[:parte.index("\nEND\n") + 5], encoding="utf-8")
    shutil.copy(MOD / "tra/pt_br/setup.tra", t / "m/setup.tra")
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nLANGUAGE ~p~ ~p~ ~m/setup.tra~\nBEGIN ~a~\nINCLUDE ~m/lib/p.tph~\n")
    (t / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "m/m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    assert r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout), r.stdout[-1500:]
    b = next(x for x in (t / "override").iterdir() if x.name.lower() == "uvfada3.spl").read_bytes()
    q, = struct.unpack_from("<H", b, 0x68)
    assert (struct.unpack_from("<H", b, 0x1C)[0], struct.unpack_from("<I", b, 0x34)[0]) == (4, 1) and q
    assert [struct.unpack_from("<H", b, o + 40 * i + 2)[0] for i in range(q)] == [4] * q
