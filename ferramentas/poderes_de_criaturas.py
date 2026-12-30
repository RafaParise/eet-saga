#!/usr/bin/env python3
"""poderes_de_criaturas.py - P315: todo poder que uma criatura da saga usa (ficha, roteiro, item que ela carrega e poder que outro poder aplica), com os numeros dele e o que esta errado (so le).

Um poder = um .spl que faz alguma coisa. Fonte de cada um, a primeira que servir:
  MAGIA     e magia de mago ou de sacerdote que o jogador tambem lanca: numeros conferidos por tempo_do_livro, duracao_do_livro e magias_do_livro
  IGUAL A   poder nato com o nome de uma magia: tem de fazer o que ela faz (efeito, duracao, salvamento e resistencia a magia do mesmo nivel de quem lanca)
  PROPRIO   nao ha magia com esse nome: fica o numero do jogo original, escrito na tabela
Acusa, no que e IGUAL A: FRACO/FORTE (duracao menor que metade ou maior que o dobro), SEM SALVAMENTO (a magia tem, o poder nao), SEM RM (a magia respeita a resistencia a magia, o poder nao), FALTA EFEITO (o efeito
principal da magia nao esta no poder). Em todos: SEM NOME e SEM TEXTO quando o jogador ve o nome (o poder aparece no dialogo do jogo), e DURACAO QUEBRADA (efeito que fere ou prende por tempo que nao e rodada inteira).
Uso: python3 poderes_de_criaturas.py JOGO [--md ARQ] [--json ARQ] [--achados]     (~40 s)
Saida 0 = todo achado tem motivo em docs/poderes-de-criaturas-motivos.json; 1 = ha achado aberto
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

DOCS = Path(__file__).resolve().parents[1] / "docs"
ASPAS = re.compile(rb'"([A-Za-z0-9_#\-!~\']{2,8})"')
NUMERO = re.compile(rb"(?<![\d-])([1-4]\d{3})(?!\d)")
ACAO = re.compile(rb"AC\n(.*?)AC\n", re.S)
# acoes que lancam: Spell, ForceSpell, ReallyForceSpell e irmas; ApplySpell so poe o efeito, quase sempre na propria criatura (cura de cena, marca, invulneravel)
LANCA = {**dict.fromkeys((31, 95, 113, 114, 181, 191, 192, 240, 318, 319, 337), "roteiro"), **dict.fromkeys((160,), "marca de roteiro")}
LISTA = {1: "sppr", 2: "spwi", 3: "spin", 4: "spcl"}
APLICA = {146, 147, 148, 326, 333, 232, 248, 249, 214, 402}  # efeito que lanca outro .spl
POR_EFF = {177, 272, 283}
ENFEITE = {139, 141, 142, 174, 215, 50, 51, 52, 61, 7, 8, 9, 65, 66, 169, 240, 287, 290, 291, 296, 303, 315, 318, 321, 324, 328, 330, 336, 337, 339, 341, 342, 344, 360, 206, 267, 271, 273, 290, 292, 303, 60, 112, 187, 265, 309, 256, 218, 201}
RUIM = {3, 5, 12, 24, 25, 38, 39, 40, 45, 55, 74, 76, 78, 80, 98, 109, 128, 134, 157, 158, 175, 185, 209, 210, 211, 213, 216, 217, 238}
ESCOLA = {0: "-", 1: "abjuração", 2: "invocação", 3: "adivinhação", 4: "encantamento", 5: "ilusão", 6: "evocação", 7: "necromancia", 8: "transmutação", 9: "geral"}
OP = {0: "armadura", 3: "fúria", 5: "encantar", 12: "dano", 13: "matar", 16: "velocidade", 17: "curar", 20: "invisível", 24: "medo", 25: "veneno", 38: "silêncio", 39: "sono", 40: "lentidão", 44: "Força", 45: "atordoar",
      55: "matar", 58: "dissipar", 67: "invocar", 74: "cegueira", 76: "enfraquecer a mente", 78: "doença", 80: "surdez", 98: "regenerar", 109: "paralisar", 128: "confusão", 134: "pedra", 135: "mudar de forma",
      145: "calar feitiços", 151: "substituir", 157: "teia", 158: "graxa", 166: "resistência à magia", 175: "prender", 211: "aprisionar", 213: "labirinto", 216: "drenar nível", 217: "palavra de poder: sono", 218: "pele de pedra",
      238: "desintegrar", 23: "moral", 33: "salvamento", 54: "acerto", 73: "dano a mais", 101: "imunidade", 204: "proteção", 206: "proteção de magia", 335: "tremor", 124: "teleportar"}


def formas(d):
    """todas as formas do .spl, uma por nivel escrito nele"""
    ab, na = struct.unpack_from("<IH", d, 0x64)
    return [f for n in sorted({struct.unpack_from("<H", d, ab + 40 * i + 0x10)[0] for i in range(na) if ab + 40 * i + 40 <= len(d)}) if (f := forma(d, n))]


def forma(d, nivel=99):
    """a forma do .spl que uma criatura do nivel dado lanca: {alcance, tempo, alvo, projetil, efeitos}"""
    ab, na = struct.unpack_from("<IH", d, 0x64)
    fx, = struct.unpack_from("<I", d, 0x6A)
    vale = None
    for i in range(na):
        o = ab + 40 * i
        if o + 40 <= len(d) and (vale is None or struct.unpack_from("<H", d, o + 0x10)[0] <= nivel):
            vale = o
    if vale is None:
        return None
    alvo, _, alcance, _, vel = d[vale + 0xC], d[vale + 0xD], *struct.unpack_from("<HHH", d, vale + 0xE)
    q, p, _, _, proj = struct.unpack_from("<HHHHH", d, vale + 0x1E)
    efs = []
    for k in range(p, p + q):
        e = d[fx + 48 * k:fx + 48 * k + 48]
        if len(e) == 48:
            op, tg, pw, p1, p2, tm, rm, du, p100, p0, r, dn, df, sv, sb = struct.unpack("<HBBiiBBIBB8siiIi", e[:44])
            efs.append(dict(op=op, alvo=tg, p1=p1, p2=p2, tempo=tm, rm=rm, dur=du, prob=(p100, p0), res=res(r), dados=(dn, df), salva=sv, bonus=sb))
    return dict(alvo=alvo, alcance=alcance, tempo=vel, projetil=proj, efeitos=efs)


class Saga:
    def __init__(self, jogo):
        self.l = Leitor(jogo)
        self.spl = {}
        self.ids = {}
        for x in self.l.ler("spell", "ids").decode("latin1").splitlines():
            p = x.split()
            if len(p) > 1 and p[0].isdigit() and int(p[0]) // 1000 in LISTA:
                self.ids[int(p[0])] = f"{LISTA[int(p[0]) // 1000]}{int(p[0]) % 1000:03d}"
        self.nomes = set(self.l.nomes("spl"))
        self.bcs = {}

    def magia(self, n):
        if n not in self.spl:
            d = self.l.ler(n, "spl") if n in self.nomes else None
            self.spl[n] = d if d and d[:4] == b"SPL " and len(d) >= 0x72 else None
        return self.spl[n]

    def txt(self, d, p):
        return (self.l.txt(struct.unpack_from("<i", d, p)[0]) or "").strip()

    def roteiro(self, b):
        if b not in self.bcs:
            d, f = self.l.ler(b, "bcs") or b"", {"roteiro": set(), "marca de roteiro": set()}
            for ac in ACAO.findall(d):
                if (m := re.match(rb"(\d+)OB", ac)) and int(m[1]) in LANCA:
                    resto = ac.rpartition(b"OB")[2]  # depois dos tres objetos: numeros e textos
                    f[LANCA[int(m[1])]] |= ({x.decode("latin1").lower() for x in ASPAS.findall(resto)} | {self.ids[int(k)] for k in NUMERO.findall(resto.split(b'"')[0]) if int(k) in self.ids}) & self.nomes
            self.bcs[b] = f
        return self.bcs[b]

    def filhos(self, efs):
        out = set()
        for e in efs:
            if e["op"] in APLICA and e["res"] in self.nomes:
                out.add(e["res"])
            elif e["op"] in POR_EFF and (d := self.l.ler(e["res"], "eff")) and len(d) >= 0x38:
                r = res(d[0x30:0x38])
                if struct.unpack_from("<I", d, 0x10)[0] in APLICA and r in self.nomes:
                    out.add(r)
        return out

    def item(self, n):
        d = self.l.ler(n, "itm")
        if not d or d[:4] != b"ITM ":
            return set()
        fx, = struct.unpack_from("<I", d, 0x6A)
        efs = [dict(op=struct.unpack_from("<H", d, o)[0], res=res(d[o + 0x14:o + 0x1C])) for o in range(fx, len(d) - 47, 48)]
        return self.filhos(efs)

    def usados(self):
        """{poder: {como: conjunto de criaturas}}"""
        usa, itens = collections.defaultdict(lambda: collections.defaultdict(set)), {}
        for c in self.l.nomes("cre"):
            d = self.l.ler(c, "cre")
            if not d or d[:8] != b"CRE V1.0":
                continue
            o, q = struct.unpack_from("<II", d, 0x2A0)
            for k in range(q):
                usa[res(d[o + 12 * k:o + 12 * k + 8])]["ficha"].add(c)
            for p in range(0x248, 0x270, 8):
                if b := res(d[p:p + 8]):
                    for k, v in self.roteiro(b).items():
                        for s in v:
                            usa[s][k].add(c)
            o, q = struct.unpack_from("<II", d, 0x2BC)
            for k in range(q):
                n = res(d[o + 20 * k:o + 20 * k + 8])
                if n not in itens:
                    itens[n] = self.item(n)
                for s in itens[n]:
                    usa[s]["item"].add(c)
        usa = {s: dict(v) for s, v in usa.items() if self.magia(s)}
        fila = list(usa)
        while fila:
            s = fila.pop()
            d = self.magia(s)
            fx, = struct.unpack_from("<I", d, 0x6A)
            efs = [dict(op=struct.unpack_from("<H", d, o)[0], res=res(d[o + 0x14:o + 0x1C])) for o in range(fx, len(d) - 47, 48)]
            quem = set().union(*usa[s].values())
            for r in self.filhos(efs):
                if self.magia(r) and not quem <= usa.get(r, {}).get("outro poder", set()):
                    usa.setdefault(r, {}).setdefault("outro poder", set()).update(quem)
                    fila.append(r)
        return usa


def nome_puro(n):
    return re.sub(r"\W+", " ", n.lower()).strip()


def segundos(e):
    return e["dur"] if e["tempo"] in (0, 3, 4) and e["dur"] else e["dur"] / 15 if e["tempo"] == 10 else None


def principal(f):
    return [e for e in f["efeitos"] if e["op"] not in ENFEITE]


def comparar(p, ms):
    """achados do poder p contra a magia de mesmo nome, em todas as formas dela: duracao de qualquer nivel de lancador serve"""
    out, ep, em = [], principal(p), [e for m in ms for e in principal(m)]
    if not em or not ep:
        return ["SEM EFEITO"] if em and not any(e["op"] in APLICA | POR_EFF for e in p["efeitos"]) else []
    op, om = {e["op"] for e in ep}, {e["op"] for e in em}
    if any(e["op"] in APLICA | POR_EFF for e in ep + em):
        if not op & om:
            return []  # um deles manda o servico para outro .spl: o filho e julgado sozinho
    if not op & om:
        return ["FALTA EFEITO"]
    for o in sorted(op & om):
        a, b = [e for e in ep if e["op"] == o], [e for e in em if e["op"] == o]
        da, tb = max((segundos(e) or 0 for e in a), default=0), sorted(x for e in b if (x := segundos(e)))
        if da and tb and da * 2 < tb[0]:
            out.append(f"FRACO: {OP.get(o, o)} dura {da:g} s, a magia de {tb[0]:g} a {tb[-1]:g} s")
        elif da and tb and da > tb[-1] * 2:
            out.append(f"FORTE: {OP.get(o, o)} dura {da:g} s, a magia de {tb[0]:g} a {tb[-1]:g} s")
        if o in RUIM and any(e["salva"] & 0x1F for e in b) and not any(e["salva"] & 0x1F for e in a):
            out.append(f"SEM SALVAMENTO: {OP.get(o, o)}")
        if o in RUIM and any(e["rm"] & 1 for e in b) and not any(e["rm"] & 1 for e in a):
            out.append(f"SEM RM: {OP.get(o, o)}")
    return out


def medir(jogo):
    s = Saga(jogo)
    usa = s.usados()
    magias = {}
    for n in sorted(s.nomes):  # a magia que o jogador lanca: a do nome oficial do spell.ids, de mago ou sacerdote
        if re.fullmatch(r"sp(wi|pr)[1-9]\d\d", n) and (d := s.magia(n)) and struct.unpack_from("<H", d, 0x1C)[0] in (1, 2) and (nome := s.txt(d, 8)):
            magias.setdefault(nome_puro(nome), n)
    linhas = []
    for n, como in sorted(usa.items()):
        d = s.magia(n)
        tipo, nivel, escola = struct.unpack_from("<H", d, 0x1C)[0], struct.unpack_from("<I", d, 0x34)[0], d[0x25]
        nome, texto, f = s.txt(d, 8), s.txt(d, 0x50), forma(d)
        quem = set().union(*como.values())
        ach, fonte = [], "PROPRIO"
        if magias.get(nome_puro(nome)) == n or re.fullmatch(r"sp(wi|pr)[1-9]\d\d", n) and nome:
            fonte = "MAGIA"
        elif nome and nome_puro(nome) in magias:
            fonte = "IGUAL A " + magias[nome_puro(nome)]
            m = s.magia(magias[nome_puro(nome)])
            if f and (fm := formas(m)):
                ach += comparar(f, fm)
        direto = set(como) & {"ficha", "roteiro"}  # o que vem do golpe de um item ja tem o nome do item
        faz = bool(f and any(e["op"] in RUIM | {17, 16, 67, 218} for e in f["efeitos"]))  # so troca de marca, de roteiro ou de imunidade e engrenagem, nao poder
        if direto and faz:
            if not nome:
                ach.append("SEM NOME")
            elif len(texto) < 40:
                ach.append("SEM TEXTO")
        if f and fonte != "MAGIA":
            for e in principal(f):
                x = segundos(e)
                if e["op"] in RUIM - {12} and x and x > 6 and x % 6 and x % 7:
                    ach.append(f"DURACAO QUEBRADA: {OP.get(e['op'], e['op'])} {x:g} s")
                    break
        linhas.append(dict(arquivo=n, nome=nome, tipo=tipo, nivel=nivel, escola=escola, fonte=fonte, como={k: len(v) for k, v in como.items()}, quem=sorted(quem)[:6], quantos=len(quem), faz=faz, forma=f, achados=ach))
    return linhas


def descreve(f):
    if not f:
        return "-"
    out = []
    for e in principal(f):
        x = segundos(e)
        t = OP.get(e["op"], f"efeito {e['op']}")
        if e["op"] in (12, 17) and (e["dados"][0] or e["p1"]):
            t += f" {e['dados'][0]}d{e['dados'][1]}" * bool(e["dados"][0]) + f"{e['p1']:+d}" * bool(e["p1"])
        if x:
            t += f" {x / 6:g} rod."
        if t not in out:
            out.append(t)
    return "; ".join(out[:6]) + ("; ..." if len(out) > 6 else "") or "só desenho e som"


SALVA = {1: "Feitiço", 2: "Sopro", 4: "Morte", 8: "Varinha", 16: "Petrificação"}


def salvamento(f):
    x = {(e["salva"] & 0x1F, e["bonus"]) for e in principal(f) if e["salva"] & 0x1F} if f else set()
    return "; ".join(sorted("/".join(v for k, v in SALVA.items() if a & k) + (f" {b:+d}" if b else "") for a, b in x)) or "não"


def documento(saida, ls, motivos):
    nota = {k: i for i, k in enumerate(motivos, 1)}
    c = collections.Counter(x["fonte"].split(" A ")[0] for x in ls)
    l = ["# Os poderes que as criaturas usam (P315)", "", "Gerado por `ferramentas/poderes_de_criaturas.py JOGO --md docs/PODERES-DE-CRIATURAS.md`. Entram os da ficha, os que o roteiro lança, os do golpe de um item e os que outro poder aplica.", "",
         f"**{len(ls)} poderes**: {c['MAGIA']} são magias que o jogador também lança (fonte: o livro da magia, em docs/MAGIAS-LIVRO.md); {c['IGUAL']} têm o nome de uma magia e são comparados com ela; {c['PROPRIO']} são próprios do jogo e ficam com o "
         "número do arquivo original.", "", "Duração em rodadas de 6 segundos; tempo de lançar em décimos de rodada; alcance em pés do motor. \"Resist.\" diz se a resistência à magia vale contra o poder.", "", "## Diferenças que ficam, e por quê", "",
         *(f"{i}. {motivos[k]}" for k, i in nota.items()), "", "## Um por um", "", "| Poder | Arquivo | Quem usa | Nível | Escola | Tempo | Alcance | Salvamento | Resist. | Efeito | Fonte | Nota |", "|" + "---|" * 12]
    for x in sorted(ls, key=lambda x: (nome_puro(x["nome"]) or "~", x["arquivo"])):
        f = x["forma"]
        ns = sorted({nota[k] for y in x["achados"] for k in motivos if re.fullmatch(k, f"{x['arquivo']}/{y.split(':')[0]}")})
        ab = [y for y in x["achados"] if not any(re.fullmatch(k, f"{x['arquivo']}/{y.split(':')[0]}") for k in motivos)]
        quem = ", ".join(x["quem"][:2]) + (f" e mais {x['quantos'] - 2}" if x["quantos"] > 2 else "")
        rm = "sim" if f and any(e["rm"] & 1 for e in principal(f)) else "não"
        fonte = {"MAGIA": "a própria magia", "PROPRIO": "arquivo do jogo"}.get(x["fonte"], x["fonte"].lower())
        l.append(f"| {(x['nome'] or 'sem nome (engrenagem)').replace('|', '/')} | {x['arquivo']} | {quem} | {x['nivel']} | {ESCOLA.get(x['escola'], x['escola'])} | {f['tempo'] if f else '-'} | {f['alcance'] if f else '-'} | {salvamento(f)} | {rm} | "
                 f"{descreve(f)} | {fonte} | {', '.join(map(str, ns))}{' ABERTO: ' + '; '.join(ab) if ab else ''} |")
    saida.write_text("\n".join(l) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--achados", action="store_true")
    a = ap.parse_args(argv)
    ls = medir(a.jogo)
    p = DOCS / "poderes-de-criaturas-motivos.json"
    motivos = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    ab = [(x["arquivo"], x["nome"], y, x["quantos"]) for x in ls for y in x["achados"] if not any(re.fullmatch(k, f"{x['arquivo']}/{y.split(':')[0]}") for k in motivos)]
    print(len(ls), "poderes;", dict(collections.Counter(x["fonte"].split(" A ")[0] for x in ls)), ";", len(ab), "achados sem motivo:", dict(collections.Counter(y.split(":")[0] for _, _, y, _ in ab)))
    if a.achados:
        for n, nome, y, q in ab:
            print(f"  {n:9s} {q:4d} {nome[:34]:34s} {y}")
    if a.md:
        documento(a.md, ls, motivos)
    if a.json:
        a.json.write_text(json.dumps(ls, ensure_ascii=False), encoding="utf-8")
    return int(bool(ab))


if __name__ == "__main__":
    sys.exit(main())
