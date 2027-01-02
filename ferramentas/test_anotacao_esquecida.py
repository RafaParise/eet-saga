"""o 2960 acrescenta a anotacao onde ela falta, sem tocar em fala, resposta, destino nem no que ja estava la; duas vezes da no mesmo"""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest
import respostas_gemeas as g

RAIZ = Path(__file__).resolve().parent.parent
TPH = RAIZ / "mods/univo_eet/lib/anotacao_esquecida.tph"
LINHA = re.compile(r"^  ~(\w+)~,\s*(\d+),\s*~?(-?\d+)~?, ~?(\w+)~? => ~(.*)~", re.M)
SO_SE = {(d, int(e), int(x), s): q for d, e, x, s, q in LINHA.findall(TPH.read_text().split("uv_so_se BEGIN")[1].split("\nEND")[0])}
LISTA = [(d, int(e), int(t), s, a) for d, e, t, s, a in LINHA.findall(TPH.read_text().split("uv_so_se BEGIN")[0])]
VELHA = 'AddXP2DA("ID1EX1E")'

REAIS = {"63newzam", "bdsafana", "63vylu", "20newemm", "30gobkru"}  # por posicao ou por condicao: so com a conversa de verdade (provar_2960.py)
SIMPLES = [x for x in LISTA if x[0] not in REAIS and x[2] >= 0]


def dlg(falas):
    """falas = [[(texto, acao, destino)]]"""
    ts = [r for f in falas for r in f]
    n, m = len(falas), len(ts)
    oa = 0x34 + 16 * n + 32 * m
    acoes = [a.encode() for _, a, _ in ts if a]
    b, k = b"", 0
    for f in falas:
        b += struct.pack("<IIIi", 1, k, len(f), -1)
        k += len(f)
    i, corpo = 0, oa + 8 * len(acoes)
    for t, a, para in ts:
        b += struct.pack("<5I8sI", 1 | (4 if a else 0), t, 0, 0, i if a else 0, b"", para).replace(b"\0" * 8 + struct.pack("<I", para), b"XXXXXXXX" + struct.pack("<I", para))
        i += bool(a)
    idx, txt = b"", b""
    for a in acoes:
        idx += struct.pack("<II", corpo + len(txt), len(a))
        txt += a
    return b"DLG V1.0" + struct.pack("<11I", n, 0x34, m, 0x34 + 16 * n, oa, 0, oa, 0, oa, len(acoes), 0) + b + idx + txt


def test_a_lista_tem_o_que_foi_lido():
    assert len(LISTA) == 117 and {x[0] for x in LISTA} >= {"djoril", "dgaspar", "trhmer01", "gaelan", "hexxat"}
    assert all(s.lower() in a.lower() for *_, s, a in LISTA)  # o sinal tem de estar na acao, senao ela entra duas vezes


def test_a_capa_da_hexxat_segue_aberta_quando_ela_entra_sem_a_capa():
    acao = {e: a for d, e, _, _, a in LISTA if d == "hexxat"}
    assert "84955" not in acao[111] and "84955" in acao[119] and "84955" in acao[122]


@pytest.mark.skipif(not shutil.which("weidu"), reason="sem weidu")
def test_componente_com_o_weidu(tmp_path):
    t = tmp_path
    for p in ("override", "lang/pt_BR"):
        (t / p).mkdir(parents=True)
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 44) + bytes(26))
    (t / "override/trigger.ids").write_text("IDS\n0x400F Global(S:Name*,S:Area*,I:Value*)\n")
    (t / "override/action.ids").write_text("IDS\n30 SetGlobal(S:Name*,S:Area*,I:Value*)\n161 AddJournalEntry(I:Entry*,I:JourType*Jourtype)\n329 EraseJournalEntry(I:STRREF*)\n218 AddXP2DA(S:Column*)\n262 DisplayStringNoNameDlg(O:Object*,I:StrRef*)\n110 RevealAreaOnMap(S:Area*)\n")
    (t / "override/object.ids").write_text("IDS\n0 Nothing\n17 LastTalkedToBy\n")
    (t / "override/jourtype.ids").write_text("IDS\n0 INFO\n1 QUEST\n2 QUEST_DONE\n4 USER\n")
    falas = {d: [[(9000 + i, "", 1), (9500 + i, VELHA, 2)] for i in range(60)] for d in {x[0] for x in SIMPLES} | {"dnym"}}
    for d, e, texto, _, _ in SIMPLES:  # a resposta certa nao esta na posicao do jogo: o componente a acha pelo texto
        falas[d][e].append((texto, VELHA + (' RevealAreaOnMap("ID9200")' if d == "droald" else ""), 3))
    falas["droald"][17].append((282252, 'SetGlobal("Outra","GLOBAL",1)', 3))  # a de quem ja sabe do acampamento: fica como esta
    for e in (6, 23):
        falas["dnym"][e].append((281459, 'SetGlobal("Voice_Quest","GLOBAL",1)', 7))
    for d, f in falas.items():
        (t / f"override/{d}.dlg").write_bytes(dlg(f).replace(b"XXXXXXXX", d.upper().encode().ljust(8, b"\0")))
    antes = {d: g.conversa((t / f"override/{d}.dlg").read_bytes()) for d in falas}
    inc = f"INCLUDE ~{TPH}~\n"
    (t / "m.tp2").write_text("BACKUP ~b~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    foto = []
    for n in "01":
        r = subprocess.run(["weidu", "m.tp2", "--no-exit-pause", "--noautoupdate", "--language", "0", "--use-lang", "pt_BR", "--force-install", n], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert r.returncode == 0, r.stdout[-3000:]
        foto.append({d: g.conversa((t / f"override/{d}.dlg").read_bytes()) for d in falas})
    assert foto[0] == foto[1]
    junto = lambda s: re.sub(r"\s+", "", s)  # noqa: E731
    for d, e, texto, _, acao in SIMPLES:
        x, *resto = [r for r in foto[0][d][e][2] if r["texto"] == texto]
        assert len(resto) == (d == "droald") and all("AddJournal" not in r["acao"] for r in resto)
        assert junto(VELHA) in junto(x["acao"]) and junto(acao) in junto(x["acao"]) and (x["fala"], x["cond"]) == (3, "")
    mexidas = {(d, e) for d, e, *_ in SIMPLES} | {("dnym", 6), ("dnym", 23)}
    for d, c in antes.items():
        for e, f in enumerate(c):
            if (d, e) not in mexidas:
                assert foto[0][d][e] == f
            else:
                assert foto[0][d][e][2][:2] == f[2][:2]
    for e in (6, 23):
        a, b = [r for r in foto[0]["dnym"][e][2] if r["texto"] == 281459]
        assert "Voice_Quest" in a["acao"] and a["cond"].strip() == 'Global("Voice_Quest","GLOBAL",0)'
        assert not b["acao"] and b["cond"].strip() == '!Global("Voice_Quest","GLOBAL",0)' and a["fala"] == b["fala"] == 7
