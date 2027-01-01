#!/usr/bin/env python3
"""soma_pacotes.py JOGO PASTA - P390: tudo o que cada raca, sub-raca e classe recebe, ANTES (JOGO) e DEPOIS (JOGO com o que enxuga_pacotes.py gerou em PASTA). So le.

Le os bytes por conta propria: nao usa a comparacao do levantamento nem o plano, so os arquivos gerados e a lista do que sai. Confere:
  1. raca nova (o que a tela aplica), sub-raca (cada bloco de roteiro que aplica) e classe (cada nivel de cada tabela): a soma dos efeitos, com icone, marca, valor, prazo e condicao
  2. cada escolha dos menus com vaga: o que ela da, e que tira so o menu dela
  3. cada arquivo que mudou: o que ele da, a quem o recebe
  4. ficha: os mesmos itens (pelo que fazem) e os mesmos bytes, fora os campos corrigidos da lista
  5. nenhum nome que saiu continua citado, e tudo o que se aplica existe
Saida 0 = 0 diferenca fora as fichas corrigidas; 1 = lista o que difere
"""
import collections
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

APLICA, TIRA, MENU = {146, 148, 326}, {172, 206, 318, 321, 324}, 214
TEXTO_DO_AVISO = {267, 169, 296, 297 + 1000}  # calam a mensagem, o icone e a luz de um mal que a imunidade ja barra
UMA_BASTA = {101, 292, 206}
APLICADO = re.compile(r"""ApplySpellRES\(\s*\\?["']+\s*(\w+)""")


def nome(b):
    return b.split(b"\0")[0].decode("latin1").lower().strip()


def curto(x):
    """resumo de tamanho fixo: descricao dentro de descricao crescia sem fim"""
    return hashlib.md5(repr(x).encode()).hexdigest()[:16]


