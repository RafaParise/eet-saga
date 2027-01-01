#!/usr/bin/env python3
"""provar_estresse_itens.py - P167, numa COPIA: milhares de pocoes bebidas e de itens guardados e largados ao mesmo tempo, e no fim ficha, peso, pilhas e save certos?

Monta uma partida com a equipe cheia e uma multidao (190 pessoas com ficha propria, porque o motor so deixa cada um beber uma pocao por rodada). Todos bebem Heroismo juntos: cada gole
deixa um efeito contavel na ficha, que tem de bater com o que saiu da pilha. Depois um recebe milhares de pocoes de uma vez (o que nao cabe cai no chao), todos largam tudo, a equipe
dorme (os efeitos vencem), grava e RECARREGA. Cada item e contado em todos os saves: mochilas + chao = o que havia - o que se bebeu + o que se deu.
Controle na mesma partida: UVT0 nao bebe nem ganha nada (ficha e mochila iguais ate a hora de largar). Peso: UVT1 leva peso demais e nao anda; depois de largar, anda; UVT2 leva pouco e anda.
Uso: python3 ferramentas/provar_estresse_itens.py COPIA DESTINO [--gente 190] [--semente 167] [--so-comparar]   (uma partida, ~3 min)
Saida 0 = tudo certo; 1 = item que sumiu ou se repetiu, ficha mudada, pilha impossivel, peso ignorado; 2 = a partida nao acabou ou bebeu-se pouco (sem prova).
"""
import argparse
import collections
import random
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
import saves_rapidos as sr  # noqa: E402

E = p.r.eval_
AREA = "BG2600"
BEBIDA, DADA = "potn09", "potn41"  # Heroismo (10 min de efeito) e a Pocao de Poder comum
GOLES, DADAS, PILHA = 12, 120, 24   # ordens de beber por pessoa; pilhas dadas de uma vez a UVT3
MINIMO = 2000                      # pocoes bebidas para valer como "milhares"
VAGAS = range(21, 37)              # as 16 da mochila
# campos da ficha que beber, largar, dormir e recarregar nao podem mudar: XP, vida maxima, CA, acerto, resistencias, pericias, niveis e atributos
FIXOS = ((0x18, 4), (0x26, 2), (0x46, 0x26), (0x234, 3), (0x238, 7))
EQUIPE = ("EU", *(f"UVT{i}" for i in range(5)))
# partida em pausa nao prova nada: em 25/12 o relogio andou 1 s na prova inteira e ninguem bebeu
SOLTA = "if e:GetActiveEngine() == worldScreen and worldScreen:CheckIfPaused() then uvLog('estava em pausa') worldScreen:TogglePauseGame(true) end "
LIVRO = "uvlivr"  # componente 1760: o proprio jogo entrega ao heroi o livro da campanha, assim que ha lugar na mochila
SNAPS = ("bebeu", "largou", "dormiu", "recarregou")


