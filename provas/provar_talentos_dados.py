#!/usr/bin/env python3
"""provar_talentos_dados.py - P89, numa COPIA: as magias de verdade do gerar_talentos.py (EET) fazem na pessoa o que o texto do talento promete? (univo-core, 25/12/2026)

  ficha    uma pessoa por talento; um roteiro le o numero que o MOTOR da (CheckStat) e o escreve em globais. O controle, sem talento, tem de dar o numero de base
  golpes   punhalada e critico contra um alvo comum e um morto-vivo: a marca do golpe esta na ficha do alvo?
Em todas: a escolha (variavel do talento) tem de estar na ficha do save. Todo talento e dado DUAS vezes: nao pode somar. Dureza vai de grau em grau (1, 2, 3).
  Os do roteiro (Inspiracao, Tiro Rapido, Tiro Preciso, duas armas, Acuidade) rodam com os mesmos blocos que vao para a campanha, com o nome da pessoa no lugar do Player.
Uso: python3 provar_talentos_dados.py COPIA DESTINO [--casos ficha,golpes] [--so-comparar]      ~1 min por caso
Saida 0 = como o texto; 1 = o motor deu outro numero; 2 = falta prova.
"""
import argparse
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import provar_talentos as pt
import provar_escolha as pe

p, v, mm, r, E, pr = pt.p, pt.v, pt.mm, pt.r, pt.E, pt.pr
sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import gerar_talentos as g  # noqa: E402

FICHA = {0x46: 5, 0x47: 0, 0x48: 5, 0x49: 0, **dict.fromkeys(range(0x4A, 0x52), 0), 0x52: 10, 0x53: 1, **dict.fromkeys(range(0x54, 0x59), 10), **dict.fromkeys(range(0x59, 0x64), 0)}
SALVA = ("SAVEVSDEATH", "SAVEVSWANDS", "SAVEVSPOLY", "SAVEVSBREATH", "SAVEVSSPELL")
BASE = {"MAXHITPOINTS": 400, "ARMORCLASS": 5, "ACMISSILEMOD": 0, "THAC0": 10, "NUMBEROFATTACKS": 1, "RESISTPOISON": 0, "TURNUNDEADLEVEL": 0, "MISSILETHAC0BONUS": 0, "THAC0BONUSRIGHT": 0, "THAC0BONUSLEFT": 0, "CRITICALHITBONUS": 0,
        **dict.fromkeys(SALVA, 10), **dict.fromkeys(("RESISTFIRE", "RESISTCOLD", "RESISTELECTRICITY", "RESISTACID", "RESISTMAGICFIRE", "RESISTMAGICCOLD"), 0)}
# talento: {numero da ficha: quanto muda}. Salvamento e TAC0 menores sao melhores
MUDA = {0: {"RESISTCOLD": 25, "RESISTMAGICCOLD": 25}, 2: {"RESISTACID": 25}, 7: {"SAVEVSSPELL": -1}, 13: {"ACMISSILEMOD": -1}, 15: {"SAVEVSSPELL": -1}, 16: {"ARMORCLASS": -1}, 26: {"SAVEVSDEATH": -2},
        29: {"THAC0": -1, **dict.fromkeys(SALVA, -1)}, 30: {"CRITICALHITBONUS": 1}, 33: {"TURNUNDEADLEVEL": 2}, 34: {"SAVEVSSPELL": -2}, 35: {"SAVEVSBREATH": -2}, 37: dict.fromkeys(SALVA, -1),
        1: {"THAC0BONUSLEFT": 4}, 48: {"MISSILETHAC0BONUS": 4}, 70: {"THAC0BONUSRIGHT": 2, "THAC0BONUSLEFT": 2}, 71: {"THAC0": -3}, 49: {"NUMBEROFATTACKS": 1, "MISSILETHAC0BONUS": -2}, 50: {"RESISTPOISON": 20}, 51: {"RESISTELECTRICITY": 25}, 59: {"SAVEVSBREATH": -1, "RESISTPOISON": 10}, 65: {"RESISTFIRE": 25, "RESISTMAGICFIRE": 25},
        69: {"MAXHITPOINTS": 9}}
