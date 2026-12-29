#!/usr/bin/env python3
"""provar_vigia.py - P342 (EET): a vigia que nao pisca. O feitico que pergunta nao tira mais nada; cada grau tira so a si mesmo. Num CLONE _prova-*. (univo-core, 29/12/2026)

  antes  a forma velha (o vigia tira os graus e os da de novo): 13 pessoas com Forca 19. E o controle: aqui o buraco TEM de poder aparecer
  forca  dardo (ate 3) e arco (ate 4: Forca 19, ou excepcional de 76 para cima); a excepcional so se pergunta a quem tem Forca 18 ou mais; 18/90 enfraquecido para 15 da 0;
         e uma funda com os dois vigias juntos
  funda  o meio ataque de quem tem 2 pontos, nos niveis 1, 7 e 13, com +1 ataque e com pressa
  mesma  a cena do peso (medir_arma_vigiada.py), em que a uvza25 ficou sem o bonus no primeiro save nas duas vezes que se jogou, com a forma velha e com a nova
  comeco so a forma nova, na mesma cena, em duas partidas: "igual" (a cena de antes e mais 6 saves no fim) e "troca" (7 saves desde a troca de arma). Separa
         quem PISCOU (tinha o bonus, perdeu e estava com a arma na mao) de quem so COMECOU TARDE (nunca tinha tido)
  grupo  a cena do peso com o heroi e cinco das 26 na equipe dele, sem ninguem mudar de lugar; duas partidas, com a tela em cima do grupo ("perto") e no outro canto do mapa ("longe"), 12 saves cada:
         alguem da EQUIPE pisca? As outras 21 ficam de controle: se nenhuma piscar, a cena nao prova nada (saida 2)
         com --instalado: os dardos da propria copia (componente 2280), nada de arquivo de prova; confere antes o prazo que veio no feitico (--prazo) e so passa (saida 0) se NINGUEM piscar, dentro ou fora
Dez saves em mais de 60 s de arma na mao: em cada um, cada pessoa tem de ter o bonus certo, uma vez de cada grau (falta = piscou; sobra = acumulou). Mais a conta de cada golpe e a leitura do motor.
No fim todos sacam a espada: o bonus some em ate PRAZO + 2 s?
Uso: ~/.cache/eet-vaga.sh python3 provar_vigia.py COPIA DESTINO [antes|forca|funda|mesma|comeco|grupo] [--prazo N] [--instalado] [--girar N] [--so-comparar]      ~2 min por cena, duas por vez
Saida 0 = forca e funda certas em todos os saves; 1 = diferenca; 2 = falta prova. A cena antes so informa.
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

import medir_arma_vigiada as w
import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import criaturas, fases as cena_de

DARDO, ARCO, FUNDA, DOIS, VELHO = "UVWDAR", "UVWARC", "UVWFUN", "UVWFU2", "UVDARC"
GRAUS = ("UVW", "UVVI", "UVFLG")  # o feitico da prova, o velho e o do componente 2280
FRACO = "enfraquecido para 15"
# (arma, Forca, excepcional, a mais, dano certo)
FORCA = ((DARDO, 10, 0, "", 0), (DARDO, 16, 0, "", 1), (DARDO, 18, 0, "", 2), (DARDO, 18, 75, "", 3), (DARDO, 18, 76, "", 3), (DARDO, 19, 0, "", 3),
         (ARCO, 16, 0, "", 1), (ARCO, 18, 0, "", 2), (ARCO, 18, 75, "", 3), (ARCO, 18, 76, "", 4), (ARCO, 19, 0, "", 4), (ARCO, 18, 90, FRACO, 0), (DOIS, 19, 0, "", 4))
# (arma, nivel, pontos, a mais, ataques na ficha, tiros por rodada certos)
FUNDAS = ((FUNDA, 1, 1, "", 1, 1), (FUNDA, 1, 2, "", 2, 2), (FUNDA, 7, 1, "", None, None), (FUNDA, 7, 2, "", 2.5, 2.5), (FUNDA, 13, 2, "", 3, 3), (FUNDA, 13, 2, "+1 ataque", 4, 4), (FUNDA, 13, 2, "pressa", 2, 4), (FUNDA, 30, 2, "", 3, 3))
CENAS = {"antes": tuple((VELHO, 19, 0, "", 3) for _ in range(13)), "forca": FORCA, "funda": FUNDAS}
ENTRAM = ("uvya02", "uvya05", "uvya09", "uvya18", "uvya22")  # os cinco do lado do heroi mais longe da uvya25, que e a que pisca
CAMERA = {"perto": (1080, 740), "longe": (4000, 3000)}
SAVES_GRUPO = 12
SAVES, PRAZO = 10, 2  # PRAZO = quantos segundos dura cada bonus; a volta da vigia e sempre de 1 s
ESPERA = 2350  # entre um save e outro: fora do compasso de 1 s da vigia


def some(prazo):
    """(leituras depois de sacar a espada, a partir de qual o bonus tem de ter sumido): 1 s entre elas, com 2 s de folga alem do prazo"""
    return prazo + 4, prazo + 2


def feitico(magia, *efs):
    b = bytearray(magia([]))
    struct.pack_into("<H", b, 0x72 + 0x1E, len(efs))
    return bytes(b) + b"".join(efs)


def arquivos(ler, eff, magia, dura=PRAZO):
    out = w.arquivos(ler, eff, magia)
    _, linha = w.condicoes(ler("splprot", "2da").decode("latin1"))
    e = w.efeito
    se = lambda n, qual, spl: e(326, n, linha[qual], spl)  # noqa: E731
    grau = lambda nome, *mais: feitico(magia, e(321, res=nome), e(286, 1, 0, modo=0, dur=dura), *mais)  # noqa: E731
    out |= {"uvw1.spl": grau("UVW1"), "uvw2.spl": grau("UVW2", se(1, "EXCEPCIONAL", "UVW3")), "uvw3.spl": grau("UVW3"), "uvw4.spl": grau("UVW4"),
            "uvwx.spl": feitico(magia, se(76, "EXCEPCIONAL", "UVW4")), "uvwa.spl": feitico(magia, e(321, res="UVWA"), e(1, 7, 1, modo=0, dur=dura))}
    tres = [se(16, "FORCA", "UVW1"), se(18, "FORCA", "UVW2"), se(19, "FORCA", "UVW3")]
    quatro = [*tres, se(18, "FORCA", "UVWX"), se(19, "FORCA", "UVW4")]
    for letra, pergunta in (("D", tres), ("Q", quatro), ("F", [se(2, "FUNDA", "UVWA")])):
        out[f"uvwv{letra.lower()}.spl"] = feitico(magia, *pergunta)
        out[f"uvwe{letra.lower()}.eff"] = eff(146, 0, 1, modo=1, alvo=2, rec="UVWV" + letra)
    vigia = lambda letra: e(272, 1, 3, "UVWE" + letra, modo=2, alvo=1)  # noqa: E731
    out |= {"uvwdar.itm": w.ao_vestir(ler("dart01", "itm"), vigia("D"), marca=8), "uvwarc.itm": w.ao_vestir(ler("bow01", "itm"), vigia("Q")), "uvwfun.itm": w.ao_vestir(ler("slng01", "itm"), vigia("F")),
            "uvwfu2.itm": w.ao_vestir(ler("slng01", "itm"), vigia("F"), vigia("Q"), marca=0)}
    return out


def girada(casos, n):
    """a mesma lista comecando n lugares depois: diz se uma leitura estranha e da pessoa ou do lugar dela na fila"""
    n %= len(casos)
    return (*casos[n:], *casos[:n])


def ja_vigiada(b):
    """a arma ja traz a vigia do componente 2280 (efeito 272 que chama um UVFLV*)? Entao a da prova soma com ela e tudo sai em dobro (29/12/2026)"""
    fo, fi, n = struct.unpack_from("<IHH", b, 0x6A)
    return any(struct.unpack_from("<H", b, z)[0] == 272 and b[z + 20:z + 28].upper().startswith(b"UVFLV") for z in range(fo + 48 * fi, fo + 48 * (fi + n), 48))


def dano(ficha):
    """(soma do bonus da vigia, quantas vezes veio o grau que mais se repete)"""
    c = collections.Counter(z[5] for z in t.efeitos(ficha) if z[0] == 286 and z[5].startswith(GRAUS))
    return sum(c.values()), max(c.values(), default=0)


def meio(ficha):
    c = [z for z in t.efeitos(ficha) if z[0] == 1 and z[5].startswith("UVWA")]
    return len(c), len(c)


def julgar(certo, vistos):
    """(quantas vezes faltou, quantas sobrou, quantas acumulou); vistos = [(soma, maior repeticao)]"""
    return sum(v < certo for v, _ in vistos), sum(v > certo for v, _ in vistos), sum(k > 1 for _, k in vistos)


def pessoas(d, l, nome, letra, bcs):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, c in enumerate(CENAS[nome]):
        x, y = m.LUGARES[i]
        ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x238: 10, 0x239: 0, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        pontos, efs = 2, []
        if nome == "funda":
            arma, ficha[0x234], pontos, mais, *_ = c
            efs = list(m.MAIS[mais])
        else:
            arma, ficha[0x238], ficha[0x239], mais, _ = c
            efs = [(54, 40, 0)] + ([(44, 15, 1)] if mais == FRACO else [])
        tiro = arma if arma in (DARDO, VELHO) else m.FLECHA if arma == ARCO else w.BALA
        itens = [(d.pt.ARMA1, arma), (d.pt.ARMA2, m.ESPADA)] + ([] if tiro == arma else [(z, tiro) for z in m.ALJAVAS])
        a, b = f"uv{letra}a{i:02}", f"uv{letra}c{i:02}"
        f = bytearray(w.com_pilha(d.pt.bicho(molde, a, [*efs, *((233, pontos, k) for k in (w.P_FUNDA, w.P_DARDO, m.P_ARCO))], ficha=ficha, itens=itens), tiro, m.PILHA))
        f[0x248:0x250] = f"UVNA{i:02}".encode().ljust(8, b"\0")
        struct.pack_into("<II", f, 8, *[(*w.NOMES, 1078)[i]] * 2)
        arq |= {f"{a}.cre": bytes(f), f"{b}.cre": d.pt.bicho(molde, b, d.pt.IMORTAL)}
        z = bcs
        for g in "ABF":
            z = z.replace(f"UVN{g}XX".encode(), f"UVN{g}{i:02}".encode())
        arq[f"uvna{i:02}.bcs"] = z
        cria += [(a, (x, y)), (b, (x, y + 45))]
    return arq, cria


def fases(E, cria, letra, n, prazo=PRAZO):
    junto = lambda xs: [(100, " ".join(E(x) for x in xs[i:i + 13])) for i in range(0, len(xs), 13)]  # noqa: E731
    le = lambda k, ms=100: [(ms, "".join(f"uvLog('le{g} {k} '" + "".join(f"..Infinity_GetScriptVarInt('UVN{g}{i:02}')..' '" for i in range(n)) + "..'.') " for g in "ABF"))]  # noqa: E731
    todos = lambda acao: junto([f'ActionOverride("uv{letra}a{i:02}",{acao})' for i in range(n)])  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    out = [*antes, *todos("SelectWeaponAbility(SLOT_WEAPON0,0)"), (6000, "uvLog('armados')"), *le(0), *junto([f'ActionOverride("uv{letra}a{i:02}",Attack("uv{letra}c{i:02}"))' for i in range(n)]), (3000, "uvLog('atiram')")]
    for k in range(1, SAVES + 1):
        out += [(700, E("SaveGame(1)")), (900, f"uvLog('salvo{k}.')"), (ESPERA + 170 * k, f"uvLog('copia{k}')"), *le(k)]
    out += [*todos("ClearActions(Myself)"), *todos("SelectWeaponAbility(SLOT_WEAPON1,0)"), (100, "uvLog('mudou')")]
    return [*out, *(y for k in range(some(prazo)[0]) for y in le(20 + k, 1000)), fim]


def relata(nome, por, saves, log, copia, prazo=PRAZO):
    """(linhas, falta, erro)"""
    ultimas, zero = some(prazo)
    out, falta, erro, total = [], 0, 0, [0, 0, 0, 0]
    vistos = w.golpes(log, {w.nome_na_tela(copia, k) for k in (*w.NOMES, 1078)})
    for i, c in enumerate(CENAS[nome]):
        fichas = [next((f for n, f in s.items() if n.endswith(f"a{i:02}")), None) for _, s in saves]
        g = vistos.get(w.nome_na_tela(copia, (*w.NOMES, 1078)[i]), [])
        ler = lambda k, letra: por.get(k, {}).get(letra, {i: None})[i]  # noqa: E731, B023
        if None in fichas or len(fichas) < SAVES or len(g) < 5:
            falta += 1
            out.append(f"SEM PROVA {c}: {len(fichas)} saves de {SAVES}, {len(g)} golpes")
            continue
        if nome == "funda":
            arma, nivel, pontos, mais, ficha, tiros = c
            certo = int(pontos >= 2)
            ve, motor, fim = [meio(f) for f in fichas], [m.ATAQUES.get(ler(k, "A")) for k in range(SAVES + 1)], [m.ATAQUES.get(ler(20 + k, "A")) for k in range(ultimas)]
            gasta = m.por_rodada(fichas[0], fichas[-1], saves[-1][0] - saves[0][0], w.BALA)
            bom = (ficha is None or set(motor) == {ficha}) and (tiros is None or tiros * .84 - .1 <= gasta <= tiros * 1.04)
            quem, viu = f"funda, nivel {nivel}, {pontos} pontos{', ' + mais if mais else ''}", f"motor {sorted(set(motor), key=str)}, {gasta} tiros por rodada (certo {tiros}); espada, por segundo {fim}"
            sumiu = len(set(fim[zero:])) == 1
        else:
            arma, forca, extra, mais, certo = c
            ve, motor, fim = [dano(f) for f in fichas], [ler(k, "B") for k in range(SAVES + 1)], [ler(20 + k, "B") for k in range(ultimas)]
            tiro = collections.Counter(x.get("Missile") for x in g)
            bom = set(motor) == {certo} == set(tiro)
            quem, viu = f"{arma}, Forca {forca}{'/' + str(extra) if extra else ''}{', ' + mais if mais else ''}", f"certo {certo}; motor {sorted(set(motor), key=str)}, golpes {dict(tiro)}; espada, por segundo {fim}"
            sumiu = not any(fim[zero:])
            if arma == DOIS:
                x = {meio(f) for f in fichas}
                bom = bom and x == {(1, 1)}
                viu += f"; meio ataque junto {sorted(x)}"
        a = julgar(certo, ve)
        total = [total[0] + len(ve), *(p + q for p, q in zip(total[1:], a))]
        ok = bom and sumiu and not any(a)
        erro += not ok
        out.append(f"{'certo    ' if ok else 'DIFERENTE'} {quem}: {viu}; em {len(ve)} saves faltou {a[0]}, sobrou {a[1]}, acumulou {a[2]}")
    return [*out, f"TOTAL {nome}: {total[0]} fichas lidas; faltou {total[1]}, sobrou {total[2]}, acumulou {total[3]}"], falta, erro


def mesma(a, d, l):
    """0 = a forma nova nao falhou em nenhum save e a velha falhou no mesmo lugar; 2 = a velha tambem nao falhou: nao prova nada"""
    arq = arquivos(l.ler, d.pt.eff, d.pr.magia, a.prazo)
    gente, cria = w.pessoas(d, l, "peso", b"")
    velha, nova = {}, []
    for n, b in gente.items():
        velha[n], velha[n.replace("uvza", "uvya")] = b, b.replace(VELHO.encode(), DARDO.encode()).replace(b"uvza", b"uvya")
        assert velha[n] != velha[n.replace("uvza", "uvya")]
    nova = [(n.replace("uvza", "uvya"), q) for n, q in cria]
    cenas = {"velha": w.fases_peso(d.E, cria), "nova": [(ms, x.replace("uvza", "uvya")) for ms, x in w.fases_peso(d.E, nova)]}
    passos = "log:UVREF.peso.1.vigiado log:UVREF.peso.3.vigiado log:UVREF.salvo1[.] saves:s1,0 log:UVREF.salvo2[.] saves:s2,0 log:UVREF.fim"
    over, base = a.copia / "override", {x: a.destino / f"base-{x}" for x in cenas}
    if not a.so_comparar:
        for x in base.values():
            t.por_base(d, x)
        existe = {z.name.lower(): z for z in over.iterdir()}
        arq |= velha
        antes = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
        try:
            for n, z in arq.items():
                existe.get(n, over / n).write_bytes(z)
            d.p.rodar(a.copia, a.destino, cenas, dict.fromkeys(cenas, passos), base=base, juntos=1, extra=w.CONTA)  # uma de cada vez, como quando falhou
        finally:
            for z, b in antes.items():
                z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
        for x in base.values():
            d.r.shutil.rmtree(x, ignore_errors=True)
    faltou = {}
    for x in cenas:
        saves = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in (a.destino / x).glob("s*/000000001-*")}.items())
        faltou[x] = []
        for h, s in saves:
            fs = {n: dano(f)[0] for _, n, _, _, f in criaturas(d, s) if n.startswith(("uvza", "uvya"))}
            faltou[x] += [(h, n, v) for n, v in sorted(fs.items()) if v != 3]
            print(f"{x}: save {h}, {len(fs)} pessoas, sem o +3: {[(n, v) for n, v in sorted(fs.items()) if v != 3] or 'ninguem'}")
        if len(saves) < 2:
            print(f"SEM PROVA {x}: {len(saves)} saves de 2")
            return 2
    return 1 if faltou["nova"] else 0 if faltou["velha"] else 2


def historia(vistos, certo=3):
    """vistos = o bonus de uma pessoa em cada save, na ordem -> 'sempre', 'nunca', 'comecou no save N' ou 'PISCOU no save N'"""
    bom = [v == certo for v in vistos]
    if not any(bom):
        return "nunca"
    um = bom.index(True)
    if not all(bom[um:]):
        return f"PISCOU no save {um + bom[um:].index(False) + 1}"
    return f"comecou no save {um + 1}" if um else "sempre"


def fases_comeco(E, cria):
    """a cena do peso com a forma nova; 'troca' corta o fim e guarda saves desde a ultima troca de arma"""
    x = [(ms, y.replace("uvza", "uvya")) for ms, y in w.fases_peso(E, cria)]
    ultima = max(i for i, (_, y) in enumerate(x) if "trocou" in y)
    salva = lambda ks, a, b: [y for k in ks for y in ((a, E("SaveGame(1)")), (b, f"uvLog('salvo{k}.')"))]  # noqa: E731
    return {"igual": [*x[:-1], *salva(range(3, 9), 1500, 2300), x[-1]], "troca": [*x[:ultima], *salva(range(1, 8), 1300, 1200), x[-1]]}


def comeco(a, d, l):
    """0 = ninguem piscou, e a falha do primeiro save apareceu e e de quem ainda nao tinha comecado; 1 = alguem piscou ou nunca recebeu; 2 = a falha nao apareceu ou faltou save"""
    gente, cria = w.pessoas(d, l, "peso", b"")
    arq = arquivos(l.ler, d.pt.eff, d.pr.magia, a.prazo) | {n.replace("uvza", "uvya"): b.replace(VELHO.encode(), DARDO.encode()).replace(b"uvza", b"uvya") for n, b in gente.items()}
    cenas, quantos = fases_comeco(d.E, cria), {"igual": 8, "troca": 7}
    over, base = a.copia / "override", {x: a.destino / f"base-{x}" for x in cenas}
    if not a.so_comparar:
        for x in base.values():
            t.por_base(d, x)
        existe = {z.name.lower(): z for z in over.iterdir()}
        antes = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
        passos = {x: "log:UVREF.peso.1.vigiado log:UVREF.peso.3.vigiado " + " ".join(f"log:UVREF.salvo{k}[.] saves:s{k},0" for k in range(1, n + 1)) + " log:UVREF.fim" for x, n in quantos.items()}
        try:
            for n, z in arq.items():
                existe.get(n, over / n).write_bytes(z)
            d.p.rodar(a.copia, a.destino, cenas, passos, base=base, juntos=1, extra=w.CONTA)
        finally:
            for z, b in antes.items():
                z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
        for x in base.values():
            d.r.shutil.rmtree(x, ignore_errors=True)
    piscou = tarde = falta = 0
    for x in cenas:
        saves = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in (a.destino / x).glob("s*/000000001-*")}.items())
        fichas = [{n: f for _, n, _, _, f in criaturas(d, s) if n.startswith("uvya")} for _, s in saves]
        print(f"== {x}: {len(saves)} saves de {quantos[x]}, horas {[h for h, _ in saves]}")
        if len(saves) < quantos[x] or any(len(f) != w.GENTE for f in fichas):
            falta += 1
            print(f"SEM PROVA {x}: faltou save ou gente {[len(f) for f in fichas]}")
        for n in sorted(set().union(*fichas)):
            minhas = [f[n] for f in fichas if n in f]
            vistos, mao = [dano(f)[0] for f in minhas], [struct.unpack_from("<h", f, struct.unpack_from("<I", f, 0x2B8)[0] + 76)[0] for f in minhas]
            que = historia(vistos)
            piscou += que == "nunca" or que.startswith("PISCOU")
            tarde += que.startswith("comecou")
            if que != "sempre":
                print(f"   {n}: {que}; bonus {vistos}, arma na mao {mao}")
    print(f"TOTAL: piscou ou nunca {piscou}, comecou tarde {tarde}")
    return 1 if piscou else 0 if tarde and not falta else 2


def vistos_no_grupo(gam):
    """({nome: ficha} da equipe, canto da tela, lugar do heroi) do .gam"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = {}
    for z in range(o, o + 352 * n, 352):
        c, tam = struct.unpack_from("<II", gam, z + 4)
        f = gam[c:c + tam]
        out["heroi" if z == o else f[0x280:0x2A0].split(b"\0")[0].decode("latin1").lower()] = f
    return out, struct.unpack_from("<HH", gam, o + 0x24), struct.unpack_from("<HH", gam, o + 0x20)


