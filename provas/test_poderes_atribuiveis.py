"""P317: as regras de barra, e o conserto com o WeiDU de verdade num jogo de mentira, duas vezes igual."""
import shutil
import struct
import subprocess
from types import SimpleNamespace as N

import pytest

import poderes_atribuiveis as p


def spl(tipo, nivel, pos, icone=b"", livro=b"spwi304c", alvo=1, formas=1):
    d = bytearray(0x72)
    d[:8] = b"SPL V1  "
    struct.pack_into("<HI", d, 0x1C, tipo, 0)
    struct.pack_into("<I", d, 0x34, nivel)
    d[0x3A:0x42] = livro.ljust(8, b"\0")
    struct.pack_into("<IHIHH", d, 0x64, 0x72, formas, 0x72 + 40 * formas, 0, 0)
    for _ in range(formas):
        h = bytearray(40)
        h[0], h[12] = 1, alvo
        struct.pack_into("<H", h, 2, pos)
        h[4:12] = icone.ljust(8, b"\0")
        struct.pack_into("<H", h, 0x10, 1)
        d += h
    return bytes(d)


def ef(op, p2=0, r="", t=2, p1=0):
    return N(op=op, p1=p1, p2=p2, t=t, r=r)


def jogo(tipo, nivel, d, efs, cres=()):
    return {"S": {"x": {"tipo": tipo, "nivel": nivel, "g": [], "h": [{"nivel": 1, "ef": efs}]}}, "E": {}, "l": N(ler=lambda n, t: d if t == "spl" else dict(cres).get(n, b""))}


DANO = ef(12)


def test_botao_por_tipo_e_por_pagina_no_livro():
    assert "BOTAO" in p.julgar(jogo(4, 1, spl(4, 1, 2, b"a"), [DANO]), "x", set())
    assert "BOTAO" not in p.julgar(jogo(4, 1, spl(4, 1, 4, b"a"), [DANO]), "x", set())
    assert p.julgar(jogo(1, 3, spl(1, 3, 2, b"a"), [DANO]), "x", set()) == {} == p.julgar(jogo(1, 3, spl(1, 3, 4, b"a"), [DANO]), "x", set())
    assert "BOTAO" in p.julgar(jogo(1, 0, spl(1, 0, 2, b"a"), [DANO]), "x", set()) and "BOTAO" in p.julgar(jogo(1, 3, spl(1, 3, 0, b"a"), [DANO]), "x", set())


def test_tipo_e_nivel_que_o_botao_nao_lanca():
    assert [bool(p.nao_sai(*x)) for x in ((4, 1), (4, 0), (3, 1), (0, 1), (0, 0), (1, 0), (2, 8), (1, 3), (2, 7))] == [False, True, False, False, True, True, True, False, False]
    assert "TIPO" in p.julgar(jogo(4, 0, spl(4, 0, 4, b"a"), [DANO]), "x", set())


def test_alvo_icone_e_vazio():
    r = p.julgar(jogo(4, 1, spl(4, 1, 4, alvo=0), [ef(174)]), "x", set())
    assert set(r) == {"ALVO", "ICONE", "VAZIO"}
    assert "VAZIO" not in p.julgar(jogo(4, 1, spl(4, 1, 4, b"a"), [ef(220)]), "x", set())


def test_estado_que_outro_feitico_consulta_nao_e_vazio():
    """31/12: o Asas sem Jaula da Aerie (dois efeitos 328, imunidade a Teia e a Emaranhar) saia VAZIO"""
    def com(*da_teia):
        j = jogo(4, 1, spl(4, 1, 4, b"a"), [ef(328, 132)])
        j["S"]["teia"] = {"tipo": 1, "nivel": 2, "g": [], "h": [{"nivel": 1, "ef": list(da_teia)}]}
        return "VAZIO" in p.julgar(j, "x", set())
    assert not any(com(ef(op, 110, "teia", p1=132)) for op in (318, 324, 326))
    assert com() and com(ef(324, 110, "teia", p1=133)) and com(ef(324, 63, "teia", p1=132)) and com(ef(12, 110, p1=132))  # ninguem consulta, outro estado, outra pergunta, outro efeito


def test_quem_vem_contra_quem_chama():
    cre = bytearray(0x300)
    cre[:8], cre[0x270] = b"CRE V1.0", 255
    for modo, contra in ((0, False), (3, False), (2, True), (4, True), (5, True)):
        assert ("CONTRA" in p.julgar(jogo(4, 1, spl(4, 1, 4, b"a"), [ef(67, modo, "mau")], {"mau": bytes(cre)}), "x", set())) == contra, modo


def test_imunidade_com_condicao_nao_e_so_do_dono():
    d = spl(4, 1, 4, b"a")
    assert "DONO" in p.julgar(jogo(4, 1, d, [ef(326, 104, "y", 1, 6)]), "x", set())
    assert "DONO" not in p.julgar(jogo(4, 1, d, [ef(318, 104, "x", 1, 6), DANO]), "x", set())