GRAUS = {69: (1, 2, 3)}  # magias dadas em seguida; os outros, duas vezes o grau 1
FERIDO = {29: (150, 400)}
ARCO = [(pt.ARMA1, "BOW01"), (13, "AROW01")]  # 13 = primeira aljava
NA_MAO = {48: ARCO, 49: ARCO, 1: [(pt.ARMA1, pt.ESPADA), (2, pt.ESPADA)], 70: [(pt.ARMA1, pt.ESPADA), (2, pt.ESPADA)], 71: [(pt.ARMA1, pt.ADAGA)]}  # lugar 2 = mao do escudo
ATRIBUTO = {71: {0x238: 10, 0x239: 0, 0x23C: 19}}  # Forca 10 (0), Destreza 19 (+3)
DO_ROTEIRO = sorted({n for n, *_ in g.ROTEIRO.values()})
# (rotulo, talento ou None, marca no alvo, espera, efeitos do autor, ficha do alvo)
PUNHAL, CRITICO = (303, 0, 1), (301, 20, 0)
GOLPES = [("Golpe Arterial", 5, "UVQ05X", True, PUNHAL, {}), ("Golpe Arterial em morto-vivo", 5, "UVQ05X", False, PUNHAL, {0x271: 4}), ("Golpe Incapacitante", 11, "UVQ11X", True, PUNHAL, {}),
          ("Cortar Tendao", 27, "UVQ27X", True, PUNHAL, {}), ("Golpe Sujo", 14, "UVQ14X", True, CRITICO, {}), ("Golpe Sujo em morto-vivo", 14, "UVQ14X", False, CRITICO, {0x271: 4}),
          ("controle: ladrao sem talento", None, "UVQ05X", False, PUNHAL, {})]
VEZES = 3


def pessoas():
    """[(nome, talento ou None)] do caso ficha: os talentos todos e o controle"""
    return [(f"uvqa{n:02d}", n) for n in g.TALENTOS] + [("uvqa99", None)]


def medidas():
    """[(global, pessoa, atributo, valor esperado)]"""
    out = []
    for nome, n in pessoas():
        for s, d in ({s: 0 for s in BASE} if n is None else MUDA.get(n, {})).items():
            out.append((f"UVQM{len(out):03d}", nome, s, BASE[s] + d))
    return out


def roteiro():
    """um bloco por valor possivel: o global recebe o valor lido + 1000 (0 = nenhum bloco serviu)"""
    return "".join(f"""IF
  Global("{gl}","GLOBAL",0)
  GlobalGT("UVQPRON","GLOBAL",0)
  CheckStat("{nome}",{x},{s})
THEN
  RESPONSE #100
    SetGlobal("{gl}","GLOBAL",{x + 1000})
    Continue()
END
""" for gl, nome, s, quer in medidas() for x in range(min(quer, BASE[s]) - (14 if s == "MAXHITPOINTS" else 5), max(quer, BASE[s]) + (15 if s in ("MAXHITPOINTS", "TURNUNDEADLEVEL") else 6))) + g.roteiro([f"uvqa{n:02d}" for n in DO_ROTEIRO], na_equipe=False)


def compilar(copia):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        (Path(pasta) / "uvqler.baf").write_text(roteiro())
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{pasta}/w.log", "--out", pasta, f"{pasta}/uvqler.baf"], cwd=copia, capture_output=True, text=True, timeout=110)
        feito = Path(pasta) / "uvqler.bcs"
        if not feito.is_file():
            sys.exit("o leitor nao compilou:\n" + s.stdout[-600:])
        return feito.read_bytes()


def lutas():
    return [(f"uvqg{i:02d}a", f"uvqg{i:02d}b", z) for i, z in enumerate(z for z in GOLPES for _ in range(VEZES))]