def fases_grupo(E, cria, camera, dardo=DARDO):
    """a cena do peso, todos no mesmo lugar; cinco entram na equipe do heroi, ele ganha o dardo, e a tela fica em `camera`"""
    junto = lambda xs, ms=100: [(ms, " ".join(E(x) for x in xs[i:i + 13])) for i in range(0, len(xs), 13)]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    out = [*antes, *((700, " ".join(E(f'ActionOverride("{q}",{x})') for x in ("SetNumTimesTalkedTo(1)", "JoinParty()"))) for q in ENTRAM), (3000, "uvLog('entraram')"),
           (1500, E(f'GiveItemCreate("{dardo}",Player1,40,0,0)')), (1500, E(f'ActionOverride(Player1,XEquipItem("{dardo}",Player1,SLOT_WEAPON0,EQUIP))')), (500, E("ActionOverride(Player1,SelectWeaponAbility(SLOT_WEAPON0,0))")),
           *junto([f'ActionOverride("{n}",SelectWeaponAbility(SLOT_WEAPON1,0))' for n, _ in cria])]
    out += [(500, E(f"MoveViewPoint([{camera[0]}.{camera[1]}],INSTANT)")), (9000, "uvLog('camera')")]
    return [*out, *(y for k in range(1, SAVES_GRUPO + 1) for y in ((1500, E("SaveGame(1)")), (ESPERA, f"uvLog('salvo{k}.')"))), fim]


