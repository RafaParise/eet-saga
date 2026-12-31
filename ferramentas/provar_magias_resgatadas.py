#!/usr/bin/env python3
"""provar_magias_resgatadas.py - P392, numa COPIA com o componente 2745: Tremor de Terra, Matador Fantasmal e Neblina Mental lancados de verdade e lidos no save.

  tremor-mago, tremor-druida   inimigo e aliado perto: 1 a 6 de dano e caidos por 6 s; quem passa na salvaguarda, quem esta a mais de 3 m e o lancador: nada
  matador    falha nas duas: morre; falha so na 1a: perde 3 a 18 e vive; passa na 1a, morto-vivo e golem: nada
  neblina    quem falha: -10 so contra Encantamento e Ilusao, e quem passa: nada, nas rodadas seguintes tambem; fora dela a pena nao se renova, resta por ate 72 s e acaba; quem sai e volta testa de novo
  nuvem      criaturas novas entram na nevoa de 20 em 20 s: ate os 180 s ela age, depois acabou (~5 min)
As criaturas uvmz* so existem na copia durante a partida. Em cada trio vale a maioria: o dado natural 1 ou 20 pode virar uma delas. Imunidade, lancador e prazo nao tem dado: valem para todos.
Nao mede: o -1 a cada 4 niveis do Matador, nem uma magia de Encantamento lancada por cima da Neblina (le o efeito na ficha: 346, escolas 4 e 5).
Uso: python3 ferramentas/provar_magias_resgatadas.py COPIA DESTINO [--so CASO ...] [--so-comparar]      ~6 min tudo, duas partidas por vez
Saida 0 = tudo certo; 1 = algo diferente; 2 = sem prova (faltou save, ou a cena nao saiu como devia)
"""
import argparse
import json
import shutil
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos/univo-core/entregas-eet")]
import provar_risco as r  # noqa: E402

mm, v, p, E, LANCA = r.mm, r.v, r.p, r.E, r.LANCA
VIDA, DUVIDA = mm.VIDA, "SEM PROVA"
CENTRO, FORA, ALEM = (1230, 720), (860, 860), (1000, 760)  # chao livre na bg2600 (31/12): o centro da cena, fora da nevoa, fora do tremor
RAIO_TREMOR, RAIO_NEVOA = 171, 341  # dos projeteis uvmt10 e uvmfneb
ROSCA = [(0, -45), (70, 0), (-70, 0), (0, 45), (60, 40), (-60, 40), (60, -40), (-60, -40), (110, 15), (-110, 15), (25, 60)]
MORTO = 0xFC0  # estados de morte da ficha
FALHA, PASSA = 40, 0  # o jogo le o byte SEM sinal: com -20 (236) quem devia passar falhava sempre (31/12)
BONUS = {33: "morte", 36: "sopro", 37: "feitico"}  # opcodes que somam 20 na salvaguarda: com 0 na ficha, o -5 do Matador ainda derrubava 1 em 5
# letra: (salvaguarda contra morte, as outras, lado, {posicao da ficha: valor})
TIPOS = {"f": (FALHA, FALHA, 255, {}), "a": (FALHA, FALHA, 6, {}), "p": (PASSA, PASSA, 255, {}), "s": (PASSA, FALHA, 255, {}), "l": (FALHA, FALHA, 255, {}),
         "u": (FALHA, FALHA, 255, {0x271: 4}), "g": (FALHA, FALHA, 255, {0x272: 144})}  # u = morto-vivo, g = golem: as linhas 1 e 27 da splprot
TRIO = lambda letra: [f"{letra}{i}" for i in (1, 2, 3)]  # noqa: E731
PERTO = {"tremor": TRIO("f") + TRIO("a") + TRIO("p"), "matador": TRIO("f") + TRIO("s") + TRIO("p") + ["u1", "g1"], "neblina": TRIO("f") + TRIO("p") + ["u1", "g1"]}
MOMENTOS = [f"f{i}" for i in range(1, 7)]  # na nuvem, um par por momento: f1x e f1y
FIM_NEVOA, MARGEM = 180, 8  # s; a nuvem comeca um pouco depois da ordem
IDADE = 14  # s de jogo, no maximo, entre a criatura nascer e o save dela
MAGIAS = {"tremor-mago": ("sppr523", 1), "tremor-druida": ("sppr523", 2), "matador": ("spwi707", 1), "neblina": ("spwi804", 1), "nuvem": ("spwi804", 1)}
PECAS = ("uvmnebp", "uvmnebt", "uvmnebr")
CASOS = ["nuvem", "tremor-mago", "tremor-druida", "matador", "neblina"]  # a mais longa primeiro, com as outras ao lado


