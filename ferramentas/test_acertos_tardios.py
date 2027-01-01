"""P138, P139 e P370: o 2890 com WeiDU de verdade num jogo de mentira, sem pacotes: conserta a montagem velha, da no mesmo duas vezes e nao toca na que ja esta certa"""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import acertos_tardios as a
import equipe_padrao as q
import poderes_dos_seis as ps
from conferir_componentes import tabela
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-leva21"))
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
TEXTOS = "clastext", "bgclatxt", "sodcltxt"  # BG2 em diante, BG1 e Dragonspear
TABELAS = "kitlist", "thiefscl", *TEXTOS, "splprot"
FIGURAS = {"uvas03": "SPCL905", "uvje04": "SPCL908", "uvbm07": "SPCL920"}  # poder: de quem e a figura


def test_figura_que_falta():
    f = lambda livro: {"uvx": bytes(0x3A) + livro.ljust(8, b"\0") + bytes(0x26) + b"\1\0" + bytes(0x40)}  # noqa: E731
    assert a.figuras(f(b"SPCL905C"), lambda n: n == "spcl905b") == {"uvx": "spcl905c"}
    assert not a.figuras(f(b"SPCL905B"), lambda n: n == "spcl905b") and not a.figuras(f(b""), lambda n: False)


def test_kit_nas_duas_tabelas():
    k = (["ROWNAME"], {"52": ["UVMONT", "1", "2", "3", "X"]})
    t, c = (["FIGHTER_THIEF", "UVMONT"], {"P": ["100", "100"]}), ([], {"UVMONT": ["4", "52", "1", "3", "2", "-1"]})
    assert a.kit(k, t, c) == [] and a.kit((["ROWNAME"], {}), (["A"], {}), ([], {})) == []
    assert len(a.kit(k, (["FIGHTER_THIEF"], {"P": ["100"]}), ([], {}))) == 2
    assert a.kit(k, (t[0], {"P": ["100", "0"]}), c) and a.kit(k, (t[0] + ["UVMONT"], {"P": ["100"] * 3}), c) and a.kit(k, t, ([], {"UVMONT": ["4", "10", "1", "3", "2"]}))


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    """(pasta, sombras de sono): a montagem velha, com a figura que nao existe, o kit fora das duas tabelas e a Vigilancia com as sombras de outra montagem"""
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t, l = tmp_path_factory.mktemp("tardios"), Leitor(COPIA)
    o = t / "override"
    for d in (o, t / "lang/pt_BR", t / "univo_eet/lib", t / "univo_eet/acertos_tardios"):
        d.mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    lingua, falas = q.ler_tlk(COPIA / "lang/pt_BR/dialog.tlk")
    q.gravar_tlk(t / "lang/pt_BR/dialog.tlk", lingua, falas[:2000])
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "WeiDU.log").touch()
    for n in TABELAS:
        b = l.ler(n, "2da").decode("latin-1").splitlines()
        if n in TEXTOS:
            b = [x for x in b if not x.upper().startswith("UVMONT")]
        if n == "thiefscl" and b[2].split()[-1].upper() == "UVMONT":
            b = b[:2] + [x.rstrip().rsplit(None, 1)[0] for x in b[2:] if x.strip()]
        (o / f"{n}.2da").write_text("\r\n".join(b) + "\r\n", "latin-1")
    sombras = [n.lower() for n in l.nomes("spl") if ps.SOMBRA.fullmatch(n.upper())]
    for n in (*sombras, "bdsleep", "uvs4p", *FIGURAS):
        (o / f"{n}.spl").write_bytes(l.ler(n, "spl"))
    for n, f in FIGURAS.items():
        b = bytearray((o / f"{n}.spl").read_bytes())
        b[0x3A:0x42] = f"{f}C".encode()
        (o / f"{n}.spl").write_bytes(b)
        (o / f"{f}B.bam").write_bytes(l.ler(f"{f}B".lower(), "bam"))
    b = bytearray((o / "uvas03.spl").read_bytes())  # a magia comum, com a figura no lugar, e a que nao tem figura nem no botao
    b[0x3A:0x42] = b"SPCL908B"
    (o / "uvboa.spl").write_bytes(b)
    b[0x3A:0x42] = b"NAOTEM_C"
    p = struct.unpack_from("<I", b, 0x64)[0] + 4
    b[p:p + 8] = b"NAOTEM_B"
    (o / "uvruim.spl").write_bytes(b)
    sono = vigia(o)
    andar(o / "uvs4p.spl", sono, sorted({n.upper() for n in sombras} - sono)[-len(sono):])
    for n in ("acertos_tardios", "kit_do_montaron", "sono_da_vigilancia"):
        shutil.copy(LIB / f"{n}.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/acertos_tardios.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\n" + "".join(f"BEGIN ~{x}~\n{inc}" for x in "abc"))
    return t, sono


