#!/usr/bin/env python3
"""provar_poderes_racas.py - P374, numa COPIA com o componente 2 do univo_aparencia: os nove poderes novos das racas em partida, lidos nos saves.

  dano    Ataque surpresa e Furia dos pequenos somam os dados em UM golpe que acerta (a arma nao fere: a vida perdida veio do poder), de perto e de arco; o goblin nao soma nem gasta em criatura pequena;
          Mandibula faminta fere 1d6 e da 2 pontos de vida no nivel 1 e 6 no 16; Frenesi da um ataque a mais
  corpo   Grito draconico: -5 de armadura so nos inimigos a ate 3 metros; o empurrao do minotauro (perto de 3 metros, menos em quem salva ou e enorme), com a arma e solto;
          o orc: o golpe mortal o deixa com 1 ponto uma vez, o segundo mata, e morte instantanea mata sempre
  equipe  usos no nivel 1, 3, 9 e 17 pelo roteiro; Forca da tropa para em +3 com cinco companheiros; o orc gasta o vigor e o descanso o devolve
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_poderes_racas.py COPIA DESTINO [--caso dano,corpo,equipe] [--so-comparar] [--por]     (~3 min, os tres juntos)
  --por: a copia ainda nao tem os poderes: entram so durante a prova, com o roteiro compilado agora (a copia ja tem de ter as racas de antes)
Saida 0 = tudo como a ficha; 1 = diferente; 2 = falta prova.
"""
import argparse
import math
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import enxuga_pacotes as ep  # noqa: E402
import gerar_racas as gr  # noqa: E402
import lugar_aberto as la  # noqa: E402
import poderes_racas as pr  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_poderes_novos as pn  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_volta as v  # noqa: E402
import ver_ficha_raca as ver  # noqa: E402
import saves_rapidos as sr  # noqa: E402

dl, q, pi, E, VIDA = pn.dl, pn.q, pn.pi, pn.E, pn.VIDA
SALVA = E("SaveGame(1)")
GUERREIRO = Path.home() / "Jogos/_saves-do-windows/Baldur's Gate - Enhanced Edition/save/1 - Capítulo 1 - Morte De Gorion/000000007-(Rafael Parise)-Prólogo Começo"
KOBOLD, GOBLIN, OGRO, GIGANTE, HUMANO, ORC = 112, 161, 113, 142, 1, 143
# dano: {letras: (nivel, poder, arco?, raca do alvo, x, y, (minimo, maximo) de vida perdida)}; quem bate fica 45 (190 de arco) a esquerda
BATE = {"b1": (1, "UVRPBUG", False, HUMANO, 130, 200, (2, 12)), "b2": (1, "UVRPBUG", True, HUMANO, 1090, 200, (2, 12)), "g1": (1, "UVRPGOB", False, OGRO, 400, 200, (1, 6)),
        "g2": (1, "UVRPGOB", False, KOBOLD, 670, 200, (0, 0)), "g3": (1, "UVRPGOB", True, HUMANO, 1090, 560, (1, 6)), "nt": (1, None, True, HUMANO, 1090, 380, (0, 0))}  # nt = controle: arco sem poder
MORDE = {"l1": (1, 130, 560, 2), "l2": (16, 400, 560, 6)}  # (nivel, x, y, vida que ele ganha)
# corpo: quem ouve o grito {nome: (lado, distancia, ouve?)}
GRITO = {"k1": (dl.MAU, 110, True), "k2": (dl.MAU, -130, True), "k3": (dl.MAU, 330, False), "k4": (dl.AMIGO, 60, False)}
# quem leva o empurrao: (raca, salva?, com a arma?, x, y, anda?)
EMPURRA = {"e1": (OGRO, False, False, 130, 180, True), "e2": (HUMANO, False, False, 420, 180, True), "e3": (HUMANO, True, False, 700, 180, False), "e4": (GIGANTE, False, False, 960, 180, False), "e5": (HUMANO, False, True, 250, 640, True)}
# em_aberto da ficha: empurrar toda rodada tira a reacao? {letras: (feitico que o minotauro usa antes, x, y)}: r1 com a Cabecada, r2 = controle com um cajado
REVIDA = {"r1": ("UVTCABS", 700, 700), "r2": (None, 1000, 700)}
ORCS = {"o1": ("uvqdan", 700), "o2": ("uvqmor", 820), "o3": ("spwi713", 940), "o4": ("uvqdan", 1060)}  # o4 = controle, sem o vigor
EQUIPE = [("hobgoblin", 1), ("orc", 1), ("pixie", 3), ("gnoll", 9), ("homem-lagarto", 17)]
XP = {1: 0, 3: 4000, 9: 250000, 17: 2250000}


