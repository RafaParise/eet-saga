#!/usr/bin/env python3
"""armas_fora_da_curva.py - P340: que arma fica muito acima das outras do mesmo momento da saga (so le).

A ficha e uma so (guerreiro sem kit, Forca 18, Destreza 18, 5 pontos na pericia da arma; no nivel 1, os 2 que a criacao deixa pôr) e muda so a arma. Momentos, inimigos, resistencias, encanto que nao fere e a conta de longe sao os do armas_de_longe.py.
Mede todas as armas que se largam e se alcancam no jogo daquele momento, de perto e de longe. A regua e a MEDIANA do melhor de cada pericia: acima de LIMITE vezes ela, a arma esta fora da curva.
Conta de perto: ataques (ficha, pericia, os que a arma da, pressa), acerto, critico em dobro, dados, Forca (a que a arma da, se der), dano extra do golpe vezes a chance (metade com salvaguarda), resistencia do inimigo.
Golpe que MATA qualquer um (efeitos 13 e 238; o 55 e so contra uma raca): chance por acerto, vezes quem falha na salvaguarda, vezes metade da vida do inimigo medio (em media ele ja vai pela metade). Quem PARA o inimigo sai na coluna "para".
NAO conta: dano so contra uma raca, magia que o golpe solta (146, 148, 177, 326: aparece em "solta"), defesa que a arma da. E conta, nao partida.
Uso: python3 ferramentas/armas_fora_da_curva.py JOGO [--limite 1.5] [--topo 5] [--json ARQ]
Saida 1 = ha arma acima do limite sem motivo em docs/armas-fora-da-curva-motivos.json.
"""
import argparse
import json
import statistics
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import armas_de_longe as al  # noqa: E402
from balanco_armas import PERICIAS, RES, TIPO_DANO, efeitos  # noqa: E402
from estilos_conta import chance, golpe  # noqa: E402
from lojas_itens import res  # noqa: E402
from medir_classes import ATAQUES, ataques_por_estrela, ler_2da  # noqa: E402

LIMITE = 1.5
SUSTENTO = 1000  # municao que as lojas do jogo vendem ao menos tantas (sem fim = 9999): flecha rara acaba, e com ela a vantagem do arco
MOTIVOS = Path(__file__).resolve().parent.parent / "docs/armas-fora-da-curva-motivos.json"
MATA, SOLTA = {13, 238}, {146, 148, 177, 326, 283}
PARA = {5, 24, 39, 45, 74, 109, 175, 185, 211, 213}  # encanta, apavora, dorme, atordoa, cega, paralisa, prende, segura, labirinto
SALVA = ((1, 4), (2, 3), (4, 0), (8, 1), (16, 2))  # bit da salvaguarda -> lugar na ficha a partir de 0x54 (morte, varinha, polimorfia, sopro, magia)


def falha(salva, bonus, medias):
    """parte dos inimigos que falha; sem salvaguarda, todos"""
    v = [medias[i] for b, i in SALVA if salva & b]
    return 1 if not v else min(1, max(0, (min(v) - bonus - 1) / 20))


