"""2320 com WeiDU de verdade, num jogo de mentira: o brilho entra por cima, nada mais da magia muda, instalar de novo da no mesmo, e o conferidor ve cada defeito"""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import brilho_das_magias as g
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-classes"
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/brilho_da_magia.tph"
MAGIAS = ("spwi304", "spwi112", "sppr103", "spwi502", "spin714", "bdsumfir", "spcl731", "spwi408", "sppr705", "spwi905", "u!kgen")


def sem_brilho(d):
    """desfaz o 2320: a copia de prova pode ja te-lo"""
    d = bytearray(d)
    o, n, f, _, q = struct.unpack_from("<IHIHH", d, 0x64)
    for i in range(q):
        if struct.unpack_from("<H", d, f + 48 * i)[0] == 140:
            del d[f + 48 * i:f + 48 * i + 48]
            struct.pack_into("<H", d, 0x70, q - 1)
            for h in range(n):
                k = o + 40 * h + 0x20
                struct.pack_into("<H", d, k, struct.unpack_from("<H", d, k)[0] - 1)
            break
    return bytes(d)


def instalar(t, k):
    r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]


def test_instala_e_duas_vezes_da_no_mesmo(tmp_path):
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "univo_eet/brilho", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    tudo = g.tabela(l)
    (t / "inteiro.tpa").write_text(g.tph(tudo))  # o arquivo do jogo inteiro: nome como U!KGEN, sem aspas, parava a leitura (29/12)
    r = subprocess.run(["weidu", "--parse-check", "tpa", "inteiro.tpa"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
    assert r.returncode == 0 and "ERROR" not in (r.stdout + r.stderr).upper(), r.stdout[-1500:]
    tab = {n: tudo[n] for n in MAGIAS}
    assert tab["spwi304"] == "uvcgevfg" and len(set(tab.values())) >= 6
    antes = {n: sem_brilho(l.ler(n, "spl")) for n in MAGIAS}
    for n, d in antes.items():
        (t / f"override/{n}.spl").write_bytes(d)
    ids = "\r\n".join(x for x in l.ler("projectl", "ids").decode("latin-1").splitlines() if "uvcg" not in x.lower()) + "\r\n"
    (t / "override/projectl.ids").write_text(ids, encoding="latin-1", newline="")
    (t / "override/missile.ids").write_bytes(l.ler("missile", "ids"))
    for p in set(tab.values()):
        (t / f"univo_eet/brilho/{p}.bam").write_bytes(b"BAM V1  ")
        (t / f"univo_eet/brilho/{p}.pro").write_bytes(g.projetil(l.ler(g.b.ESCOLAS[p[4:6]], "pro"), p))
    shutil.copy(LIB, t / "univo_eet/lib")
    (t / "univo_eet/brilho/brilho.tph").write_text(g.tph(tab))
    inc = "INCLUDE ~univo_eet/brilho/brilho.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    foto = lambda: {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()}  # noqa: E731
    instalar(t, "0")
    uma = foto()
    num = {int(a, 0): x.lower() for a, x in re.findall(r"(?m)^\s*(0x[0-9A-Fa-f]+|\d+)\s+(\S+)", uma["projectl.ids"].decode("latin-1"))}
    for n, p in tab.items():
        d = uma[f"{n}.spl"]
        assert g.problemas(d, p, num) == [], n
        assert sem_brilho(d) == antes[n], n  # so o brilho entrou
        assert f"{p}.bam" in uma and f"{p}.pro" in uma
        assert g.problemas(d, "outro", num) and g.problemas(antes[n], p, num)
        torta = bytearray(d)
        o = struct.unpack_from("<I", d, 0x64)[0]
        struct.pack_into("<H", torta, o + 0x20, 0)
        assert g.problemas(bytes(torta), p, num) or not struct.unpack_from("<H", d, o + 0x1E)[0]
    instalar(t, "1")
    assert foto() == uma


def test_na_ordem_da_montagem():
    o = re.search(r'ORDEM="([^"]+)"', (Path(__file__).with_name("instalar_na_prova.sh")).read_text(encoding="utf-8"))[1].split()
    assert max(o.index(x) for x in ("975", "2190", "2290", "2230", "2250")) < o.index("2320") < o.index("1690")  # depois de tudo que cria ou copia magia


def test_so_as_que_faltam(monkeypatch):
    monkeypatch.setattr(g, "problemas", lambda d, p, _: [d])
    l = type("L", (), {"ler": lambda s, n, e: {"a": "0 brilhos por cima", "b": "projetil 3 e None"}[n]})()
    assert g.sem_brilho(l, {"a": "p", "b": "p"}) == {"a": "p"}
    assert "COPY" not in g.tph({}) and "~univo_eet/outra/p.bam~" in g.tph({"a": "p"}, "outra")
