"""itens_de_autor.tph com WeiDU de verdade num jogo de mentira: número e texto novos em toda cópia e nos dois dialog, os vizinhos não mudam e instalar de novo dá no mesmo"""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import itens_de_autor_certos as f
import pytest
from lojas_itens import Leitor, ler_tlk

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-congelada"))
TPH = Path(__file__).with_name("itens_de_autor.tph")
VIZINHOS = ("bdhelm12", "bddagg04", "leat25", "plat04")  # o 1º tem o nome do Chapéu de Mago
pytestmark = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


def montar(t, l, mexe):
    for d in ("override", "lang/pt_BR", "m"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    for x in ("dialog.tlk", "dialogf.tlk"):
        shutil.copy(COPIA / "lang/pt_BR" / x, t / "lang/pt_BR")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in (*mexe, *VIZINHOS):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    shutil.copy(TPH, t / "m/x.tph")
    inc = "INCLUDE ~m/x.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()


def instalar(t, k):
    r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    return r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]


def estado(t):
    return {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {x: (t / "lang/pt_BR" / x).read_bytes() for x in ("dialog.tlk", "dialogf.tlk")}


def test_instala_duas_vezes_e_so_mexe_no_que_deve(tmp_path):
    l = Leitor(COPIA)
    mexe = f.alvos(l)
    assert len(mexe) >= 11 and set(mexe.values()) == set(f.DIZ)  # os sete e as quatro cópias à venda
    montar(tmp_path, l, mexe)
    antes = estado(tmp_path)
    assert {x.split(":")[0] for x in f.faltas(Leitor(tmp_path), tmp_path)} == set(mexe)  # antes, os onze reprovam
    voltas = []
    for k in ("0", "1"):
        ok, saida = instalar(tmp_path, k)
        assert ok, saida
        voltas.append(estado(tmp_path))
    assert voltas[0] == voltas[1]
    assert list(f.faltas(Leitor(tmp_path), tmp_path)) == []
    so_texto = {n for n, c in mexe.items() if c in ("cmax03", "t-hamm01")}
    assert {n[:-4] for n in antes if n.endswith(".itm") and antes[n] != voltas[0][n]} == set(mexe) - so_texto
    refs = {struct.unpack_from("<I", antes[f"{n}.itm"], 0x54)[0] for n in mexe}
    for x in ("dialog.tlk", "dialogf.tlk"):
        a, z = ler_tlk(COPIA / "lang/pt_BR" / x), ler_tlk(tmp_path / "lang/pt_BR" / x)
        assert len(a) == len(z) and {i for i, (p, q) in enumerate(zip(a, z)) if p != q} == refs, x  # só as fichas destes
    chapeu, novo = antes["rgwhat01.itm"], voltas[0]["rgwhat01.itm"]
    assert len(novo) == len(chapeu) - 56 - 48 and f.ao_vestir(novo) == f.ao_vestir(chapeu)  # o resto do chapéu fica inteiro


def test_se_o_item_mudou_para_em_vez_de_calar(tmp_path):
    l = Leitor(COPIA)
    montar(tmp_path, l, f.alvos(l))
    p = tmp_path / "override/t-dagg02.itm"
    d = bytearray(p.read_bytes())
    o, i, n = struct.unpack_from("<IHH", d, 0x6A)
    for e in range(o + 48 * i, o + 48 * (i + n), 48):
        if struct.unpack_from("<H", d, e)[0] == 1:
            struct.pack_into("<H", d, e, 999)
    p.write_bytes(d)
    ok, saida = instalar(tmp_path, "0")
    assert not ok and "mudou" in saida


def test_a_grafia_de_antes_do_corretor_tambem_sai(tmp_path):
    """o corrigir_textos.py da EET roda depois dos componentes: na instalação o texto ainda pode dizer 'periodo'"""
    l = Leitor(COPIA)
    montar(tmp_path, l, f.alvos(l))
    for x in ("dialog.tlk", "dialogf.tlk"):
        p = tmp_path / "lang/pt_BR" / x
        a = p.read_bytes()
        z = a.replace("Tempo por um curto período,".encode(), "Tempo por um curto periodo ,".encode())  # o mesmo tamanho: os índices ficam
        assert z != a and len(z) == len(a)
        p.write_bytes(z)
    ok, saida = instalar(tmp_path, "0")
    assert ok, saida
    assert list(f.faltas(Leitor(tmp_path), tmp_path)) == []
