"""consertos_guia.tph com WeiDU de verdade num jogo de mentira feito com os arquivos do jogo: so os bytes e os dois textos mudam, e instalar de novo da no mesmo."""
import json
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

from consertos_guia import estouradas, main
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

RAIZ = Path(__file__).resolve().parent.parent
LIB = RAIZ / "mods/univo_eet/lib/consertos_guia.tph"
TABELA = [(n, x["lugar"], x["esta"], x["certo"]) for x in json.loads((RAIZ / "docs/pacotes-motivos.json").read_text("utf-8"))["estouro"] for n in x["fichas"]]


def test_a_biblioteca_e_a_tabela_com_fonte():
    feito = re.findall(r"^  ~(\w+)~ , (\d+) => (\d+)", LIB.read_text("utf-8"), re.M)
    assert [(n, int(o), int(c)) for n, o, c in feito] == [(n, o, c) for n, o, _, c in TABELA]
    assert all(0 <= c <= 100 for *_, c in TABELA)


def test_quem_fica():
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x5E] = 131
    assert estouradas("41goleic", d) == []
    assert estouradas("outro", d) == [("fogo mágico", -125)]


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_so_o_conserto_muda_e_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    fichas = {}
    for n, o, esta, _ in TABELA:  # a copia de prova pode nao ter a ficha, ou ja ter o conserto: a base e sempre a estragada
        d = fichas.setdefault(n, bytearray(l.ler(n, "cre") or l.ler("shadfi01", "cre")))
        struct.pack_into("<b", d, o, esta)
    fichas["imoen"] = bytearray(l.ler("imoen", "cre"))
    fichas["41goleic"] = bytearray(l.ler("41goleic", "cre"))
    for n, d in fichas.items():
        (t / f"override/{n}.cre").write_bytes(d)
    for n in ("spin974", "spin788", "spwi910"):
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert main(t)
    shutil.copy(LIB, t / "univo_eet/lib")
    shutil.copy(LIB.with_name("consertos_textos.tph"), t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/consertos_guia.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.name: p.read_bytes() for p in (t / "override").iterdir()})
    assert voltas[0] == voltas[1] and voltas[0].keys() == antes.keys()
    assert not main(t)
    for n, a in antes.items():
        b = voltas[0][n]
        fora = {i for i, (x, y) in enumerate(zip(a, b)) if x != y}
        espera = {o for f, o, _, _ in TABELA if f"{f}.cre" == n}
        assert len(a) == len(b) and (fora <= set(range(0x50, 0x54)) if n in ("spin974.spl", "spin788.spl") else fora == espera), n
    d = Leitor(t)
    assert all(struct.unpack_from("<b", d.ler(n, "cre"), o)[0] == c for n, o, _, c in TABELA)
    nenhuma = d.txt(struct.unpack_from("<i", d.ler("spwi910", "spl"), 0x50)[0])
    assert "Jogada de Salvamento: Nenhuma" in nenhuma and "Não há jogada de Salvamento" in nenhuma