def prazo_instalado(ler):
    """os segundos que dura o grau 1 do componente 2280 na copia; None = sem o componente"""
    b = ler("uvflg1", "spl")
    return next((struct.unpack_from("<i", b, z + 14)[0] for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b), 48) if struct.unpack_from("<H", b, z)[0] == 286), None) if b else None


def julgar_instalado(historias):
    """com o componente de verdade: 0 = todos com o bonus em todos os saves (ou desde que comecou); 1 = alguem piscou ou nunca teve"""
    return int(any(q == "nunca" or q.startswith("PISCOU") for h in historias.values() for q in h.values()))


def julgar_grupo(historias):
    """historias = {cena: {nome: historia}} -> 1 = alguem do grupo piscou; 0 = ninguem do grupo, e a falha apareceu em quem esta fora; 2 = a falha nao apareceu em ninguem: nao prova nada"""
    ruim = lambda q: q == "nunca" or q.startswith("PISCOU")  # noqa: E731
    dentro = [q for h in historias.values() for n, q in h.items() if n in (*ENTRAM, "heroi")]
    fora = [q for h in historias.values() for n, q in h.items() if n not in (*ENTRAM, "heroi")]
    return 1 if any(map(ruim, dentro)) else 0 if any(map(ruim, fora)) else 2


