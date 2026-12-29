"""2370 com WeiDU de verdade num jogo de mentira feito com os arquivos do jogo: so a velocidade muda, cuspe e flecha ficam, e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

from desenhos_do_iwd import campo, ler, numeros
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA
from voo_do_arremesso import VOA, arremessos

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_so_a_velocidade_muda_e_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    na, lentos = numeros(l), {16: 40, 24: 40, 29: 35, 21: 20, 25: 30}
    (t / "override/projectl.ids").write_bytes(l.ler("projectl", "ids"))
    itens = {n for n, *_ in arremessos(l)} | {"arow01", "cwmjell"}
    pros = {}
    for n in itens:
        d = l.ler(n, "itm")
        (t / f"override/{n}.itm").write_bytes(d)
        for h in ler(d, 56)[1]:
            if x := na.get(campo(h, "<H", 0x2A) - 1):
                if p := l.ler(x, "pro"):
                    p = bytearray(p)
                    if h[0] == 2 and campo(d, "<H", 0x1C) in lentos and n != "cwmjell" and campo(p, "<H", 0xA) in (50, 55):
                        struct.pack_into("<H", p, 0xA, lentos[campo(d, "<H", 0x1C)])  # a copia ja pode ter o 2370
                    pros[x] = bytes(p)
    for x, p in pros.items():
        (t / f"override/{x}.pro").write_bytes(p)
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert any(not VOA[k][1] <= v for _, k, _, v, _ in arremessos(Leitor(t)))
    shutil.copy(LIB / "voo_do_arremesso.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/voo_do_arremesso.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.name: p.read_bytes() for p in (t / "override").iterdir()})
    assert voltas[0] == voltas[1] and voltas[0].keys() == antes.keys()
    muda = {n for n in antes if antes[n] != voltas[0][n]}
    assert muda and all(n.endswith(".pro") for n in muda)
    assert all(antes[n][:0xA] + antes[n][0xC:] == voltas[0][n][:0xA] + voltas[0][n][0xC:] for n in muda)
    assert all(VOA[k][1] <= v <= 60 for _, k, _, v, _ in arremessos(Leitor(t)))
    assert not muda & {"acidblmu.pro", "1arow01.pro"}


def test_ligado_no_mod_e_na_ordem():
    raiz = LIB.parent
    assert "DESIGNATED 2370" in (raiz / "univo_eet.tp2").read_text(encoding="utf-8")
    ordem = Path(__file__).with_name("instalar_na_prova.sh").read_text(encoding="utf-8").split('ORDEM="')[1].split('"')[0].split()
    assert ordem.index("2350") < ordem.index("2370") < ordem.index("1690")