@pytest.mark.skipif(not shutil.which("weidu"), reason="precisa do WeiDU")
def test_conserto_instala_duas_vezes_igual_e_so_mexe_na_barra(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "m"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 18 + 26) + b"\0" * 26)
    (t / "lang/en_US").symlink_to("pt_BR")
    antes = {"nato": spl(4, 1, 2, formas=3), "mago0": spl(1, 0, 2, b"tem"), "soicone": spl(1, 3, 2), "idwi899": spl(1, 6, 2, livro=b""), "iwpr801": spl(2, 8, 2, b"SPPR801B", livro=b"SPPR801C")}
    efs = b"".join(struct.pack("<HB", op, alvo) + b"\1" * 45 for op, alvo in ((0, 1), (232, 1), (232, 5)))  # so o do meio e o gatilho que barrava quem lanca
    antes["iwpr801"] += efs
    antes["nato"] += efs
    for n, b in antes.items():
        (t / f"override/{n}.spl").write_bytes(b)
    S = {"nato": dict(tipo=4, nivel=1, ic="spwi304c"), "mago0": dict(tipo=1, nivel=0, ic="x"), "soicone": dict(tipo=1, nivel=3, ic="spwi304c"), "idwi899": dict(tipo=1, nivel=6, ic=""), "iwpr801": dict(tipo=2, nivel=8, ic="sppr801c"), "naoha": dict(tipo=4, nivel=1, ic="x")}
    (t / "m/a.tph").write_text(p.consertos({"S": S}, {"nato": {"BOTAO": "", "ICONE": ""}, "mago0": {"BOTAO": "", "TIPO": ""}, "soicone": {"ICONE": ""}, "idwi899": {"ICONE": ""}, "iwpr801": {"BOTAO": "", "ICONE": "", "TIPO": ""}, "naoha": {"BOTAO": ""}}), encoding="utf-8")
    (t / "m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~m/a.tph~\n")
    (t / "WeiDU.log").touch()
    voltas = []
    for _ in range(2):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2000:]
        voltas.append({n: (t / f"override/{n}.spl").read_bytes() for n in antes})
    assert voltas[0] == voltas[1]
    v = {n: [(a, i, z) for _, a, i, z in p.formas(b)] for n, b in voltas[0].items()}
    assert v == {"nato": [(4, "spwi304c", 1)] * 3, "mago0": [(4, "tem", 1)], "soicone": [(2, "spwi304c", 1)], "idwi899": [(2, "spwi819c", 1)], "iwpr801": [(4, "uvmp801c", 1)]}
    cabeca = {n: struct.unpack_from("<H", b, 0x1C) + struct.unpack_from("<I", b, 0x34) for n, b in voltas[0].items()}
    assert cabeca == {"nato": (4, 1), "mago0": (4, 1), "soicone": (1, 3), "idwi899": (1, 6), "iwpr801": (2, 8)}  # o que tem dono no livro nao muda
    c = voltas[0]["uvpr801"] if "uvpr801" in voltas[0] else (t / "override/uvpr801.spl").read_bytes()
    assert struct.unpack_from("<H", c, 0x1C) == (4,) and c[:0x1C] == voltas[0]["iwpr801"][:0x1C] and p.formas(c) == p.formas(voltas[0]["iwpr801"])
    certo = bytearray(efs)
    certo[48 + 2] = 2
    assert voltas[0]["iwpr801"][-144:] == c[-144:] == bytes(certo)
    assert p.GATILHO in p.Path(p.__file__).with_suffix(".tph").read_text(encoding="utf-8")
    for n in ("nato", "mago0", "soicone"):  # fora a posicao e o icone do botao, nem um byte
        a, b = bytearray(antes[n]), bytearray(voltas[0][n])
        for o, *_ in p.formas(antes[n]):
            a[o + 2:o + 12] = b[o + 2:o + 12] = b"\0" * 10
        if n == "mago0":  # e, nele, o tipo e o nivel
            a[0x1C], a[0x34] = 4, 1
        assert a == b


JOGOS = p.Path.home() / "Jogos"
ANTES = [JOGOS / n for n in ("_prova-luth5", "_prova-luth4", "_prova-virtude")]  # cópias de ANTES do conserto: numa já consertada o teste não prova nada
COPIA = next((c for c in ANTES if c.is_dir()), ANTES[0])  # sumiram todas: falha, não pula (01/01/2027)


@pytest.mark.skipif(not shutil.which("weidu") or not JOGOS.is_dir(), reason="precisa do jogo")
def test_os_poderes_de_verdade_ficam_todos_com_botao_e_icone(tmp_path):
    from types import SimpleNamespace
    J, poderes, ruins, _ = p.medir(COPIA)
    alvo = [n for n, z in ruins.items() if {"BOTAO", "ICONE", "TIPO"} & z.keys()]
    assert alvo, "cópia já com o conserto: o teste não prova nada nela"
    t = tmp_path
    for d in ("override", "lang/pt_BR", "m"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 18 + 26) + b"\0" * 26)
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in alvo:
        (t / f"override/{n}.spl").write_bytes(J["l"].ler(n, "spl"))
    (t / "m/a.tph").write_text(p.consertos(J, ruins), encoding="utf-8")
    (t / "m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~m/a.tph~\n")
    (t / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2000:]
    ler = J["l"].ler
    J["l"] = SimpleNamespace(ler=lambda n, e: (t / f"override/{n}.spl").read_bytes() if e == "spl" and n in alvo else ler(n, e))
    bams = set(J["bams"])  # com a lista das figuras: com o conjunto vazio, icone que nao existe passava por bom (30/12)
    assert bams
    for n in alvo:
        b = ler(n, "spl") if n in p.COPIAS else J["l"].ler(n, "spl")
        J["S"][n] |= {"tipo": struct.unpack_from("<H", b, 0x1C)[0], "nivel": struct.unpack_from("<I", b, 0x34)[0]}
    assert all((t / f"override/{c}.spl").exists() for n, c in p.COPIAS.items() if "TIPO" in ruins.get(n, ()))
    sobra = {n: z for n in alvo if (z := {k: v for k, v in p.julgar(J, n, bams).items() if k in ("BOTAO", "ICONE", "TIPO")})}
    assert set(sobra) <= set(p.COPIAS) and all(set(z) == {"TIPO"} for z in sobra.values())
