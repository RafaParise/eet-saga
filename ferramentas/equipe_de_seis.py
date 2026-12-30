#!/usr/bin/env python3
"""equipe_de_seis.py - P341: alguma classe, kit ou familia e obrigatoria na equipe de 6 mais forte? (so le)

Obrigatorio, em conta: a melhor equipe SEM ele fica abaixo de 95% da melhor de todas. Morto: a melhor equipe COM ele fica abaixo de 95%. Isso diz o mesmo que "esta em todas as equipes do topo",
e nao depende de sortear equipes: para cada um se acha a melhor equipe que nao o tem (e a melhor que o tem).
Forca da equipe = raiz de (dano que ela da por rodada x vida que ela aguenta): dobrar os dois dobra a forca. O dia tem algumas lutas de RODADAS rodadas (CENARIOS); cada um gasta a rodada no que rende mais:
  golpe    o de medir_classes.py, com os atributos de quem joga (ATRIBUTO), ou a melhor forma do druida; um golpe pelas costas por luta; o animal chamado soma
  magia    uma por rodada, do circulo mais alto para o mais baixo, ate acabar o dia. Vale o dano que a 5a edicao manda uma magia daquele circulo dar (Dungeon Master's Guide de 2014, cap. 9,
           "Creating a Spell"), num alvo ou em cada um dos inimigos juntos, o que for mais; e vale igual para dano, cura e controle: a regra do livro e que elas se troquem
  poder    o de usos por dia: o reforco vale pela parte do dia em que dura, o dano gasta a rodada, a cura se reparte pelas lutas (ativados)
  cancao   o bardo canta e nao faz mais nada: o que a cancao da aos outros sai do .spl do jogo
Vida que aguenta = vida / (parte dos golpes do inimigo que acerta x o que a resistencia fisica deixa passar), com a armadura que a classe veste, e um quarto do dano vindo de magia, contra a jogada de protecao e a resistencia.
LIMITES: animal chamado so soma dano, nao apanha; sem raca, item magico nem HLA; do poder ativado conta o reforco, a cura e o dano (nao o que enfraquece ou prende o inimigo, nem o que se escolhe num menu); classe dupla e multipla ficam fora; armadilha, fechadura e libertar preso tem conta propria (so_uma_classe.py). E conta de papel: escolhe o que ver em partida.
Uso: python3 ferramentas/equipe_de_seis.py JOGO [--niveis 1,5,10,20,30] [--fonte] [--md ARQ]      saida 0 = ninguem obrigatorio num nivel em todos os cenarios, e ninguem morto em todos os niveis e cenarios
"""
import argparse
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import juiz_classes as jc  # noqa: E402
import medir_classes as mc  # noqa: E402
from lojas_itens import res  # noqa: E402

FOLGA = .95
RODADAS = 5
ENTRE_LUTAS = 120  # segundos de uma luta e do caminho ate a proxima (suposto): poder de 1 hora do jogo (300 s) cobre duas
# (inimigos juntos, lutas por dia): obrigatorio ou morto de verdade e o que vale em TODOS os cenarios; num so, e gosto do cenario
CENARIOS = ((1, 2), (1, 6), (3, 2), (3, 6))
MAGIA = {0: 0, 1: 11, 2: 16.5, 3: 27.5, 4: 33, 5: 44, 6: 55, 7: 60.5, 8: 66, 9: 82.5}  # DMG 5e (2014), "Spell Damage", um alvo: 2d10, 3d10, 5d10, 6d10, 8d10, 10d10, 11d10, 12d10, 15d10
AREA = {0: 0, 1: 7, 2: 14, 3: 21, 4: 24.5, 5: 28, 6: 38.5, 7: 42, 8: 45.5, 9: 49}  # a mesma tabela, varios alvos, em cada um: 2d6, 4d6, 6d6, 7d6, 8d6, 11d6, 12d6, 13d6, 14d6
METADE = .75  # quem passa na jogada de protecao leva metade: metade dos alvos passa
ARMADURA = {"MAGE": 6, "SORCERER": 6, "BARD": 4, "THIEF": 5, "DRUID": 5, "SHAMAN": 5, "MONK": 10}  # armadura arcana ou couro; os outros vestem placas (3)
# a ficha de quem joga, nas tabelas do jogo (strmod, strmodex, hpconbon, dexmod): guerreiro com Forca 18/76 e Constituicao 18, os outros com 17 e 16; Destreza 18 em todos
ATRIBUTO = {"guerreiro": (2, 4, 4), "outros": (1, 1, 2)}  # acerto, dano, vida por nivel ate o 9
DESTREZA = 4
VESTE = ("plat01", 3), ("chan04", 4), ("leat01", 5)  # placas, talas ou couro: a melhor que o jogo deixa este kit vestir (o Kensai, nenhuma; o barbaro e os kits de patrulheiro, sem placas)
GUERREIROS = "FIGHTER", "PALADIN", "RANGER"
FAMILIA = {"arcana": ("MAGE", "SORCERER", "BARD"), "divina": ("CLERIC", "DRUID", "SHAMAN"), "guerreira": ("FIGHTER", "PALADIN", "RANGER", "MONK"), "ladina": ("THIEF", "BARD")}


