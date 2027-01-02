#!/usr/bin/env python3
"""provar_ocultos.py - P155, numa COPIA com o componente 977: os dez feiticos liberados lancados de verdade por um clerigo/mago 20/20, com foto e conferencia no save.

  eu       as tres de Daer'Ragh no lancador: cada efeito com o valor e o prazo do nivel 20
  outros   Transformacao Drow no companheiro, Protecao contra o Bem nos dois, Luzes Dancantes, e a Porta Dimensional: o lancador aparece no ponto escolhido
  volta    dissipar (efeito 58, sempre) desfaz a Transformacao Drow
  ferir    Ferir, a do Icewind Dale 1: deixa o ogro de 400 de vida com 1 a 4, nao faz nada no morto-vivo e nao toca em quem lanca
  fere     Escuridao cega o inimigo; a Vaca tira 3d10+3; a Nevoa de Malavon tira 3d8 por rodada
Uso: python3 ferramentas/provar_ocultos.py COPIA DESTINO --base SAVE --equipe SAVE [--casos eu,outros,fere] [--so-comparar]     (~1,5 min)
Saida 0 = tudo certo; 1 = algo diferente; 2 = alguma partida nao acabou.
"""
import argparse
import collections
import json
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as ep  # noqa: E402
import gerar_magias_iwd2 as gm  # noqa: E402
import magias_novas as mn  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402

E, LANCA, ALVO = pn.E, pn.LANCA, pn.ALVO
LONGE = "1230.720"
CASOS = {"eu": ("marw201", "marw301", "marw401"), "outros": ("spin825", "ohprgd10", "spwi126", "spwi402"), "fere": ("spwi228", "spwi299", "idwi904"), "volta": ("spin825", "dissipa"), "ferir": ("sppr608", "morto")}
QUEM = {"spin825": ALVO, "dissipa": ALVO, "spwi299": "uvalvoa", "sppr608": "uvalvoa", "morto": "uvalvom", "spwi126": LONGE, "spwi402": LONGE, "spwi228": pn.PERTO, "idwi904": pn.PERTO}  # o resto e no proprio lancador
DEMORA = {"idwi904": 15000}


def casos(copia):
    num = {f["de"]: f["spl"] for f in json.loads((copia / "univo_eet/ocultos/feitas.json").read_text(encoding="utf-8"))}
    num["dissipa"] = "uvmalvd"  # posta so na prova: a Dissipar Magia (spwi326) entre dois de nivel 20 falha metade das vezes
    num["morto"] = num["sppr608"]
    return {c: [(num[x], x) for x in xs] for c, xs in CASOS.items()}


def lancar(spl, de):
    q = QUEM.get(de, LANCA)
    if q[0].isdigit():
        return E(f'ActionOverride("{LANCA}",ReallyForceSpellPointRES("{spl.upper()}",[{q}]))')
    return E(f'ActionOverride("{LANCA}",ReallyForceSpellRES("{spl.upper()}",{"Myself" if q == LANCA else chr(34) + q + chr(34)}))')


def fases(caso, itens):
    out = [(800, "uvLog('comeca')"), (800, "game:SelectAll() game:CenterOnGroupLeader()")]
    if caso in ("fere", "ferir"):
        out.append((900, E(f'ActionOverride(Player1,CreateCreature("uvmalva",[{pn.PERTO}],0))')))
    if caso == "ferir":
        out.append((900, E(f'ActionOverride(Player1,CreateCreature("uvmalvm",[{pn.LONGE}],0))')))
    out.append((3500, E("SaveGame(1)")))
    for i, (spl, de) in enumerate(itens):
        out += [(1500, "uvLog('meio.')")] if i == 2 and len(itens) > 3 else []  # o jogo so guarda 4 saves rapidos: copiar os primeiros
        out += [(3500 + DEMORA.get(de, 0), lancar(spl, de)), (900, f"uvLog('foto {spl}.')"), (2500, E("SaveGame(1)"))]
    return out + [(1500, "uvLog('salvo.')"), (500, "uvLog('fim')")]


def passos(itens):
    return "".join(("log:UVREF.meio[.] saves:sm,0 " if i == 2 and len(itens) > 3 else "") + f"log:UVREF.foto.{spl}[.] foto:{de} " for i, (spl, de) in enumerate(itens)) + "log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"