def alvo(molde, nome, raca, lado, vida=VIDA, salva=False, preso=True):
    b = bytearray(pn.bicho(molde, nome, {0x270: lado, 0x234: 10, 0x273: 2, 0x272: raca}, efs=((185, 0, 2),) if preso else ()))
    struct.pack_into("<HH", b, 0x24, vida, vida)
    b[0x54:0x59] = bytes([0 if salva else 40] * 5)
    return bytes(b)


def montar_dano(l, molde):
    arq = {}
    for n, (nivel, _, arco, raca, *_) in BATE.items():
        arq[f"uvqa{n}.cre"] = alvo(molde, f"uvqa{n}", raca, dl.MAU)
        itens = [("bow01", 9, 0), (f"uvqi{n}", 13, 200)] if arco else [(f"uvqi{n}", 9, 0)]
        arq[f"uvqb{n}.cre"] = pn.bicho(molde, f"uvqb{n}", {0x270: dl.AMIGO, 0x234: nivel, 0x273: 2, 0x52: 0xEC, 0x53: 3}, itens)
        arq[f"uvqi{n}.itm"] = pn.arma(l.ler("arow01" if arco else "staf01", "itm"), n)
    for n, (nivel, *_) in MORDE.items():
        arq[f"uvqa{n}.cre"] = alvo(molde, f"uvqa{n}", HUMANO, dl.MAU)
        arq[f"uvqb{n}.cre"] = pn.bicho(molde, f"uvqb{n}", {0x270: dl.AMIGO, 0x234: nivel, 0x273: 2})
    arq["uvqbgn.cre"] = pn.bicho(molde, "uvqbgn", {0x270: dl.AMIGO, 0x234: 1, 0x273: 2})
    return arq


def estado_do_vigor(l):
    """o numero que a instalacao deu ao estado"""
    return next(int(x.split()[0], 0) for x in l.ler("splstate", "ids").decode("latin1").splitlines() if x.split()[1:] == [pr.ESTADO["vigor"]])


def poe(n, x, y):
    return E(f'ActionOverride(Player1,CreateCreature("uvq{n}",[{round(x)}.{round(y)}],0))')


def usa(n, feitico, em="Myself"):
    return E(f'ActionOverride("uvq{n}",ReallyForceSpellRES("{feitico}",{em}))')


def aplica(n, feitico, em="Myself"):
    return E(f'ActionOverride("uvq{n}",ApplySpellRES("{feitico}",{em}))')