class Lado:
    """o jogo, com os arquivos de PASTA por cima; sem PASTA, como esta"""
    def __init__(self, l, pasta=None):
        self.l, self.novos, self.saiu, self.guarda = l, {}, set(), {}
        if pasta:
            self.novos = {p.name.lower(): p for p in (Path(pasta) / "override").iterdir()}
            self.saiu = set(json.loads((Path(pasta) / "enxuga.json").read_text(encoding="utf-8"))["apaga"])
        self.tem = {e: {n for n in l.nomes(e)} | {f.rsplit(".", 1)[0] for f in self.novos if f.endswith("." + e)} for e in ("spl", "itm", "eff", "2da")}
        for f in self.saiu:
            self.tem[f.rsplit(".", 1)[1]].discard(f.rsplit(".", 1)[0])

    def ler(self, n, e):
        f = f"{n}.{e}"
        if f in self.saiu:
            return b""
        if f in self.novos:
            return self.novos[f].read_bytes()
        return self.l.over[f].read_bytes() if e == "lua" and f in self.l.over else b"" if e == "lua" else self.l.ler(n, e)

    def formas(self, n, e="spl"):
        """{nivel: [48 bytes]}; item: o que age enquanto vestido e cada golpe"""
        d = self.ler(n, e)
        if len(d) < 0x72:
            return {}
        oh, nh, oe, g, q = struct.unpack_from("<IHIHH", d, 0x64)
        corta = lambda i, k: [d[oe + 48 * (i + j):oe + 48 * (i + j) + 48] for j in range(k)]  # noqa: E731
        fixo, passo, out = corta(g, q), 0x28 if e == "spl" else 0x38, {}
        for i in range(nh):
            p = oh + passo * i
            k, ix = struct.unpack_from("<HH", d, p + 0x1E)
            out[(struct.unpack_from("<H", d, p + 0x10)[0], i) if e == "spl" else i] = (fixo if e == "spl" else []) + corta(ix, k)
        return out | ({"veste": fixo} if e == "itm" else {}) or {0: fixo}

    def da(self, n, barra=frozenset(), pai=(), aparece=True):
        """[conta de efeitos] por nivel do feitico n, com o que ele aplica por dentro. barra = nomes de que a pessoa esta protegida"""
        k = (n, barra, aparece)
        if k not in self.guarda:
            self.guarda[k] = [self.soma(efs, n, barra, (*pai, n), aparece) for _, efs in sorted(self.formas(n).items(), key=lambda t: str(t[0]).zfill(9))]
        return self.guarda[k]

    def soma(self, efs, eu, barra=frozenset(), pai=(), aparece=True):
        c, porta = collections.Counter(), ()
        for e in efs:
            op, alvo, pot, p1, p2, tempo, resist, dur, a, z = struct.unpack_from("<HBBiiBBiBB", e)
            r, resto = nome(e[20:28]), struct.unpack_from("<iiiii", e, 28)
            if op == 318 and r == eu:
                porta += ((p2, p1),)  # o que vem depois so vale para quem nao cai na condicao
            elif op in (321, 206) and (r == eu or r.startswith("uvporta") or op == 321 and r in pai):
                continue
            elif op in APLICA and r in self.tem["spl"] and r not in pai and len(pai) < 7:
                if r in barra:
                    continue
                for k, q in (self.da(r, barra, pai, aparece) or [{}])[-1].items():
                    k = (*k, "se", p2, p1) if op == 326 and p2 else k
                    c[(*k, "porta", porta) if porta else k] += q
            elif not (op in TEXTO_DO_AVISO or op == 321) or aparece == "tudo":
                if op == 171:
                    r = self.poder(r, pai)
                elif op in (177, 283, 272, 248, 249, 283) and r in self.tem["eff"]:
                    r = self.eff(r, eu, pai)
                k = (op, p1, p2, "@eu" if r == eu else r, 9 if tempo == 1 else tempo, dur, (a, z), resto)
                c[(*k, "porta", porta) if porta else k] += 1
        return collections.Counter({k: 1 if k[0] in UMA_BASTA else q for k, q in c.items()})

    def eff(self, r, eu, pai):
        k = ("eff", r, eu)
        if k not in self.guarda:
            self.guarda[k] = "volta"  # ciclo: o .eff que relanca quem o tem
            d = self.ler(r, "eff")
            x, op = nome(d[0x30:0x38]), struct.unpack_from("<I", d, 0x10)[0]
            dentro = [sorted(map(repr, y.items())) for y in self.da(x, pai=(x,))] if op in APLICA and x in self.tem["spl"] and x != eu else "@eu" if x == eu else x
            self.guarda[k] = curto((d[0x10:0x30], dentro, d[0x38:0x50]))
        return self.guarda[k]

    def poder(self, r, pai=()):
        """um poder que a pessoa ganha vale pelo que mostra e pelo que faz; o menu, pelas escolhas dele"""
        k = ("poder", r)
        if k not in self.guarda:
            self.guarda[k] = r
            if r in self.tem["spl"]:
                d = self.ler(r, "spl")
                self.guarda[k] = f"{r}: " + curto((d[8:12], d[0x3A:0x42], d[0x50:0x54], [sorted(map(repr, c.items())) for c in self.da(r, pai=(r,))], sorted(self.escolhas(r).items(), key=str)))
        return self.guarda[k]

    def linhas(self, t):
        return [x.split()[1].lower() for x in self.ler(t, "2da").decode("latin1").splitlines()[3:] if len(x.split()) > 1]

    def escolhas(self, vaga, menu=None, fundo=0):
        """{caminho de nomes na tela: (o que se ganha, os menus que somem)} da vaga, como o jogo faz: a vaga aplica as protecoes, a folha age sob elas"""
        efs = [e for v in self.formas(vaga if menu is None else menu).values() for e in v]
        tab = [nome(e[20:28]) for e in efs if struct.unpack_from("<Hxxii", e)[0] == MENU and struct.unpack_from("<i", e, 8)[0] == 0]
        out = {}
        barra = frozenset(nome(e[20:28]) for v in self.formas(vaga).values() for e in v if struct.unpack_from("<H", e)[0] == 206)
        for t in tab:
            for i, x in enumerate(self.linhas(t)):
                d = self.ler(x, "spl")
                rotulo = (i, d[8:12], nome(d[0x3A:0x42]), d[0x50:0x54])
                if fundo < 3 and (sub := self.escolhas(vaga, x, fundo + 1)):
                    out |= {(rotulo, *k): v for k, v in sub.items()}
                else:
                    c = (self.da(x, barra) or [collections.Counter()])[0]
                    out[(rotulo,)] = (sorted(repr((k, q)) for k, q in c.items() if k[0] != 172), sorted({k[3] for k in c if k[0] == 172}))
        return out

    # --- quem recebe
    def de(self, nomes):
        c = collections.Counter()
        for n in nomes:
            if n not in self.tem["spl"]:
                c[("NAO EXISTE", n)] += 1
            for k, q in (self.da(n) or [{}])[-1].items():
                c[k] += q
        return collections.Counter({k: 1 if k[0] in UMA_BASTA else q for k, q in c.items()})

    def racas(self):
        """{raca: [feiticos]} da tela: a lista e, se o arquivo da tela a le, os tracos"""
        t, usa = self.ler("m_uvracd", "lua").decode("latin1"), "r.tracos" in self.ler("m_uvraca", "lua").decode("latin1")
        out = {}
        for m in re.finditer(r"raca = (\d+),.*?magia = '(\w+)',(?: tracos = \{([^}]*)\},)?", t):
            out[f"raça {m[1]} ({m[2]})"] = [m[2].lower()] + ([x.lower() for x in re.findall(r"'(\w+)'", m[3] or "")] if usa else [])
        out |= {f"ladrão da raça {x}": [y.lower()] for x, y in re.findall(r"raca = (\d+),[^\n]*?ladrao = '(\w+)'", t)}
        return out

    def roteiros(self, quais):
        """{(roteiro, bloco, resposta): [feiticos aplicados, na ordem]}"""
        out = {}
        for n in quais:
            for i, b in enumerate(self.ler(n, "bcs").replace(b"\r\n", b"\n").split(b"CR\n")):
                for j, r in enumerate(b.split(b"RE\n")):
                    if x := re.findall(rb'AC\n160OB\n(?:[^\n]*\n){5}[^\n"]*"([^"]+)"', r):
                        out[n, i, j] = [y.decode("latin1").lower() for y in x]
        return out

    def classes(self):
        """{(tabela, linha, coluna): (tipo, feitico)}"""
        out = {}
        for t in self.tem["2da"]:
            d = self.ler(t, "2da")
            if re.search(rb"(?i)\b[AG]._\w", d):
                for i, x in enumerate(d.decode("latin1").splitlines()):
                    for j, y in enumerate(x.split()):
                        if m := re.fullmatch(r"(?i)(ap|ga)_(\S+)", y):
                            out[t, i, j] = (m[1].lower(), m[2].lower())
        return out