def espacos(j, kit, classe, nivel):
    """{circulo: magias por dia}"""
    num = next(k for k, v in mc.PURAS.items() if v == classe)
    if num not in mc.MAGIA:
        return {}
    t = j.tab("mxspldd" if kit == "DRAGON_DISCIPLE" else mc.MAGIA[num])
    r = t.get(str(nivel)) or (t[max(t, key=int)] if nivel > int(max(t, key=int)) else {})
    extra = 1 if kit == "DRAGON_DISCIPLE" or classe == "MAGE" and kit not in ("MAGE", "WILDMAGE") else 0
    return {int(c): int(x) + extra for c, x in r.items() if int(x)}


def bichos(j, kit, nivel, thac0, ca_alvo):
    """(a melhor forma, o melhor animal) em dano por rodada JA com a chance de acertar: a tabela de KITS-FORMAS-DRUIDA.md supoe que todo golpe acerta"""
    if "bichos" not in j.t:
        j.t["bichos"], k = {}, None
        for x in (jc.RAIZ / "docs/KITS-FORMAS-DRUIDA.md").read_text(encoding="utf-8").splitlines():
            if x.startswith("## "):
                k = jc.SECAO.get(x[3:].strip())
            c = [y.strip() for y in x.strip("|").split("|")]
            if k and x.startswith("|") and (m := re.search(r"\(([\d, ]+)(?:; degrau (\d+))?\)", c[0])):
                proprio = re.match(r"TAC0 (\d+) \+(\d+)", c[5])
                mais = int(re.search(r"\+(\d+)$", c[5])[1])
                j.t["bichos"].setdefault(k, []).append((int(m[2] or m[1].split(",")[0]), bool(m[2]), int(proprio[1]) if proprio else None, mais, float(c[9].replace(",", "."))))
    f = [(animal, media * mc.acerto((t if t is not None else thac0) - mais, ca_alvo)) for n, animal, t, mais, media in j.t["bichos"].get(kit, ()) if n <= nivel]
    return max([x for a, x in f if not a] or [0]), max([x for a, x in f if a] or [0])


def do_poder(j, nome, nivel, fundo=0):
    """{acerto, dano, armadura, ataque} que o .spl da a quem o recebe, na habilidade deste nivel"""
    s = dict.fromkeys(("acerto", "dano", "armadura", "ataque"), 0)
    d = j.l.ler(nome.lower(), "spl") or b""
    if len(d) < 0x72 or fundo > 3:
        return s
    a, q = struct.unpack_from("<IH", d, 0x64)
    fx, = struct.unpack_from("<I", d, 0x6A)
    boas = [i for i in range(q) if struct.unpack_from("<H", d, a + 40 * i + 0x10)[0] <= max(nivel, 1)] or [0]
    n, ini = struct.unpack_from("<HH", d, a + 40 * boas[-1] + 0x1E)
    vistos = set()
    for e in range(ini, ini + n):
        o = fx + 48 * e
        op, = struct.unpack_from("<H", d, o)
        p1, p2 = struct.unpack_from("<ii", d, o + 4)
        r = res(d[o + 0x14:o + 0x1C])
        if (op, p1, p2, r) in vistos:  # o mesmo efeito escrito para dois publicos (aliado e equipe) conta uma vez
            continue
        vistos.add((op, p1, p2, r))
        if op in (54, 278) and p2 == 0:
            s["acerto"] += p1
        elif op == 73 and p2 == 0:
            s["dano"] += p1
        elif op == 0:
            s["armadura"] += p1
        elif op == 1 and p2 == 0:
            s["ataque"] += mc.ATAQUES.get(p1, 0)
        elif op == 22:  # sorte: no acerto e no dano
            s["acerto"] += p1
            s["dano"] += p1
        elif op in (146, 148, 272, 326) and r and r != nome.lower():
            for k, v in do_poder(j, r, nivel, fundo + 1).items():
                s[k] = max(s[k], v)
    return s


