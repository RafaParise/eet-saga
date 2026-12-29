"""P289: o 1970 no WeiDU de verdade, num rascunho so com o que ele toca. Confere 100% dos itens: original intacto, copia com a frase no fim, efeitos, tabelas, roteiros e rodar duas vezes"""
import os
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest
from gerar_itens_do_norte import AREA, FRASE1, MOD, TPH, TRA, gemeos
from itens_do_norte import cargas
from lojas_itens import Leitor, ler_tlk

COPIA = Path.home() / "Jogos/_prova-congelada-antes"
LINHA = re.compile(r"(?m)^  ~(uvj\d{3}) (\S+) (\d+)~")
TABELAS = ("itemexcl", "tooltip", "itemdial")


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t = tmp_path_factory.mktemp("norte")
    for d in ("override", "lang/en_US", "lang/pt_BR", "univo_eet/lib", "univo_eet/tra/pt_br"):
        (t / d).mkdir(parents=True)
    (t / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", t)
    for f in ("dialog.tlk", "dialogf.tlk"):
        shutil.copy(COPIA / "lang/pt_BR" / f, t / "lang/pt_BR" / f)
    os.symlink((COPIA / "lang/pt_BR/dialog.tlk").resolve(), t / "lang/en_US/dialog.tlk")
    for q in (COPIA / "override").iterdir():
        if q.suffix.lower() == ".ids":
            shutil.copy(q, t / "override" / q.name.lower())
    l = Leitor(COPIA)
    itens = LINHA.findall(TPH.read_text(encoding="utf-8"))
    for n, e in [(o, "itm") for _, o, _ in itens] + [(a, "bcs") for a in {*AREA.values(), "ar0406"}] + [("cutspy", "cre")] + [(x, "2da") for x in TABELAS]:
        (t / f"override/{n}.{e}").write_bytes(l.ler(n, e))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    shutil.copy(TPH, t / "univo_eet/lib")
    shutil.copy(TRA, t / "univo_eet/tra/pt_br")
    inc = "INCLUDE ~univo_eet/lib/itens_do_norte.tph~\n"
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nLANGUAGE ~x~ ~pt_br~ ~univo_eet/tra/pt_br/setup.tra~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc, encoding="utf-8")
    (t / "WeiDU.log").touch()
    fim = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and "WARNING" not in r.stdout and "ERROR" not in r.stdout, r.stdout[-1500:]
        fim.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()})
    return antes, fim, itens, ler_tlk(t / "lang/pt_BR/dialog.tlk"), l


def test_original_intacto(jogo):
    antes, fim, itens, _, _ = jogo
    assert len(itens) == 754
    assert [o for _, o, _ in itens if fim[0][f"{o}.itm"] != antes[f"{o}.itm"]] == []


def test_copia(jogo):
    antes, fim, itens, tlk, l = jogo
    frases = dict(re.findall(r"@(\d+) = ~(Saiu do [^~]+)~", TRA.read_text(encoding="utf-8")))
    for c, o, f in itens:
        a, b = bytearray(antes[f"{o}.itm"]), fim[0][f"{c}.itm"]
        velho = [struct.unpack_from("<i", a, x)[0] for x in (0x54, 0x50)]
        velho = next(tlk[i] for i in velho if 0 <= i < len(tlk) and tlk[i])
        assert tlk[struct.unpack_from("<i", b, 0x54)[0]].replace("\r", "") == f"{velho}\n\n{frases[f]}".replace("\r", ""), o
        a[0x54:0x58] = b[0x54:0x58]
        fx = struct.unpack_from("<I", a, 0x6a)[0]
        for k in range(fx, len(a) - 0x2f, 0x30):
            if a[k + 0x14:k + 0x1c].split(b"\0")[0].decode("latin-1").lower() == o and (
                    a[k] in (111, 112, 122, 123, 143) or struct.unpack_from("<H", a, k)[0] in (318, 324) and not l.ler(o, "spl")) and a[k + 1] in (0, 1):
                a[k + 0x14:k + 0x1c] = c.encode().ljust(8, b"\0")
        assert bytes(a) == b, o