def nome(quem):
    return "uvmz" + quem


def magias(copia):
    """{caso: arquivo da magia}, pelo que o gerador escreveu: o numero pode mudar na versao final"""
    fs = json.loads((copia / "univo_eet/magias_resgatadas/feitas.json").read_text(encoding="utf-8"))
    por = {(f["iwd"], f["tipo"]): f["spl"].lower() for f in fs}
    return {c: por[x] for c, x in MAGIAS.items()}


def criaturas():
    out = {q for x in PERTO.values() for q in x} | {"l1", "l2", "l3"}
    return sorted(out | {m + z for m in MOMENTOS for z in "xy"})


def ficha(l, quem):
    morte, outras, lado, mais = TIPOS[quem[0]]
    b = bytearray(mm.alvo(l, "a"))
    b[0x54:0x59] = bytes([morte] + [outras] * 4)
    b[0x270] = lado
    for onde, x in mais.items():
        b[onde] = x
    b[0x280:0x2A0] = nome(quem).encode().ljust(32, b"\0")
    o, n = struct.unpack_from("<II", b, 0x2C4)
    novos = [op for op in BONUS if (morte if op == 33 else outras) == PASSA]
    if novos and (b[0x33] != 1 or o + 264 * n != len(b)):
        raise ValueError("a lista de efeitos do ogre01 nao esta no fim da ficha: nao da para somar o bonus")
    for op in novos:
        ef = bytearray(264)
        struct.pack_into("<IIIiIII", ef, 8, op, 1, 0, 20, 0, 9, 0)
        struct.pack_into("<HH", ef, 0x24, 100, 0)
        b += ef
    struct.pack_into("<I", b, 0x2C8, n + len(novos))
    return bytes(b)


def postos(copia):
    l = mm.gm.Leitor(copia)
    return p.quieto(copia) | {copia / f"override/{nome(q)}.cre": ficha(l, q) for q in criaturas()}


# ---- a cena: [(ms de espera depois, Lua)]
SALVA = E("SaveGame(1)")
ponto = lambda x: f"[{x[0]}.{x[1]}]"  # noqa: E731


def cria(quem, onde):
    return 400, E(f'ActionOverride(Player1,CreateCreature("{nome(quem)}",{ponto(onde)},0))')


def pula(quem, onde):
    return 200, E(f'ActionOverride("{quem}",JumpToPoint({ponto(onde)}))')


def em_volta(i):
    return CENTRO[0] + ROSCA[i][0], CENTRO[1] + ROSCA[i][1]


def lanca(spl, onde="Myself", espera=2500):
    ordem = "ReallyForceSpellPointRES" if onde.startswith("[") else "ReallyForceSpellRES"
    return espera, E(f'ActionOverride("{LANCA}",{ordem}("{spl.upper()}",{onde}))')