def de_perto(d, medias, vida, forcas):
    """a arma de perto, ou None"""
    if d[:4] != b"ITM " or len(d) < 0x72 or d[0x31] not in PERICIAS:
        return None
    flags, = struct.unpack_from("<I", d, 0x18)
    enc, o, n, oe, ini, q = struct.unpack_from("<IIHIHH", d, 0x60)
    x = {"pericia": d[0x31], "enc": enc, "larga": bool(flags & 4), "magica": bool(flags & 0x40) or enc > 0, "base": 1, "mais": 0, "dobra": 1, "fixo": None, "forca": None, "meia": False, "hit": 0, "dano": 0, "golpes": []}
    for i in range(ini, ini + q):  # componente 2580: duas maos soma uma vez e meia a Forca
        x["meia"] |= struct.unpack_from("<H", d, oe + 0x30 * i)[0] == 272 and res(d[oe + 0x30 * i + 0x14:oe + 0x30 * i + 0x1C]).upper() == "UVF2V"
    for op, p1, p2, *_ in efeitos(d, oe + 0x30 * ini, q):
        if op == 1 and p2 == 3:  # "ataques fixos em N": nem a pericia nem a pressa somam (a alabarda de Chesley)
            x["fixo"] = ATAQUES.get(p1, p1)
        elif op == 1:
            x.update(base=ATAQUES.get(p1, p1)) if p2 == 1 else x.update(mais=x["mais"] + (ATAQUES.get(p1, 0) if p1 >= 0 else -ATAQUES.get(-p1, 0)))
        elif op in (16, 317):
            x["mais"], x["dobra"] = (x["mais"], 2) if op == 317 or p2 == 1 else (x["mais"] + 1, x["dobra"])
        elif op == 44:
            x["forca"] = p1 if p2 == 1 else 18 + p1
        elif op in (54, 278, 284) and p2 == 0:
            x["hit"] += p1
        elif op in (73, 285) and p2 == 0:
            x["dano"] += p1
    for i in range(n):
        p = o + 0x38 * i
        if p + 0x38 > len(d) or d[p] != 1 or d[p + 2] not in (0, 1):
            continue
        hit, = struct.unpack_from("<h", d, p + 0x14)
        bonus, tipo, nf, k = struct.unpack_from("<hHHH", d, p + 0x1A)
        g = {"hit": hit, "dado": d[p + 0x18] * (d[p + 0x16] + 1) / 2, "bonus": bonus, "tipo": TIPO_DANO.get(tipo, "-"), "forca": struct.unpack_from("<I", d, p + 0x26)[0],
             "extra": al.efeitos_do_golpe(d, oe, k, nf), "mata": 0, "para": 0, "solta": []}
        for j in range(k, k + nf):
            e = oe + 0x30 * j
            if e + 0x30 > len(d) or d[e + 2] != 2:
                continue
            op, = struct.unpack_from("<H", d, e)
            _, _, salva, mais = struct.unpack_from("<IIIi", d, e + 0x1C)
            parte = min(100, max(0, d[e + 0x12] - d[e + 0x13] + 1)) / 100 * falha(salva, mais, medias)
            if op in MATA:
                g["mata"] = max(g["mata"], parte)
            elif op in PARA:
                g["para"] = max(g["para"], parte)
            elif op in SOLTA and (r := res(d[e + 0x14:e + 0x1C])):
                g["solta"].append(r)
        g["extra"] += g["mata"] * vida / 2
        x["golpes"].append(g)
    if x["forca"] is not None:
        x["bonus_forca"] = forcas(min(25, x["forca"]))
    return x if x["golpes"] else None


def pontos(nivel):
    """a linha das tabelas de pericia: ninguem nasce com 5 pontos (profsmax.2da, FIRST_LEVEL = 2)"""
    return "2" if nivel == 1 else "5"


def por_rodada(x, g, nivel, tabs, ca, rs, passa):
    """(dano por rodada, chance de parar o inimigo por rodada)"""
    esp, atk = tabs["wspecial"][pontos(nivel)], tabs["wspatck"][pontos(nivel)]
    # guerreiro: 1, 3/2 no nivel 7 e 2 no 13 (PHB, tabela 15)
    apr = min(5, x["base"] + x["mais"] + (nivel > 6) * .5 + (nivel > 12) * .5 + ataques_por_estrela(int(atk["LEVEL1" if nivel == 1 else str(nivel)]))) * x["dobra"]
    apr = apr if x["fixo"] is None else x["fixo"]
    ah, ad = x.get("bonus_forca", al.FORCAS[18])
    ad += ad // 2 if x["meia"] and g["forca"] & 5 else 0
    tac0 = 21 - nivel - (g["hit"] + x["hit"] + int(esp["HIT"]) + ah)
    dano = (g["dado"] + g["bonus"] + x["dano"] + int(esp["DAMAGE"]) + ad) * al.fisico(g["tipo"], rs)
    acerta = sum(q * chance(tac0, c) for c, _, q in ca)
    return passa * apr * (sum(q * golpe(tac0, c, dano, 0) for c, _, q in ca) + acerta * g["extra"]), 1 - (1 - passa * acerta * g["para"]) ** apr