def dano_a_mais(j, nome, ext, nivel, fundo=0):
    """(dano medio que o recurso causa em quem leva o golpe, ha trava de uma vez por rodada?), seguindo .eff e .spl"""
    d = j.l.ler(nome.lower(), ext) or b""
    if fundo > 5:
        return 0, False
    if ext == "eff":
        efs = [(struct.unpack_from("<I", d, 0x10)[0], struct.unpack_from("<i", d, 0x1C)[0], struct.unpack_from("<ii", d, 0x34), res(d[0x30:0x38]))] if len(d) >= 0x38 else []
        return next((dano_a_mais(j, r, "spl", nivel, fundo + 1) for op, _, _, r in efs if op in (146, 148, 326) and r), (0, False))
    if len(d) < 0x72:
        return 0, False
    a, q = struct.unpack_from("<IH", d, 0x64)
    fx, = struct.unpack_from("<I", d, 0x6A)
    boas = [i for i in range(q) if struct.unpack_from("<H", d, a + 40 * i + 0x10)[0] <= max(nivel, 1)] or [0]
    n, ini = struct.unpack_from("<HH", d, a + 40 * boas[-1] + 0x1E)
    soma, trava = 0, False
    for o in range(fx + 48 * ini, fx + 48 * (ini + n), 48):
        op, = struct.unpack_from("<H", d, o)
        if op == 12:
            vezes, lados = struct.unpack_from("<II", d, o + 0x1C)
            soma += struct.unpack_from("<i", d, o + 4)[0] + vezes * (lados + 1) / 2
        elif op in (318, 324) and res(d[o + 0x14:o + 0x1C]) == nome.lower():
            trava = True
    return soma, trava


def gasta_se(j, eff):
    """o 248 vale para um golpe so? Entao o feitico que ele chama tira o poder de quem bateu (321 no alvo 9)"""
    d = j.l.ler(eff.lower(), "eff") or b""
    b = j.l.ler(res(d[0x30:0x38]).lower(), "spl") or b"" if len(d) >= 0x38 else b""
    return len(b) > 0x72 and any(struct.unpack_from("<HB", b, o) == (321, 9) for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48))


def efeitos_de(d):
    return [(struct.unpack_from("<H", d, o)[0], res(d[o + 20:o + 28])) for o in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 47, 48)] if len(d) > 0x72 else []


def no_golpe(j, nome, nivel, fundo=0):
    """o melhor 248 deste feitico, tambem por dentro da porta que confere a classe (326)"""
    achado = 0, False
    for op, r in efeitos_de(j.l.ler(nome.lower(), "spl") or b""):
        if op == 248:
            achado = max(achado, dano_a_mais(j, r, "eff", nivel))
        elif op in (146, 326) and r and r != nome.lower() and fundo < 3:
            achado = max(achado, no_golpe(j, r, nivel, fundo + 1))
    return achado


def golpe_a_mais(j, clab, nivel):
    """(dano, trava) do melhor poder de sempre que poe dano em todo golpe corpo a corpo (efeito 248), ate este nivel: o degrau novo tira o velho"""
    return max([(0, False)] + [no_golpe(j, v[3:], nivel) for hab in j.tab(clab).values() for v in {hab.get(str(n), "****") for n in range(1, nivel + 1)} if v[:3] == "AP_"])


def cancoes(j, clab, nivel):
    """as cancoes que a tabela da ate este nivel, com o que cada uma da"""
    out = {}
    for hab in j.tab(clab).values():
        for n in range(1, nivel + 1):
            v = hab.get(str(n), "****")
            d = (j.l.ler(v[3:].lower(), "spl") or b"") if v[:3] in ("GA_", "AP_") else b""
            for op, r in ((struct.unpack_from("<H", d, o)[0], res(d[o + 20:o + 28])) for o in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 47, 48)) if len(d) > 0x72 else ():
                if op == 251 and r:
                    out[r] = do_poder(j, r, nivel)
    return out


