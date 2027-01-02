#!/usr/bin/env python3
"""sondar_gatilhos.py - pergunta ao JOGO se um gatilho de roteiro e verdadeiro, num save e numa copia, em vez de adivinhar pelo executavel (~2 min)

Duas criaturas sem corpo nascem ao lado do Player1 e respondem a mesma lista: A e a cutspy de fabrica (invisivel, sem figura) e B e a mesma sem os efeitos. Com --area, C e o roteiro da
area (que nao tem posicao). Cada --antes e uma acao, com 1,5 s de folga. O save tem de ser o gravado na cena (partida/NOME/000000001-*), nao o de abertura (000000007-Prova).
Uso: python3 ferramentas/sondar_gatilhos.py COPIA DESTINO --save PASTA_DO_SAVE 'GATILHO' ['GATILHO' ...] [--antes 'ACAO' ...] [--area BG1001]     (a COPIA tem de se chamar _prova-*)
Saida 0 = a partida acabou e as respostas valem (uma linha por gatilho, com A, B e C); 2 = sem prova.
"""
import argparse
import shutil
import subprocess
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402


def roteiro(gatilhos, letra):
    """o .baf: uma variavel por gatilho verdadeiro (UVSA01...), e UVSA00 diz que a criatura rodou"""
    return "".join(f'IF\n  !Global("UVS{letra}{i:02d}","GLOBAL",1)\n  {g}\nTHEN\n  RESPONSE #100\n    SetGlobal("UVS{letra}{i:02d}","GLOBAL",1)\n    Continue()\nEND\n\n' for i, g in enumerate(["True()", *gatilhos]))


def criatura(cre, nome, efeitos):
    b = bytearray(cre)
    b[0x248:0x250] = b[0x280:0x288] = nome.encode().ljust(8, b"\0")
    if not efeitos:
        struct.pack_into("<I", b, 0x2C8, 0)
    return bytes(b)


def por_cima(velho, novo):
    """os blocos do .bcs novo na frente dos do velho (os dois sao texto: SC, blocos, SC)"""
    assert novo.startswith(b"SC\n") and velho.startswith(b"SC\n") and novo.rstrip().endswith(b"SC")
    return novo.rstrip()[:-2] + velho[3:]


def respostas(var, gatilhos, quem="ab"):
    """[(gatilho, [A, B, C])]; None se alguem nao rodou"""
    if not all(var.get(f"uvs{x}00") for x in quem):
        return None
    return [(g, [bool(var.get(f"uvs{x}{i:02d}")) for x in quem]) for i, g in enumerate(gatilhos, 1)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--save", type=Path, required=True)
    ap.add_argument("--antes", action="append", default=[])
    ap.add_argument("--area", default="")
    ap.add_argument("gatilhos", nargs="+")
    a = ap.parse_args(argv)
    o = a.copia / "override"
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    menu, alvo = o / "ui.menu", o / r.LUA
    if alvo.exists():
        sys.exit("outra prova esta usando esta copia")
    area = next((q for q in o.iterdir() if q.name.lower() == f"{a.area}.bcs".lower()), None) if a.area else None
    if a.area and not area:
        sys.exit(f"o roteiro {a.area} nao esta no override")
    quem, velho = "ABC" if area else "AB", lembra(area) if area else b""
    novo = b""
    with tempfile.TemporaryDirectory() as t:
        for x in quem:
            f = Path(t) / f"uvsond{x.lower()}.baf"
            f.write_text(roteiro(a.gatilhos, x), encoding="ascii")
            q = subprocess.run(["./weidu", "--game", ".", "--no-exit-pause", "--noautoupdate", "--use-lang", "pt_BR", "--out", t, str(f)], cwd=a.copia, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            b = Path(t) / f"uvsond{x.lower()}.bcs"
            if not b.exists():
                sys.exit("nao compilou:\n" + (q.stdout + q.stderr)[-1500:])
            if x == "C":
                novo = por_cima(velho, b.read_bytes())
                continue
            shutil.copy(b, o / f"UVSOND{x}.bcs")  # a grafia que o motor do Linux pede (grafia_override.py)
            (o / f"UVSOND{x}.cre").write_bytes(criatura(next(q for q in o.iterdir() if q.name.lower() == "cutspy.cre").read_bytes(), f"uvsond{x.lower()}", x == "A"))
    shutil.rmtree(a.destino, ignore_errors=True)
    shutil.copytree(a.save, a.destino / "base")
    fases = [*((1500, r.eval_(x)) for x in a.antes), (6000, r.eval_('ActionOverride(Player1,CreateCreatureObject("uvsonda",Player1,0,0,0))') + " " + r.eval_('ActionOverride(Player1,CreateCreatureObject("uvsondb",Player1,0,0,0))')),
             (4000, r.eval_("SaveGame(1)")), (1000, "uvLog('fim')")]
    lua = r.MOTOR + p.FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases) + "}\n"
    passos = v.ABRE + "".join(f"log:UVREF.fase.{i}[.] " for i in range(1, len(fases))) + "espera:3 foto:sonda saves:sonda,0 "
    original = lembra(menu)
    try:
        alvo.write_text(lua, encoding="utf-8")
        if area:
            area.write_bytes(novo)
        menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
        v.partida(a.copia, a.destino / "partida", a.destino / "base", "uvN=1", passos.split(), ["--sem-depuracao"])
    finally:
        devolve(menu, original)
        alvo.unlink(missing_ok=True)
        if area:
            devolve(area, velho)
    s = v.ultimo(a.destino / "partida" / "sonda")
    x = respostas(p.variaveis(v.gam_de(s).read_bytes()), a.gatilhos, quem.lower()) if s else None
    if x is None:
        print("SEM PROVA: a partida nao acabou ou as criaturas nao rodaram")
        return 2
    print(*quem, " gatilho")
    print(*(" ".join(str(int(k)) for k in v) + f"  {g}" for g, v in x), sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
