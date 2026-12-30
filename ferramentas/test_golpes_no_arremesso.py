"""2375: a conta, a biblioteca, e o componente com o WeiDU de verdade sobre as armas do jogo"""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import golpes_no_arremesso as ga
from test_gerar_arremesso import COPIA
from test_golpes_variados import item

RAIZ = Path(__file__).resolve().parent.parent


def longe(b):
    return [struct.unpack_from("<6H", b, q + 0x2C) for q, t in ga.ataques(b) if t == 2]


def com_bala(b):
    r = bytearray(b)
    for q, _ in ga.ataques(b):
        struct.pack_into("<3H", r, q + 0x32, 0, 0, 0)
    q = next(q for q, t in ga.ataques(b) if t == 2)
    r[q + 0x36] = 1
    return bytes(r)


@pytest.mark.parametrize("golpes, fica", [([(2, (0, 0, 0)), (1, (22, 18, 60))], (22, 18, 60)), ([(2, (100, 0, 0))], (60, 20, 20)), ([(2, (0, 0, 0))], (60, 20, 20)),
                                          ([(2, (100, 0, 0)), (1, (0, 0, 0))], (60, 20, 20)), ([(2, (100, 0, 0)), (1, (50, 50, 0))], (40, 40, 20))])
def test_conta(golpes, fica):
    b = com_bala(item(golpes, tipo=16))
    c = ga.certo(b)
    assert longe(c) == [(*fica, 0, 0, 0)] and ga.certo(c) == c
    assert [ga.pesos(c, q) for q, t in ga.ataques(c) if t == 1] == [p for t, p in golpes if t == 1]  # o ataque de perto fica como estava


def test_arco_e_espada_ficam_como_estao():
    for t in (15, 18, 20, 27):
        b = item([(2, (0, 0, 0))], tipo=t)
        assert ga.certo(b) == b


def test_o_sorteio_da_biblioteca(tmp_path):
    c = (RAIZ / "ferramentas/gestos/gestos.c").read_text(encoding="utf-8")
    f = re.search(r"static int golpe_sorteado.*?\n}\n", c, re.S)[0]
    e = re.search(r"enum \{ ATIRA.*?;", c)[0]
    (tmp_path / "a.c").write_text(f'#include <stdio.h>\n{e}\n{f}int main(void){{unsigned short p[][6]={{{{20,20,60}},{{0,0,0,0,0,1}},{{60,20,20,1}},{{100}}}};for(int k=0;k<4;k++){{int n[14]={{0}};'
                                   'for(unsigned i=0;i<100;i++)n[golpe_sorteado(p[k],i)]++;printf("%d %d %d\\n",n[8],n[12],n[13]);}}')
    subprocess.run(["gcc", "-o", tmp_path / "a", tmp_path / "a.c"], check=True)
    assert subprocess.run([tmp_path / "a"], capture_output=True, text=True).stdout.split("\n")[:4] == ["20 20 60", "100 0 0", "100 0 0", "100 0 0"]


def test_ordem_e_conferencia():
    o = re.search(r'ORDEM="([^"]+)"', (RAIZ / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert max(o.index(x) for x in ("995", "2330", "2370")) < o.index("2375") < o.index("2380")
    assert "golpes_no_arremesso.py" in (RAIZ / "ferramentas/provar_final.sh").read_text(encoding="utf-8")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente_nas_armas_do_jogo(tmp_path):
    from lojas_itens import Leitor
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    antes = {n: b for n in l.nomes("itm") if ga.ataques(b := l.ler(n, "itm")) or n.lower() in ("bow01", "arow01", "sw1h04", "slng01")}
    for n, b in antes.items():
        (t / f"override/{n.lower()}.itm").write_bytes(b)
    (t / "override/uvcaso1.itm").write_bytes(c1 := com_bala(item([(2, (0, 0, 0)), (1, (0, 20, 80))], tipo=25)))
    antes["uvcaso1"] = c1
    shutil.copy(RAIZ / "mods/univo_eet/lib/golpes_no_arremesso.tph", t / "lib")
    inc = "INCLUDE ~lib/golpes_no_arremesso.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        ruim = [n for n, b in antes.items() if (t / f"override/{n.lower()}.itm").read_bytes() != ga.certo(b)]
        assert not ruim, (c, len(ruim), ruim[:5])
    assert sum(ga.certo(b) != b for b in antes.values()) >= 1 and len(antes) > 100