def fases(caso, spl):
    out = [(800, "uvLog('comeca')"), (900, "game:SelectAll() game:CenterOnGroupLeader()")]
    nasce = [cria(q, em_volta(i)) for i, q in enumerate(PERTO.get(caso.split("-")[0], ()))]
    if caso.startswith("tremor"):
        out += [pula(LANCA, CENTRO), *nasce, *(cria(q, ALEM) for q in TRIO("l")), (2500, SALVA), lanca(spl, espera=1200), (1000, "uvLog('foto')"), (8000, SALVA), (2500, SALVA)]
    elif caso == "matador":
        out += [*nasce, (2500, SALVA), *(lanca(spl, f'"{nome(q)}"', 1500) for q in PERTO[caso]), (1500, "uvLog('foto')"), (2500, SALVA)]
    elif caso == "neblina":
        out += [*nasce, (2500, SALVA), lanca(spl, ponto(CENTRO), 5000), (1500, "uvLog('foto')"), (12000, SALVA), (2500, SALVA), (1500, "uvLog('dentro')")]
        out += [pula(nome(q), FORA) for q in TRIO("f") + TRIO("p")] + [(1500, "uvLog('saiu')"), (14000, SALVA)]
        out += [pula(nome(q), em_volta(3 + i)) for i, q in enumerate(TRIO("p"))] + [(9000, "uvLog('voltou')"), (2500, SALVA), (3000, E("AdvanceTime(100)")), (2500, SALVA)]
    else:
        out += [(2500, SALVA), lanca(spl, ponto(CENTRO), 17000)]
        out += [(20000, f"uvLog('passa {i}.')") for i in range(6)]
        for i, m in enumerate(MOMENTOS):
            out += [cria(m + "x", em_volta(1)), cria(m + "y", em_volta(2)), (9000, f"uvLog('entra {i}.')"), (2500, SALVA), (8000, f"uvLog('salvo {i}.')")]
    return out + [(500, "uvLog('fim')")]


def passos(caso):
    if caso == "nuvem":  # o jogo guarda 4 saves rapidos: copia depois de cada par de momentos. Um sinal por vez: cada um tem 40 s para vir
        return " ".join([f"log:UVREF.passa.{i}[.]" for i in range(6)]
                        + [f"log:UVREF.entra.{i}[.] foto:entra{i} log:UVREF.salvo.{i}[.]" + (f" saves:s{i},0" if i % 2 else "") for i in range(len(MOMENTOS))] + ["log:UVREF.fim"])
    if caso == "neblina":
        return "log:UVREF.foto foto:neblina log:UVREF.dentro saves:s0,0 log:UVREF.saiu log:UVREF.voltou log:UVREF.fim saves:s1,0"
    return f"log:UVREF.foto foto:{caso} log:UVREF.fim saves:s0,0"