def difere(a, b):
    return f"perde {sorted(map(str, (a - b).items()))[:3]} ganha {sorted(map(str, (b - a).items()))[:3]}"


def conferir(jogo, pasta):
    """(contagem, [diferencas])"""
    l = Leitor(Path(jogo))
    a, b, plano, ruim, quantos = Lado(l), Lado(l, pasta), json.loads((Path(pasta) / "enxuga.json").read_text(encoding="utf-8")), [], collections.Counter()

    def compara(tipo, quem, x, y):
        quantos[tipo] += 1
        if x != y:
            ruim.append(f"{tipo} {quem}: {difere(x, y) if isinstance(x, collections.Counter) else f'{str(x)[:200]} virou {str(y)[:200]}'}")
    ra, rb_ = a.racas(), b.racas()
    for k in sorted(ra.keys() | rb_.keys()):
        compara("raça", k, a.de(ra.get(k, [])), b.de(rb_.get(k, [])))
    mudou = [f[:-4] for f in b.novos if f.endswith(".bcs")]
    sa, sb = a.roteiros(mudou), b.roteiros(mudou)
    for k in sorted(sa.keys() | sb.keys()):
        compara("bloco de roteiro (sub-raça)", k, a.de(sa.get(k, [])), b.de(sb.get(k, [])))
    # a ficha do companheiro: recebe a sub-raca e depois o conserto dela, que tira pelo nome
    for lado, s in ((a, sa), (b, sb)):
        lado.final = {}
        for r in {k[0] for k in s}:
            tem = {}
            for k in sorted(k for k in s if k[0] == r):
                for n in s[k]:
                    for t in [nome(e[20:28]) for v in lado.formas(n).values() for e in v if struct.unpack_from("<H", e)[0] == 321]:
                        tem.pop(t, None)
                    tem[n] = tem.get(n, 0) + 1
            lado.final[r] = lado.de([n for n, q in tem.items() for _ in range(q)])
    for r in sorted(a.final):
        compara("roteiro inteiro, com quem tira pelo nome", r, a.final[r], b.final.get(r))
    ca, cb = a.classes(), b.classes()
    for k in sorted(ca.keys() | cb.keys()):
        (ta, na), (tb, nb) = ca.get(k, ("", "")), cb.get(k, ("", ""))
        compara("classe, nível a nível", k, (ta, a.de([na]) if ta == "ap" else a.poder(na)), (tb, b.de([nb]) if tb == "ap" else b.poder(nb)))
    for v in sorted(plano["vagas"]):
        x, y = a.escolhas(v), b.escolhas(v)
        for k in sorted(x.keys() | y.keys(), key=str):
            compara("escolha de menu", (v, k), x.get(k), y.get(k))
            if y.get(k, (0, 0))[1] != [v]:
                ruim.append(f"escolha de menu {v} {k}: tira {y.get(k, (0, 0))[1]}")
    raca = set(plano["partes"])
    for f in sorted(b.novos):
        n, e = f.rsplit(".", 1)
        if e == "spl" and n in a.tem["spl"] and n not in raca and n not in plano["vagas"] and not any(172 == struct.unpack_from("<H", x)[0] and nome(x[20:28]) in plano["vagas"] for v in a.formas(n).values() for x in v):
            compara("feitiço que mudou", n, [c for c in a.da(n)], [c for c in b.da(n)])
        elif e == "itm":
            compara("item que mudou", n, [a.soma(v, n) for v in a.formas(n, e).values()], [b.soma(v, n) for v in b.formas(n, e).values()])
        elif e == "cre":
            x, y = bytearray(a.ler(n, e)), bytearray(b.ler(n, e))
            for lugar, certo in plano["fichas"].get(n, {}).items():
                quantos["campo de ficha corrigido"] += 1
                if y[int(lugar)] != certo:
                    ruim.append(f"ficha {n}: o campo {lugar} ficou {y[int(lugar)]}, e o certo e {certo}")
                x[int(lugar)] = y[int(lugar)] = 0
            o, q = struct.unpack_from("<II", x, 0x2BC)
            veste = lambda lado, d: [[lado.soma(v, i) for v in lado.formas(i, "itm").values()] for k in range(q) for i in [nome(d[o + 20 * k:o + 20 * k + 8])]]  # noqa: E731
            compara("ficha: itens", n, veste(a, x), veste(b, y))
            for d in (x, y):
                for k in range(q):
                    d[o + 20 * k:o + 20 * k + 8] = b"\0" * 8
            compara("ficha: o resto dos bytes", n, bytes(x), bytes(y))
    # nome que saiu
    saiu, citam = {f.rsplit(".", 1)[0] for f in b.saiu}, collections.defaultdict(list)
    pedaco = re.compile(rb"[A-Za-z0-9_#!-]{3,11}")  # separa os nomes e so entao compara: uma busca com 656 nomes levava minutos
    for e in ("spl", "eff", "2da", "sto", "are", "itm", "cre", "bcs", "dlg") if saiu else ():
        for n in b.tem.get(e) or l.nomes(e):
            x = {y.decode("latin1").lower() for y in set(pedaco.findall(b.ler(n, e)))}
            if x := {re.sub("^(ap|ga)_", "", y) for y in x} & saiu:
                citam[e].append((n, sorted(x)))
            quantos["arquivo sem nome que saiu"] += 1
    outro = {x for x in saiu if any(x in b.tem[e] for e in ("spl", "itm"))}  # o nome continua vivo noutro tipo: saiu so o .eff BDAMUL11, e o anel BDAMUL11 fica
    ruim += [f"{n}.{e} ainda cita {y[:4]}" for e, v in citam.items() for n, x in v if (y := [k for k in x if k not in outro or e == "eff"])]
    return quantos, ruim


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    quantos, ruim = conferir(*argv)
    print(*ruim[:40], sep="\n")
    print(", ".join(f"{k}: {v}" for k, v in quantos.items()))
    print(f"{len(ruim)} diferença(s)")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
