#!/usr/bin/env python3
"""provar_magias_novas.py - P93, numa COPIA com o componente 975: as 64 magias novas do IWD2 lancadas de verdade, com foto e conferencia no save.

  bichos     cada criatura convocavel nasce na partida: vida viva = vida da ficha original
  convoca    cada convocacao: quem apareceu esta na lista do texto, na quantidade certa, do lado certo
  boas       as que ajudam: cada efeito esta em quem devia, com o valor e o prazo do nivel 20
  danos      as que ferem: a vida que o alvo perdeu cabe nos dados da magia
  fere, bane, chama, apanha, revida   as que precisam de inimigo: criaturas de prova uvmalv?, postas na copia so durante a partida
Lanca um clerigo/mago 20/20; o alvo falha em toda jogada de salvamento. A acao do console lanca na hora, pelo mesmo feitico do livro.
Uso: python3 ferramentas/provar_magias_novas.py COPIA DESTINO --base SAVE --equipe SAVE [--casos bichos0,boas0] [--so-comparar]
Saida 0 = tudo certo; 1 = algo diferente; 2 = alguma partida nao acabou.
"""
import argparse
import collections
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_magias_iwd2 as gm  # noqa: E402
import magias_novas as mn  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_criaturas_iwd as pi  # noqa: E402
import provar_equipe as q  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_volta as v  # noqa: E402
import saves_rapidos as sr  # noqa: E402

E = p.r.eval_
NIVEL, VIDA = 20, 400
LANCA, ALVO = f"{v.MARCA}0", f"{v.MARCA}1"
LONGE, PERTO = "1230.720", "1110.630"
DANO = ("spwi227", "spwi122", "sppr117", "sppr226", "sppr802", "sppr427", "spwi810")  # a Cura Completa em Massa depois do dano e ANTES das muralhas, que seguem queimando o alvo (02/01/2027: 400 virou 357); Esfolar por ultimo: sangra dez rodadas
A_PARTE = ("spwi323", "spwi228", "sppr801", "spwi524", "spwi718", "sppr901", "spwi911", "sppr719", "spwi719")  # precisam de inimigo ou de bicho: casos proprios
INIMIGO = {"fere": ("spwi227", "sppr719", "spwi911"), "bane": ("spwi524", "spwi718"), "chama": ("spwi719", "sppr901"), "apanha": ("nada", "spwi323"), "revida": ("spwi228", "sppr801")}
DEMORA = {"spwi719": 14000, "nada": 24000, "spwi323": 24000, "spwi228": 9000, "sppr801": 12000}  # ms de partida antes do save
DESCONTO = lambda x: x - x * 25 // 100  # noqa: E731  a partida da prova e na dificuldade 3: SetDifficulty do motor tira 25% do dano NA EQUIPE (4 = 0, 5 = +50%)
CONJURA = {}  # {magia: ms ate ela sair}: cada ponto do tempo de conjuracao e 0,6 s; casos() preenche
POR_LOTE = 4  # o jogo so guarda 4 saves rapidos


def dados():
    return {m["iwd"]: m for m in mn.M}


def lista_de(m):
    """[(criatura, quantas)] que a convocacao pode trazer no nivel da prova"""
    out = collections.Counter()
    for x in m["f"](NIVEL):
        if x["op"] == 67:
            out[(gm.nome_cre(x["res"]), x["prob"])] += 1
    return [(c, n) for (c, _), n in out.items()]


