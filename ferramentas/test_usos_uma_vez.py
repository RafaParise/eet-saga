"""cada entrega que somaria na volta a equipe passa a ter a marca de dentro; o que o motor ja limpa fica igual; duas vezes da no mesmo"""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest
import usos_uma_vez as u

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/usos_uma_vez.tph"
SEMPRE = 1  # a linha "nivel > n" da splprot de mentira


def spl(*efs):
    """efs = (op, p1, p2, tempo, recurso)"""
    b = bytearray(0x72 + 0x28)
    b[:8] = b"SPL V1  "
    struct.pack_into("<ii", b, 8, -1, -1)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x9A)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    for op, p1, p2, t, r in efs:
        e = bytearray(48)
        struct.pack_into("<HBBii", e, 0, op, 2, 0, p1, p2)
        e[12], e[18], e[20:28] = t, 100, r.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def tabela(*linhas):
    return ("2DA V1.0\n****\n      " + " ".join(map(str, range(1, 7))) + "\n" + "".join(f"L{i} " + " ".join(x) + "\n" for i, x in enumerate(linhas))).encode()


N = "****"
MAGIAS = {
    "uvusoa": spl((171, 0, 0, 1, "UVUSO")), "uvusob": spl((326, 19, 0, 1, "UVUSOA")),  # a porta de classe e o que ela da
    "uvvida": spl((18, 1, 0, 9, "")), "uvvidb": spl((326, 3, 0, 1, "UVVIDA")),  # vida por magia de dentro; direto na celula o motor limpa
    "spcl421": spl((73, 1, 0, 9, "")), "uvroda": spl((326, 1, 0, 1, "UVRODB")), "uvrodb": spl((326, 1, 0, 1, "UVRODA")),  # roda em circulo: nao pode travar
    "uvlv00": spl((328, 0, 217, 9, ""), (326, 19, 0, 1, "UVLV00A")),
    "uvlv00a": spl((326, 2, SEMPRE, 1, "UVUSOB"), (326, 2, SEMPRE, 1, "UVUSOB"), (326, 4, SEMPRE, 1, "UVUSOB"), (326, 0, SEMPRE, 1, "SPCL421")),
}
TABELAS = {
    "clabma01": tabela([N, N, "AP_UVUSOB", N, "AP_UVUSOB", N], [N, N, "AP_UVUSOB", N, N, "GA_UVUSO"], ["AP_SPCL421", N, "AP_SPCL421", "AP_UVVIDA", "AP_UVRODA", N]),
    "deus": tabela(["AP_UVVIDB", "AP_UVVIDB", N, N, N, N]),  # tabela de kit com nome fora do clab*
    "clablivre": tabela(["AP_SPCL421", N, N, N, N, N]),
}


def test_o_que_soma():
    le = lambda n: MAGIAS.get(n, b"")  # noqa: E731
    assert [n for n in MAGIAS if u.soma(le, n) and not n.startswith("uvlv")] == ["uvusoa", "uvusob", "uvvidb"]
    assert len(u.defeitos(le, TABELAS, ["uvlv00", "uvlv00a"])) == 5


def test_a_marca_na_celula_ou_fora_do_fim_nao_vale():
    certo = {"uvua001": spl((326, 0, 1, 1, "UVUD001")), "uvud001": spl((326, 0, 1, 1, "UVUSOB"), (206, 0, 0, 9, "UVUD001"))}
    le = lambda d: lambda n: (MAGIAS | d).get(n, b"")  # noqa: E731
    assert u.guardada(le(certo), "uvua001") == "uvusob"
    assert not u.guardada(le(certo | {"uvud001": spl((206, 0, 0, 9, "UVUD001"), (326, 0, 1, 1, "UVUSOB"))}), "uvua001")
    assert not u.guardada(le(certo | {"uvud001": spl((326, 0, 1, 1, "UVUSOB"), (206, 0, 0, 9, "UVUA001"))}), "uvua001")
    dois = {"clabma01": tabela(["AP_UVUA001", N, "AP_UVUA001", N, N, N])}
    assert any("dois niveis" in x for x in u.defeitos(le(certo), dois, []))


@pytest.mark.skipif(not shutil.which("weidu"), reason="sem weidu")
def test_com_o_weidu(tmp_path):
    t = tmp_path
    for p in ("override", "lang/pt_BR"):
        (t / p).mkdir(parents=True)
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 44) + bytes(26))
    o = t / "override"
    for n, b in MAGIAS.items():
        (o / f"{n}.spl").write_bytes(b)
    for n, b in TABELAS.items():
        (o / f"{n}.2da").write_bytes(b)
    (o / "splprot.2da").write_text("2DA V1.0\n0xffff\n      STAT VALUE RELATION\n0_X 1 1 1\n1_UVNIVEL>n 34 -1 3\n")
    (o / "kitlist.2da").write_text("2DA V1.0\n****\n      ROWNAME LOWER MIXED HELP ABILITIES PROFICIENCY UNUSABLE CLASS\n0 RESERVE * * * * * * *\n1 DEUS 1 1 1 DEUS 1 0x1 3\n")
    inc = f"INCLUDE ~{TPH}~\n"
    (t / "m.tp2").write_text("BACKUP ~b~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    tudo = lambda: {p.name.lower(): p.read_bytes() for p in o.iterdir()}  # noqa: E731  (o WeiDU grava UVUA001.spl)
    le = lambda n: tudo().get(f"{n}.spl", b"")  # noqa: E731
    ler = lambda: {n: tudo()[f"{n}.2da"] for n in TABELAS}  # noqa: E731
    fotos = []
    for n in "01":
        r = subprocess.run(["weidu", "m.tp2", "--no-exit-pause", "--noautoupdate", "--language", "0", "--use-lang", "pt_BR", "--force-install", n], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert r.returncode == 0, r.stdout[-3000:]
        assert u.defeitos(le, ler(), ["uvlv00", "uvlv00a"]) == []
        fotos.append(tudo())
    assert fotos[0] == fotos[1]
    novas = [n for n in fotos[0] if n.startswith("uvu") and n[3] in "ad" and n[4:7].isdigit()]
    assert len(novas) == 2 * 5  # 3 do uso (duas no nivel 3, uma no 5) e 2 da vida
    assert all(fotos[0][f"{n}.spl"] == MAGIAS[n] for n in MAGIAS if n != "uvlv00a") and fotos[0]["clablivre.2da"] == TABELAS["clablivre"]
    antes, depois = ([li.split() for li in b.decode().splitlines()] for b in (TABELAS["clabma01"], fotos[0]["clabma01.2da"]))
    assert [[c if not c.startswith("AP_UVUA") else "AP_UVUSOB" for c in li] for li in depois] == antes
    assert sorted(r for _, _, _, _, r in u.efeitos(le("uvlv00a")))[1:] == sorted(u.efeitos(le(c[3:].lower()))[0][4] for li in depois for c in li if c.startswith("AP_UVUA"))
