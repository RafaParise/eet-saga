"""2400: a conta da biblioteca com uma pessoa de mentira, e o componente com o WeiDU de verdade num jogo feito com os arquivos do jogo."""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import pericias
import provar_pressa as pp
from lojas_itens import Leitor
from pressa_do_livro import DIZ, encurta, faltas, levantar, sai_em

RAIZ = Path(__file__).resolve().parent.parent
LIB = RAIZ / "mods/univo_eet/lib"
COPIA = Path(os.environ.get("UVCOPIA", Path.home() / "Jogos/_prova-luth4"))
ITENS = ("amul21", "bdhelm12", "bdrobe03", "cishelh", "kossuth", "uvj097", "dw#kakat", "dw#udkak", "dwchan01", "wa2robe", "rgwa2roa", "rgwa2rob", "sw1h01")
MAGIAS = ("marw201", "spwi249", "uvdv01a", "uvdv01e", "uvpm03a", "uvcl02a", "spwm104", "dw#cc13b", "spwi304", "dw#qalac")

PROVA = r"""
#include "%s"
static char p[0x6000], jogo[8];
int main(void) {
    int modo, v, lado, t, velha;
    while (scanf("%%d %%d %%d %%d %%d", &modo, &v, &lado, &t, &velha) == 5) {
        memset(p, 0, sizeof p);
        char *d = p + 0x20 + (velha ? FICHA_VELHA : FICHA_NOVA);
        EM(uintptr_t, p + 0x20) = PESSOA;
        LADO(p + 0x20) = (unsigned char)lado;
        EM(int, d + 0xcc) = modo, EM(short, d + 0xd0) = (short)v;
        printf("%%d\n", demora_nova(d, t));
    }
    (void)jogo;
}
"""


def rodar(tmp, casos):
    (tmp / "override").mkdir(exist_ok=True)
    c = tmp / "p.c"
    c.write_text(PROVA % pericias.FONTE, encoding="utf-8")
    subprocess.run(["gcc", "-O1", "-g", "-o", str(tmp / "p"), str(c)], check=True)
    r = subprocess.run([str(tmp / "p")], input="\n".join(" ".join(map(str, x)) for x in casos), capture_output=True, text=True, cwd=tmp, check=True)
    return [int(x) for x in r.stdout.split()]


def test_a_conta_da_biblioteca(tmp_path):
    casos = [(0, v, 2, t, velha) for v in range(-3, 10) for t in range(11) for velha in (0, 1)]
    livre = [max(0, t - v) for _, v, _, t, _ in casos]
    assert rodar(tmp_path, casos) == livre  # sem o arquivo, a conta do motor
    (tmp_path / "override/uvpressa.txt").touch()
    com = rodar(tmp_path, casos)
    assert com == [sai_em(t, v) for _, v, _, t, _ in casos]
    assert not [c for c, r in zip(casos, com) if c[3] >= 1 and r < 1]  # nada sai na hora
    assert com[casos.index((0, 7, 2, 9, 0))] == 7 and com[casos.index((0, 7, 2, 4, 1))] == 3 and com[casos.index((0, -3, 2, 4, 1))] == 7
    assert rodar(tmp_path, [(0, 5, 255, 6, 0), (0, 10, 255, 9, 0), (1, 1, 2, 9, 0), (2, 4, 2, 9, 1), (2, 4, 2, 3, 1)]) == [1, 0, 1, 4, 3]  # inimigo e os outros modos do efeito: como o motor


def test_a_funcao_trocada_e_a_do_executavel():
    exe = COPIA / "BaldursGateII"
    if not exe.is_file():
        pytest.skip("sem o jogo")
    b = exe.read_bytes()
    assert b[0x15D210:0x15D21E] == bytes.fromhex("f30f1efa4883ec288b97cc000000")
    dono = subprocess.run(["nm", "-C", str(exe)], capture_output=True, text=True).stdout
    assert "0000000000cf9520 V vtable for CGameSprite\n" in dono and "000000000015d210 T CDerivedStats::GetCastingTime(int)\n" in dono


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    velhos = COPIA / "univo_eet/backup/2400"  # copia que ja tem o 2400: os arquivos de antes dele
    guardados = {p.name.lower(): p.read_bytes() for p in velhos.iterdir() if p.is_file()} if velhos.is_dir() else {}
    for n, e in [(n, "itm") for n in ITENS] + [(n, "spl") for n in MAGIAS] + [("kitlist", "2da")]:
        d = guardados.get(f"{n}.{e}") or l.ler(n, e)
        if d:  # o SCS sorteia pecas e o 2750 tira as repetidas: nem toda copia tem o dw#cc13b
            (t / f"override/{n}.{e}").write_bytes(d)
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    ha = " ".join(faltas(Leitor(t)))
    assert all(x in ha for x in ("uvpressa.txt", ".itm encurta", ".spl encurta"))  # ha o que consertar, em item e em feitico
    shutil.copy(LIB / "pressa_do_livro.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/pressa_do_livro.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARN" not in r.stdout, r.stdout[-2500:]
        j = Leitor(t)
        voltas.append(({p.name: p.read_bytes() for p in (t / "override").iterdir()}, levantar(j)))
        assert faltas(j) == []
    assert voltas[0] == voltas[1] and voltas[0][0].keys() == antes.keys() | {"uvpressa.txt"}
    for n, a in antes.items():
        b = voltas[0][0][n]
        fora = [i for i in range(len(a)) if a[i] != b[i]]
        assert len(a) == len(b) and len(fora) == (sum(v > 2 for v in encurta(a)) if n[-3:] in ("itm", "spl") else 0), n
        if fora:
            assert max(encurta(b)) == 2, n
    diz = {n: next((x for x in s.splitlines() if DIZ in x), "") for n, _, s in voltas[0][1]}
    assert "-2 (" in diz["wa2robe.itm"] and "-2 (" in diz["kossuth.itm"] and "-1 (" in diz["amul21.itm"] and "2 no nível 12. O limite" in diz["spwi249.spl"]


def test_ligado_no_mod_na_ordem_e_na_bateria():
    assert "DESIGNATED 2400" in (LIB.parent / "univo_eet.tp2").read_text(encoding="utf-8")
    ordem = Path(__file__).with_name("instalar_na_prova.sh").read_text(encoding="utf-8").split('ORDEM="')[1].split('"')[0].split()
    assert max(ordem.index(x) for x in ("2150", "2190", "2390")) < ordem.index("2400") < ordem.index("1690")
    assert "tem 2400" in Path(__file__).with_name("provar_final.sh").read_text(encoding="utf-8")


def test_a_prova_em_partida_le_o_tempo_e_acusa_o_errado():
    def diario(teto):
        sai = [300 + 600 * pp.deve(c, teto) for c in pp.CASOS]
        return [f"pressa {t} " + "".join(str(int(t >= s)) for s in sai) for t in range(0, 9000, 110)]
    for teto in (True, False):
        assert pp.comparar(diario(teto), teto)[1] == []
        assert len(pp.comparar(diario(not teto), teto)[1]) == 3  # os dois aliados com 7 e o protagonista
    assert "SEM PROVA" in pp.comparar(diario(True)[:20], True)[1][0]
    assert [pp.deve(c, True) for c in pp.CASOS] == [9, 7, 3, 2, 0, 0, 7]