def fim():
    return [(1500, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def fases_dano():
    nasce = [z for n, (_, _, arco, _, x, y, _) in BATE.items() for z in (poe(f"a{n}", x, y), poe(f"b{n}", x - (190 if arco else 45), y))]
    nasce += [z for n, (_, x, y, _) in MORDE.items() for z in (poe(f"a{n}", x, y), poe(f"b{n}", x - 45, y))] + [poe("bgn", 670, 560)]
    poder = [usa(f"b{n}", x[1]) for n, x in BATE.items() if x[1]] + [usa(f"b{n}", "UVRPLAG", f'"uvqa{n}"') for n in MORDE] + [usa("bgn", "UVRPGNO")]
    bate = [(E(f'ActionOverride("uvqb{n}",EquipRanged())') + " " if x[2] else "") + E(f'ActionOverride("uvqb{n}",Attack("uvqa{n}"))') for n, x in BATE.items()]
    return [*la.fases(" ".join(nasce)), (4000, " ".join(poder)), (300, " ".join(bate)), (3200, SALVA), (3000, SALVA), (7000, "uvLog('meio')"), (2500, SALVA), *fim()]


def montar_corpo(l, molde):
    arq = {"uvqbko.cre": pn.bicho(molde, "uvqbko", {0x270: dl.AMIGO, 0x234: 1, 0x273: 2, 0x272: KOBOLD})}
    for n, (lado, *_) in GRITO.items():
        arq[f"uvqa{n}.cre"] = alvo(molde, f"uvqa{n}", HUMANO, lado)
    for n, (raca, salva, arma, *_) in EMPURRA.items():
        arq[f"uvqa{n}.cre"] = alvo(molde, f"uvqa{n}", raca, dl.MAU, salva=salva, preso=False)
        arq[f"uvqb{n}.cre"] = pn.bicho(molde, f"uvqb{n}", {0x270: dl.AMIGO, 0x234: 10, 0x273: 2, 0x272: 171, 0x52: 0xEC, 0x53: 1})
    for n in REVIDA:
        arq[f"uvqa{n}.cre"] = pn.bicho(molde, f"uvqa{n}", {0x270: dl.MAU, 0x234: 10, 0x273: 2, 0x272: HUMANO, 0x52: 0xEC, 0x53: 2, **{k: 40 for k in range(0x54, 0x59)}}, [(f"uvqi{n}", 9, 0)])
        arq[f"uvqi{n}.itm"] = pn.arma(l.ler("staf01", "itm"), n)
        arq[f"uvqb{n}.cre"] = pn.bicho(molde, f"uvqb{n}", {0x270: dl.AMIGO, 0x234: 10, 0x273: 2, 0x272: 171, 0x52: 0xEC, 0x53: 1}, [("uvqinada", 9, 0)] if n == "r2" else ())
    arq["uvqinada.itm"] = pn.arma(l.ler("staf01", "itm"), "nada")
    for n in ORCS:
        arq[f"uvqa{n}.cre"] = alvo(molde, f"uvqa{n}", ORC, dl.MAU, vida=60)
    arq["uvqdan.spl"] = pr.feitico([pr.ef(12, 500, 0, 0)], alvo=1)
    arq["uvqmor.spl"] = pr.feitico([pr.ef(13, 0, 4, 0), pr.ef(326, estado_do_vigor(l), pr.DO_ESTADO, 0, pr.MATA_ORC)], alvo=1)  # como a instalacao deixa
    return arq


def fases_corpo():
    nasce = [poe("bko", 500, 400)] + [poe(f"a{n}", 500 + d, 400) for n, (_, d, _) in GRITO.items()]
    nasce += [z for n, (_, _, _, x, y, _) in EMPURRA.items() for z in (poe(f"a{n}", x, y), poe(f"b{n}", x - 45, y))] + [poe(f"a{n}", x, 560) for n, (_, x) in ORCS.items()]
    nasce += [z for n, (_, x, y) in REVIDA.items() for z in (poe(f"a{n}", x, y), poe(f"b{n}", x - 45, y))]
    antes = [aplica(f"a{n}", pr.ORC) for n in ORCS if n != "o4"] + [aplica("be5", "UVTCABS"), aplica("br1", "UVTCABS")]
    solta = [aplica(f"b{n}", pr.EMPURRA, f'"uvqa{n}"') for n, x in EMPURRA.items() if not x[2]] + [E('ActionOverride("uvqbe5",Attack("uvqae5"))')]
    solta += [E(f'ActionOverride("uvq{a}{n}",Attack("uvq{b}{n}"))') for n in REVIDA for a, b in ("ab", "ba")]
    solta += [usa("bko", "UVRPKOB")] + [E(f'ActionOverride(Player1,ApplySpellRES("{f}","uvqa{n}"))') for n, (f, _) in ORCS.items()]
    return [*la.fases(" ".join(nasce)), (3000, " ".join(antes)), (2500, SALVA), (2500, " ".join(solta)), (3000, SALVA), (9000, "uvLog('meio')"),
            (2500, E('ActionOverride(Player1,ApplySpellRES("uvqdan","uvqao1"))')), (2500, SALVA), *fim()]


def ler(pasta):
    """[(hora, {nome: (x, y, ficha)}, variaveis)] na ordem do relogio"""
    out = []
    for s in sr.da_partida(pasta):
        b = v.gam_de(s).read_bytes()
        out.append((sr.relogio(s), pi.gente(s)[0], pn.globais(b)))
    return out


def valores(f, op):
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [struct.unpack_from("<i", f, z + 0x14)[0] for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] == op]


def perdeu(gente, n):
    return VIDA - struct.unpack_from("<h", gente[f"uvqa{n}"][2], 0x24)[0]


def julgar_dano(ss):
    if len(ss) != 3:
        return [(None, f"dano: {len(ss)} de 3 saves")]
    (_, cedo, _), (_, tarde, _) = ss[0], ss[-1]
    out, nt = [], ss[-1][2].get(pn.var("nt"), 0)
    do_arco = perdeu(tarde, "nt") // nt if nt else 0  # o arco soma um tanto fixo por acerto, com poder ou sem
    for n, (_, pod, arco, _, _, _, (a, b)) in BATE.items():
        k = [z[2].get(pn.var(n), 0) for z in ss]
        x = [perdeu(z[1], n) - (z_ * do_arco if arco else 0) for z, z_ in zip(ss, k)]
        ganchos = [len([1 for o, _, r in dl.efeitos(z[1][f"uvqb{n}"][2]) if o in (248, 249) and r.startswith("uvrp")]) for z in ss]
        diz = f"{pod or 'sem poder'}{' de arco' if arco else ''} ({n}): acertos {k}, vida tirada{f" (menos {do_arco} por acerto, do arco)" if arco else ""} {x}, ganchos {ganchos}; certo: {a} a {b} num golpe so"
        gasto = all(not g_ or not h for g_, h in zip(ganchos, k)) if b else True  # acertou: o gancho ja saiu
        out.append((None if k[-1] < 2 else a <= x[-1] <= b and ganchos[-1] == 0 and gasto, diz))
    for n, (nivel, _, _, vida) in MORDE.items():
        d, ganhou = perdeu(tarde, n), valores(tarde[f"uvqb{n}"][2], 18)
        out.append((1 <= d <= 6 and ganhou == [vida], f"Mandibula faminta, nivel {nivel}: feriu {d} (1 a 6), vida ganha {ganhou}, certo [{vida}]"))
    f = [valores(z["uvqbgn"][2], 1) for z in (cedo, tarde)]
    out.append((f == [[1], []], f"Frenesi: ataques a mais {f}; certo [[1], []]"))
    return out


def julgar_corpo(ss):
    if len(ss) != 3:
        return [(None, f"corpo: {len(ss)} de 3 saves")]
    antes, logo, fim_ = (s[1] for s in ss)
    golpes = {n: ss[-1][2].get(pn.var(n), 0) for n in REVIDA}
    out = [(None if golpes["r2"] < 4 else golpes["r1"] * 2 >= golpes["r2"], f"quem o minotauro empurra ainda luta: {golpes['r1']} golpes acertados, contra {golpes['r2']} sem empurrao; certo: pelo menos metade")]
    for n, (_, d, ouve) in GRITO.items():
        x = [z for z in valores(logo[f"uvqa{n}"][2], 0) if z == -5]
        out.append((x == ([-5] if ouve else []), f"Grito draconico, {n} a {abs(d)} pontos: {x}; certo {'[-5]' if ouve else '[]'}"))
    for n, (raca, salva, arma, *_, anda) in EMPURRA.items():
        a, b = (z.get(f"uvqa{n}") for z in (antes, logo))
        d = math.hypot(b[0] - a[0], (b[1] - a[1]) * 4 / 3)
        diz = f"empurrao {n} (raca {raca}{', salva' if salva else ''}{', pela arma' if arma else ''}): {d:.0f} pontos; certo {'60 a 215, em media 3 metros (170)' if anda else 'parado'}"
        out.append((60 <= d <= 215 if anda else d < 25, diz))  # o motor corta o 235 entre 5 e 14 quadros, sem regra (dez alvos, 31/12), com a duracao em segundos ou em quadros
    def vivo(z, n):
        x = z.get(f"uvqa{n}")
        return struct.unpack_from("<h", x[2], 0x24)[0] if x and not struct.unpack_from("<I", x[2], 0x20)[0] & 0x800 else 0
    out.append(((vivo(logo, "o1"), vivo(fim_, "o1")) == (1, 0), f"orc, dano mortal: vida {vivo(logo, 'o1')} e, no segundo golpe, {vivo(fim_, 'o1')}; certo 1 e 0"))
    out.append((vivo(logo, "o2") == 0, f"orc, morte instantanea direta (efeito 13): vida {vivo(logo, 'o2')}; certo 0"))
    out.append((vivo(logo, "o3") == 0, f"orc, Dedo da Morte: vida {vivo(logo, 'o3')}; certo 0"))
    out.append((vivo(logo, "o4") == 0, f"controle, orc sem o vigor: vida {vivo(logo, 'o4')}; certo 0"))
    return out


def montar_equipe(base, equipe):
    reg, molde = next(z for z in v.criados(v.gam_de(equipe).read_bytes()) if z[1][0x273] == 2)
    fichas = []
    for _, nivel in EQUIPE:
        b = bytearray(pc.nua(molde, 2, 0, (nivel, 1)))
        g.sem_memorizadas(b)
        struct.pack_into("<HH", b, 0x24, 60, 60)
        struct.pack_into("<I", b, 0x18, XP[nivel])
        fichas.append((reg, bytes(b)))
    gam = v.gam_de(base)
    gam.write_bytes(v.montar(gam.read_bytes(), fichas))


def fases_equipe(tracos=None):
    """tracos = ep.partes(copia): desde o 2870 a magia da raca e so a casca, e cada traco (o 1o uso do poder, o vigor do orc) se aplica a parte (02/01/2027).
    Depois do golpe no orc, 9 s: quem tira o vigor gasto e um 232, que o motor confere uma vez por rodada; com 2,5 s o save pegava antes"""
    quem = {n: f"{v.MARCA}{i}" for i, (n, _) in enumerate(EQUIPE)}
    da = [(200, E(f'ActionOverride("{quem[n]}",{acao})')) for n, _ in EQUIPE
          for acao in ep.com_tracos([f'ApplySpellRES("UVR{gr.RACAS[n][0]}",Myself)'], tracos or {})]
    return [(800, "uvLog('comeca')"), *da, (9000, SALVA), (2500, E(f'ActionOverride("{quem["hobgoblin"]}",ReallyForceSpellRES("UVRPHOB",Myself))')), (2500, SALVA),
            (9000, E(f'ActionOverride(Player1,ApplySpellRES("uvqdan","{quem["orc"]}"))')), (9000, SALVA), (2500, E("RestParty()")), (14000, "uvLog('meio')"), (3000, SALVA), *fim()]


def ler_equipe(pasta):
    out = []
    for s in sr.da_partida(pasta):
        b = v.gam_de(s).read_bytes()
        out.append([ver.resumo(f) for _, f in list(ver.pessoas(b))[1:]])
    return out


def julgar_equipe(ss):
    if len(ss) != 4:
        return [(None, f"equipe: {len(ss)} de 4 saves")]
    out = []
    for i, (n, nivel) in enumerate(EQUIPE):
        tem = sorted(x for x in cl.sem_os_da_classe(ss[1][i]["prontas"], nivel) if x.startswith("UVRP"))
        out.append((tem == sorted(pr.ate(n, nivel)), f"{n} nivel {nivel}: botoes {tem}; certo {sorted(pr.ate(n, nivel))}"))
    conta = lambda s, i, op, p1: sum(e[0] == op and e[1] == p1 for e in s[i]["efeitos"])  # noqa: E731
    f = [conta(ss[1], 0, op, 1) for op in (278, 325)]
    out.append((f == [3, 3], f"Forca da tropa com cinco companheiros: ataque +{f[0]}, salvaguarda +{f[1]}; certo +3 e +3"))
    vigor, vida = [conta(s, 1, 208, 1) for s in ss], [struct.unpack("<h", struct.pack("<H", s[1]["vida"][0]))[0] for s in ss]
    # o save guarda a vida sem o bonus de Constituicao (4 por nivel no guerreiro de 18): 1 ponto vira -3. Quem morreu nao acorda do descanso com a vida cheia
    out.append((vigor == [1, 1, 0, 1] and vida[2] == 1 - 4 and vida[3] == vida[0], f"vigor do orc: {vigor}, vida gravada {vida}; certo [1, 1, 0, 1], com 1 ponto (-3 gravado) no terceiro e vivo no fim"))
    return out


def roteiros(l, copia):
    """baldur.bcs e baldur25.bcs com os blocos novos na frente (os de antes, com o mesmo estado, tambem ficam: sem efeito, porque so olham o ogro mago e o sol)"""
    with tempfile.TemporaryDirectory(prefix="uvbaf-", dir=Path.home() / ".cache") as d:
        (Path(d) / "uvnovo.baf").write_text("".join(pr.roteiro(gr.RACAS, f"Player{i}") for i in range(1, 7)))
        subprocess.run(["./weidu", "--game", ".", "--no-exit-pause", "--noautoupdate", "--use-lang", "pt_BR", "--out", d, f"{d}/uvnovo.baf"], cwd=copia, stdin=subprocess.DEVNULL, capture_output=True, check=False)
        novo = next(x for x in Path(d).iterdir() if x.suffix.lower() == ".bcs").read_bytes()
    corpo = novo[novo.index(b"CR"):novo.rindex(b"SC")]
    out = {}
    for n in gr.CAMPANHAS:
        b = l.ler(n, "bcs")
        i = b.index(b"CR")
        out[f"{n}.bcs"] = b[:i] + corpo + b[i:]
    return out


def emprestados(l, copia):
    """os arquivos dos poderes, com os projeteis no fim do PROJECTL.IDS, para uma copia sem eles"""
    numeros = {x.split()[1]: int(x.split()[0], 0) for x in l.ler("splstate", "ids").decode("latin1").splitlines() if len(x.split()) > 1}
    estado = {n: numeros[n] for n in ("UV_SOL", *(f"UV_OGRO{i}" for i in range(2, 6)))}
    ids = l.ler("projectl", "ids").decode("latin1").rstrip() + "\n"
    livre = max(int(x.split()[0], 0) for x in ids.splitlines() if x[:1].isdigit() and len(x.split()) > 1) + 1
    out, numero = {}, {}
    for i, (n, campos) in enumerate(pr.PROJETEIS.items()):
        out[f"{n}.pro".lower()] = pr.projetil(l.ler("invis10", "pro"), campos)
        ids += f"{livre + i} {n}\n"
        numero[n] = livre + i + 1
    for n, b in {**pr.arquivos(estado), **gr.do_natural("minotauro")}.items():
        b = bytearray(b)
        if n[:-4] in pr.COM_PROJETIL:
            struct.pack_into("<H", b, 0x98, numero[pr.COM_PROJETIL[n[:-4]]])
        out[n.lower()] = bytes(b)
    racas = {f"{n.lower()}.spl": b for n, b in gr.magias(gr.g.Fonte(copia), gr.dados(), estado).items()}
    return out | racas | roteiros(l, copia) | {"projectl.ids": ids.encode("latin1")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", default="dano,corpo,equipe")
    ap.add_argument("--base", type=Path, default=Path.home() / ".cache/eet-prova-volta/base")
    ap.add_argument("--equipe", type=Path, default=GUERREIRO, help="save de onde sai o molde do guerreiro")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--por", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino, casos = a.copia.resolve(), a.destino.resolve(), a.caso.split(",")
    julga = {"dano": lambda d: julgar_dano(ler(d)), "corpo": lambda d: julgar_corpo(ler(d)), "equipe": lambda d: julgar_equipe(ler_equipe(d))}
    if not a.so_comparar:
        if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
            ap.error("so em copia _prova-*, nunca na congelada")
        l = pn.Leitor(a.copia)
        if not la.conferir(l):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        molde = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")
        arq, bases = {pi.AREA: pi.area_da_prova(l)} | montar_dano(l, molde) | montar_corpo(l, molde), {}
        arq |= emprestados(l, a.copia) if a.por else {}
        assert all(len(n) <= 12 for n in arq), "nome com mais de 8 letras derruba o jogo"
        for c in casos:
            bases[c] = a.destino / f"base-{c}"
            shutil.rmtree(bases[c], ignore_errors=True)
            shutil.copytree(a.base if c == "equipe" else p.BASE, bases[c])
            if c == "equipe":
                montar_equipe(bases[c], a.equipe)
            else:
                gam = v.gam_de(bases[c])
                gam.write_bytes(q.mm.forte(gam.read_bytes()))
        fases = {"dano": fases_dano, "corpo": fases_corpo, "equipe": lambda: fases_equipe(ep.partes(a.copia))}
        r = p.rodar(a.copia, a.destino, {c: fases[c]() for c in casos}, dict.fromkeys(casos, "log:UVREF.meio log:UVREF.meio log:UVREF.salvo[.] saves:s0,0 foto:fim log:UVREF.fim"), base=bases, postos={a.copia / "override" / n: b for n, b in arq.items()})
        print(*(f"{c}: {x}" for c in casos for x in r[c] if x.startswith(("ERRO", "nao veio"))), sep="\n")
    linhas = [x for c in casos for x in julga[c](a.destino / c)]
    for certo, texto in linhas:
        print({True: "certo     ", False: "DIFERENTE ", None: "SEM PROVA "}[certo] + texto)
    return 1 if any(c is False for c, _ in linhas) else 2 if any(c is None for c, _ in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