def casos(copia):
    """{caso: [(rotulo, magia ou criatura)]}"""
    fs, d = json.loads((copia / "univo_eet/magias_iwd2/feitas.json").read_text(encoding="utf-8")), dados()
    l = gm.Leitor(copia)
    for f in fs:
        b = l.ler(f["spl"], "spl")
        CONJURA[f["spl"]] = 1200 + 600 * struct.unpack_from("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 0x12)[0]
    conv = [f for f in fs if d[f["iwd"]]["f"] and any(x["op"] == 67 for x in d[f["iwd"]]["f"](NIVEL)) and f["iwd"] not in A_PARTE]
    dano = sorted((f for f in fs if f["iwd"] in DANO), key=lambda f: DANO.index(f["iwd"]))
    boas = [f for f in fs if f not in conv and f not in dano and f["iwd"] not in A_PARTE]
    boas.sort(key=lambda f: f["iwd"] in ("spwi909", "sppr222"))  # a Egide barra magias de 1o a 3o nivel e o Casco isola: no fim
    out = {f"bichos{i}": [(c, c) for c in x] for i, x in enumerate(partes([gm.nome_cre(c) for c in gm.usadas()], 45))}
    for nome, x in (("convoca", conv), ("boas", boas), ("danos", dano)):
        out |= {f"{nome}{i}": [(f["spl"], f["iwd"]) for f in y] for i, y in enumerate(partes(x, 6 if nome == "convoca" else 12))}  # a convocacao espera o bicho sumir: grupo menor, partida curta
    for nome, x in INIMIGO.items():
        out[nome] = [("nada", "nada")] * ("nada" in x) + [(f["spl"], i) for i in x for f in fs if f["iwd"] == i]
    return out


def alvo(l, letra):
    """uvmalvX.cre: ogro de 400 de vida que falha em toda jogada de salvamento e acerta sempre; o `a` e inimigo comum, os outros sao convocados"""
    b = bytearray(l.ler("ogre01", "cre"))
    struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
    b[0x52] = 256 - 20  # TAC0
    b[0x53] = 5  # ataques
    b[0x54:0x59] = bytes([40] * 5)
    b[0x59:0x64] = bytes(11)
    b[0x248:0x270] = bytes(40)  # sem scripts: so faz o que a prova manda
    b[0x270], b[0x275], b[0x27B] = 255, 1 if letra == "a" else 6, 0x33
    b[0x280:0x2A0] = f"uvalvo{letra}".encode().ljust(32, b"\0")
    return bytes(b)


def preparo(caso, i):
    """o que entra na partida antes do save i (0 = o do comeco)"""
    cria = lambda x, onde=PERTO: (700, E(f'ActionOverride(Player1,CreateCreature("uvmalv{x}",[{onde}],0))'))  # noqa: E731
    out = [cria("a")] if i == 0 and caso in ("fere", "bane", "apanha", "revida") else []
    if caso == "fere" and i == 0:
        out.append(cria("f", LONGE))
    if caso == "bane" and i < 4:
        out.append(cria("bcde"[i], "1130.650"))
    if caso in ("apanha", "revida") and i == 0:
        out.append((1500, E(f'ActionOverride("uvalvoa",AttackReevaluate("{LANCA}",3000))')))
    return out


def partes(x, n):
    return [x[i:i + n] for i in range(0, len(x), n)]


def lancar(spl, m, quem=ALVO):
    if m["alvo"] == 4:
        onde = LONGE if m["f"] and any(x["op"] == 67 for x in m["f"](NIVEL)) else PERTO
        return E(f'ActionOverride("{LANCA}",ReallyForceSpellPointRES("{spl.upper()}",[{onde}]))')
    return E(f'ActionOverride("{LANCA}",ReallyForceSpellRES("{spl.upper()}",{"Myself" if m["alvo"] == 5 else chr(34) + quem + chr(34)}))')


def fases(caso, itens):
    d, out = dados(), [(800, "uvLog('comeca')"), (800, "game:SelectAll() game:CenterOnGroupLeader()")]
    if caso.startswith("bichos"):
        out += [(400, E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{c}",Myself,[{60 + 45 * (i % 5)}.{60 + 45 * (i // 5)}]))')) for i, (c, _) in enumerate(itens)]
        return out + [(1500, "uvLog('lote0.')"), (4000, E("SaveGame(1)")), (500, "uvLog('fim')")]
    for i, (spl, iwd) in enumerate(itens):
        if i % POR_LOTE == 0:
            out += [*preparo(caso, 0), (3500, E("SaveGame(1)"))] if i == 0 else []
        quem = "uvalvo" + "bcde"[i] if caso == "bane" else ALVO
        out += [(max(1800, CONJURA.get(spl, 0)) + DEMORA.get(iwd, 0), lancar(spl, d[iwd], quem) if iwd in d else "uvLog('nada')"), (900, f"uvLog('foto {spl}.')"), *preparo(caso, i + 1), (2000, E("SaveGame(1)"))]
        if i % POR_LOTE == POR_LOTE - 2 or i == len(itens) - 1:  # com o save do comeco, o 1o lote tem 1 + 3
            out += [(1500, f"uvLog('salvo {spl}.')")]
        if caso.startswith("convoca"):
            out += [(1500, E("AdvanceTime(9000)"))]
    return out + [(500, "uvLog('fim')")]


def passos(caso, itens):
    if caso.startswith("bichos"):
        return "log:UVREF.lote0 foto:bichos log:UVREF.fim saves:s0,1"
    out = ""
    for i, (spl, _) in enumerate(itens):
        out += f"log:UVREF.foto.{spl}[.] foto:{spl} "
        if i % POR_LOTE == POR_LOTE - 2 or i == len(itens) - 1:
            out += f"log:UVREF.salvo.{spl}[.] saves:s{i},0 "
    return out + "log:UVREF.fim"


def ficha(base, classe, niveis):
    b = bytearray(pc.nua(base, classe, 0, niveis))
    g.sem_memorizadas(b)
    struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
    struct.pack_into("<I", b, 0x18, 3000000)
    b[0x54:0x59] = bytes([40] * 5)
    b[0x59:0x64] = bytes(11)
    return bytes(b)


def forte(gam):
    """o .gam com 400 de vida em quem ja estava na equipe: morto o protagonista (12 de vida), o jogo para de salvar"""
    b = bytearray(gam)
    o, n = struct.unpack_from("<II", b, 0x20)
    for i in range(n):
        cre = struct.unpack_from("<I", b, o + 352 * i + 4)[0]
        if b[cre:cre + 4] != b"CRE ":
            raise ValueError("ficha da equipe fora do lugar")
        struct.pack_into("<HH", b, cre + 0x24, VIDA, VIDA)
    return bytes(b)


def efeitos(f, fonte):
    """[(opcode, p1, p2, segundos do fim no relogio do jogo)] que a magia deixou na ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    out = []
    for z in range(o, o + 264 * n, 264):
        if v.c.txt(f[z + 0x8C:z + 0x94]).lower() == fonte:
            out.append((struct.unpack_from("<I", f, z + 8)[0], *struct.unpack_from("<iI", f, z + 0x14), struct.unpack_from("<I", f, z + 0x20)[0] / 15))
    return out


def do_arquivo(d, nivel=NIVEL):
    """efeitos com prazo da forma daquele nivel: [(opcode, p1, p2, prazo, prob baixa, prob alta)]"""
    ho, nh, eo = struct.unpack_from("<IHI", d, 0x64)
    h = max((ho + 40 * i for i in range(nh) if struct.unpack_from("<H", d, ho + 40 * i + 0x10)[0] <= nivel), key=lambda x: struct.unpack_from("<H", d, x + 0x10)[0])
    n, j = struct.unpack_from("<HH", d, h + 0x1E)
    out = []
    for z in range(eo + 48 * j, eo + 48 * (j + n), 48):
        op, p1, p2, prazo = struct.unpack_from("<H", d, z)[0], *struct.unpack_from("<iI", d, z + 4), struct.unpack_from("<I", d, z + 0xE)[0]
        if d[z + 0xC] in (0, 10) and prazo and op not in (111, 215) and not (op == 50 and prazo <= 3):  # item na mao, brilho e o clarao de 3 s nao ficam na lista de efeitos
            out.append((op, p1, p2, prazo, d[z + 0x13], d[z + 0x12]))
    return out


def lidos(pasta):
    """[(relogio, fichas da equipe por nome, criaturas vivas das areas)] de todos os saves copiados, na ordem do relogio do jogo"""
    out = []
    for s in sr.da_partida(pasta):
        gam = v.gam_de(s).read_bytes()
        out.append((sr.relogio(s), {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(gam)}, bichos(s)))
    return out


def bichos(save):
    """[(arquivo, ficha)] das criaturas uvm*, uvtd* e uvdt* vivas nas areas do save"""
    sav, out = next(x for x in Path(save).iterdir() if x.name.lower() == "baldur.sav").read_bytes(), []
    for nome, a in pi.area(sav).items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", a, 0x54)
            for z in range(o, o + 272 * n, 272):
                r = v.c.txt(a[z + 0x80:z + 0x88]).lower()
                if r[1:3] == "vm" or r[1:4] in ("vtd", "vdt"):  # uvtd* = provar_tipo_dano.py; uvdt* = provar_defesa_por_tipo.py (30/12: fora daqui, duas partidas boas deram SEM PROVA)
                    c, t = struct.unpack_from("<II", a, z + 0x88)
                    out.append(("u" + r[1:], a[c:c + t]))
    return out


def vida_da_ficha(tem, quer):
    """(atual, maxima) da criatura viva contra a ficha: a maxima e a dela; a atual pode estar abaixo, porque 45 nascem juntas e a Salamandra queima as vizinhas (02/01/2027)"""
    return tem[1] == quer[1] and 0 < tem[0] <= quer[0]


def pode_trazer(spl, m, l):
    """[(criatura, quantas)]: o Aliado da Natureza VII a IX do 2290 traz o que o texto de hoje promete (regra no conferir_magias_que_valem.py); sem ele, e no resto, a tabela da magia"""
    import conferir_magias_que_valem as cv
    return list(cv.ALIADOS[spl][0]) if spl in cv.ALIADOS and not cv.aliados(l) else lista_de(m)


def conferir(copia, destino, caso, itens):
    """[(rotulo, 'ok' | 'ERRO' | 'SEM PROVA' | 'OLHAR', texto)]"""
    l, d, out = gm.Leitor(copia), dados(), []
    ss = lidos(destino / caso)
    if caso.startswith("bichos"):
        vivos = collections.defaultdict(list)
        for c, f in ss[-1][2] if ss else ():
            vivos[c].append(f)
        for c, _ in itens:
            quer = struct.unpack_from("<HH", l.ler(c, "cre"), 0x24)
            tem = [struct.unpack_from("<HH", f, 0x24) for f in vivos[c]]
            out.append((c, "SEM PROVA" if not tem else "ok" if vida_da_ficha(tem[0], quer) else "ERRO", f"vida {tem}, ficha {quer}, lado {[f[0x270] for f in vivos[c]]}, nome interno {[v.c.txt(f[0x280:0x2A0]) for f in vivos[c]]}"))
        return out
    if len(ss) != len(itens) + 1:
        out.append((caso, "SEM PROVA", f"{len(ss)} saves de {len(itens) + 1}"))
        if len(ss) < 2:
            return out
    for i, (spl, iwd) in enumerate(itens):
        if i + 1 >= len(ss):
            break
        (_, antes, _), (agora, depois, vivas) = ss[i], ss[i + 1]
        if caso in INIMIGO:
            out.append((spl, *luta(iwd, spl, i, antes, depois, ss[i][2], vivas, agora)))
        elif caso.startswith("convoca"):
            tem, pode = collections.Counter(c for c, _ in vivas), pode_trazer(spl, d[iwd], l)
            out.append((spl, "ok" if len(tem) == 1 and next(iter(tem.items())) in pode else "ERRO", f"{d[iwd]['pt']}: veio {dict(tem)}, lado {sorted({f[0x270] for _, f in vivas})}"))
        elif caso.startswith("danos"):
            a, b = (struct.unpack_from("<H", x[ALVO], 0x24)[0] for x in (antes, depois))
            if iwd == "sppr802":
                out.append((spl, "SEM PROVA" if a >= VIDA else "ok" if b == VIDA else "ERRO", f"{d[iwd]['pt']}: tinha {a} de vida, ficou com {b} de {VIDA}"))
                continue
            cabe = [(DESCONTO(x["p1"] + x["dado"][0]), DESCONTO(x["p1"] + x["dado"][0] * x["dado"][1])) for x in d[iwd]["f"](NIVEL) if x["op"] == 12 and x["t"] == 1]
            lo, hi = map(sum, zip(*cabe))
            out.append((spl, "ok" if lo <= a - b <= hi else "OLHAR", f"{d[iwd]['pt']}: perdeu {a - b}, cabe {lo} a {hi}; efeitos {[(x[0], x[1], x[2], round(x[3] - agora)) for x in efeitos(depois[ALVO], spl)]}"))
        else:
            quer = do_arquivo(l.ler(spl, "spl"))
            for quem in (LANCA, ALVO):
                tem = efeitos(depois[quem], spl)
                falta = []
                for op, p1, p2, prazo, lo, hi in quer:
                    achou = [t for t in tem if t[:3] == (op, p1, p2) and prazo - 15 <= t[3] - agora <= prazo]
                    if not achou and (lo, hi) == (0, 100):
                        falta.append((op, p1, p2, prazo))
                sorte = [t for t in quer if t[4:] != (0, 100)]
                if sorte and not falta and sum(t[:3] == x[:3] for t in tem for x in sorte) != 1:
                    falta = [("sorteio", len(sorte))]
                eu = d[iwd]["alvo"] == 5
                cria = [x["res"].lower() for x in d[iwd]["f"](NIVEL) if x["op"] == 111] if d[iwd]["f"] and quem == LANCA else []
                falta += [("item", x) for x in cria if x not in pegar_itens(depois[quem])]
                if tem or (quem == LANCA) == eu:
                    itens_ = [x for x in pegar_itens(depois[quem]) if x not in pegar_itens(antes[quem])]
                    out.append((spl, "ERRO" if falta else "ok" if quer or cria else "OLHAR", f"{d[iwd]['pt']} em {quem}: {len(tem)} efeito(s)" + (f", FALTA {falta}; tem {[(*t[:3], round(t[3] - agora)) for t in tem]}" if falta else "")
                                + (f", item {itens_}" if itens_ else "")))
    return out


def luta(iwd, spl, i, antes, depois, eram, vivas, agora):
    """(estado, texto) de uma magia que precisa de inimigo"""
    eram, tem = dict(eram), collections.Counter(c for c, _ in vivas)
    viva = dict(vivas)
    vida = lambda f: struct.unpack_from("<H", f, 0x24)[0]  # noqa: E731
    a = viva.get("uvmalva")
    nossos = {q_[-1]: vida(antes[q_]) - vida(depois[q_]) for q_ in (LANCA, ALVO)}
    if iwd in ("spwi524", "spwi718"):
        eu = "uvmalv" + "bcde"[i]
        return ("ok" if eu in eram and eu not in viva and a else "ERRO"), f"{eu} estava {eu in eram}, ficou {eu in viva}; o inimigo comum ficou {bool(a)}"
    if iwd == "spwi719":
        return ("ok" if tem["uvmvpr"] >= 2 else "ERRO"), f"vivas {dict(tem)}"
    if iwd == "sppr901":
        ele = [(c, f[0x270]) for c, f in vivas if c in {gm.nome_cre(x) for x in gm.LEGIAO}]
        return ("ok" if len(ele) == 4 and all(x[1] >= 200 for x in ele) else "ERRO"), f"{ele}; nossos perderam {nossos}"
    if not a:
        return "SEM PROVA", "o inimigo sumiu"
    perdeu = vida(eram["uvmalva"]) - vida(a) if "uvmalva" in eram else 0
    if iwd in INIMIGO["fere"]:  # o segundo inimigo esta a uns 3 metros: fora do Laco (1,5), dentro das outras
        b = viva.get("uvmalvf")
        if not b or "uvmalvf" not in eram:
            return "SEM PROVA", "o inimigo de longe sumiu"
        pegou = bool(efeitos(b, spl)) or vida(b) < vida(eram["uvmalvf"])
        if pegou == (iwd == "spwi227"):
            return "ERRO", f"o inimigo a 3 metros {'foi' if pegou else 'NAO foi'} pego; o de perto perdeu {perdeu}, efeitos {[x[:3] for x in efeitos(a, spl)]}"
    ef = [(x[0], x[1], x[2], round(x[3] - agora)) for x in efeitos(a, spl)]
    diz = f"inimigo perdeu {perdeu}, efeitos {ef}, lado {a[0x270]}; nossos perderam {nossos}"
    if iwd == "spwi227":
        return ("ok" if 5 <= perdeu <= 30 and any(x[0] == 45 for x in ef) and not nossos["0"] else "ERRO"), diz
    if iwd == "sppr719":
        return ("ok" if 6 <= perdeu <= 42 and any(x[0] == 39 for x in ef) and not any(nossos.values()) else "ERRO"), diz
    if iwd == "spwi911":
        return ("ok" if any(x[0] == 5 for x in ef) else "ERRO"), diz
    if iwd == "spwi228":
        return ("ok" if perdeu >= 6 else "ERRO"), diz
    if iwd == "sppr801":
        cega = efeitos(a, "uvmcega")
        return ("ok" if any(x[0] == 74 for x in cega) else "ERRO"), f"{diz}; cegueira {cega}"
    return "OLHAR", diz  # nada x Piscar: comparar o que o lancador perdeu no mesmo tempo


def pegar_itens(f):
    o, n = struct.unpack_from("<II", f, 0x2BC)
    return [v.c.txt(f[o + 20 * i:o + 20 * i + 8]).lower() for i in range(n)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    todos = casos(a.copia)
    quais = a.casos.split(",") if a.casos else list(todos)
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(forte(v.montar(gam.read_bytes(), [(reg, ficha(molde, 14, (NIVEL, NIVEL))), (reg, ficha(molde, 2, (NIVEL, 0)))])))
        l, postos = gm.Leitor(a.copia), [a.copia / f"override/uvmalv{x}.cre" for x in "abcdef"]
        try:
            for f in postos if set(quais) & set(INIMIGO) else ():
                f.write_bytes(alvo(l, f.stem[-1]))
            for n, x in p.rodar(a.copia, a.destino, {c: fases(c, todos[c]) for c in quais}, {c: passos(c, todos[c]) for c in quais}, base=pasta, postos=p.quieto(a.copia)).items():
                print(*(f"{n}: {y}" for y in x if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for f in postos:
                f.unlink(missing_ok=True)
    conta = collections.Counter()
    for c in quais:
        achados = conferir(a.copia, a.destino, c, todos[c])
        if c == "apanha" and all(x[1] == "OLHAR" for x in achados):  # o mesmo tempo apanhando, sem nada e com o Piscar: tem de perder menos da metade
            sem, com = (int(re.search(r"nossos perderam \{'0': (-?\d+)", x[2])[1]) for x in achados)
            achados = [(n, "ok" if sem > 50 and com < sem / 2 else "ERRO", t) for n, _, t in achados]
        for nome, estado, texto in achados:
            conta[estado] += 1
            print(f"{estado:9} {c} {nome}: {texto}")
    print(dict(conta))
    return 2 if conta["SEM PROVA"] else int(bool(conta["ERRO"]))


if __name__ == "__main__":
    sys.exit(main())