# ---- a leitura
def efeitos(f, fontes, agora):
    """[(fonte, opcode, p1, especial, s que restam)] dos efeitos ainda vivos que essas magias deixaram na ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    out = []
    for z in range(o, o + 264 * n, 264):
        fonte = v.c.txt(f[z + 0x8C:z + 0x94]).lower()
        resta = struct.unpack_from("<I", f, z + 0x20)[0] / 15 - agora
        if fonte in fontes and resta > 0:
            out.append((fonte, struct.unpack_from("<I", f, z + 8)[0], struct.unpack_from("<i", f, z + 0x14)[0], struct.unpack_from("<I", f, z + 0x40)[0], resta))
    return out


def bichos(save):
    """{quem: (ficha, (x, y))} das criaturas da prova nas areas do save, que troca a 1a letra do nome por *"""
    out = {}
    for n, a in mm.pi.area(next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes()).items():
        if n.upper().endswith(".ARE"):
            o, q = struct.unpack_from("<IH", a, 0x54)
            for z in range(o, o + 272 * q, 272):
                c = v.c.txt(a[z + 0x80:z + 0x88]).lower()
                if c[1:4] == "vmz":
                    onde, t = struct.unpack_from("<II", a, z + 0x88)
                    out[c[4:]] = (a[onde:onde + t], struct.unpack_from("<HH", a, z + 0x20))
    return out


def lidos(pasta):
    """[(relogio em s, ficha do lancador, bichos)] na ordem do relogio do jogo"""
    out = {}
    for s in pasta.glob("s*/000000001-*"):
        gam = v.gam_de(s).read_bytes()
        t = struct.unpack_from("<I", gam, 8)[0]
        if t not in out:
            out[t] = (t, {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(gam)}.get(LANCA), bichos(s))
    return [out[t] for t in sorted(out)]


vida = lambda f: struct.unpack_from("<H", f, 0x24)[0]  # noqa: E731
longe = lambda a, b=CENTRO: ((a[0] - b[0]) ** 2 + ((a[1] - b[1]) * 4 / 3) ** 2) ** 0.5  # noqa: E731  o chao e visto de lado: a altura vale 4/3


def morto(x):
    return x is None or bool(struct.unpack_from("<I", x[0], 0x20)[0] & MORTO) or vida(x[0]) == 0


def tremeu(f, spl, agora):
    perdeu, caido = VIDA - vida(f), [e for e in efeitos(f, (spl,), agora) if e[1] == 39]
    if not perdeu and not caido:
        return "nada"
    return "caido" if 1 <= perdeu <= 6 and len(caido) == 1 and caido[0][4] <= 6 else f"estranho: perdeu {perdeu}, caido {[round(e[4], 1) for e in caido]}"


def tocado(x, spl, agora):
    if morto(x):
        return "morto"
    perdeu = VIDA - vida(x[0])
    return "nada" if not perdeu else "ferido" if 3 <= perdeu <= 18 else f"estranho: perdeu {perdeu}"


def nevoa(f, spl, agora):
    """pena = as tres pecas do -10, e so elas; protegido = passou no teste; nada = nem um nem outro nem o ritmo da nuvem"""
    tem = efeitos(f, (*PECAS, spl), agora)
    pena = sorted((e[1], e[2], e[3]) if e[1] == 346 else (e[1], 0, 0) for e in tem if e[0] == "uvmnebp")
    guarda = [e for e in tem if e[:2] == ("uvmnebt", 206)]
    if not tem:
        return "nada"
    if pena == [(142, 0, 0), (346, -10, 4), (346, -10, 5)] and not guarda:
        return "pena"
    return "protegido" if not pena and len(guarda) == 1 else f"estranho: pena {pena}, protecoes {len(guarda)}"


def acaba(f, spl, agora, fonte):
    """relogio em que acaba o efeito daquela peca; None = nao tem"""
    fim = [e[4] + agora for e in efeitos(f, (fonte,), agora) if fonte != "uvmnebt" or e[1] == 206]
    return max(fim) if fim else None


def grupo(rotulo, estados, quer, todos=False):
    """(rotulo, veredito, texto): a maioria no estado certo e ninguem num estado que a magia nao preve; todos = sem folga para o dado"""
    certos = estados.count(quer)
    ok = certos == len(estados) if todos else 2 * certos > len(estados) and not any(x.startswith("estranho") for x in estados)
    return rotulo, "ok" if estados and ok else "ERRO", f"esperado {quer}, veio {estados}"


def faltou(caso, texto):
    return [(caso, DUVIDA, texto)]


def julga_tremor(caso, spl, ss):
    if len(ss) != 3 or not ss[0][2]:
        return faltou(caso, f"{len(ss)} saves de 3")
    (_, _, antes), (t1, eu, b1), (t2, _, b2) = ss
    trios = [("inimigo perto", "f", "caido"), ("aliado perto", "a", "caido"), ("passa na salvaguarda", "p", "nada"), ("a mais de 3 m", "l", "nada")]
    quem = [q for _, z, _ in trios for q in TRIO(z)]
    if eu is None or any(q not in b for q in quem for b in (antes, b1, b2)):
        return faltou(caso, f"faltam na cena: {[q for q in quem if any(q not in b for b in (antes, b1, b2))] or 'o lancador'}")
    fora = [q for q in quem if (longe(antes[q][1]) > RAIO_TREMOR + 25 if q[0] == "l" else longe(antes[q][1]) < RAIO_TREMOR - 15) is False]
    if fora or t2 - t1 <= 6:
        return faltou(caso, f"fora do lugar: {[(q, round(longe(antes[q][1]))) for q in fora]}; {t2 - t1} s entre os saves (mais de 6)")
    out = [grupo(f"{caso}: {rot}", [tremeu(b1[q][0], spl, t1) for q in TRIO(z)], quer, todos=z == "l") for rot, z, quer in trios]
    out.append((f"{caso}: o lancador", "ok" if vida(eu) == VIDA and not efeitos(eu, (spl,), t1) else "ERRO", f"vida {vida(eu)} de {VIDA}, efeitos {efeitos(eu, (spl,), t1)}"))
    de_pe = {q: (vida(b1[q][0]) - vida(b2[q][0]), len(efeitos(b2[q][0], (spl,), t2))) for q in quem}
    return out + [(f"{caso}: {t2 - t1} s depois, de pe e sem dano novo", "ok" if set(de_pe.values()) == {(0, 0)} else "ERRO", f"(vida perdida, efeitos): {de_pe}")]


def julga_matador(caso, spl, ss):
    if len(ss) != 2 or any(q not in ss[0][2] for q in PERTO[caso]):
        return faltou(caso, f"{len(ss)} saves de 2, ou criatura que nao nasceu")
    t, _, b = ss[1]
    ve = lambda qs: [tocado(b.get(q), spl, t) for q in qs]  # noqa: E731
    return [grupo("matador: falha nas duas", ve(TRIO("f")), "morto"), grupo("matador: falha so na 1a", ve(TRIO("s")), "ferido"), grupo("matador: passa na 1a", ve(TRIO("p")), "nada"),
            grupo("matador: morto-vivo", ve(["u1"]), "nada", True), grupo("matador: golem", ve(["g1"]), "nada", True)]


def julga_neblina(caso, spl, ss):
    if len(ss) != 6 or any(q not in b for q in PERTO[caso] for _, _, b in ss):
        return faltou(caso, f"{len(ss)} saves de 6, ou criatura que sumiu")
    _, a, b, c, d, e = [(t, z) for t, _, z in ss]
    f, pp = TRIO("f"), TRIO("p")
    ruim = [f"{q} a {round(longe(z[q][1]))} no save {i}" for i, z, qs, dentro in ((1, a[1], PERTO[caso], 1), (2, b[1], PERTO[caso], 1), (3, c[1], f + pp, 0), (4, d[1], f, 0), (4, d[1], pp, 1), (5, e[1], f, 0))
            for q in qs if (longe(z[q][1]) < RAIO_NEVOA - 20 if dentro else longe(z[q][1]) > RAIO_NEVOA + 20) is False]
    if ruim or e[0] - c[0] <= 72:
        return faltou(caso, f"fora do lugar: {ruim}; {e[0] - c[0]} s de fora ate o fim (mais de 72)")
    ve = lambda x, qs: [nevoa(x[1][q][0], spl, x[0]) for q in qs]  # noqa: E731
    fim = lambda x, q, peca: acaba(x[1][q][0], spl, x[0], peca)  # noqa: E731
    out = []
    for quando, x in (("na 1a rodada", a), (f"{b[0] - a[0]} s depois", b)):
        out += [grupo(f"neblina: falha, {quando}", ve(x, f), "pena"), grupo(f"neblina: passa, {quando}", ve(x, pp), "protegido"),
                grupo(f"neblina: morto-vivo e golem, {quando}", ve(x, ["u1", "g1"]), "nada", True)]
    # daqui em diante, so quem cada um era dentro da nevoa: quem o dado virou ja foi contado acima
    pena, livre = [q for q in f if ve(b, [q]) == ["pena"]], [q for q in pp if ve(b, [q]) == ["protegido"]]
    igual = {q: (fim(a, q, "uvmnebt"), fim(b, q, "uvmnebt")) for q in livre if ve(a, [q]) == ["protegido"]}
    out.append(("neblina: quem passou nao testa de novo la dentro", "ok" if igual and all(x == y for x, y in igual.values()) else "ERRO", f"fim da protecao nos dois saves {igual}"))
    resta = {q: None if (z := fim(c, q, "uvmnebp")) is None else round(z - c[0], 1) for q in pena}
    out.append(("neblina: a pena continua ao sair", "ok" if resta and all(z is not None and z <= 72 for z in resta.values()) else "ERRO", f"s que restam ao sair {resta} (cada rodada sorteia de 12 a 72)"))
    renova = {q: (fim(c, q, "uvmnebp"), fim(d, q, "uvmnebp")) for q in pena}
    out.append(("neblina: fora dela a pena nao se renova", "ok" if renova and all(y is None or x == y for x, y in renova.values()) else "ERRO", f"fim da pena ao sair e {d[0] - c[0]} s depois {renova}"))
    out.append(grupo(f"neblina: {e[0] - c[0]} s fora, acabou", ["pena" if fim(e, q, "uvmnebp") else "nada" for q in pena], "nada", True))
    volta = {q: (fim(c, q, "uvmnebt"), fim(d, q, "uvmnebt"), ve(d, [q])[0]) for q in livre}
    novo = [z == "pena" or None not in (x, y) and y > x + 5 for x, y, z in volta.values()]  # testou de novo: protecao nova, ou falhou desta vez
    out.append(("neblina: quem sai e volta testa de novo", "ok" if novo and all(novo) else "ERRO", f"fim da protecao ao sair, ao voltar, e o estado {volta}"))
    return out


def julga_nuvem(caso, spl, ss):
    if len(ss) != len(MOMENTOS) + 1:
        return faltou(caso, f"{len(ss)} saves de {len(MOMENTOS) + 1}")
    t0, out, idades = ss[0][0], [], []
    for m, (t, _, b) in zip(MOMENTOS, ss[1:]):
        par, idade = [m + "x", m + "y"], t - t0
        if any(q not in b or longe(b[q][1]) > RAIO_NEVOA - 20 for q in par):
            return faltou(caso, f"{m} nao nasceu, ou nasceu fora da nevoa")
        tem = [nevoa(b[q][0], spl, t) for q in par]
        if idade <= FIM_NEVOA:
            idades.append(idade)
            out.append((f"nuvem: aos {idade} s", "ok" if "pena" in tem else "ERRO", f"ainda age? {tem}"))
        elif idade - IDADE >= FIM_NEVOA + MARGEM:
            idades.append(idade)
            out.append(grupo(f"nuvem: aos {idade} s, ja acabou", tem, "nada", True))
    if not any(FIM_NEVOA - 40 <= i <= FIM_NEVOA for i in idades) or not any(i > FIM_NEVOA for i in idades):
        return faltou(caso, f"os saves nao cercaram os {FIM_NEVOA} s: {[t - t0 for t, *_ in ss[1:]]}")
    return out


JULGA = {"tremor-mago": julga_tremor, "tremor-druida": julga_tremor, "matador": julga_matador, "neblina": julga_neblina, "nuvem": julga_nuvem}


def saida(achados):
    vs = {x[1] for x in achados}
    return 2 if DUVIDA in vs or not vs else int("ERRO" in vs)


def jogar(copia, destino, casos, spl):
    reg, molde = next(z for z in v.criados(v.gam_de(r.equipe_padrao()).read_bytes()) if z[1][0x273] == 2)
    base = destino / "base"
    shutil.rmtree(base, ignore_errors=True)
    shutil.copytree(p.BASE, base)
    gam = v.gam_de(base)
    gam.write_bytes(mm.forte(v.montar(gam.read_bytes(), [(reg, mm.ficha(molde, 1, (mm.NIVEL, mm.NIVEL))), (reg, mm.ficha(molde, 2, (mm.NIVEL, 0)))])))
    return p.rodar(copia, destino, {c: fases(c, spl[c]) for c in casos}, {c: passos(c) for c in casos}, base=base, juntos=2, prazo=600, postos=lambda: postos(copia))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", nargs="+", choices=CASOS, default=CASOS)
    ap.add_argument("--so-comparar", action="store_true", help="le os saves que ja estao no DESTINO, sem abrir o jogo")
    a = ap.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    try:
        spl = magias(copia)
    except (OSError, KeyError, ValueError) as x:
        print(f"{DUVIDA}: o componente 2745 nao esta nesta copia ({x})")
        return 2
    casos = [c for c in CASOS if c in a.so]
    linhas = {} if a.so_comparar else jogar(copia, a.destino, casos, spl)
    achados = []
    for c in casos:
        print(*(f"{c}: {z}" for z in linhas.get(c, ()) if z.startswith("ERRO")), sep="\n", end="")
        achados += JULGA[c](c, spl[c], lidos(a.destino / c))
    for rot, ver, texto in achados:
        print(f"{ver:9} {rot}: {texto}")
    print(f"{sum(x[1] == 'ok' for x in achados)} de {len(achados)} certos; saida {saida(achados)}")
    return saida(achados)


if __name__ == "__main__":
    sys.exit(main())
