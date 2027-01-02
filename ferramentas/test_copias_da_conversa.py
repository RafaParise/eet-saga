"""o companheiro que repete a resposta passa a ter a condicao, a acao e o destino do dono; fala, texto e o que e so dele ficam; duas vezes da no mesmo"""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import copias_da_conversa as cc
import pytest
import respostas_gemeas as g

RAIZ = Path(__file__).resolve().parent.parent
TPH = RAIZ / "mods/univo_eet/lib/copias_da_conversa.tph"


def fala(n, *respostas):
    return f"IF ~~ s{n} SAY #{9000 + n}\n" + "\n".join(respostas) + "\nEND\n"


def test_a_lista_cobre_as_falas_consertadas():
    assert len(cc.donos()) == 10 and {d for d, _ in cc.donos()} == {"10brogan", "dbaldemr", "ddavin", "ddenaini", "dhjollde", "dnorl", "dogre"}


def test_cadeia_e_marca_de_alinhamento():
    r = lambda t, a="", fim=False, d="x", f=0: {"texto": t, "cond": "", "acao": a, "diario": None, "fim": fim, "dlg": d, "fala": f}  # noqa: E731
    c = {"dono": [(1, "", [r(5, 'A("globaluva_p_dono")', True), r(None, d="amigo")])],
         "amigo": [(1, "", [r(5, 'A( "globaluva_p_amigo")', True), r(None, d="outro")])],
         "outro": [(1, "", [r(5, "", True), r(6, "", True), r(None, d="amigo")])]}
    assert cc.velhas(c, [("dono", 0)]) == [("dono", 0, "outro", 0, 5, "acao")]


@pytest.mark.skipif(not shutil.which("weidu"), reason="sem weidu")
def test_com_o_weidu(tmp_path):
    t = tmp_path
    for p in ("override", "lang/pt_BR"):
        (t / p).mkdir(parents=True)
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 44) + bytes(26))
    (t / "override/trigger.ids").write_text("IDS\n0x400F Global(S:Name*,S:Area*,I:Value*)\n")
    (t / "override/action.ids").write_text("IDS\n30 SetGlobal(S:Name*,S:Area*,I:Value*)\n")
    (t / "override/object.ids").write_text("IDS\n0 Nothing\n")
    certo = ('IF ~Global("nova","GLOBAL",1)~ THEN REPLY #100 DO ~SetGlobal("paga","GLOBAL",2)~ GOTO s19', "IF ~~ THEN REPLY #101 EXIT",
             'IF ~Global("x","GLOBAL",1)~ THEN REPLY #102 EXIT', 'IF ~Global("x","GLOBAL",2)~ THEN REPLY #102 EXIT')  # a 102 o dono tem duas vezes: nao se mexe na copia
    d = "BEGIN ddenaini\n" + "".join(fala(n, *(certo + ("IF ~~ THEN EXTERN xanj a",) if n == 12 else ("IF ~~ THEN EXIT",))) for n in range(20))
    # xanj: condicao, acao e destino velhos, uma resposta so dele, e chama a alora; ela volta a ele (nao pode rodar para sempre)
    d += ('BEGIN xanj\nIF ~~ a SAY #1\nIF ~Global("velha","GLOBAL",1)~ THEN REPLY #100 DO ~SetGlobal("errada","GLOBAL",1)~ EXIT\nIF ~Global("x","GLOBAL",2)~ THEN REPLY #102 EXIT\nIF ~~ THEN REPLY #777 DO ~SetGlobal("dele","GLOBAL",1)~ EXIT\n'
          "IF ~~ THEN EXTERN aloraj b\nEND\nIF ~~ fora SAY #2\nIF ~~ THEN REPLY #100 EXIT\nEND\n")
    d += ('BEGIN aloraj\nIF ~~ b SAY #3\nIF ~~ THEN REPLY #101 DO ~SetGlobal("sobra","GLOBAL",1)~ EXIT\nIF ~Global("nova","GLOBAL",1)~ THEN REPLY #100 DO ~SetGlobal("paga","GLOBAL",2)~ EXTERN ddenaini s19\n'
          "IF ~~ THEN EXTERN xanj a\nEND\n")
    (t / "x.d").write_text(d)
    inc = f"INCLUDE ~{TPH}~\n"
    (t / "m.tp2").write_text("BACKUP ~b~\nAUTHOR ~u~\nBEGIN ~a~\nCOMPILE ~x.d~\nBEGIN ~b~\n" + inc + "BEGIN ~c~\n" + inc)
    (t / "WeiDU.log").touch()
    foto = []
    for n in "012":
        r = subprocess.run(["weidu", "m.tp2", "--no-exit-pause", "--noautoupdate", "--language", "0", "--use-lang", "pt_BR", "--force-install", n], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert r.returncode == 0, r.stdout[-3000:]
        foto.append({q: g.conversa((t / f"override/{q.upper()}.dlg").read_bytes()) for q in ("ddenaini", "xanj", "aloraj")})
    antes, depois, outra = foto
    assert depois == outra and depois["ddenaini"] == antes["ddenaini"]
    assert len(cc.velhas(antes, cc.donos())) == 2 and not cc.velhas(depois, cc.donos())
    x = depois["xanj"][0][2]
    assert (x[0]["texto"], re.sub(r"\s", "", x[0]["cond"]), x[0]["dlg"], x[0]["fala"], x[0]["fim"]) == (100, 'Global("nova","GLOBAL",1)', "ddenaini", 19, False)
    assert "paga" in x[0]["acao"] and x[1:] == antes["xanj"][0][2][1:] and depois["xanj"][1] == antes["xanj"][1]
    y = depois["aloraj"][0][2]
    assert not y[0]["acao"] and y[0]["fim"] and y[1:] == antes["aloraj"][0][2][1:]
    assert [f[0] for q in antes for f in antes[q]] == [f[0] for q in depois for f in depois[q]]
