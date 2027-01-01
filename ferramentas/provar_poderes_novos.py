#!/usr/bin/env python3
"""provar_poderes_novos.py - P341 e P200, numa COPIA com o componente 2190: os poderes que entraram em 30/12/2026, em partida e lidos no save.

  luta     Destruicao Divina: um uso soma os dados em UM golpe que acerta e acaba (2d8 no nivel 2, 4d8 no 17; usada duas vezes antes de bater, segue um golpe so)
           Marca do Cacador: 1d6 em todo golpe e em todo tiro; 1 turno no nivel 1, 1 hora do 2 em diante; usada de novo nao soma duas vezes
           O alvo e imune ao dano da arma: toda vida que ele perde veio do poder. A arma conta os proprios acertos numa variavel. Controle: quem nao usou poder nenhum tira zero
  equipe   Postura do Anao defensor: armadura 2 em todo nivel e a mesma resistencia a dano fisico de antes dela (3% no 12, 9% no 14, 15% no 17), na ficha da tela e no save, igual depois de gravar e carregar
           O Anao de nivel 8 sobe do 1 ao 8 pela tela: a ficha pronta no nivel nao recebe do jogo os 5% da classe, e a comparacao seria de zero com zero
           Discipulo de dragao que so escolhe a cor depois do nivel, pelos dois caminhos (entra na equipe ja no 15; sobe do 1 ao 15 pela tela): sopro, garras e afinidade da cor, uma vez so, iguais depois de carregar
Uso: python3 ferramentas/provar_poderes_novos.py COPIA DESTINO [--caso luta,equipe] [--por] [--so-comparar]     (~2 min por caso)
  --por: a copia ainda nao tem os poderes de 30/12: os feiticos feitos agora por classes_do_livro.py entram so durante a prova, com os que a cor do discipulo chama
Saida 0 = tudo como o livro; 1 = diferente; 2 = falta prova.
"""
import argparse
import collections
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import comparar_personagem as c  # noqa: E402
import lugar_aberto as la  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_do_livro as dl  # noqa: E402
import provar_equilibrio as eq  # noqa: E402
import provar_recrutas_do_livro as rl  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
import saves_rapidos as sr  # noqa: E402

q, pi, E, VIDA = dl.q, dl.pi, dl.E, dl.VIDA
PALADINO, PATRULHEIRO, GUERREIRO, FEITICEIRO = 6, 12, 2, 19
CASTIGO, MARCA, POSTURA = ("PALADIN", "Destruição Divina"), ("RANGER", "Marca do Caçador"), ("DWARVEN_DEFENDER", "Postura Defensiva")
# quem bate: (classe, nivel, poder, quantas vezes o usa, arco?, x e y do alvo)
LUTA = {"n0": (GUERREIRO, 17, None, 0, False, 130, 200), "d2": (PALADINO, 2, CASTIGO, 1, False, 400, 200), "d17": (PALADINO, 17, CASTIGO, 1, False, 830, 200), "dd": (PALADINO, 2, CASTIGO, 2, False, 1090, 200),
        "m1": (PATRULHEIRO, 1, MARCA, 1, False, 130, 560), "m2": (PATRULHEIRO, 2, MARCA, 2, False, 400, 560), "t2": (PATRULHEIRO, 2, MARCA, 1, True, 1090, 560), "nt": (GUERREIRO, 17, None, 0, True, 700, 560)}
DADOS = {"d2": (2, 16), "d17": (4, 32), "dd": (2, 16)}  # de um golpe so
DURA = {"m1": 60, "m2": 300, "t2": 300}
MINIMO = 12  # acertos ate o ultimo save: com poucos, "um golpe so" e "somou duas vezes" nao se distinguem (o arco da 18, a maca 36)
ANOES = {"UVT0": (1, 2), "UVT1": (17, 2)}   # pessoa: (nivel, armadura da postura)
NIVEL, COR = 15, "uvds01a"
DISCIPULOS = {"UVT2": "entrou na equipe no nivel 15", "UVT3": "subiu do 1 ao 15 pela tela"}
SOBE = {"UVT1": (2, "FIGHTER", 17), "UVT3": (4, "SORCERER", NIVEL)}   # pessoa: (lugar na equipe, linha do xplevel, ate que nivel sobe pela tela)
CORTE = {86: "cortante", 87: "esmagamento", 88: "perfuracao", 89: "projetil"}
RAPIDA = "000000001-(Abdel)-Gravação-Rápida"