def lugares(pasta):
    """{relogio: {nome: (x, y)}} da equipe em cada save"""
    out = {}
    for s in pasta.glob("s*/000000001-*"):
        g = v.gam_de(s).read_bytes()
        o, n = struct.unpack_from("<II", g, 0x20)
        fora = {}
        for r in range(o, o + 352 * n, 352):
            c = struct.unpack_from("<I", g, r + 4)[0]
            fora[v.c.txt(g[c + 0x280:c + 0x2A0])] = struct.unpack_from("<HH", g, r + 0x20)
        out[struct.unpack_from("<I", g, 8)[0]] = fora
    return out


def reputacao(pasta):
    """{relogio: reputacao da equipe}: cai quando morre inocente"""
    return {struct.unpack_from("<I", g, 8)[0]: struct.unpack_from("<I", g, 0x54)[0] for g in (v.gam_de(s).read_bytes() for s in pasta.glob("s*/000000001-*"))}


def dados_do_dano(d):
    """[(quantos, faces)] de cada efeito de dano (12) da ultima habilidade do feitico"""
    o, n, f = struct.unpack_from("<IHI", d, 0x64)
    q, i = struct.unpack_from("<HH", d, o + 40 * (n - 1) + 0x1E)
    return [struct.unpack_from("<II", d, f + 48 * k + 0x1C) for k in range(i, i + q) if struct.unpack_from("<H", d, f + 48 * k)[0] == 12]


def da_nevoa(perdeu, rodadas):
    """3d8 por rodada dentro dela: de uma pancada minima ao maximo de todas. O relogio conta tambem a conjuracao, entao as pancadas sao menos que as rodadas
    (02/01/2027: 25 em 3,7 rodadas, duas pancadas normais, reprovava por um minimo de 8 por rodada)"""
    return 3 <= perdeu <= 24 * (rodadas + 1)


def conferir(copia, destino, caso, itens):
    l, ss, out = gm.Leitor(copia), pn.lidos(destino / caso), []
    if len(ss) != len(itens) + 1:
        return [(caso, "SEM PROVA", f"{len(ss)} saves de {len(itens) + 1}")]
    onde = lugares(destino / caso)
    vida = lambda f: struct.unpack_from("<H", f, 0x24)[0]  # noqa: E731
    for i, (spl, de) in enumerate(itens):
        (ta, antes, eram), (agora, depois, vivas) = ss[i], ss[i + 1]
        a, b = dict(eram).get("uvmalva"), dict(vivas).get("uvmalva")
        if caso == "ferir":
            x = "uvmalva" if de == "sppr608" else "uvmalvm"
            a, b = dict(eram).get(x), dict(vivas).get(x)
            if not a or not b:
                out.append((de, "SEM PROVA", f"{x} sumiu"))
                continue
            nosso = vida(antes[LANCA]) - vida(depois[LANCA])
            livre = lambda f: vida(f) > 100  # noqa: E731  ha briga em volta: uma pancada tira pouco; o Ferir deixa em 4 ou menos
            ok = livre(depois[LANCA]) and livre(a) and (1 <= vida(b) <= 4 if de == "sppr608" else livre(b))
            out.append((de, "ok" if ok else "ERRO", f"{spl}: {'inimigo' if de == 'sppr608' else 'morto-vivo'} de {vida(a)} para {vida(b)} de vida; quem lancou perdeu {nosso}"))
        elif caso == "fere":
            if not a or not b:
                out.append((de, "SEM PROVA", "o inimigo sumiu"))
                continue
            perdeu, ef = vida(a) - vida(b), sorted({x[0] for x in pn.efeitos(b, spl)})
            if de == "spwi228":
                ok = 74 in ef
            elif de == "spwi299":
                rep, nossos = reputacao(destino / caso), {n: vida(antes[n]) - vida(depois[n]) for n in (LANCA, ALVO)}
                ok = 6 <= perdeu <= 33 and rep[ta] == rep[agora] and not any(nossos.values())  # so o alvo: o projetil do BG2 pegava a praca inteira
                perdeu = f"{perdeu}, nossos perderam {nossos}, reputacao {rep[ta]} > {rep[agora]}"
            else:
                rodadas = (agora - ta) / 6  # o relogio do save e em segundos
                ok = da_nevoa(perdeu, rodadas) and dados_do_dano(l.ler(spl, "spl")) == [(3, 8)]  # os dados se leem no feitico: o 1d8 do iwd1_eet reprova ali
                perdeu = f"{perdeu} em {rodadas:.1f} rodadas"
            out.append((de, "ok" if ok else "ERRO", f"{spl}: inimigo perdeu {perdeu}; efeitos {ef}"))
        elif de == "spwi402":
            x, y = onde[agora][LANCA]
            quer = tuple(map(int, LONGE.split(".")))
            out.append((de, "ok" if max(abs(x - quer[0]), abs(y - quer[1])) < 40 and onde[ta][LANCA] != (x, y) else "ERRO", f"{spl}: de {onde[ta][LANCA]} para {(x, y)}, pedido {quer}"))
        elif de == "dissipa":
            tinha, tem = (pn.efeitos(f[ALVO], itens[0][0]) for f in (antes, depois))
            out.append((de, "ok" if tinha and not tem else "ERRO", f"{len(tinha)} efeitos da transformacao antes, {len(tem)} depois"))
        elif de == "spwi126":
            out.append((de, "OLHAR", f"{spl}: so luz, ver a foto"))
        else:
            quer = [x for x in pn.do_arquivo(l.ler(spl, "spl")) if x[0] != 177]
            for quem in (LANCA, ALVO) if de == "ohprgd10" else (QUEM.get(de, LANCA),):
                tem = pn.efeitos(depois[quem], spl)
                falta = [x[:4] for x in quer if not any(t[:3] == x[:3] and x[3] - 15 <= t[3] - agora <= x[3] for t in tem)]
                if de == "spin825" and not any(t[0] == 177 for t in tem):  # o save guarda a casca do 177; o corpo novo se ve na foto
                    falta.append(("sem a aparencia (177)",))
                out.append((de, "ERRO" if falta else "ok", f"{spl} em {quem}: {[(*t[:3], round(t[3] - agora)) for t in tem]}" + (f" FALTA {falta}" if falta else "")))
    return out


