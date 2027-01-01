import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import acertos_da_zero as a
import equipe_padrao as q
import poderes_do_livro as pl
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-leva21"))
MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"


def test_cada_um_desce_o_que_saiu_antes_e_o_buraco_fica():
    troca, sai = a.trocas(["uvmg04y", "uvmg04z", "uvmg040", "uvmg041", "uvmg048", "uvmg049", "uvmg04aa"], ["uvmg04z"])
    assert troca == {"uvmg040": "uvmg04z", "uvmg041": "uvmg040", "uvmg048": "uvmg047", "uvmg049": "uvmg048", "uvmg04aa": "uvmg049"}
    assert sai == ["uvmg041", "uvmg04aa"]
    assert [a.na_casa("uvmg04", a.casa(n)) for n in ("uvmg04a", "uvmg049", "uvmg04aa", "uvmg04b9")] == ["uvmg04a", "uvmg049", "uvmg04aa", "uvmg04b9"]


def test_nome_de_antes_para_o_de_hoje(tmp_path):
    (tmp_path / "univo_eet/acertos_da_zero").mkdir(parents=True)
    (tmp_path / "univo_eet/acertos_da_zero/andaram.json").write_text('["uvmg040"]')
    (tmp_path / "WeiDU.log").write_text("nada\n")
    assert a.de_hoje(tmp_path)("uvmg048") == "uvmg048"
    (tmp_path / "WeiDU.log").write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #2865 // x\n")
    assert [a.de_hoje(tmp_path)(n) for n in ("uvmg048", "uvmg04a", "uvmg094", "uvlv00f")] == ["uvmg047", "uvmg04a", "uvmg094", "uvlv00f"]


def test_janela_e_tabela_de_classe():
    t = "2DA V1.0\r\n****\r\n ResRef Type\r\n0 UVMG04Y 3\r\n1 UVMG04Z 3\r\n2 UVMG040 3\r\n"
    assert a.janela(t, {"uvmg04z"}, {"uvmg040": "uvmg04z"}).splitlines()[3:] == ["0 UVMG04Y 3", "1 UVMG04Z 3"]
    assert a.troca_texto("ABILITY1 AP_UVMG04AA UVMG04_A GA_UVMG041", {"uvmg04aa": "uvmg049", "uvmg041": "uvmg040"}) == "ABILITY1 AP_UVMG049 UVMG04_A GA_UVMG040"


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    """a montagem velha: um botao a mais na janela do 2o circulo, as duas descricoes trocadas e a Cadeia de Raios sem resistencia"""
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t, l = tmp_path_factory.mktemp("zero"), Leitor(COPIA)
    o = t / "override"
    for d in (o, t / "lang/pt_BR", t / "univo_eet/lib", t / "univo_eet/acertos_da_zero"):
        d.mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    lingua, falas = q.ler_tlk(COPIA / "lang/pt_BR/dialog.tlk")
    q.gravar_tlk(t / "lang/pt_BR/dialog.tlk", lingua, falas[:2000])
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "WeiDU.log").touch()
    for n in ("srffire", "srsnscoh", "spdr601"):
        b = bytearray(l.ler(n, "spl"))
        struct.pack_into("<i", b, 0x50, 1500)
        if n == "spdr601":
            for x in a.efeitos(b):
                b[x + 13] = 0
        (o / f"{n}.spl").write_bytes(b)
    molde = l.ler("uvmg040", "spl")
    for i, m in enumerate(("spwi224", "spwi220", "spwi215")):
        b = bytearray(molde)
        for x in a.efeitos(b):
            if struct.unpack_from("<H", b, x)[0] == 328:
                struct.pack_into("<i", b, x + 8, pl.ESCULPE_TEMPO)
                b[x + 20:x + 28] = m.upper().encode().ljust(8, b"\0")
        (o / f"uvmg04{'z01'[i]}.spl").write_bytes(b)
    (o / "uvmg04_b.2da").write_text("2DA V1.0\n****\n ResRef Type\n0 UVMG04Z 3\n1 UVMG040 3\n2 UVMG041 3\n")
    shutil.copy(MOD / "lib/acertos_da_zero.tph", t / "univo_eet/lib")
    shutil.copy(MOD / "tra/pt_br/setup.tra", t / "setup.tra")
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nLANGUAGE ~p~ ~p~ ~setup.tra~\n" + "".join(f"BEGIN ~{x}~\nINCLUDE ~univo_eet/lib/acertos_da_zero.tph~\n" for x in "ab"))
    return t


def por(t, *que):
    r = subprocess.run(["weidu", "m.tp2", *que, "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
    return {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()}


def test_conserta_repete_e_desfaz(jogo, monkeypatch):
    t, o = jogo, jogo / "override"
    monkeypatch.setattr(a, "serve", lambda l: {pl.ESCULPE_TEMPO: {"spwi224", "spwi215"}})
    antes = {p.name.lower(): p.read_bytes() for p in o.iterdir()}
    pasta = str(t / "univo_eet/acertos_da_zero")
    assert a.main([str(t)]) == 1 and a.main(["montar", str(t), pasta]) == 0
    um = por(t, "--force-install", "0")
    assert um.keys() == antes.keys() - {"uvmg041.spl"} and um["uvmg040.spl"] == antes["uvmg041.spl"] and um["uvmg04z.spl"] == antes["uvmg04z.spl"]
    assert a.linhas(Leitor(t), "uvmg04_b") == ["uvmg04z", "uvmg040"]
    assert a.main([str(t)]) == 0  # descricao certa pelo texto, e os dois efeitos com a resistencia
    x, y = antes["spdr601.spl"], um["spdr601.spl"]
    assert {i for i in range(len(x)) if x[i] != y[i]} <= {i + 13 for i in a.efeitos(x)}
    assert a.main(["montar", str(t), pasta]) == 0 and por(t, "--force-install", "1") == um
    assert por(t, "--force-uninstall", "1", "--force-uninstall", "0") == antes
