#!/usr/bin/env python3
"""provar_estalagem.py - P25: num JOGO NOVO, quem espera na Estalagem do Braco Amigo esta la, vivo e recrutavel (os 10 livres dos componentes 400 e 1000).

Antes: bash ferramentas/prova_criacao_iwd2.sh COPIA p25 estalagem   (~2 min, com fotos dos tres andares)
     python3 ferramentas/provar_estalagem.py COPIA --recrutar      (~1 min) parte do save da anterior: conversa com os quatro do 1000 e todos entram na equipe, com foto em cada andar
Uso: python3 ferramentas/provar_estalagem.py COPIA [PASTA_DAS_FOTOS]     saida 0 = os 10 no andar certo, na lista de quem se recruta; 1 = falta alguem; 2 = sem save
"""
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
RAIZ = Path(__file__).resolve().parents[1]


def tabela():
    """{nome no baldur.gam: (area, x, y)} dos dois .tpa"""
    t = "".join((RAIZ / "mods/univo_eet/lib" / n).read_text(encoding="utf-8") for n in ("estalagem.tpa", "estalagem_mais.tpa"))
    return {n: (a, int(x), int(y)) for n, a, x, y in re.findall(r"^  (\w+) , (bg23\d\d) => \"(\d+)\.(\d+)\"", t, re.M)}


def viva(g, c):
    """vida gravada, ou 0 se o estado e de morto (0xFC0, com a pedra). O numero do save nao soma a Constituicao: a Branwen do jogo original sai da pedra com -1 e aparece com 1"""
    return 0 if struct.unpack_from("<I", g, c + 0x20)[0] & 0xFC0 else struct.unpack_from("<h", g, c + 0x24)[0] or 1


def fora_do_grupo(g):
    """[(nome de script, area, x, y, vida)] da lista de quem nao esta na equipe, em qualquer .gam"""
    txt = lambda b: b.split(b"\0")[0].decode("latin-1").lower()  # noqa: E731
    o, n = struct.unpack_from("<II", g, 0x30)
    out = []
    for b in range(o, o + 0x160 * n, 0x160):
        c = struct.unpack_from("<I", g, b + 4)[0]
        dv = txt(g[c + 0x280:c + 0x2A0]) if c else txt(g[b + 0xC:b + 0x14])
        out.append((dv, txt(g[b + 0x18:b + 0x20]), *struct.unpack_from("<HH", g, b + 0x20), (viva(g, c) if c else None)))
    return out


def conferir(tab, lista):
    """[(ok, texto)]; o nome no .gam tem 6 letras (faldor), o de script e inteiro (faldorn)"""
    out = []
    for n, (area, x, y) in tab.items():
        q = [z for z in lista if z[0].startswith(n.rstrip("_"))]
        la = [z for z in q if z[1] == area and abs(z[2] - x) < 260 and abs(z[3] - y) < 260 and z[4] != 0]
        out.append((len(la) == 1, f"{n}: {la[0] if la else q or 'sumiu'}"))
    return out


RESPOSTAS = ("destruir qualquer mal", "procuramos destruir", "seguiremos aonde quer", "Sim, conte-nos", "Sim.", "nós te ajudaremos", "estamos com sede", "Passa o rum", "poderíamos aproveitar", "Certo, o que")
QUATRO = (("BG2301", ("KIVAN", "CORAN")), ("BG2302", ("FALDORN",)), ("BG2303", ("ELDOTH",)))


def com_carisma(g, valor=12):
    """o .gam com o Carisma do protagonista em `valor`. A criacao sorteia os atributos: em 02/01/2027 saiu 7, a reacao caiu a 6 e Kivan, Coran e Faldorn
    recusaram, como no jogo original. Com 12 a reacao e 10, neutra, e os quatro tem a conversa que recruta"""
    g = bytearray(g)
    o = struct.unpack_from("<I", g, 0x20)[0]
    g[struct.unpack_from("<I", g, o + 4)[0] + 0x23E] = valor
    return bytes(g)


def recrutar(copia, pasta):
    import prova_rapida as p  # noqa: PLC0415  so aqui: as outras funcoes nao precisam do jogo
    import provar_convite as cv  # noqa: PLC0415
    import provar_reforma as r  # noqa: PLC0415
    base = max((x.parent for x in pasta.glob("save/*/BALDUR.gam")), key=lambda x: x.stat().st_mtime)
    fs, passos = [(800, "uvAcha = {" + ", ".join(f"[[{x}]]" for x in RESPOSTAS) + "}")], ""
    olha = "game:SelectAll() game:CenterOnGroupLeader() "
    for area, gente in QUATRO:
        fs += [(6000, f"game:SelectAll() uvC:MoveToArea('{area}')"), (1500, olha + f"uvLog('sala {area}.')")]
        passos += f"log:UVREF.sala.{area}[.] espera:0.7 foto:{area} "
        for q in gente:
            fs += [(1500, r.eval_(f'ActionOverride("{q}",JumpToObject(Player1))')), (9000, r.eval_(f'ActionOverride("{q}",StartDialogNoSet(Player1))')), (800, olha + f"uvLog('falou {q}.')")]
            passos += f"log:UVREF.falou.{q}[.] foto:{q} "
    fs = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end")] + fs + [(4000, r.eval_("SaveGame(1)")), (500, "uvLog('fim')")]
    with tempfile.TemporaryDirectory() as t:
        save = Path(shutil.copytree(base, Path(t) / base.name))
        (save / "BALDUR.gam").write_bytes(com_carisma((save / "BALDUR.gam").read_bytes()))
        linhas = p.rodar(copia, pasta / "recruta", {"quatro": fs}, {"quatro": passos + "log:UVREF.fim saves:s0,0"}, base=save, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"},
                         extra=re.sub(r"\buvD\b", "uvDito", cv.FALA))["quatro"]
    print(*(x for x in linhas if x.startswith(("responde", "ERRO", "nao"))), sep="\n")
    gams = [x for x in (pasta / "recruta/quatro").glob("s0/**/BALDUR.gam")]
    if not gams:
        print("sem save no fim")
        return 2
    g = max(gams, key=lambda x: x.stat().st_mtime).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    eq = {g[c + 0x280:c + 0x2A0].split(b"\0")[0].decode("latin-1").upper() for b in range(o, o + 0x160 * n, 0x160) for c in struct.unpack_from("<I", g, b + 4)}
    falta = {q for _, x in QUATRO for q in x} - eq
    print("equipe:", sorted(eq), "FALTA" if falta else "ok", sorted(falta) or "")
    return int(bool(falta))


def main(argv=None):
    a = argv or sys.argv[1:]
    if "--recrutar" in a:
        a.remove("--recrutar")
        return recrutar(Path(a[0]).resolve(), Path(a[1]) if len(a) > 1 else Path.home() / "Jogos/_fotos-provas/p25")
    pasta = Path(a[1]) if len(a) > 1 else Path.home() / "Jogos/_fotos-provas/p25"
    gams = sorted((p for p in pasta.rglob("*") if p.name.lower() == "baldur.gam" and "recruta" not in p.parts), key=lambda p: p.stat().st_mtime)
    if not gams:
        print("sem save em", pasta)
        return 2
    r = conferir(tabela(), fora_do_grupo(gams[-1].read_bytes()))
    print(*(("ok   " if ok else "ERRO ") + t for ok, t in r), sep="\n")
    return int(not all(ok for ok, _ in r) or len(r) != 10)


if __name__ == "__main__":
    sys.exit(main())
