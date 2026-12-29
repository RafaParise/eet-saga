#!/usr/bin/env python3
"""provar_invocados.py - P336, componente 2290, em partida: Elementais do Ar e da Agua e Djinn que a equipe invoca, no lugar aberto (BG5600). Quatro saves.

  andou   quatro elementais correm a mesma reta: o do Ar da equipe (12 e 16 Dados) anda o dobro da Terra; o de sempre, nao mais que ela
  luta    Ar (5 ataques, para juntar golpes): o alvo perde do golpe, quem esta perto perde do redemoinho, o de 2o nivel morre; aliado, neutro e quem esta longe nao perdem nada.
          A chance parece sair uma vez por rodada, e nao por golpe: com 5 golpes, a soma varia muito (44 a 112 em seis partidas).
          Outro Ar com o golpe em zero e o vento em todo golpe: o alvo quase nada perde, o vizinho sim: o redemoinho nao pega o alvo do golpe. Agua do mesmo jeito: quem falha perde vida e fica preso; quem passa, nada
  acabou  Djinn: um turno de redemoinho (2d6 por rodada) em quem esta perto; o de 1o nivel que falha morre, o que passa vive
  fim     o Djinn nao faz outro; e as magias: a equipe invoca os novos, o inimigo os de sempre
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_invocados.py COPIA DESTINO [--so-comparar]     ~2,5 min (o redemoinho dura 1); COPIA ja com o 2290
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import lugar_aberto as la  # noqa: E402
import provar_detectar as d  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, VIDA, CHAO, AREA = q.E, 3000, 960, "bg5600.are"
EQUIPE, ALIADO, NEUTRO, INIMIGO = 2, 4, 128, 255
# corredor: (criatura, y)
CORRE = {"uvqv0": ("elairsu2", 230), "uvqv1": ("uvair2", 290), "uvqt1": ("elearsu2", 440), "uvqv2": ("uvair3", 500)}  # a vista da equipe: no escuro ninguem saiu do lugar
# quem luta: (criatura, arma no lugar da dela, ataques, x, y, alvo)
LUTA = {"uvqa1": ("uvair2", None, 5, 200, 250, "uvqe1"), "uvqa2": ("uvair2", "uvqgar", 5, 900, 150, "uvqz1"), "uvqw1": ("uvagu2", "uvqgag", 5, 900, 500, "uvqk1"), "uvqw2": ("uvagu2", "uvqgag", 5, 1100, 500, "uvqk2"),
        "uvqj": ("uvdjin1", None, 1, 500, 800, None)}
# quem apanha: (lado, nivel, passa na salvaguarda?, x, y)
APANHA = {"uvqe1": (INIMIGO, 9, False, 235, 250), "uvqe2": (INIMIGO, 9, False, 300, 300), "uvqe3": (INIMIGO, 9, False, 180, 330), "uvqe4": (INIMIGO, 9, False, 60, 560), "uvqf": (INIMIGO, 2, True, 290, 205),
          "uvqg": (ALIADO, 9, False, 255, 175), "uvqn": (NEUTRO, 9, False, 165, 180), "uvqz1": (INIMIGO, 9, False, 935, 150), "uvqz2": (INIMIGO, 9, False, 985, 200), "uvqk1": (INIMIGO, 9, False, 935, 500),
          "uvqk2": (INIMIGO, 9, True, 1135, 500), "uvqd1": (INIMIGO, 9, False, 585, 800), "uvqd2": (INIMIGO, 1, False, 540, 850), "uvqd3": (INIMIGO, 1, True, 450, 850), "uvqd4": (INIMIGO, 9, False, 1000, 850)}
MAGAS = {"uvqm1": (EQUIPE, "spwi621", 1080, 60), "uvqm2": (EQUIPE, "spwi633", 1080, 130), "uvqm3": (EQUIPE, "spwi718", 1080, 200), "uvqh1": (INIMIGO, "spwi621", 60, 60), "uvqh2": (INIMIGO, "spwi633", 60, 100),
         "uvqh3": (INIMIGO, "spwi718", 60, 140)}
SAVES = ("andou", "luta", "acabou", "fim")


def boneco(l, nome, de, arma, ataques):
    """a criatura do componente, sem roteiro, do lado da equipe, que acerta sempre"""
    b = bytearray(l.ler(de, "cre"))
    struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
    b[0x52], b[0x53], b[0x270] = 256 - 20, ataques, ALIADO
    b[0x248:0x270] = bytes(40)
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    if arma:
        b[0x238] = 10  # sem o bonus da Forca, o golpe de dado zero da zero
        i, n = struct.unpack_from("<II", b, 0x2BC)
        k, = (k for k in range(i, i + 20 * n, 20) if b[k:k + 8].split(b"\0")[0].lower() in (b"uvargol", b"uvaggol"))
        b[k:k + 8] = arma.encode().ljust(8, b"\0")
    return bytes(b)


def montar(l, molde):
    arq = {f"{n}.cre": boneco(l, n, de, None, 1) for n, (de, _) in CORRE.items()} | {f"{n}.cre": boneco(l, n, de, arma, k) for n, (de, arma, k, *_) in LUTA.items()}
    for n, de in (("uvqgar", "uvargol"), ("uvqgag", "uvaggol")):
        b = bytearray(l.ler(de, "itm"))
        h, f = struct.unpack_from("<I", b, 0x64)[0], struct.unpack_from("<I", b, 0x6A)[0]
        b[h + 0x18] = 0
        quantos, i = struct.unpack_from("<HH", b, h + 0x1E)
        for z in range(f + 48 * i, f + 48 * (i + quantos), 48):
            b[z + 18], b[z + 19] = 100, 0  # todo golpe: a chance se confere no arquivo; aqui, o que acontece quando sai
        arq[f"{n}.itm"] = bytes(b)
    for n, (lado, nivel, passa, *_) in APANHA.items():
        b = bytearray(q.bicho(molde, n, {0x270: lado, 0x234: nivel, 0x273: 2}))
        struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
        b[0x54:0x59] = bytes([0 if passa else 40] * 5)
        arq[f"{n}.cre"] = bytes(b)
    return arq | {f"{n}.cre": bytes(q.bicho(molde, n, {0x270: lado, 0x234: 14, 0x273: 1})) for n, (lado, *_) in MAGAS.items()}


def fases():
    nasce = lambda lugares: " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))') for n, (x, y) in lugares.items())  # noqa: E731
    manda = lambda n, acao: E(f'ActionOverride("{n}",{acao})')  # noqa: E731
    s = E("SaveGame(1)")
    return [*la.fases(nasce({n: (CHAO, y) for n, (_, y) in CORRE.items()})), (1500, " ".join(manda(n, f"MoveToPoint([200.{y}])") for n, (_, y) in CORRE.items())), (300, "uvLog('corre')"), (2000, s),
            (500, " ".join(manda(n, "DestroySelf()") for n in CORRE)), (1500, nasce({n: x[3:5] for n, x in APANHA.items()} | {n: x[2:] for n, x in MAGAS.items()})), (1000, nasce({n: x[3:5] for n, x in LUTA.items()})),
            (12000, " ".join(manda(n, f'AttackReevaluate("{x[5]}",3000)') for n, x in LUTA.items() if x[5])), (13000, "uvLog('meio')"), (3000, s),
            (10000, " ".join(manda(n, "DestroySelf()") for n, x in LUTA.items() if x[5])), (13000, "uvLog('gira')"), (13000, "uvLog('gira')"), (3000, s), (13000, "uvLog('depois')"),
            (2500, " ".join(manda(n, f'ReallyForceSpellRES("{m}",Myself)') for n, (_, m, *_) in MAGAS.items())), (4000, "uvLog('chamou')"),
            (2500, s), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def gente(save):
    """{nome ou recurso: (x, y, ficha)} e a lista de quem nao tem nome uvq, de todas as areas do save"""
    nomes, outros = {}, []
    for a, ar in q.r.pi.area(next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes()).items():
        if a.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", ar, 0x54)
            for z in range(o, o + 272 * n, 272):
                k, t = struct.unpack_from("<II", ar, z + 0x88)
                f = ar[k:k + t]
                nome = q.v.c.txt(f[0x280:0x2A0]).lower()
                (nomes.__setitem__(nome, (*struct.unpack_from("<HH", ar, z + 0x20), f)) if nome.startswith("uvq") else outros.append(f))
    return nomes, outros


def ler(pasta):
    out = {struct.unpack_from("<I", q.v.gam_de(s).read_bytes(), 8)[0]: s for s in Path(pasta).glob("s0/000000001-*")}
    return [gente(out[t]) for t in sorted(out)]


def tipo(f):
    """que invocado e este, pela arma e pelo disparo do Djinn"""
    i, n = struct.unpack_from("<II", f, 0x2BC)
    itens = {f[k:k + 8].split(b"\0")[0].lower().decode() for k in range(i, i + 20 * n, 20)}
    if "dw#djinn" in itens:
        return "djinn novo" if d.efeitos(f, 232) or d.efeitos(f, 206) and d.marcado(f, "uvredds") else "djinn"
    return "ar novo" if "uvargol" in itens else "agua nova" if "uvaggol" in itens else "de sempre" if "b1-20m4" in itens else None


def julgar(saves):
    """[(certo?, texto)]"""
    out = []
    (andou, _), (luta, _), (acabou, _), (fim, outros) = saves
    anda = {n: CHAO - andou[n][0] for n in CORRE if n in andou}
    terra = anda.get("uvqt1") or 0
    for n, (de, ate) in {"uvqv0": (0.5, 1.05), "uvqv1": (1.8, 2.2), "uvqv2": (1.8, 2.2)}.items():
        r = anda[n] / terra if terra > 60 and n in anda else None
        out.append((None if r is None else de <= r <= ate, f"andou: {CORRE[n][0]} fez {anda.get(n)} pontos e a Terra {terra}: {r and round(r, 2)} vez; a regra da de {de} a {ate}"))
    perdeu = lambda quem, n: VIDA - struct.unpack_from("<H", quem[n][2], 0x24)[0] if n in quem else None  # noqa: E731
    p = {n: perdeu(luta, n) for n in APANHA}

    def diz(teste, texto, *ns):
        out.append((None if any(p[n] is None for n in ns) else bool(teste(*(p[n] for n in ns))), f"{texto}: {[(n, p[n]) for n in ns]}"))
    venta = p["uvqe2"] or p["uvqe3"]
    diz(lambda a, b, e: a >= 150 and all(2 <= x <= 0.75 * a for x in (b, e)), "luta: o alvo do Ar perde do golpe, e os dois vizinhos do redemoinho" + ("" if venta else " (nenhum saiu)"), "uvqe1", "uvqe2", "uvqe3")
    if venta == 0:  # 5 rodadas sem o 50%: 3 em 100
        out[-1] = (None, out[-1][1])
    for n in ("uvqe4", "uvqg", "uvqn", "uvqk2"):
        diz(lambda a: a == 0, {"uvqe4": "luta: longe do redemoinho", "uvqg": "luta: aliado dentro dele", "uvqn": "luta: neutro dentro dele", "uvqk2": "luta: quem passa contra a Agua"}[n] + " nao perde nada", n)
    feridos = {n: perdeu(luta, n) for n in LUTA}
    out.append((None if None in feridos.values() else not any(feridos.values()), f"luta: os da equipe nao se ferem com o proprio poder: {feridos}"))
    morto = lambda quem, n: None if n not in quem else perdeu(quem, n) == VIDA  # noqa: E731  (o corpo fica no save, com vida zero)
    out.append((morto(luta, "uvqf"), f"luta: o de 2o nivel no redemoinho morreu? {morto(luta, 'uvqf')}; a regra e morrer"))
    diz(lambda a, b: b >= 90 and a == 0, "luta: com o golpe em zero, o alvo fica fora do redemoinho e o vizinho nao", "uvqz1", "uvqz2")
    diz(lambda a: a >= 75, "luta: quem falha contra a Agua perde vida a mais", "uvqk1")
    for n, quer in (("uvqk1", True), ("uvqk2", False)):
        tem = [bool(d.efeitos(luta[n][2], op)) for op in (126, 278, 0)] if n in luta else None
        out.append((tem and tem == [quer] * 3, f"luta: {n} preso, com menos acerto e menos armadura = {tem}; a regra da {quer}"))
    a, z = perdeu(acabou, "uvqd1"), perdeu(fim, "uvqd1")
    out.append((None if a is None else 40 <= a <= 110, f"acabou: o Djinn tirou {a} de quem esta perto; dez rodadas de 2d6 dao 70"))
    out.append((None if a is None or z is None else a == z, f"fim: depois do turno, de {a} para {z}: nao ha outro redemoinho"))
    fraco = [morto(acabou, n) for n in ("uvqd2", "uvqd3")]
    out.append((None if None in fraco else fraco == [True, False], f"acabou: de 1o nivel, o que falha morreu? {fraco[0]}; o que passa? {fraco[1]}; a regra e so o primeiro"))
    b = perdeu(acabou, "uvqd4")
    out.append((None if b is None else b == 0, f"acabou: longe do Djinn perdeu {b}"))
    ha = sorted((f[0x270] < 31, tipo(f)) for f in outros if tipo(f))
    quer = sorted([(True, "ar novo"), (True, "agua nova"), (True, "djinn novo"), (False, "de sempre"), (False, "de sempre"), (False, "djinn")])
    out.append((None if not ha else ha == quer, f"fim: invocados (da equipe?, qual) = {ha}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        l = Leitor(a.copia)
        if fs := c.invocados(l):
            print(f"a copia nao tem os invocados do 2290: {fs[0]}")
            return 2
        if not la.conferir(l):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        arq = montar(l, q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
        ha = {x.name.lower() for x in over.iterdir()}
        ha -= {AREA}  # guardada e devolvida
        are = bytearray(l.ler("bg5600", "are"))
        are[0x14] &= 0xFE  # a area aberta proibe salvar: liberada so durante a prova
        velha = next((x for x in over.iterdir() if x.name.lower() == AREA), None)
        era = velha and velha.read_bytes()
        if ruim := [n for n in arq if n.lower() in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            (velha or over / AREA).write_bytes(are)
            vigia = la.VAZIA + " log:UVREF.corre foto:corre log:UVREF.meio foto:luta log:UVREF.gira foto:gira log:UVREF.gira log:UVREF.depois log:UVREF.salvo[.] foto:invocados saves:s0,0 log:UVREF.fim"
            for y in q.p.rodar(a.copia, a.destino, {"inv": fases()}, {"inv": vigia}, base=base, juntos=1)["inv"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
            velha.write_bytes(era) if velha else (over / AREA).unlink(missing_ok=True)
    ss = ler(a.destino / "inv")
    if len(ss) != len(SAVES):
        print(f"SEM PROVA: {len(ss)} saves de {len(SAVES)}")
        return 2
    fim = julgar(ss)
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