def var(n):
    return f"UVK{n}".upper()


def arma(b, n):
    """a arma sem dano, que soma 1 na variavel de `n` a cada golpe que acerta"""
    b = bytearray(b)
    h, quantas, e = struct.unpack_from("<IHI", b, 0x64)
    assert quantas >= 1 and e + 48 * struct.unpack_from("<H", b, h + 0x20)[0] <= len(b)
    b[h + 0x16] = b[h + 0x18] = 0
    j = struct.unpack_from("<H", b, h + 0x20)[0]
    k = struct.unpack_from("<H", b, h + 0x1E)[0]
    efs = bytes(b[e + 48 * j:e + 48 * (j + k)]) + struct.pack("<HBBiIBBIBB8sIIiII", 265, 2, 0, 1, 1, 1, 0, 0, 100, 0, var(n).encode(), 0, 0, 0, 0, 0)
    todos = bytes(b[e:])
    struct.pack_into("<HH", b, h + 0x1E, k + 1, len(todos) // 48)
    return bytes(b[:e]) + todos + efs


def bicho(molde, nome, ficha, itens=(), efs=()):
    """q.bicho com varios itens: [(recurso, vaga, quantos)]; a arma da 1a vaga na mao"""
    b = bytearray(q.bicho(molde, nome, ficha, efs=efs))
    struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
    vagas = struct.unpack_from("<I", b, 0x2B8)[0]
    onde = len(b)
    for i, (r, vaga, quantos) in enumerate(itens):
        b += r.encode().ljust(8, b"\0") + struct.pack("<HHHHI", 0, quantos, 0, 0, 1)
        struct.pack_into("<H", b, vagas + 2 * vaga, i)
    struct.pack_into("<II", b, 0x2BC, onde, len(itens))
    struct.pack_into("<HH", b, vagas + 76, 0, 0)
    return bytes(b)


def montar_luta(l, molde):
    arq = {}
    for n, (classe, nivel, _, _, arco, _, _) in LUTA.items():
        arq[f"uvqa{n}.cre"] = bicho(molde, f"uvqa{n}", {0x270: dl.MAU, 0x234: 20, 0x273: GUERREIRO, 0x61: 100, 0x63: 100}, efs=((185, 0, 2),))
        itens = [("bow01", 9, 0), (f"uvqi{n}", 13, 200)] if arco else [(f"uvqi{n}", 9, 0)]
        arq[f"uvqb{n}.cre"] = bicho(molde, f"uvqb{n}", {0x270: dl.AMIGO, 0x234: nivel, 0x273: classe, 0x52: 0xEC, 0x53: 3}, itens)
        arq[f"uvqi{n}.itm"] = arma(l.ler("arow01" if arco else "staf01", "itm"), n)
    assert all(len(n) <= 12 for n in arq), "nome com mais de 8 letras derruba o jogo"
    return arq


def fases_luta(feitico):
    s = E("SaveGame(1)")
    nasce = [E(f'ActionOverride(Player1,CreateCreature("uvqa{n}",[{x}.{y}],0))') + " " + E(f'ActionOverride(Player1,CreateCreature("uvqb{n}",[{x - (190 if arco else 45)}.{y}],0))') for n, (_, _, _, _, arco, x, y) in LUTA.items()]
    usa = [E(f'ActionOverride("uvqb{n}",ReallyForceSpellRES("{feitico[pod]}",Myself))') for n, (_, _, pod, vezes, *_) in LUTA.items() for _ in range(vezes)]
    bate = [(E(f'ActionOverride("uvqb{n}",EquipRanged())') + " " if arco else "") + E(f'ActionOverride("uvqb{n}",Attack("uvqa{n}"))') for n, (_, _, _, _, arco, _, _) in LUTA.items()]
    anda = lambda k: [(12000, f"uvLog('bate{k}')")]  # noqa: E731
    return [*la.fases(" ".join(nasce)), (4000, " ".join(usa)), (300, " ".join(bate)), *anda(0), (2500, s), *anda(1), (2500, s), *anda(2), *anda(3), *anda(4), (2500, s), *anda(5), (2500, s), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def globais(g):
    """{variavel: valor} do save"""
    o, n = struct.unpack_from("<II", g, 0x38)
    return {res(g[z:z + 32]).upper(): struct.unpack_from("<i", g, z + 0x28)[0] for z in range(o, o + 84 * n, 84)}


def ler_luta(pasta):
    """[{hora, acertos {n: x}, perdeu {n: x}, ganchos {n: [(248 ou 249, segundos que faltam)]}}] na ordem do relogio"""
    out = []
    for s in sr.da_partida(pasta):
        g = v.gam_de(s).read_bytes()
        hora, var_, gente = struct.unpack_from("<I", g, 8)[0], globais(g), {n: f for n, (_, _, f) in pi.gente(s)[0].items()}
        if not all(f"uvq{x}{n}" in gente for n in LUTA for x in "ab"):
            continue
        out.append({"hora": hora, "acertos": {n: var_.get(var(n), 0) for n in LUTA}, "perdeu": {n: VIDA - struct.unpack_from("<h", gente[f"uvqa{n}"], 0x24)[0] for n in LUTA},
                     "ganchos": {n: sorted((o, round(z - hora)) for o, z, r in dl.efeitos(gente[f"uvqb{n}"]) if o in (248, 249) and r.startswith("uv")) for n in LUTA}})
    return out


def julgar_luta(s):
    """[(certo?, texto)]"""
    if len(s) != 4:
        return [(None, f"luta: {len(s)} de 4 saves com todos em campo")]
    out = []
    for n, (_, nivel, pod, vezes, arco, *_) in LUTA.items():
        k, v_, g = [x["acertos"][n] for x in s], [x["perdeu"][n] for x in s], [x["ganchos"][n] for x in s]
        diz = f"{n}: {pod[1] if pod else 'sem poder'}, nivel {nivel}{', usada 2 vezes' if vezes == 2 else ''}{', com arco' if arco else ''}: acertos {k}, vida tirada {v_}"
        if k[0] < 1 or k[3] < MINIMO or k[3] <= k[2]:
            out.append((None, diz + ": acertou pouco para provar"))
        elif not pod:
            out.append((v_ == [0] * 4, diz + "; tem de ser zero"))
        elif pod == CASTIGO:
            a, b = DADOS[n]
            out.append((a <= v_[0] <= b and len(set(v_)) == 1 and not any(g), diz + f"; ganchos {g}; tem de ser um golpe de {a} a {b}, e o gancho acabar"))
        elif DURA[n] == 60:
            certo = k[0] <= v_[0] <= 6 * k[0] and v_[2] == v_[3] and [len(x) for x in g] == [2, 2, 0, 0] and all(0 < z <= 60 for x in g for _, z in x)
            out.append((certo, diz + f"; ganchos {g}; 1 a 6 por acerto durante 60 s, e nada depois"))
        else:
            certo = all(a <= b <= 6 * a for a, b in zip(k, v_)) and v_[3] > v_[2] and all([o for o, _ in x] == [248, 249] and all(120 < z <= 300 for _, z in x) for x in g)
            out.append((certo, diz + f"; ganchos {g}; 1 a 6 por acerto o tempo todo, um gancho de cada, 300 s"))
    return out


def equipe(l, base):
    g = v.gam_de(base).read_bytes()
    o, _ = struct.unpack_from("<II", g, 0x20)
    reg, eu = g[o:o + 352], can.equipe(base)[1]
    anao = lambda n: rl.pessoa(l, reg, eu, ("DWARVEN_DEFENDER", GUERREIRO, (n, 0), n, False))  # noqa: E731
    disc = lambda n: rl.pessoa(l, reg, eu, ("DRAGON_DISCIPLE", FEITICEIRO, (n, 0), n, False))  # noqa: E731

    def novo(x):  # sem experiencia: a da prova o leva ao nivel certo
        b = bytearray(x[1])
        struct.pack_into("<I", b, 0x18, 0)
        return x[0], bytes(b)
    return rl.pn.forte(v.montar(g, [novo(anao(1)) if x in SOBE else anao(n) for x, (n, _) in ANOES.items()] + [disc(NIVEL), novo(disc(1))]))


def experiencia(l):
    """{pessoa: a que a leva ao nivel do SOBE}"""
    linhas = {w[0]: w for w in map(str.split, l.ler("xplevel", "2da").decode("latin1").splitlines()) if w}
    return {x: int(linhas[classe][n]) + 1 for x, (_, classe, n) in SOBE.items()}


def fases_equipe(postura, xp):
    s, mundo = E("SaveGame(1)"), "e:SelectEngine(worldScreen)"
    ficha = lambda quando: [z for i, x in enumerate(ANOES, 1) for z in ((1000, f"uvVai({i})"), (900, f"uvFicha('{x}-{quando}')"))] + [(1500, mundo)]  # noqa: E731
    sobe = [z for x, (i, *_) in SOBE.items() for z in ((900, E(f'AddXPObject("{x}",{xp[x]})')), (1200, f"uvVai({i})"), (1500, f"uvLog('sobe {x} ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"), (600, "uvAnda()"), (1500, mundo))]
    usa = [E(f'ActionOverride("{x}",ReallyForceSpellRES("{postura}",Myself))') for x in ANOES] + [E(f'ActionOverride("{x}",ReallyForceSpellRES("{COR}",Myself))') for x in DISCIPULOS]
    return [(1500, "uvLog('comeca')"), (13000, "uvLog('entrou')"), *sobe, *ficha("antes"), (6000, " ".join(usa)), *ficha("com"), (6000, s), (12000, f"loadScreen:LoadGame('{RAPIDA}')"), *ficha("volta"), (6000, s), (500, "uvLog('fim')")]


def ler_fichas(log):
    """{(pessoa, quando): {campo: texto}} do que a tela da ficha mostrou"""
    out = collections.defaultdict(dict)
    for quem, quando, campo, x in re.findall(r"UVREF FICHA (UVT\d)-(\w+) (\w+) (.*)", log):
        out[quem, quando][campo] = x.strip()
    return dict(out)


def armadura(x):
    return int(re.match(r"-?\d+", x)[0])


def julgar_anoes(fs):
    out = []
    for quem, (nivel, bonus) in ANOES.items():
        f = [fs.get((quem, z)) for z in ("antes", "com", "volta")]
        if not all(x and "ca" in x and "resiste" in x for x in f):
            out.append((None, f"Anao nivel {nivel}: faltou ficha na tela"))
            continue
        ca = [armadura(x["ca"]) for x in f]
        out.append((ca[0] - ca[1] == bonus and ca[2] == ca[1], f"Anao nivel {nivel}: armadura {ca} (antes, na postura, recarregado); tem de melhorar {bonus} e ficar"))
        out.append((f[0]["resiste"] == f[1]["resiste"] == f[2]["resiste"], f"Anao nivel {nivel}: resistencias iguais nas tres; antes: {f[0]['resiste']}" + ("" if f[0]["resiste"] == f[1]["resiste"] == f[2]["resiste"] else f" | na postura: {f[1]['resiste']} | recarregado: {f[2]['resiste']}")))
    return out


def couro(nivel):
    return 15 if nivel >= 17 else 9 if nivel >= 14 else 3 if nivel >= 12 else 0


def julgar_corte(saves):
    """a resistencia a dano fisico gravada: 3% no 12, 9% no 14 e 15% no 17, dos quatro tipos, e nada da postura"""
    if len(saves) != 2:
        return [(None, f"Anao: {len(saves)} de 2 saves")]
    out = []
    for quem, (nivel, _) in ANOES.items():
        if not all(quem in s and s[quem][0x234] == nivel for s in saves):
            out.append((None, f"Anao nivel {nivel}: esta no nivel {[s[quem][0x234] if quem in s else None for s in saves]}"))
            continue
        lidas = [c.ler_cre(s[quem]) for s in saves]
        tem = [{CORTE[op]: sum(k[1] * n for k, n in (x["efeitos"] + x["passageiros"]).items() if k[0] == op) for op in CORTE} for x in lidas]  # a postura tem prazo: vem nos passageiros
        out.append((all(set(x.values()) == {couro(nivel)} for x in tem), f"Anao nivel {nivel}: resistencia no save, na postura e recarregado: {tem}; tem de ser {couro(nivel)} em cada"))
    return out


def chamados(b, op):
    """[(p1, p2, recurso)] dos efeitos `op` de um feitico"""
    return [(*struct.unpack_from("<iI", e, 4), res(e[20:28]).lower()) for e in cl.so_efeitos(b) if struct.unpack_from("<H", e)[0] == op]


def esperado(m, nivel):
    """{poder nato: usos} que a cor da ao discipulo ate este nivel: o sopro e as garras"""
    estado = next(p2 for _, p2, _ in chamados(m.spl[COR][0], 328))
    out = collections.Counter()
    for poder in ("Sopro", "Garras e mordida"):
        for n, porta in m.degraus["DRAGON_DISCIPLE", poder]:
            if n <= nivel:
                da = [r for p1, _, r in chamados(m.spl[porta][0], 326) if p1 == estado]
                out.update(r.upper() for x in da for _, _, r in chamados(m.spl[x][0], 171))
    return out


def julgar_discipulos(m, saves):
    """saves: [{pessoa: ficha}] antes e depois de carregar"""
    if len(saves) != 2:
        return [(None, f"discipulos: {len(saves)} de 2 saves")]
    out, quer = [], esperado(m, NIVEL)
    da_cor = {r.upper() for poder in ("Sopro", "Garras e mordida") for _, porta in m.degraus["DRAGON_DISCIPLE", poder] for _, _, x in chamados(m.spl[porta][0], 326) for _, _, r in chamados(m.spl[x][0], 171)}
    for quem, como in DISCIPULOS.items():
        if not all(quem in s for s in saves):
            out.append((None, f"discipulo que {como}: fora da equipe"))
            continue
        lidas = [c.ler_cre(s[quem]) for s in saves]
        if any(s[quem][0x234] != NIVEL for s in saves):
            out.append((None, f"discipulo que {como}: esta no nivel {saves[0][quem][0x234]}"))
            continue
        for quando, x in zip(("ao escolher a cor", "recarregado"), lidas):
            tem = collections.Counter({k.upper(): n for k, n in x["memo"].items() if k.upper() in da_cor})
            out.append((tem == quer, f"discipulo que {como}, {quando}: tem {dict(tem)}; a cor da {dict(quer)}"))
            afins = sum(n for (op, *_), n in x["efeitos"].items() if op == 332)
            out.append((afins == 1, f"discipulo que {como}, {quando}: {afins} afinidade elemental; tem de ser 1"))
    return out


def ler_equipe(pasta):
    """[{nome: ficha}] dos dois saves, na ordem em que foram gravados"""
    ss = sorted(Path(pasta).glob("s0/000000001-*Rápida*"), key=lambda x: (len(x.name), x.name))
    return [can.equipe(s)[0] for s in ss]


def alcance(m, raizes):
    """{arquivo: bytes} dos feiticos e .eff a que estes chegam"""
    fila, out = [r.lower() for r in raizes], {}
    while fila:
        n = fila.pop()
        if n in m.eff and f"{n}.eff" not in out:
            out[f"{n}.eff"] = m.eff[n]
            fila.append(res(m.eff[n][0x30:0x38]).lower())
        if n in m.spl and f"{n}.spl" not in out:
            out[f"{n}.spl"] = m.spl[n][0]
            fila += [res(e[20:28]).lower() for e in cl.so_efeitos(m.spl[n][0]) if struct.unpack_from("<H", e)[0] in (146, 171, 232, 248, 249, 272, 326)]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", default="luta,equipe")
    ap.add_argument("--por", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.so_comparar and (not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada"):
        ap.error("so em copia _prova-*, nunca na congelada")
    l = Leitor(a.copia)
    m = cl.montar(l)
    feitico = {k: m.titulos[k] for k in (CASTIGO, MARCA, POSTURA)}
    meus, da_cor = alcance(m, feitico.values()), alcance(m, [COR])
    difere = lambda f: [n for n, b in f.items() if (cl.so_efeitos(l.ler(*n.split("."))) != cl.so_efeitos(b) if n.endswith(".spl") and l.ler(*n.split(".")) else l.ler(*n.split(".")) != b)]  # noqa: E731
    linhas = []
    for caso in a.caso.split(","):
        if not a.so_comparar:
            fora = difere(meus)
            if fora and not a.por:
                print(f"SEM PROVA: a copia nao tem os poderes de 30/12 ({', '.join(fora[:6])}); instale o 2190 novo ou use --por")
                return 2
            over, base = a.copia / "override", a.destino / f"base-{caso}"
            arq = {n: meus[n] for n in fora}
            shutil.rmtree(base, ignore_errors=True)
            if caso == "luta":
                if not la.conferir(l):
                    sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
                shutil.copytree(p.BASE, base)
                gam = v.gam_de(base)
                gam.write_bytes(q.mm.forte(gam.read_bytes()))
                are = bytearray(l.ler("bg5600", "are"))
                are[0x14] &= 0xFE  # a area aberta proibe salvar: liberada so durante a prova
                arq |= {pi.AREA: bytes(are)} | montar_luta(l, q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
                fs, ganchos, ajuda = fases_luta(feitico), None, ""
                passos = la.VAZIA + " log:UVREF.bate0 foto:luta" + "".join(f" log:UVREF.bate{k}" for k in range(1, 6)) + " log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
            else:
                shutil.copytree(can.BASE, base)
                gente = equipe(l, base)
                v.gam_de(base).write_bytes(gente)
                if a.por:
                    novos = difere(da_cor)
                    arq |= {n: da_cor[n] for n in novos}
                    print("feiticos da cor postos so na prova:", ", ".join(novos) or "nenhum, a copia ja os tem")
                fs, ganchos = fases_equipe(feitico[POSTURA], experiencia(l)), {k: x for k, x in pc.GANCHOS.items() if "CHARGEN" in k}
                ajuda = pc.d.GASTA + pc.t.AJUDA + pc.AJUDA + eq.AJUDA
                passos = eq.passos(fs).replace(p.FIM, "saves:s0,0 foto:fim " + p.FIM)
            r = p.rodar(a.copia, a.destino, {caso: fs}, {caso: passos}, base=base, ganchos=ganchos, extra=ajuda, juntos=1, postos={over / n: b for n, b in arq.items()})
            print(*(x for x in r[caso] if x.startswith(("ERRO", "nao veio", "PRESA", "sobe"))), sep="\n")
        if caso == "luta":
            linhas += julgar_luta(ler_luta(a.destino / caso))
        else:
            log = a.destino / caso / "jogo.log"
            saves = ler_equipe(a.destino / caso)
            linhas += julgar_anoes(ler_fichas(log.read_text(errors="replace") if log.is_file() else "")) + julgar_corte(saves) + julgar_discipulos(m, saves)
    for certo, texto in linhas:
        print({True: "certo    ", False: "ERRADO   ", None: "SEM PROVA"}[certo], texto)
    print(f"{sum(x is True for x, _ in linhas)} de {len(linhas)}")
    return 1 if any(x is False for x, _ in linhas) else 2 if any(x is None for x, _ in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