def usos_do_dia(j, clab, nivel, classe=0, kit=0x4000):
    """{poder: usos por dia} que a tabela da ate este nivel: o GA_ direto e o AP_ que da (171) ou tira (172) outro, tambem por dentro da porta que confere a classe (326): e por ela que a classe sem kit recebe"""
    c = {}

    def abrir(nome, fundo=0):
        for op, p1, p2, _, r in mc.efeitos_spl(j.l.ler(nome, "spl") or b"", nivel):
            if op == 171:
                c[r] = c.get(r, 0) + 1
            elif op == 172:
                c.pop(r, None)
            elif op == 326 and r and r != nome and fundo < 3 and j.vale(p2, p1, classe, kit, nivel):
                abrir(r, fundo + 1)

    for hab in j.tab(clab).values():
        for n in range(1, nivel + 1):
            v = hab.get(str(n), "****")
            if v[:3] == "GA_":
                c[v[3:].lower()] = c.get(v[3:].lower(), 0) + 1
            elif v[:3] == "AP_":
                abrir(v[3:].lower())
    return c


def abrir_poder(j, nome, nivel, fundo=0):
    """(em quem se lanca, [(op, alvo, p1, p2, dura, (dados, lados), recurso)]) da habilidade deste nivel, por dentro do 146"""
    d = j.l.ler(nome, "spl") or b""
    if len(d) < 0x72:
        return 0, []
    a, q = struct.unpack_from("<IH", d, 0x64)
    fx, = struct.unpack_from("<I", d, 0x6A)
    h = a + 40 * ([i for i in range(q) if struct.unpack_from("<H", d, a + 40 * i + 0x10)[0] <= max(nivel, 1)] or [0])[-1]
    n, ini = struct.unpack_from("<HH", d, h + 0x1E)
    l = []
    for o in range(fx + 48 * ini, fx + 48 * (ini + n), 48):
        op, = struct.unpack_from("<H", d, o)
        r = res(d[o + 0x14:o + 0x1C])
        if op == 146 and r and r != nome and fundo < 3:
            l += abrir_poder(j, r, nivel, fundo + 1)[1]
        else:
            l.append((op, d[o + 2], *struct.unpack_from("<iiI", d, o + 4)[:2], struct.unpack_from("<I", d, o + 0xE)[0], struct.unpack_from("<II", d, o + 0x1C), r))
    return d[h + 0xC], l


ATIVADOS = "acerto", "dano", "armadura", "ataque", "fis", "rm", "prot", "vida"