def ficha_do_inimigo(l, criaturas):
    """(vida media, [media das cinco salvaguardas]) do terco mais forte, o mesmo do armas_de_longe"""
    v = []
    for n in sorted(criaturas):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and d[0x270] >= 200 and (xp := struct.unpack_from("<I", d, 0x14)[0]):
            v.append((xp, struct.unpack_from("<H", d, 0x26)[0], d[0x54:0x59]))
    v.sort(key=lambda t: t[0])
    v = v[len(v) * 2 // 3:]
    return statistics.mean(x[1] for x in v), [statistics.mean(x[2][i] for x in v) for i in range(5)]


def medir(pasta):
    """[{jogo, nivel, regua, armas: [(dano, para, nome, arquivo, pericia, encanto, com que municao, solta)]}]"""
    longe = al.medir(pasta, lote=SUSTENTO)
    l, alc, *_ = al.carregar(pasta, False)
    tabs = {t: ler_2da(l.ler(t, "2da").decode("latin-1"))[1] for t in ("wspecial", "wspatck")}
    sm = ler_2da(l.ler("strmod", "2da").decode("latin-1"))[1]
    forcas = lambda f: (int(sm[str(f)]["TO_HIT"]), int(sm[str(f)]["DAMAGE"]))  # noqa: E731
    out = []
    for m, (jogo, nivel, simples) in zip(longe, al.MOMENTOS):
        vida, medias = ficha_do_inimigo(l, alc[jogo]["cre"])
        v = {}
        for n in alc[jogo]["itm"]:
            d = l.ler(n, "itm")
            x = de_perto(d, medias, vida, forcas)
            if not x or not x["larga"] or simples and x["magica"]:
                continue
            passa = sum(i < x["enc"] for i in m["imunes"]) / len(m["imunes"])
            for g in x["golpes"]:
                dano, para = por_rodada(x, g, nivel, tabs, m["cas"], m["res"], passa)
                if n not in v or dano > v[n][0]:
                    a, b = struct.unpack_from("<ii", d, 8)
                    v[n] = (dano, para, l.txt(b) or l.txt(a) or n, n, PERICIAS[x["pericia"]], x["enc"], "", g["solta"])
        for t, w in m["tipos"].items():
            for (_, dois, dano), n, mu, enc in w:
                dano = dois if nivel == 1 else dano
                if n not in v or dano > v[n][0]:
                    v[n] = (dano, 0, m["nomes"](n), n, t, enc, mu or "a propria", [])
        melhor = {}
        for z in v.values():
            melhor[z[4]] = max(melhor.get(z[4], 0), z[0])
        out.append({"jogo": jogo, "nivel": nivel, "vida": vida, "regua": statistics.median(melhor.values()), "melhor": melhor, "armas": sorted(v.values(), key=lambda z: -z[0])})
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo")
    a.add_argument("--limite", type=float, default=LIMITE)
    a.add_argument("--topo", type=int, default=5)
    a.add_argument("--json")
    a = a.parse_args(argv)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    ms, sem = medir(a.jogo), set()
    for m in ms:
        fora = [z for z in m["armas"] if z[0] > a.limite * m["regua"]]
        sem |= {z[3] for z in fora} - set(motivos)
        print(f"\n## {m['jogo']}, nivel {m['nivel']}: {len(m['armas'])} armas; regua {m['regua']:.1f} por rodada; vida media do inimigo {m['vida']:.0f}; {len(fora)} acima de {a.limite}x")
        print("melhor de cada pericia: " + ", ".join(f"{t} {x:.0f}" for t, x in sorted(m["melhor"].items(), key=lambda z: -z[1])))
        for z in m["armas"][:max(a.topo, len(fora))]:
            print(f"{'FORA ' if z in fora else '     '}{z[0] / m['regua']:.2f}x {z[0]:6.1f}  para {100 * z[1]:3.0f}%  {z[2][:44]:45}{z[3]:9}{z[4]:20}+{z[5]} {z[6]} {'solta ' + ','.join(z[7]) if z[7] else ''}{' MOTIVO: ' + motivos[z[3]] if z in fora and z[3] in motivos else ''}")
    if a.json:
        Path(a.json).write_text(json.dumps(ms, ensure_ascii=False))
    print(f"\n{len(sem)} arma(s) acima do limite sem motivo")
    return int(bool(sem))


if __name__ == "__main__":
    raise SystemExit(main())