def gente(caso, molde):
    """({arquivo: bytes}, [criar])"""
    cria = lambda n, x, y: E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))')  # noqa: E731
    if caso == "ficha":
        arq = {f"{n}.cre": pt.bicho(molde, n, ficha=FICHA | ATRIBUTO.get(t, {}), itens=NA_MAO.get(t, ()), lado=28 if t == 48 else 128, vida=FERIDO.get(t, (400, 400))) for n, t in pessoas()}
        arq["uvqinim.cre"] = pt.bicho(molde, "uvqinim", pt.IMORTAL, lado=255)  # o inimigo encostado do Tiro Preciso
        arq["uvqleit.cre"] = pt.bicho(molde, "uvqleit", ficha=dict(zip(range(0x248, 0x24E), b"UVQLER")))
        lugar = {n[:-4]: (700 + 50 * (i % 12), 420 + 60 * (i // 12)) for i, n in enumerate(arq)}
        lugar["uvqa48"], lugar["uvqinim"] = (1000, 760), (1040, 760)
        return arq, [cria(n, *z) for n, z in lugar.items()]
    arq, faz = {}, []
    for i, (a, b, (_, _, _, _, extra, ficha)) in enumerate(lutas()):
        arq[a + ".cre"] = pt.bicho(molde, a, [*pt.ACERTA, extra], pt.LADRAO, [(pt.ARMA1, pt.ADAGA)])
        arq[b + ".cre"] = pt.bicho(molde, b, pt.IMORTAL, {**dict.fromkeys(range(0x54, 0x59), 40), **ficha})
        x, y = 880 + 150 * (i % 4), 480 + 60 * (i // 4)
        faz += [cria(a, x, y), cria(b, x + 34, y)]
    return arq, faz


def fases(caso, cria):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    quem = [(n, t) for n, t in pessoas() if t is not None] if caso == "ficha" else [(a, z[1]) for a, _, z in lutas() if z[1] is not None]
    da = [E(f'ActionOverride("{n}",ApplySpellRES("{g.nome(t, k)}",Myself))') for n, t in quem for k in GRAUS.get(t, (1, 1))]
    out = [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), *junto(da, 300), (9000, "uvLog('dados')")]
    if caso == "ficha":
        out += [(500, E('SetGlobal("UVQPRON","GLOBAL",1)')), (8000, "uvLog('lidos')")]
    else:
        out += junto([E(f'ActionOverride("{a}",Attack("{b}"))') for a, b, _ in lutas()], 250) + [(20000, "uvLog('bateram')")]
    return out + [(3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def escolhas(f):
    """{variavel: valor} dos efeitos 187 na ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return {v.c.txt(f[z + 0xA0:z + 0xC0]).upper(): struct.unpack_from("<i", f, z + 0x14)[0] for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] == 187}


def vivos(f):
    """os feiticos que deixaram algum efeito na ficha, fora a propria pergunta de imunidade"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return {v.c.txt(f[z + 0x8C:z + 0x94]).upper() for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] not in (321, 324)}


def julgar(caso, pasta):
    ss = pr.dos_saves(pasta)
    if len(ss) != 1:
        yield None, f"{caso}: {len(ss)} saves de 1"
        return
    if caso == "golpes":
        for a, b, (rotulo, t, marca, espera, *_) in lutas():
            fa, fb = ss[0].get(a), ss[0].get(b)
            if fa is None or fb is None or struct.unpack_from("<h", fb, 0x24)[0] >= 400:
                yield None, f"{rotulo}: nenhum golpe acertou"
                continue
            tem = marca in vivos(fb)
            yield tem == espera, f"{rotulo}: o alvo {'levou' if tem else 'nao levou'} {marca}"
            if t is not None and escolhas(fa).get(f"UVQ{t:02d}") != 1:
                yield False, f"{rotulo}: a escolha nao ficou na ficha: {escolhas(fa)}"
        return
    gl = pe.globais(pe.ultimo(pasta / "s0"))
    solto = {s: gl[n] - 1000 for n, q, s, _ in medidas() if q == "uvqa99" and gl.get(n)}  # o motor soma o dele (expulsar: pelo nivel); vale a diferenca para o controle
    for nome, quem, s, quer in medidas():
        t, lido = int(quem[-2:]), gl.get(nome, 0)
        diz = f"{'controle' if t == 99 else g.TALENTOS[t][0]}: {s} de {BASE[s]} para {lido - 1000 if lido else '?'}, esperado {quer}"
        if t != 99 and s in solto:
            quer += solto[s] - BASE[s]
            diz = f"{g.TALENTOS[t][0]}: {s} de {solto[s]} para {lido - 1000 if lido else '?'}, esperado {quer}"
        yield (None if not lido else t == 99 or lido - 1000 == quer), diz
    for quem, t in pessoas():
        f = ss[0].get(quem)
        if t is not None:
            grau = GRAUS.get(t, (1,))[-1]
            yield (None if f is None else escolhas(f) == {f"UVQ{t:02d}": grau}), f"{g.TALENTOS[t][0]}: escolha na ficha {escolhas(f) if f else '?'}, esperado grau {grau}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="ficha,golpes")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    casos = o.casos.split(",")
    if not o.so_comparar:
        over = o.copia / "override"
        if [f.name for f in over.iterdir() if f.name.lower().startswith("uvq")]:
            sys.exit("a copia ja tem arquivo UVQ*: tirar antes")
        molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
        feito = {c: gente(c, molde) for c in casos}
        arq = {**g.arquivos(), "uvqler.bcs": compilar(o.copia), **{n: b for a, _ in feito.values() for n, b in a.items()}}
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for c, z in p.rodar(o.copia, o.destino, {c: fases(c, cria) for c, (_, cria) in feito.items()}, {c: "log:UVREF.dados foto:meio log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim" for c in casos}, base=base, juntos=1).items():
                print(*(f"{c}: {'QUEDA DO JOGO: ' if 'o jogo morreu' in y else ''}{y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
    js = [z for c in casos for z in julgar(c, o.destino / c)]
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'OUTRA COISA':11} {z}" for ok, z in js), sep="\n")
    conta = [sum(ok is z for ok, _ in js) for z in (True, False, None)]
    print(f"{conta[0]} como o texto, {conta[1]} diferentes, {conta[2]} sem prova")
    return 2 if conta[2] else int(bool(conta[1]))


if __name__ == "__main__":
    sys.exit(main())