def ativados(poderes, nivel, lutas, juntos, forca_tab, con_tab, no_golpe_de=lambda r: (0, False)):
    """o que os poderes de uso por dia dao, em media por rodada do dia: [(usos, em quem se lanca, efeitos)].
    Reforco vale pela parte das rodadas em que dura (um uso cobre uma luta, ou mais se durar ate a proxima); dano gasta a rodada, como a magia; cura e vida emprestada se repartem pelas lutas. 18 = a ficha de base das duas tabelas"""
    s = dict.fromkeys(ATIVADOS, 0.)
    s["golpes"], s["solto"] = [], 0.  # solto: o dano que sai junto do golpe seguinte e acaba, em media por rodada
    for usos, lanca, efs in poderes:
        fere = 0
        for op, alvo, p1, p2, dura, (vezes, lados), r in efs:
            if alvo == 2 and p1 < 0 or usos <= 0:  # enfraquecer o inimigo fica fora da conta
                continue
            dados = vezes * (lados + 1) / 2
            if op == 12:
                fere += p1 + dados if alvo == 2 and dura == 0 else 0  # o que fere o proprio dono, depois da luta, nao conta
                continue
            if op == 17 and p2 == 0:
                s["vida"] += (p1 + dados) * usos / lutas
                continue
            f = min(1, usos * (max(1, dura // ENTRE_LUTAS) if dura >= 6 * RODADAS else dura / 6 / RODADAS) / lutas)
            if op in (54, 278) and p2 == 0:
                s["acerto"] += f * p1
            elif op == 73 and p2 == 0:
                s["dano"] += f * p1
            elif op == 250:  # todo golpe no maximo: 8 no lugar da media do 1d8
                s["dano"] += f * 3.5
            elif op == 248:
                a_mais, uma = no_golpe_de(r)
                if uma:
                    s["solto"] += a_mais * min(usos, lutas * RODADAS) / (lutas * RODADAS)
                else:
                    s["dano"] += f * a_mais
            elif op == 0 and p2 == 0:
                s["armadura"] += f * p1
            elif op == 1 and p2 == 0:
                s["ataque"] += f * mc.ATAQUES.get(p1, 0)
            elif op in (86, 87, 88, 89) and p2 == 0:
                s["fis"] += f * p1 / 4
            elif op == 166 and p2 == 0:
                s["rm"] += f * p1
            elif op in (33, 34, 35, 36, 37) and p2 == 0:
                s["prot"] += f * p1 / 5
            elif op == 325:
                s["prot"] += f * p1
            elif op == 44 and p2 == 0:
                antes, depois = forca_tab[18], forca_tab[min(18 + p1, max(forca_tab))]
                s["acerto"] += f * (depois[0] - antes[0])
                s["dano"] += f * (depois[1] - antes[1])
            elif op == 10 and p2 == 0:
                s["vida"] += f * (con_tab[min(18 + p1, max(con_tab))] - con_tab[18]) * min(nivel, 9)
            elif op == 18 and p2 in (0, 3):
                s["vida"] += p1 * min(1, usos / lutas)
        if fere:
            s["golpes"] += [fere * METADE * (juntos if lanca in (4, 5) else 1)] * usos
    return s


def tabelas_de_atributo(j, guerreiro):
    """({Forca: (acerto, dano)}, {Constituicao: vida por nivel}) a partir da ficha de base, que fica no 18"""
    d = 0 if guerreiro else 1  # quem nao e guerreiro parte de Forca 17: o 19 daqui e o 18 da tabela
    f = {int(k) + d: (int(v["TO_HIT"]), int(v["DAMAGE"])) for k, v in j.tab("strmod").items() if int(k) + d > 18}
    c = {int(k): int(v["WARRIOR" if guerreiro else "OTHER"]) for k, v in j.tab("hpconbon").items() if int(k) > 18}
    ac, da, con = ATRIBUTO["guerreiro" if guerreiro else "outros"]
    return {18: (ac, da), **f}, {18: con, **c}


def ler(j, quem, nivel, cenario=(1, 4)):
    """o que o jogo da a um kit neste nivel, antes da raca e dos atributos: a parte cara da conta"""
    juntos, lutas = cenario
    vez = lutas * RODADAS
    r = j.olhos({**j.medir(*quem, nivel), "clab": quem[2]})
    ca_alvo, mais = mc.referencia(nivel)
    seco = int(j.tab("thac0")[r["classe"]][str(nivel)])
    forma, animal = bichos(j, r["kit"], nivel, seco, ca_alvo)
    dia = sorted((max(MAGIA[c], AREA[c] * juntos * (juntos > 1)) * METADE for c, n in espacos(j, r["kit"], r["classe"], nivel).items() for _ in range(n)), reverse=True)[:vez]
    kit = next((int(x["KITIDS"], 0) for x in j.kits.values() if x["ROWNAME"].upper() == r["kit"]), 0x4000) if r["kit"] != r["classe"] else 0x4000
    abertos = [(u, *abrir_poder(j, p, nivel)) for p, u in usos_do_dia(j, quem[2], nivel, quem[1], kit).items()]
    at = ativados(abertos, nivel, lutas, juntos, *tabelas_de_atributo(j, r["classe"] in GUERREIROS), lambda e: (dano_a_mais(j, e, "eff", nivel)[0], gasta_se(j, e)))
    dia = sorted(dia + at["golpes"], reverse=True)[:vez]
    return {"r": r, "nivel": nivel, "veste": veste(j, r), "ativo": at, "vez": vez, "ca_alvo": ca_alvo, "mais": mais, "forma": forma, "animal": animal, "a_mais": golpe_a_mais(j, quem[2], nivel), "dia": dia, "cancoes": cancoes(j, quem[2], nivel) if r["classe"] == "BARD" else {}}


def veste(j, r):
    """a classe de armadura da melhor armadura comum que o kit pode usar, ou a que a classe conjura"""
    c, k = r["classe"], r["kit"]
    if c in ("MAGE", "SORCERER", "BARD", "MONK"):
        return ARMADURA[c]
    linha = j.kits.get(k) if k != c else None
    mascara = int(linha["UNUSABLE"], 16) if linha else 0
    return next((ca for a, ca in VESTE if jc.usavel(j.l.ler(a, "itm"), jc.BIT[c], mascara)), 10)


# o que a raca muda; o humano e o zero. acerto, dano e vida ja sao os do atributo final
HUMANO = {"destreza": DESTREZA, "vida1": 0, "salvamento": 0, "resistencia": 0, "natural": 10, "armadura": 0, "leva": 0}


def fechar(b, raca=None, altura=None):
    """um membro da equipe em numeros; altura = o nivel dos inimigos, quando nao e o dele"""
    r, nivel, mais, vez, ca_alvo, dia = b["r"], b["nivel"], b["mais"], b["vez"], b["ca_alvo"], b["dia"]
    ac, da, con = ATRIBUTO["guerreiro" if r["classe"] in GUERREIROS else "outros"]
    x = {**HUMANO, "acerto": ac, "dano": da, "vida": con, **(raca or {})}
    at = {**dict.fromkeys((*ATIVADOS, "solto"), 0), **b.get("ativo", {})}
    r = {**r, "dano": r["dano"] + at["dano"], "thac0": r["thac0"] - at["acerto"], "apr": min(r["apr"] + at["ataque"], 5), "ca": r["ca"] + at["armadura"],
         "fis": r["fis"] + at["fis"], "rm": r["rm"] + at["rm"], "prot": r["prot"] - at["prot"], "vida": r["vida"] + at["vida"]}
    por_golpe, chance = r["dano"] + x["dano"], mc.acerto(r["thac0"] - x["acerto"], ca_alvo)
    # um golpe pelas costas por luta: depois dele o ladrao esta a vista
    golpe = max(r["apr"] * por_golpe * chance + (r["costas"] - 1) * (4.5 + mais) * chance / RODADAS, b["forma"])
    mais_dano, trava = b["a_mais"]
    golpe += mais_dano * (1 - (1 - chance) ** r["apr"] if trava else r["apr"] * chance)
    dano = sum(max(x, golpe) for x in dia + [0] * (vez - len(dia))) / vez
    base = r["ca_base"] if r["ca_base"] is not None else 10
    ca = min(base, b.get("veste", ARMADURA.get(r["classe"], 3)), x["natural"]) - r["ca"] - mais - x["destreza"] - x["armadura"]  # armadura melhora como a arma
    inimigo = 20 - (altura or nivel)  # o inimigo da altura acerta como guerreiro do mesmo nivel
    leva_g = mc.acerto(inimigo, ca) * (1 - min(r["fis"], 90) / 100)
    leva_g *= 1 + x["leva"] / (4.5 + mais + 2)  # pontos a mais que cada golpe do inimigo da altura tira (ficha de espada longa, +2 de Forca)
    leva_m = (1 - min(r["rm"] + x["resistencia"], 100) / 100) * (1 - (21 - min(max(r["prot"] - x["salvamento"], 2), 20)) / 20 / 2)
    return {"kit": r["kit"], "classe": r["classe"], "nivel": nivel, "dano": dano + b["animal"] + at["solto"], "vida": (r["vida"] + x["vida1"] + x["vida"] * min(nivel, 9)) / (.75 * leva_g + .25 * leva_m), "golpes": 0 if dia and dia[0] > golpe else r["apr"],
            "por_golpe": por_golpe, "acerto": chance, "cancoes": b["cancoes"], "inimigo": inimigo, "ca": ca, "pv": r["vida"] + x["vida1"] + x["vida"] * min(nivel, 9),
            "leva_g": leva_g, "leva_m": leva_m, "rm": min(r["rm"] + x["resistencia"], 100)}


def medir(j, quem, nivel, cenario=(1, 4)):
    return fechar(ler(j, quem, nivel, cenario))


CANCAO = "acerto", "dano", "armadura", "ataque"


def com_cancao(m, c):
    """(dano, vida) deste membro com esta cancao no ar; guardado nele, que a busca pergunta milhares de vezes"""
    g = m.setdefault("com_cancao", {})
    if c not in g:
        acerto, dano, armadura, ataque = c
        a_mais = dano * m["golpes"] * m["acerto"] + acerto / 20 * m["golpes"] * m["por_golpe"] + ataque * m["por_golpe"] * m["acerto"] if m["golpes"] else 0
        g[c] = m["dano"] + a_mais, m["vida"] * (mc.acerto(m["inimigo"], m["ca"]) / mc.acerto(m["inimigo"], m["ca"] - armadura) * .75 + .25)
    return g[c]


def forca(time):
    """raiz(dano x vida), com o melhor cantor cantando, se render mais que ele lutando"""
    topo = sum(m["dano"] for m in time) * sum(m["vida"] for m in time)
    for m in time:
        if m["cancoes"]:
            if "sons" not in m:
                m["sons"] = {tuple(c[k] for k in CANCAO) for c in m["cancoes"].values()}
            for c in m["sons"]:
                d = v = 0
                for x in time:
                    dx, vx = com_cancao(x, c)
                    v += vx
                    d += dx if x is not m else 0
                topo = max(topo, d * v)
    return topo ** .5


def melhor(membros, sem=(), com=None):
    """(forca, equipe) da melhor equipe de 6 kits diferentes sem os de `sem` e, se pedido, com um dos de `com`"""
    pode = [m for m in membros if m["kit"] not in sem]
    achada = (0, [])
    for fixo in ([m for m in pode if m["kit"] in com] if com else [None]) + [m for m in pode if m["cancoes"] and not com]:
        resto, n = [m for m in pode if m is not fixo], 6 - (fixo is not None)
        for k in range(41):  # dano + peso x vida, com o peso varrido: acha o topo do produto de duas somas
            p = 10 ** (k / 10 - 3)
            t = sorted(resto, key=lambda m: -(m["dano"] + p * m["vida"]))[:n] + ([fixo] if fixo else [])
            achada = max(achada, (forca(t), t), key=lambda x: x[0])
    # troca um por um ate nao melhorar: a cancao muda quem vale a pena
    mudou = True
    while mudou:
        mudou = False
        for i, m in enumerate(achada[1]):
            for x in pode:
                t = [*achada[1][:i], x, *achada[1][i + 1:]]
                if x in achada[1] or com and not any(y["kit"] in com for y in t):
                    continue
                if (f := forca(t)) > achada[0] * 1.0001:
                    achada, mudou = (f, t), True
                    break
            if mudou:
                break
    return achada


def julgar(membros):
    """(forca do topo, equipe, {grupo: (sem ele, com ele)}) num nivel; o grupo e um kit, uma classe inteira ou uma familia"""
    grupos = {m["kit"]: {m["kit"]} for m in membros}
    for c in {m["classe"] for m in membros}:
        grupos[f"classe {c}"] = {m["kit"] for m in membros if m["classe"] == c}
    for f, cs in FAMILIA.items():
        grupos[f"familia {f}"] = {m["kit"] for m in membros if m["classe"] in cs}
    r = {g: (melhor(membros, ks), melhor(membros, (), ks)) for g, ks in grupos.items()}
    topo = max([melhor(membros)] + [x for p in r.values() for x in p], key=lambda x: x[0])
    return topo[0], topo[1], {g: (a[0] / topo[0], b[0] / topo[0]) for g, (a, b) in r.items()}


def abrir_jogo(jogo, fonte=False):
    """o jogo como esta; com fonte=True, com o 2190 desta pasta por cima, so na leitura: mede a mudanca antes de instalar (a leva leva duas horas, isto leva segundos)"""
    j = jc.Juiz(jogo, (jc.RAIZ / "docs/KITS-FORMAS-DRUIDA.md").read_text(encoding="utf-8"))
    if not fonte:
        return j
    import classes_do_livro as cl
    m, ler = cl.montar(j.l), j.l.ler
    novos = {**{(n.lower(), "spl"): b for n, (b, _) in m.spl.items()}, **{(n.lower(), "eff"): b for n, b in m.eff.items()}}
    j.l.ler = lambda nome, ext: novos.get((nome.lower(), ext)) or ler(nome, ext)
    j.spl.clear()
    for kit, _, clab in j.classes():
        if kit in m.linhas and clab:
            trocar_linhas(j.tab(clab), cl.CODIGO[kit], [p.troca[0] for p in cl.pl.PODERES if p.kit == kit and p.troca], m.linhas[kit])
    return j


def trocar_linhas(tab, codigo, trocados, linhas):
    """tira de uma tabela de niveis as linhas que o 2190 pos (UV, codigo do kit e numero) e as dos poderes que ele troca, e poe as novas"""
    velha = re.compile(rf"(AP|GA)_(UV{codigo}\d.*|{'|'.join(map(re.escape, trocados)) or '-'})", re.I)
    for k in [k for k, h in tab.items() if any(velha.fullmatch(v) for v in h.values())]:
        del tab[k]
    for i, l in enumerate(linhas):
        tab[f"NOVA{i}"] = {str(n): v for n, v in l.items()}


def um(x):
    """[(cenario, nivel, topo, nomes, grupos, membros)] de um nivel, em todos os cenarios: abrir o jogo custa mais que a conta, entao abre uma vez so"""
    jogo, n, fonte = x
    j = abrir_jogo(jogo, fonte)
    saida = []
    for cenario in CENARIOS:
        ms = [medir(j, q, n, cenario) for q in j.classes()]
        f, t, g = julgar(ms)
        saida.append((cenario, n, f, sorted(m["kit"] for m in t), g, ms))
    return saida


def resumo(contas):
    """({grupo: {nivel: [parte da forca sem ele, por cenario]}} dos obrigatorios em algum cenario, {grupo: a melhor parte com ele} dos mortos)"""
    ob, com = {}, {}
    for _, n, _, _, g, _ in contas:
        for k, (s, c) in g.items():
            ob.setdefault(k, {}).setdefault(n, []).append(s)
            com[k] = max(com.get(k, 0), c)
    return ob, {k: v for k, v in com.items() if v < FOLGA}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--niveis", default="1,5,10,20,30")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--fonte", action="store_true", help="mede com o 2190 desta pasta por cima do jogo, sem instalar")
    ap.add_argument("--ver", action="store_true", help="mostra os numeros de cada membro")
    a = ap.parse_args(argv)
    niveis = [int(x) for x in a.niveis.split(",")]
    with ProcessPoolExecutor(4) as p:
        contas = [c for cs in p.map(um, [(a.jogo, n, a.fonte) for n in niveis]) for c in cs]
    l = []
    for (juntos, lutas), n, f, t, _, ms in contas:
        if a.ver:
            for m in sorted(ms, key=lambda m: -m["dano"] * m["vida"]):
                print(f"{n:2} {juntos} {lutas} {m['kit']:18} dano {m['dano']:6.1f} vida {m['vida']:7.1f} canta {[tuple(c.values()) for c in m['cancoes'].values()]}")
        l.append(f"nivel {n:2}, {juntos} inimigo(s), {lutas} lutas por dia: " + ", ".join(t))
    sem, mortos = resumo(contas)
    ob = {k: {n: x for n, x in v.items() if max(x) < FOLGA} for k, v in sem.items()}
    ob = {k: v for k, v in ob.items() if v}
    papel = {k: ob.pop(k) for k in list(ob) if k.startswith("familia ")}  # papel, e nao classe: a lei do P341 fala de classe e kit. Diz, mas nao reprova
    alguns = {k: sum(x < FOLGA for v in sem[k].values() for x in v) for k in sem if k not in ob and k not in papel}
    l += [f"OBRIGATORIO {k}: sem ele a melhor equipe fica em " + ", ".join(f"{min(x):.0%} a {max(x):.0%} (nivel {n})" for n, x in v.items()) for k, v in ob.items()]
    l += [f"papel que faz falta (nao reprova): {k}, " + ", ".join(f"{min(x):.0%} a {max(x):.0%} (nivel {n})" for n, x in v.items()) for k, v in papel.items()]
    l += [f"MORTO {k}: com ele a melhor equipe nunca passa de {v:.0%}" for k, v in mortos.items()]
    l += [f"so em alguns cenarios: {k} ({v} de {len(contas)})" for k, v in alguns.items() if v]
    l.append(f"{len(ob)} obrigatorios, {len(mortos)} mortos, de {len(sem)} (kits, classes e familias)")
    print("\n".join(l))
    if a.md:
        a.md.write_text("# A equipe de seis (P341)\n\nGerado por `ferramentas/equipe_de_seis.py JOGO --md`. Conta de papel, sem partida; as regras e os limites estão no cabeçalho do programa.\n\n```\n" + "\n".join(l) + "\n```\n", encoding="utf-8")
    return int(bool(ob or mortos))


if __name__ == "__main__":
    sys.exit(main())