def vigia(o):
    """as sombras que a Vigilancia barra agora"""
    return {x[5] for x in ps.efeitos((o / "uvs4p.spl").read_bytes()) if x[0] == 206 and ps.SOMBRA.fullmatch(x[5])}


def andar(arq, velhas, novas):
    """a numeracao andou: cada sombra barrada vira outra, que nao e sono"""
    b = arq.read_bytes()
    for x, y in zip(sorted(velhas), novas):
        assert b.count(x.encode()) == 1
        b = b.replace(x.encode(), y.encode())
    arq.write_bytes(b)


def por(t, qual):
    assert a.main(["montar", str(t), str(t / "univo_eet/acertos_tardios")]) == 0
    r = subprocess.run(["weidu", "m.tp2", "--force-install", qual, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
    return foto(t)


def foto(t):
    return {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()}


def test_conserta_a_velha_e_nao_toca_na_certa(jogo):
    t, sono = jogo
    o, antes = t / "override", foto(t)
    assert len(sono) >= 4 and not vigia(o) & sono
    assert a.main([str(t)]) == 1
    um = por(t, "0")
    mudou = {n for n in um if um[n] != antes.get(n)}
    assert mudou == {f"{n}.spl" for n in FIGURAS} | {"uvs4p.spl", "thiefscl.2da", *(f"{n}.2da" for n in TEXTOS)}, mudou
    for n, f in FIGURAS.items():
        x, y = antes[f"{n}.spl"], um[f"{n}.spl"]
        assert y[0x3A:0x42].upper() == f"{f}B".encode() and y[:0x3A] + y[0x42:] == x[:0x3A] + x[0x42:]
    tab = lambda n: tabela(um[n + ".2da"])  # noqa: E731
    assert all(a.kit(tab("kitlist"), tab("thiefscl"), tab(n)) == [] for n in TEXTOS)
    assert vigia(o) == sono
    barra = lambda b: sorted(x for x in ps.efeitos(b) if x[0] == 206 and not ps.SOMBRA.fullmatch(x[5]))  # noqa: E731
    assert barra(um["uvs4p.spl"]) == barra(antes["uvs4p.spl"]) and len(list(ps.efeitos(um["uvs4p.spl"]))) == len(list(ps.efeitos(antes["uvs4p.spl"])))
    novo = {x[:5] for x in ps.efeitos(um["uvs4p.spl"]) if x[5] in sono}
    assert novo == {x[:5] for x in ps.efeitos(um["uvs4p.spl"]) if x[5] == "BDSLEEP"}  # iguais ao do BDSLEEP em tudo, menos no nome
    assert list(ps.efeitos(um["uvs4p.spl"]))[-1][5] == "UVS4P"  # o que barra a si mesma e o ultimo, senao corta o resto dela
    assert por(t, "1") == um  # por cima, sem tirar: nada muda
    b = (o / "uvs4p.spl").read_bytes()  # so falta uma: a falta tambem se conserta
    andar(o / "uvs4p.spl", {min(sono)}, [max(sono)])
    assert b != (o / "uvs4p.spl").read_bytes() and por(t, "2") and vigia(o) == sono