def test_tabelas(jogo):
    antes, fim, itens, _, _ = jogo
    for t in TABELAS:
        def linhas(x):
            return {r.split()[0].lower(): r.split()[1:] for r in x.decode("latin-1").splitlines()[3:] if r.split()}
        a, b = linhas(antes[f"{t}.2da"]), linhas(fim[0][f"{t}.2da"])
        assert b == {**a, **{c: a[o] for c, o, _ in itens if o in a}}, t


def test_um_de_cada_no_estoque(jogo):
    """medido em partida (29/12/2026, sondar_estoque.py do univo-core): o estoque e a quantidade dividida pelas cargas do 1o poder; com 0, o item some da prateleira quando a loja abre"""
    antes, _, itens, _, _ = jogo
    de = {c: o for c, o, _ in itens}
    vistos = re.findall(r'AddStoreItem\("\w+","(uvj\d{3})",(\d+),(\d+)\)', TPH.read_text(encoding="utf-8"))
    assert {c for c, _, _ in vistos} == set(de)
    assert [(c, de[c], n) for c, n, _ in vistos if int(n) != cargas(antes[f"{de[c]}.itm"])] == []


def test_cargas():
    d = bytearray(0x72 + 2 * 0x38)
    struct.pack_into("<IH", d, 0x64, 0x72, 0)
    assert cargas(d) == 1  # sem poder nenhum
    struct.pack_into("<H", d, 0x68, 2)
    struct.pack_into("<H", d, 0x72 + 0x38 + 0x22, 9)
    assert cargas(d) == 1  # so o primeiro poder conta
    struct.pack_into("<H", d, 0x72 + 0x22, 3)
    assert cargas(d) == 3


def test_gemeos():
    itens = {o for _, o, _ in LINHA.findall(TPH.read_text(encoding="utf-8"))}
    assert {i: q for i, (q, _) in gemeos(itens).items()} == {"beltgon": ["cdgond"], "cdmyr": ["myrloch"], "cdmyst": ["mystery"], "z0ring97": ["ring31"], "z0robe99": ["urobe1a"],
                                                           "zboot01z": ["bdboot05"], "zring02z": ["bdring12"]}


def test_duas_vezes(jogo):
    _, fim, _, tlk, _ = jogo
    dif = [n for n in fim[1] if fim[1][n] != fim[0].get(n)]
    assert all(re.match(r"uvj\d{3}\.itm$", n) for n in dif), dif  # so o numero do texto pode mudar
    for n in dif:
        assert tlk[struct.unpack_from("<i", fim[0][n], 0x54)[0]] == tlk[struct.unpack_from("<i", fim[1][n], 0x54)[0]]


def test_roteiros_chegam(jogo):
    antes, fim, itens, _, _ = jogo
    todos = b"".join(fim[0][f"{a}.bcs"] for a in {*AREA.values()})
    assert b"uvnorte" in fim[0]["bg1001.bcs"] and b"uvnorte" in fim[0]["ar0406.bcs"] and fim[0]["uvnorte.cre"][0x248:0x250] == b"uvnorte\0"
    assert [c for c, _, _ in itens if f'"{c}"'.encode() not in todos or f'"{c}"'.encode() not in fim[0]["uvnortc.bcs"]] == []
    assert fim[0]["uvnortc.cre"][0x248:0x250] == b"uvnortc\0" and all(b"uvnortc" in fim[0][f"{a}.bcs"] for a in AREA.values())
    assert all(fim[0][f"{a}.bcs"].endswith(antes[f"{a}.bcs"].split(b"\n", 1)[1]) for a in {*AREA.values(), "ar0406"})


def test_convidado_so_se_ve_de_uma_criatura():
    """medido em partida: o roteiro de area nao enxerga [FAMILIAR], e Nearest([FAMILIAR]) nunca acha ninguem"""
    t = TPH.read_text(encoding="utf-8")
    assert not re.search(r"(?<![A-Za-z])Nearest\(", t)
    blocos = dict(re.findall(r"<<<<<<<< \.\.\./uvn-(\w+)\.baf\n(.*?)>>>>>>>>", t, re.S))
    assert sorted(n for n, b in blocos.items() if "[FAMILIAR]" in b) == ["uvnortc", "uvnorte"]
    assert all('Global("UVNORC","GLOBAL",' in q for n, b in blocos.items() if n not in ("uvnorte", "uvnortc") for q in b.split("\nEND") if "AddStoreItem" in q)