def grupo(a, d, l):
    if a.instalado and (veio := prazo_instalado(l.ler)) != a.prazo:
        print(f"a copia traz o prazo {veio}, e a prova quer {a.prazo}: nada foi jogado")
        return 1
    dardo = w.DARDO if a.instalado else DARDO
    gente, cria = w.pessoas(d, l, "peso", b"")
    arq = ({} if a.instalado else arquivos(l.ler, d.pt.eff, d.pr.magia, a.prazo)) | {n.replace("uvza", "uvya"): b.replace(VELHO.encode(), dardo.encode()).replace(b"uvza", b"uvya") for n, b in gente.items()}
    cria = [(n.replace("uvza", "uvya"), q) for n, q in cria]
    cenas, base = {x: fases_grupo(d.E, cria, q, dardo) for x, q in CAMERA.items()}, {x: a.destino / f"base-{x}" for x in CAMERA}
    over = a.copia / "override"
    if not a.so_comparar:
        for x in base.values():
            t.por_base(d, x)
            gam = d.v.gam_de(x)
            b = bytearray(gam.read_bytes())
            b[struct.unpack_from("<I", b, struct.unpack_from("<I", b, 0x20)[0] + 4)[0] + 0x238] = 19  # o heroi com a mesma Forca dos outros
            gam.write_bytes(b)
        existe = {z.name.lower(): z for z in over.iterdir()}
        antes = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
        passos = " ".join(f"log:UVREF.salvo{k}[.] saves:s{k},0" for k in range(1, SAVES_GRUPO + 1)) + " log:UVREF.fim"
        try:
            for n, z in arq.items():
                existe.get(n, over / n).write_bytes(z)
            for x, linhas in d.p.rodar(a.copia, a.destino, cenas, dict.fromkeys(cenas, "log:UVREF.entraram foto:entraram log:UVREF.camera foto:camera " + passos), base=base, juntos=1).items():
                print(*(f"   {x}: {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        finally:
            for z, b in antes.items():
                z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
        for x in base.values():
            d.r.shutil.rmtree(x, ignore_errors=True)
    historias, falta = {}, 0
    for x in cenas:
        saves = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in (a.destino / x).glob("s*/000000001-*")}.items())
        fichas, telas, lugares = [], set(), {}
        for _, s in saves:
            dentro, tela, onde = vistos_no_grupo(d.v.gam_de(s).read_bytes())
            telas.add(tela)
            lugares = {"heroi": onde} | {n: (px, py) for _, n, px, py, _ in criaturas(d, s) if n.startswith("uvya")}
            fichas.append({n: f for _, n, _, _, f in criaturas(d, s) if n.startswith("uvya")} | dentro)
        equipe = sorted(dentro) if saves else []
        print(f"== {x}, prazo {a.prazo}: {len(saves)} saves de {SAVES_GRUPO}, horas {[h for h, _ in saves]}; canto da tela {sorted(telas)}; na equipe {equipe}")
        if len(saves) < SAVES_GRUPO or set(equipe) != {"heroi", *ENTRAM} or any(len(f) != w.GENTE + 1 for f in fichas):
            falta += 1
            print(f"SEM PROVA {x}: faltou save, equipe ou gente {[len(f) for f in fichas]}")
        historias[x] = {}
        for n in sorted(set().union(*fichas)):
            minhas = [f[n] for f in fichas if n in f]
            vistos, mao = [dano(f)[0] for f in minhas], {struct.unpack_from("<h", f, struct.unpack_from("<I", f, 0x2B8)[0] + 76)[0] for f in minhas}
            historias[x][n] = que = historia(vistos)
            if que != "sempre" or n in equipe:
                print(f"   {'EQUIPE' if n in equipe else 'fora  '} {n} em {lugares.get(n)}: {que}; bonus {vistos}, arma na mao {sorted(mao)}")
    return 2 if falta else (julgar_instalado if a.instalado else julgar_grupo)(historias)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=(*CENAS, "mesma", "comeco", "grupo"))
    ap.add_argument("--prazo", type=int, default=PRAZO, help="segundos que o bonus dura (a volta fica em 1 s)")
    ap.add_argument("--instalado", action="store_true", help="so na cena grupo: os dardos da copia, com o 2280 instalado")
    ap.add_argument("--girar", type=int, default=0, metavar="N", help="cenas antes, forca e funda: as mesmas pessoas, cada uma N lugares antes na fila")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if a.instalado and a.qual != "grupo":
        sys.exit("--instalado so vale na cena grupo")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    l, over, falta, erro = d.mm.gm.Leitor(a.copia), a.copia / "override", 0, 0
    if a.qual in ("mesma", "comeco", "grupo"):
        return {"mesma": mesma, "comeco": comeco, "grupo": grupo}[a.qual](a, d, l)
    CENAS.update({x: girada(c, a.girar) for x, c in CENAS.items()})
    quais = [a.qual] if a.qual else list(CENAS)
    if not a.so_comparar and any(ja_vigiada(l.ler(x, "itm")) for x in ("dart01", "bow01", "slng01")):
        print("SEM PROVA: a copia ja tem o 2280, e a vigia da prova somaria com a dele; para o instalado, provar_forca_instalada.py")
        return 2
    a.destino.mkdir(parents=True, exist_ok=True)
    if not a.so_comparar:
        arq, cenas, base = arquivos(l.ler, d.pt.eff, d.pr.magia, a.prazo), {}, {}
        bcs = d.compilar(a.copia, w.roteiro)
        for letra, nome in zip("xyw", quais):
            gente, cria = pessoas(d, l, nome, letra, bcs)
            arq |= gente
            cenas[nome], base[nome] = fases(d.E, cria, letra, len(CENAS[nome]), a.prazo), a.destino / f"base-{nome}"
            t.por_base(d, base[nome])
        passos = " ".join(f"log:UVREF.salvo{k}[.] saves:s{k},0" for k in range(1, SAVES + 1)) + " log:UVREF.mudou log:UVREF.fim"
        existe = {z.name.lower(): z for z in over.iterdir()}
        velho = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
        try:
            for n, z in arq.items():
                existe.get(n, over / n).write_bytes(z)
            todas = d.p.rodar(a.copia, a.destino, cenas, dict.fromkeys(cenas, passos), base=base, juntos=2, extra=mc.OUVE)
        finally:
            for z, b in velho.items():
                z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
        for nome, linhas in todas.items():
            d.r.shutil.rmtree(base[nome], ignore_errors=True)
            (a.destino / nome / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
            print(*(f"   {nome}: {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
    for nome in quais:
        aqui = a.destino / nome
        ditas = (aqui / "linhas.txt").read_text(encoding="utf-8").splitlines() if (aqui / "linhas.txt").is_file() else []
        saves = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in aqui.glob("s*/000000001-*")}.items())
        saves = [(h, {n: f for _, n, _, _, f in criaturas(d, s)}) for h, s in saves]
        log = aqui / "jogo.log"
        linhas, f, e = relata(nome, w.leituras(ditas, len(CENAS[nome])), saves, log.read_text(encoding="utf-8", errors="replace") if log.is_file() else "", a.copia, a.prazo)
        print(f"== {nome}: {len(saves)} saves em {saves[-1][0] - saves[0][0] if saves else 0} s", *linhas, sep="\n")
        if nome != "antes":
            falta, erro = falta + f, erro + e
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
