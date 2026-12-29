#!/usr/bin/env python3
"""formas_druida.py - P323 a P325 da EET: os numeros de hoje das formas e dos animais dos kits de druida (so le; ~5 s; 28/12/2026).

A lista sai das tabelas CLABDR*.2DA da copia (poder e nivel), sem nada escrito a mao: magia -> arma posta na mao (111) -> ficha (135), ou
magia -> lista de escolha (214) -> efeito externo (177) -> criatura invocada (67).
Na transformacao a ficha so da CA, ataques, resistencias, Forca e Destreza (regra de poderes_de_classe.virou); vida, acerto e testes sao os da pessoa.
O dano por golpe soma o bonus de Forca da ficha (STRMOD/STRMODEX da copia) ao dado da arma. Nada foi medido em partida.
Uso: python3 formas_druida.py COPIA [--md ARQ.md] [--json ARQ.json]     Saida 0 = escrito; 2 = poder sem arma, sem ficha ou tabela que falta
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path.insert(0, str(EET / "ferramentas"))
KITS = {"CLABDR01": "Druida sem kit", "CLABDR02": "Totêmico", "CLABDR03": "Metamorfo", "CLABDR04": "Vingador"}
RES = ("fogo", "frio", "eletricidade", "ácido", "magia", "fogo mágico", "frio mágico", "corte", "esmagamento", "perfuração", "projétil")
CONTRA = ("esmagamento", "projétil", "perfuração", "corte")  # 0x4A a 0x50, nesta ordem
OP_RES = {30: 0, 28: 1, 29: 2, 27: 3, 166: 4, 84: 5, 85: 6, 86: 7, 87: 8, 88: 9, 89: 10}
NOMES = {1: "ataques por rodada", 12: "dano", 16: "aceleração", 23: "moral firme", 24: "medo", 25: "veneno", 39: "sono", 40: "lentidão", 45: "atordoar", 65: "vulto borrado", 78: "doença", 106: "moral firme", 146: "lança", 216: "tira nível", 83: "imune ao projétil", 98: "regeneração", 101: "imune ao efeito",
         109: "paralisia", 120: "imune a arma", 163: "ação livre", 126: "movimento", 173: "resistência a veneno", 175: "imobilizar", 176: "movimento", 206: "imune à magia", 0: "CA", 54: "acerto", 73: "dano"}
IMUNE = {0: "CA", 3: "fúria", 5: "encanto", 16: "aceleração", 20: "invisibilidade", 23: "moral", 24: "medo", 25: "veneno", 39: "sono", 40: "lentidão", 45: "atordoar", 78: "doença", 93: "cansaço", 106: "moral", 109: "paralisia",
         126: "movimento", 128: "confusão", 134: "petrificação", 151: "troca de corpo", 154: "enredar", 157: "teia", 158: "graxa", 175: "imobilizar", 185: "imobilizar", 216: "dreno de nível", 217: "palavra de sono"}
DANO = {0: "esmagamento", 1: "ácido", 2: "frio", 4: "eletricidade", 8: "fogo", 16: "perfuração", 32: "veneno", 64: "mágico", 128: "projétil", 256: "corte"}
LIMPA = {337}  # tira efeito que ja estava na criatura: ao nascer nao ha nenhum
# encanamento da troca de forma e desenho: nao mudam a luta
FORA = {7, 8, 9, 50, 51, 52, 53, 61, 66, 135, 139, 141, 142, 144, 145, 169, 174, 177, 215, 233, 240, 267, 272, 282, 291, 292, 296, 315, 318, 321, 324, 328, 335, 339, 342}


def ataques(b):
    """o byte 0x53 da ficha: 1 a 5 inteiros, 6 a 10 = meio, um e meio... quatro e meio"""
    return b if b <= 5 else b - 5.5


def texto(r):
    return r.split(b"\0")[0].decode("latin-1").strip().lower()


def forca(l, f, ex):
    """(acerto, dano) da Forca, pelas tabelas da copia"""
    def linha(t, n):
        for x in (l.ler(t, "2da") or b"").decode("latin-1").splitlines():
            c = x.split()
            if len(c) > 2 and c[0] == str(n) and c[1].lstrip("-").isdigit():
                return int(c[1]), int(c[2])
        raise LookupError(f"{t}.2da sem a linha {n}")
    a = linha("strmod", f)
    b = linha("strmodex", ex) if f == 18 and ex else (0, 0)
    return a[0] + b[0], a[1] + b[1]


def ficha(l, n):
    d = l.ler(n, "cre")
    if not d or d[:4] != b"CRE ":
        raise LookupError(f"ficha {n}.cre nao existe")
    u = lambda f, o: struct.unpack_from("<" + f, d, o)
    io, ic = u("II", 0x2BC)
    lugar = u("38h", u("I", 0x2B8)[0])  # 0 elmo, 4 e 5 aneis, 9 a 12 armas; 38 e 39 sao a arma na mao
    itens = [texto(d[io + 20 * i:io + 20 * i + 8]) for i in range(ic)]
    return {"ficha": n, "nome": l.txt(u("i", 8)[0]), "vida": u("H", 0x26)[0], "ca": u("h", 0x48)[0], "ca_contra": {k: v for k, v in zip(CONTRA, u("4h", 0x4A)) if v}, "taco": u("b", 0x52)[0],
            "ataques": ataques(d[0x53]), "testes": list(d[0x54:0x59]), "resistencias": {k: v for k, v in zip(RES, u("11b", 0x59)) if v}, "niveis": d[0x234], "forca": d[0x238], "forca18": d[0x239], "destreza": d[0x23C],
            "arma": next((itens[lugar[i]] for i in range(9, 13) if 0 <= lugar[i] < ic), None), "vestidos": [itens[lugar[i]] for i in range(9) if 0 <= lugar[i] < ic]}


def le_efeito(e):
    s = NOMES.get(e["op"], f"efeito {e['op']}")
    dado = f" {e['dados']}d{e['lados']}" if e["dados"] and e["lados"] else ""
    ch = e["chance"][1] - e["chance"][0]
    return {"op": e["op"], "o_que": s + dado, "p1": e["p1"], "p2": e["p2"], "segundos": e["dur"], "recurso": e["res"], "chance": ch, "teste": e["sv"], "ajuste": e["sb"]}


def arma(l, n):
    from poderes_de_classe import efeito
    d = l.ler(n, "itm")
    if not d or d[:4] != b"ITM ":
        raise LookupError(f"arma {n}.itm nao existe")
    fx, (o, q), (vi, vq) = struct.unpack_from("<I", d, 0x6A)[0], struct.unpack_from("<IH", d, 0x64), struct.unpack_from("<HH", d, 0x6E)
    veste = [efeito(d, fx + 48 * (vi + z)) for z in range(vq)]
    golpes = []
    for h in range(q):
        b = o + 56 * h
        k, i = struct.unpack_from("<HH", d, b + 0x1E)
        golpes.append({"dado": (d[b + 0x18], d[b + 0x16], struct.unpack_from("<h", d, b + 0x1A)[0]), "acerto": struct.unpack_from("<h", d, b + 0x14)[0], "velocidade": d[b + 0x12], "soma_forca": bool(struct.unpack_from("<I", d, b + 0x26)[0] & 1),
                       "efeitos": [le_efeito(e) for e in (efeito(d, fx + 48 * (i + z)) for z in range(k)) if e["op"] not in FORA]})
    return {"arma": n, "encantamento": struct.unpack_from("<I", d, 0x60)[0], "vira": next((e["res"] for e in veste if e["op"] == 135), None), "golpes": golpes, "veste": [le_efeito(e) for e in veste if e["op"] not in FORA | LIMPA and not e["res"].startswith("#cure")]}


def efeitos_da_magia(l, n):
    """[(nivel, [efeito])] de cada degrau"""
    from poderes_de_classe import efeito
    d = l.ler(n, "spl")
    if not d or d[:4] != b"SPL ":
        raise LookupError(f"magia {n}.spl nao existe")
    o, q, fx = struct.unpack_from("<IHI", d, 0x64)
    out = []
    for h in range(q):
        p = o + 0x28 * h
        k, i = struct.unpack_from("<HH", d, p + 0x1E)
        out.append((struct.unpack_from("<H", d, p + 0x10)[0], [efeito(d, fx + 48 * (i + z)) for z in range(k)]))
    return l.txt(struct.unpack_from("<i", d, 8)[0]), out


def poderes(l, tabela):
    """{magia: [niveis em que ganha um uso]} de uma CLAB. Nome em minusculas: em maiusculas o Leitor pula a override e devolve a tabela antiga, calado (28/12/2026)"""
    out = {}
    for x in (l.ler(tabela.lower(), "2da") or b"").decode("latin-1").splitlines()[3:]:
        for nv, c in enumerate(x.split()[1:], 1):
            if re.match(r"(?i)GA_", c):
                out.setdefault(c[3:].lower(), []).append(nv)
    return {k: sorted(v) for k, v in out.items()}


def abrir(l, magia):
    """[{tipo, degrau, ficha, arma}] do poder; [] = nao e forma nem animal"""
    from poderes_de_classe import efeito_eff
    nome, degraus = efeitos_da_magia(l, magia)
    out = []
    for nv, es in degraus:
        for e in es:
            if e["op"] == 111:
                a = arma(l, e["res"])
                if a["vira"]:
                    out.append({"tipo": "vira", "poder": nome, "degrau": nv, "ficha": ficha(l, a["vira"]), "arma": a})
            elif e["op"] == 214 and e["p2"] == 0:
                for x in (l.ler(e["res"], "2da") or b"").decode("latin-1").splitlines()[3:]:
                    if len(x.split()) > 1:
                        out += abrir(l, x.split()[1].lower())
            else:
                x = efeito_eff(l.ler(e["res"], "eff")) if e["op"] == 177 and l.ler(e["res"], "eff") else e
                if x["op"] == 67:
                    f = ficha(l, x["res"])
                    if not f["arma"]:
                        raise LookupError(f"{x['res']} sem arma na mao")
                    out.append({"tipo": "invoca", "poder": nome, "degrau": nv, "segundos": e["dur"] if e["op"] == 177 else x["dur"], "ficha": f, "arma": arma(l, f["arma"]), "vestidos": [arma(l, i) | {"golpes": []} for i in f["vestidos"]]})
    return out


def conta(l, x):
    """acrescenta o dano por golpe e por rodada, e a resistencia do que se veste"""
    f, g = x["ficha"], x["arma"]["golpes"][0]
    ac, da = forca(l, f["forca"], f["forca18"]) if g["soma_forca"] else (0, 0)
    n, lados, b = g["dado"]
    x["golpe"] = f"{n}d{lados}" + (f"+{b + da}" if b + da > 0 else str(b + da) if b + da else "")
    x["acerto_forca"], x["medio"] = ac + g["acerto"], n * (lados + 1) / 2 + b + da
    extra = sum(e["chance"] / 100 * int(m[1]) * (int(m[2]) + 1) / 2 for e in g["efeitos"] if e["op"] == 12 and (m := re.search(r"(\d+)d(\d+)", e["o_que"])))
    x["medio"] += extra
    x["por_rodada"] = round(x["medio"] * f["ataques"], 1)
    r = dict(f["resistencias"])
    outros = []
    for e in [e for v in [x["arma"], *x.get("vestidos", [])] for e in v["veste"]]:
        if e["op"] in OP_RES:
            k = RES[OP_RES[e["op"]]]
            r[k] = e["p1"] if e["p2"] == 1 else r.get(k, 0) + e["p1"]
        else:
            outros.append(e)
    x["resistencias"], x["outros"] = {k: v for k, v in r.items() if v}, outros
    return x


def levantar(l):
    out = []
    for t, kit in KITS.items():
        for m, nv in poderes(l, t).items():
            for x in abrir(l, m):
                out.append({"kit": kit, "magia": m, "ganha": nv, **conta(l, x)})
    return out


def mostra(e):
    s = e["o_que"]
    if e["op"] == 25:
        s += {0: " 1 por segundo", 1: " 1 por segundo", 2: f" {e['p1']} por segundo", 3: f" 1 a cada {e['p1']} s"}.get(e["p2"], f" (p1 {e['p1']}, p2 {e['p2']})")
    elif e["op"] == 98:
        s += {2: f" {e['p1']} por segundo", 3: f" 1 a cada {e['p1']} s"}.get(e["p2"], f" (p1 {e['p1']}, p2 {e['p2']})")
    elif e["op"] == 120:
        s += {0: f" até +{e['p1']}", 1: " mágica", 2: " não mágica"}.get(e["p2"], f" (tipo {e['p2']})")
    elif e["op"] == 12:
        s += f" de {DANO.get(e['p2'] >> 16, e['p2'])}"
    elif e["op"] == 16:
        s += {0: " comum (+1 ataque, fora da média)", 1: " melhorada (dobra os ataques, fora da média)", 2: " só no movimento"}.get(e["p2"], f" (p2 {e['p2']})")
    elif e["op"] in (126, 176):
        s += {1: f" fixo em {e['p1']}", 2: f" {e['p1']}%", 5: f" {e['p1']}%"}.get(e["p2"], f" {e['p1']:+d} (p2 {e['p2']})")
    elif e["op"] == 216:
        s = f"tira {e['p1']} nível"
    elif e["op"] == 173:
        s += f" {e['p1']}%"
    elif e["op"] not in (23, 24, 39, 45, 65, 106, 109, 163):
        s += f" (p1 {e['p1']}, p2 {e['p2']}{', ' + e['recurso'] if e['recurso'] else ''})"
    return s + (f", {e['segundos']} s" if e["segundos"] else "") + (f", {e['chance']}%" if e["chance"] != 100 else "") + (f", teste {e['teste']:#x} com {e['ajuste']:+d}" if e["teste"] else "")


def resumo(es):
    """os outros efeitos numa celula: as imunidades juntas, o resto como mostra(); magia barrada por nome fica so na conta"""
    im = sorted({IMUNE.get(e["p2"], f"efeito {e['p2']}") for e in es if e["op"] == 101})
    barra = {e["recurso"] for e in es if e["op"] == 206}
    pro = sorted({e["p2"] for e in es if e["op"] == 83})
    out = list(dict.fromkeys(mostra(e) for e in es if e["op"] not in (101, 206, 83)))
    out += (["imune a: " + ", ".join(im)] if im else []) + ([f"barra {len(barra)} magias por nome"] if barra else []) + (["imune aos projéteis " + ", ".join(map(str, pro))] if pro else [])
    return "; ".join(out) or "nada"


def pagina(linhas, copia):
    v = lambda x: str(x).replace(".", ",")
    out = ["# Formas e animais dos kits de druida: os números de hoje", "", f"Lido por `formas_druida.py` na `{copia}`. Só leitura de arquivo: **nada aqui foi medido em partida**.",
           "Na transformação, a ficha dá CA, ataques, resistências, Força e Destreza; **vida, acerto e testes continuam os da pessoa** (por isso \"da pessoa\"). O dano já soma a Força da ficha. "
           "\"Média/rodada\" supõe que todo golpe acerta. A CA é a da ficha; se o motor ainda soma a Destreza não foi medido. "
           "O encanto é o do arquivo da arma: diz contra que imunidade ela acerta, não o bônus de acerto. Teste 0x4 = contra morte. O número somado ao acerto vem da Força da ficha e da arma. O veneno lê-se pelo tipo do efeito no IESDP, não por partida.", ""]
    for kit in KITS.values():
        l = [x for x in linhas if x["kit"] == kit]
        if not l:
            continue
        out += [f"## {kit}", "", "| Poder (níveis em que ganha uso) | Ficha | Arma | Encanto | Vida | Acerto | CA | Golpes/rodada | Dano | Média/rodada | Resistências | Ao acertar | Outros |", "|" + "---|" * 13]
        for x in l:
            f, a = x["ficha"], x["arma"]
            ca = str(f["ca"]) + "".join(f"; {n:+d} contra {k}" for k, n in f["ca_contra"].items())
            grau = f"; degrau {x['degrau']}" if x["tipo"] == "invoca" else ""
            out.append(f"| {x['poder']} `{x['magia']}` ({', '.join(map(str, x['ganha']))}{grau}) | {f['nome']} `{f['ficha']}` | `{a['arma']}` | +{a['encantamento']} | {f['vida'] if x['tipo'] == 'invoca' else 'da pessoa'} | {('TAC0 ' + str(f['taco'])) if x['tipo'] == 'invoca' else 'da pessoa'} {x['acerto_forca']:+d} | {ca} | {v(f['ataques'])} | "
                       f"{x['golpe']} | {v(x['por_rodada'])} | {', '.join(f'{k} {n}%' for k, n in x['resistencias'].items()) or 'nenhuma'} | {'; '.join(mostra(e) for e in a['golpes'][0]['efeitos']) or 'nada'} | {resumo(x['outros'])} |")
        out.append("")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia")
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    from lojas_itens import Leitor
    try:
        linhas = levantar(Leitor(a.copia))
    except (OSError, LookupError) as e:
        print("SEM PROVA:", e)
        return 2
    if not linhas:
        print("SEM PROVA: nenhuma forma achada")
        return 2
    md = pagina(linhas, Path(a.copia).name)
    if a.md:
        Path(a.md).write_text(md + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(linhas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(md if not a.md else f"{len(linhas)} linhas em {a.md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