def vestir(ficha, itens, nome=None, ea=None):
    """a ficha so com `itens` [(resref, quantidade)] na mochila e sem efeito; com `ea` (gente da multidao), tambem sem roteiro nem fala"""
    f = bytearray(ficha)
    o_vagas, o_itens = struct.unpack_from("<II", f, 0x2B8)
    vagas = [-1] * 38 + [0, 0]
    for k in range(len(itens)):
        vagas[VAGAS[k]] = k
    struct.pack_into("<II", f, 0x2BC, len(f), len(itens))
    struct.pack_into("<38h", f, o_vagas, *vagas[:38])
    struct.pack_into("<I", f, 0x2C8, 0)
    if nome:
        f[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    if ea is not None:
        f[0x270] = ea
        f[0x248:0x270], f[0x2CC:0x2D4] = bytes(40), bytes(8)  # roteiros e fala do protagonista: com a fala, a multidao puxa conversa e o relogio para (25/12)
    return bytes(f) + b"".join(struct.pack("<8sHHHHI", i.upper().encode(), 0, q, 0, 0, 1) for i, q in itens)


def povoar(are, gente):
    """a area com mais `gente` [(ficha, x, y)]: fichas e tabela nova de atores no fim do arquivo"""
    a = bytearray(are)
    o, n = struct.unpack_from("<IH", a, 0x54)
    velhos, molde, novos = bytes(a[o:o + 272 * n]), a[o:o + 272], b""
    for ficha, x, y in gente:
        r = bytearray(molde)
        r[0:32] = ficha[0x280:0x2A0]
        struct.pack_into("<4H", r, 0x20, x, y, x, y)
        struct.pack_into("<I", r, 0x40, 0xFFFFFF)  # presente as 24 horas: fora do horario a pessoa some da area e congela, sem cumprir ordem nem vencer efeito (26/12)
        struct.pack_into("<II", r, 0x88, len(a), len(ficha))
        a += ficha
        novos += r
    struct.pack_into("<IH", a, 0x54, len(a), n + len(gente))
    return bytes(a + velhos + novos)


def ler_ficha(f, pos=None):
    o, n = struct.unpack_from("<II", f, 0x2BC)
    eo, en = struct.unpack_from("<II", f, 0x2C4)
    goles = sum(f[eo + 264 * i + 0x8C:eo + 264 * i + 0x94].rstrip(b"\0").lower() == BEBIDA.encode() and struct.unpack_from("<I", f, eo + 264 * i + 8)[0] == 18 for i in range(en))
    return {"itens": [(res(f[o + 20 * i:o + 20 * i + 8]), struct.unpack_from("<H", f, o + 20 * i + 10)[0]) for i in range(n)], "goles": goles,
            "fixo": b"".join(f[a:a + t] for a, t in FIXOS), "vida": struct.unpack_from("<HH", f, 0x24), "pos": pos}


def ler(save):
    """{"quem": {nome: ficha lida}, "chao": [(item, quantidade)]}"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    quem = {}
    for i in range(n):
        r = g[o + 352 * i:o + 352 * (i + 1)]
        vaga, co, ct = struct.unpack_from("<HII", r, 2)
        if vaga < 6:
            f = g[co:co + ct]
            quem["EU" if vaga == 0 else res(f[0x280:0x2A0]).upper()] = ler_ficha(f, struct.unpack_from("<HH", r, 0x20))
    a = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())[f"{AREA}.ARE"]
    o, n = struct.unpack_from("<IH", a, 0x54)
    for i in range(n):
        co, ct = struct.unpack_from("<II", a, o + 272 * i + 0x88)
        nome = res(a[co + 0x280:co + 0x2A0]).upper() if ct else ""
        if nome.startswith("UVM"):
            quem[nome] = ler_ficha(a[co:co + ct])
    o, n, _, io = struct.unpack_from("<IHHI", a, 0x70)
    chao = []
    for k in range(n):
        x = o + 192 * k
        if struct.unpack_from("<H", a, x + 0x24)[0] == 4:
            pi, pn = struct.unpack_from("<II", a, x + 0x40)
            chao += [(res(a[io + 20 * j:io + 20 * j + 8]), struct.unpack_from("<H", a, io + 20 * j + 10)[0]) for j in range(pi, pi + pn)]
    return {"quem": quem, "chao": chao, "hora": struct.unpack_from("<I", g, 8)[0]}


def contar(estado, pilhas):
    """{item: quantidade} em todas as mochilas e no chao; o que nao empilha conta 1 (o numero dele sao cargas)"""
    c = collections.Counter()
    for i, q in [x for f in estado["quem"].values() for x in f["itens"]] + estado["chao"]:
        c[i] += max(1, q) if pilhas.get(i, 1) > 1 else 1
    return c


def conferir(antes, snaps, pilhas):
    """[problema]. antes = o que se montou; snaps = {bebeu, largou, dormiu, recarregou}"""
    ruim, base = [], contar(antes, pilhas)
    for nome, s in snaps.items():
        falta = set(antes["quem"]) - set(s["quem"])
        if falta:
            ruim.append(f"{nome}: sumiu gente: {sorted(falta)[:5]} ({len(falta)})")
            continue
        for q, f in s["quem"].items():
            if q in antes["quem"] and f["fixo"] != antes["quem"][q]["fixo"]:
                ruim.append(f"{nome}: a ficha de {q} mudou")
            if f["vida"][0] == 0 or f["vida"][0] > 1000:
                ruim.append(f"{nome}: {q} com vida {f['vida'][0]}")
        for i, q in [x for f in s["quem"].values() for x in f["itens"]] + s["chao"]:
            if pilhas.get(i, 1) > 1 and not 1 <= q <= pilhas[i]:
                ruim.append(f"{nome}: pilha de {q} {i}")
    if ruim:
        return ruim
    bebeu = snaps["bebeu"]
    total = 0
    for q, f in bebeu["quem"].items():
        n = lambda x: sum(c for i, c in x["itens"] if i == BEBIDA)  # noqa: E731
        saiu = n(antes["quem"][q]) - n(f)
        total += f["goles"]
        if saiu != f["goles"] and q != "UVT3":  # a que ganha as pilhas: com a mochila cheia, o que ja tinha pode ir para o chao (a soma geral confere)
            ruim.append(f"{q}: sairam {saiu} pocoes da pilha e a ficha tem {f['goles']} goles")
    if bebeu["quem"]["UVT0"]["goles"] or bebeu["quem"]["UVT0"]["itens"] != antes["quem"]["UVT0"]["itens"]:
        ruim.append("controle: UVT0 bebeu ou mudou de mochila")
    quer = base + collections.Counter({DADA: DADAS * PILHA}) - collections.Counter({BEBIDA: total})
    for nome, s in snaps.items():
        tem = contar(s, pilhas)
        for i in sorted(set(quer) | set(tem)):
            if i in quer and tem[i] != quer[i]:
                ruim.append(f"{nome}: {i}: devia haver {quer[i]}, ha {tem[i]}")
    andou = lambda a, b, q: max(abs(x - y) for x, y in zip(a["quem"][q]["pos"], b["quem"][q]["pos"])) > 40  # noqa: E731
    if andou(antes, bebeu, "UVT1"):
        ruim.append("peso: UVT1 andou com peso demais")
    if not andou(antes, bebeu, "UVT2"):
        ruim.append("peso: UVT2 leva pouco e nao andou")
    if not andou(bebeu, snaps["largou"], "UVT1"):
        ruim.append("peso: UVT1 largou tudo e continua sem andar")
    for nome in ("dormiu", "recarregou"):
        if com := [q for q, f in snaps[nome]["quem"].items() if f["goles"]]:
            ruim.append(f"{nome}: {len(com)} ainda com efeito de pocao vencida ({com[:4]})")
    if largou := [q for q, f in snaps["largou"]["quem"].items() if [i for i, _ in f["itens"] if q != "EU" or not i.lower().startswith(LIVRO)]]:
        ruim.append(f"largou: {len(largou)} ainda com itens ({largou[:4]})")
    a, b = snaps["dormiu"], snaps["recarregou"]
    if sorted(a["chao"]) != sorted(b["chao"]) or any(sorted(a["quem"][q]["itens"]) != sorted(b["quem"][q]["itens"]) for q in a["quem"]):
        ruim.append("recarregou: nao e o mesmo que se gravou")
    return ruim


def variados(l):
    """itens que se podem largar, um por mochila: sem pilha, com nome, peso de 1 a 60, nem de missao nem amaldicoado"""
    out = []
    for n in sorted(l.nomes("itm")):
        b = l.ler(n, "itm")
        if len(b) < 0x72 or n == BEBIDA:
            continue
        marca, tipo = struct.unpack_from("<IH", b, 0x18)
        if marca & 4 and not marca & 0x11 and struct.unpack_from("<H", b, 0x38)[0] == 1 and 1 <= struct.unpack_from("<I", b, 0x4C)[0] <= 60 and struct.unpack_from("<i", b, 8)[0] > 0 and tipo != 36:
            out.append(n)
    return out


def montar(base, l, gente, sorte):
    """({arquivo: conteudo} do save de partida, destino de UVT1 e UVT2)"""
    g = v.gam_de(base).read_bytes()
    o, _ = struct.unpack_from("<II", g, 0x20)
    x0, y0 = struct.unpack_from("<HH", g, o + 0x20)
    eu = can.equipe(base)[1]
    var, cheia = variados(l), (BEBIDA, PILHA)
    junta = lambda n: [(i, 0) for i in sorte.sample(var, n)]  # noqa: E731
    mochilas = [[cheia] + junta(15), [("plat01", 0)] * 15 + [cheia], [cheia, ("leat01", 0)], [cheia], [cheia] * 16]
    reg = g[o:o + 352]
    novo = v.montar(g, [(reg, vestir(eu, m)) for m in mochilas])
    novo = bytearray(novo)
    no, _ = struct.unpack_from("<II", novo, 0x20)
    meu = vestir(eu, [cheia] * 16)
    struct.pack_into("<II", novo, no + 4, len(novo), len(meu))
    novo += meu
    sav = pas.arquivo(base, "baldur.sav").read_bytes()
    are = pas.ler_sav(sav)[f"{AREA}.ARE"]
    livres, alcanca = pl.candidatas(pl.ler_busca(l.ler(f"{AREA}sr".lower(), "bmp")), pl.ler_area(are))[:2]
    perto = sorted((pl.dist(pl.centro(c), (x0, y0)), pl.centro(c)) for c in set(livres) & set(alcanca) if (c[0] + c[1]) % 2 == 0)
    multidao = [(vestir(eu, [cheia] + junta(15), f"UVM{k:03d}", 128), *pos) for k, (_, pos) in enumerate([x for x in perto if x[0] > 140][:gente])]  # longe da equipe: perto, fecha o caminho de quem tem de andar
    if len(multidao) < gente:
        sys.exit(f"so cabem {len(multidao)} pessoas em {AREA}")
    if (longe := pl.dist(multidao[-1][1:], (x0, y0))) > 300:
        print(f"aviso: gente a {longe:.0f} pontos da equipe pode ficar fora da vista e beber devagar")
    # na clareira entre a equipe e a multidao: com o alvo cercado de gente, a busca de caminho do motor congela o jogo por minutos (25/12; largar 3 mil pilhas nao pesa)
    alvo = next(c for d, c in perto if d < 120 and all(pl.dist(c, struct.unpack_from("<HH", novo, no + 352 * i + 0x20)) > 60 for i in range(6)))
    return {"BALDUR.gam": bytes(novo), "BALDUR.SAV": pas.por_no_sav(tirar_do_sav(sav, f"{AREA}.ARE"), f"{AREA}.ARE", povoar(are, multidao))}, alvo


def tirar_do_sav(b, nome):
    out = b[:8]
    for n, d in pas.ler_sav(b).items():
        if n != nome:
            out = pas.por_no_sav(out, n, d)
    return out


def fases(gente, alvo):
    manda = lambda acao: f"for _, q in ipairs(uvQuem) do {{}} end".replace("{}", f"uvA('ActionOverride('..q..',{acao})')")  # noqa: E731
    um = lambda q, a: E(f'ActionOverride("{q}",{a})')  # noqa: E731
    anda = " ".join(um(q, f"MoveToPoint([{alvo[0]}.{alvo[1]}])") for q in ("UVT1", "UVT2"))
    bebe = manda(f'UseItem("{BEBIDA}",Myself)').replace(" do ", " do if not uvSo[q] then ").replace(" end", " end end")
    bebe = f"for _ = 1, {GOLES} do {bebe} end"  # todas as ordens no mesmo instante: picadas a cada 1,5 s, cada um bebeu 3 em 66 s
    quem = f"uvQuem = {{'Player1'}} uvSo = {{['\"UVT0\"']=1, ['\"UVT1\"']=1, ['\"UVT2\"']=1}} for i = 0, 4 do uvQuem[#uvQuem+1] = '\"UVT'..i..'\"' end " \
           f"for i = 0, {gente - 1} do uvQuem[#uvQuem+1] = string.format('\"UVM%03d\"', i) end "
    salva = E("SaveGame(1)")
    fs = [(1500, quem + anda), (6200 * GOLES, bebe), (2500, manda("ClearActions(Myself)")),
            (12000, " ".join([um("UVT3", f'GiveItemCreate("{DADA}",Myself,{PILHA},0,0)')] * DADAS)), (4000, salva), (500, "uvLog('bebeu')"),
            (6000, manda("DropInventory()")), (5000, anda), (4000, salva), (500, "uvLog('largou')"),
            (18000, E("ActionOverride(Player1,RestParty())")),  # o motor tira o efeito vencido aos poucos: 4 s depois do sono, 83 ainda o tinham
            (4000, salva), (500, "uvLog('dormiu')"),
            (1000, E('SetGlobal("UVSUJO","GLOBAL",1)')), (12000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-3')"), (4000, salva), (500, "uvLog('fim')")]
    return [(ms, SOLTA + x) for ms, x in fs]


def novo_em(depois, antes):
    """a pasta de save que ha em `depois` e nao havia em `antes`, pelo conteudo: o motor guarda quatro saves rapidos, e o quinto vai por cima do primeiro, com o mesmo nome (P303, 30/12/2026)"""
    def jogo(x):
        return next((y.read_bytes() for y in sorted(x.iterdir()) if y.name.lower() == "baldur.gam"), b"")
    tinha = {x.name: jogo(x) for x in antes.glob("000000001-*")} if antes else {}
    novos = [x for x in sr.em_ordem(depois.glob("000000001-*")) if tinha.get(x.name) != jogo(x)]
    return novos[-1] if novos else None


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--gente", type=int, default=190, help="os mais perto da equipe; quem fica fora da vista dela, atras do muro, o motor atualiza devagar e ainda bebe na hora de gravar")
    a.add_argument("--semente", type=int, default=167)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    l = Leitor(a.copia)
    pilhas = {n: struct.unpack_from("<H", b, 0x38)[0] for n in l.nomes("itm") if len(b := l.ler(n, "itm")) >= 0x72}
    partida = a.destino / "partida"
    if not a.so_comparar:
        arquivos, alvo = montar(a.base, l, a.gente, random.Random(a.semente))
        partida.mkdir(parents=True, exist_ok=True)
        for x in a.base.iterdir():
            (partida / x.name).write_bytes(arquivos.get(x.name) or x.read_bytes())
        espera = lambda n, s: f"log:UVREF.{n} " * 4 + f"saves:{n},{s} "  # noqa: E731
        r = p.rodar(a.copia, a.destino, {"estresse": fases(a.gente, alvo)},
                    {"estresse": espera("bebeu", 1) + "foto:multidao " + espera("largou", 2) + "foto:chao " + espera("dormiu", 3) + espera("fim", 4)}, base=partida)
        print(*(x for x in r["estresse"] if x.startswith("ERRO")), sep="\n", end="")
    antes, snaps, ultimo = ler(partida), {}, None
    for nome, pasta in zip(SNAPS, ("bebeu", "largou", "dormiu", "fim")):
        d = a.destino / "estresse" / pasta
        s = novo_em(d, ultimo) if d.is_dir() else None
        if not s:
            print(f"SEM PROVA: a partida nao chegou em '{nome}'")
            return 2
        snaps[nome], ultimo = ler(s), d
        if nome == "recarregou" and b"UVSUJO" in v.gam_de(s).read_bytes():
            print("SEM PROVA: a recarga nao aconteceu")
            return 2
    goles = sum(f["goles"] for f in snaps["bebeu"]["quem"].values())
    print("relogio do jogo (s):", antes["hora"], *(s["hora"] for s in snaps.values()))
    print(f"{len(antes['quem'])} pessoas, {sum(contar(antes, pilhas).values())} itens no comeco, {goles} pocoes bebidas, {DADAS * PILHA} dadas de uma vez, "
          f"{len(snaps['largou']['chao'])} pilhas no chao com {sum(max(1, q) for _, q in snaps['largou']['chao'])} itens")
    ruim = conferir(antes, snaps, pilhas)
    print(*ruim[:40], *([f"... e mais {len(ruim) - 40}"] if len(ruim) > 40 else []), sep="\n") if ruim else print("tudo certo")
    if goles < MINIMO:
        print(f"SEM PROVA: beberam {goles}, o minimo e {MINIMO}")
        return 2 if not ruim else 1
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