def sem_pancada(cre):
    """o alvo imune a arma: em 27/12 o Vigilante de Candlekeep bateu 6 no ogro e a Vaca (maximo 33) pareceu tirar 38. O dano do feitico (efeito 12) passa"""
    f = ep.Ficha(cre)
    f.efeitos += [ep.efeito(120, 0, 2), *(ep.efeito(120, n, 0) for n in range(1, 7))]  # 2 = arma nao magica; 0 = encantamento ate n, como no behamu.itm
    return f.bytes()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    todos, quais = casos(a.copia), a.casos.split(",")
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, pn.ficha(molde, 14, (20, 20))), (reg, pn.ficha(molde, 2, (20, 0)))])))
        morto = bytearray(pn.alvo(gm.Leitor(a.copia), "m"))
        morto[0x271] = 4  # GENERAL.IDS: morto-vivo
        postos = {a.copia / "override/uvmalva.cre": sem_pancada(pn.alvo(gm.Leitor(a.copia), "a")), a.copia / "override/uvmalvm.cre": bytes(morto),
                  a.copia / "override/uvmalvd.spl": gm.spl(1, 1, 3, "spwi302c", [(1, 1, 100, 1, 1, [gm.efeito(mn.e(58, 0, 0, resiste=0), 0, "")])])}
        try:
            for f, b in postos.items():
                f.write_bytes(b)
            for n, x in p.rodar(a.copia, a.destino, {c: fases(c, todos[c]) for c in quais}, {c: passos(todos[c]) for c in quais}, base=pasta, postos=p.quieto(a.copia)).items():
                print(*(f"{n}: {y}" for y in x if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for f in postos:
                f.unlink(missing_ok=True)
    conta = collections.Counter()
    for c in quais:
        for nome, estado, texto in conferir(a.copia, a.destino, c, todos[c]):
            conta[estado] += 1
            print(f"{estado:9} {c} {nome}: {texto}")
    print(dict(conta))
    return 2 if conta["SEM PROVA"] else int(bool(conta["ERRO"]))


if __name__ == "__main__":
    sys.exit(main())
