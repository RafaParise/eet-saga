#!/usr/bin/env python3
"""auditar_progressao.py - P139 e P141: cada classe e kit, do nivel 1 ao maximo, pelas tabelas do jogo (so le).

Confere: XP por nivel, THAC0, salvaguardas, magias por dia, dado de vida, pericias, poderes de cada nivel (CLAB), habilidades de alto nivel (LU),
e se cada kit tem todas as linhas e colunas de que o motor precisa. Compara cada tabela com a que veio nos arquivos (.bif) do jogo.
Uso: python3 ferramentas/auditar_progressao.py JOGO [--md docs/PROGRESSAO.md] [--mudou]     saida 1 = ha defeito sem motivo
  --mudou  mostra tambem as celulas que os mods mudaram em relacao ao original
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chave_jogo import K  # noqa: E402

DOISDA, SPL, ITM, BAM, CRE = 0x3F4, 0x3EE, 0x3ED, 1000, 0x3F1
MOTIVOS = Path(__file__).resolve().parent.parent / "docs/progressao-motivos.json"
# classe -> (dado de vida, salvaguarda, magias)
CLASSES = {1: "MAGE", 2: "FIGHTER", 3: "CLERIC", 4: "THIEF", 5: "BARD", 6: "PALADIN", 11: "DRUID", 12: "RANGER", 19: "SORCERER", 20: "MONK", 21: "SHAMAN"}
VIDA = {"MAGE": "HPWIZ", "FIGHTER": "HPWAR", "CLERIC": "HPPRS", "THIEF": "HPROG", "BARD": "HPROG", "PALADIN": "HPWAR", "DRUID": "HPPRS", "RANGER": "HPWAR",
        "SORCERER": "HPWIZ", "MONK": "HPMONK", "SHAMAN": "HPPRS"}


def num(x):
    try:
        return int(x, 0)
    except (TypeError, ValueError):
        return None


class Tab:
    def __init__(self, texto):
        linhas = [x.split() for x in texto.splitlines()]
        linhas = [x for x in linhas if x]
        self.padrao = linhas[1][0] if len(linhas) > 1 else ""
        self.col = linhas[2] if len(linhas) > 2 else []
        self.lin = [(x[0], x[1:]) for x in linhas[3:]]
        self.d = {n.upper(): v for n, v in self.lin}

    def v(self, linha, coluna):
        """como o motor: celula que falta vale o padrao"""
        c = self.col.index(coluna) if isinstance(coluna, str) else coluna
        r = self.d.get(linha.upper(), [])
        return r[c] if c < len(r) else self.padrao


class Auditoria:
    def __init__(self, jogo):
        self.k = K(jogo)
        self.k.pega("ANIMATE", 0x3F0)
        self.achados = []
        b = (Path(jogo) / "lang/pt_BR/dialog.tlk").read_bytes()
        self.tlk, self.nt, self.ot = b, *struct.unpack_from("<II", b, 10)
        self.memo = {}

    def texto(self, i):
        if not 0 <= i < self.nt:
            return None
        a, n = struct.unpack_from("<II", self.tlk, 18 + 26 * i + 18)
        return self.tlk[self.ot + a:self.ot + a + n].decode("utf8", "replace")

    def tem(self, n, t):
        return (n.upper(), t) in self.k.r or f"{n}.{K.EXT[t]}".upper() in self.k.ov

    def tab(self, n, original=False):
        if (n, original) not in self.memo:
            try:
                b = self.k.ler(n, DOISDA) if original else self.k.pega(n, DOISDA)
                self.memo[n, original] = Tab(b.decode("latin1"))
            except (KeyError, StopIteration, TypeError, AttributeError):
                self.memo[n, original] = None
        return self.memo[n, original]

    def falha(self, tipo, onde, que):
        self.achados.append((tipo, onde, que))

    # --- kits -------------------------------------------------------------------------------------------------
    def kits(self):
        t = self.tab("KITLIST")
        for n, v in t.lin:
            d = dict(zip(t.col, v))
            if d.get("ROWNAME", "RESERVE") not in ("RESERVE", "*"):
                yield num(n), d

    def confere_kits(self):
        ids, clas = collections.defaultdict(list), self.tab("CLASTEXT")
        prof, lu, abre = self.tab("WEAPPROF"), self.tab("LUABBR"), self.tab("ALIGNMNT")
        textos = {(num(v[0]), num(v[1])): n for n, v in clas.lin}
        for n, d in self.kits():
            nome, cl = d["ROWNAME"], num(d["CLASS"])
            onde = f"kit {n} {nome}"
            ids[num(d["KITIDS"])].append(nome)
            for c in ("LOWER", "MIXED", "HELP"):
                s = self.texto(num(d[c]) if num(d[c]) is not None else -1)
                if not s or s.startswith("<") and c == "HELP":
                    self.falha("kit sem texto", onde, f"{c} = {d[c]}")
            ab = d["ABILITIES"]
            if ab != "*" and not self.tab(ab):
                self.falha("kit sem tabela de poderes", onde, ab)
            p = num(d["PROFICIENCY"])
            if p is None or p >= len(prof.col):
                self.falha("kit sem coluna de pericias", onde, f"{d['PROFICIENCY']} de {len(prof.col)} colunas")
            if cl in CLASSES and nome.upper() not in lu.d:
                self.falha("kit sem tabela de alto nivel", onde, "falta a linha em LUABBR (usa a da classe?)")
            if nome.upper() not in abre.d:
                self.falha("kit sem tendencias", onde, "falta a linha em ALIGNMNT")
            if not any(a == cl and b == num(d["KITIDS"]) & 0xFFFFFFFF or a == cl and b in (n, 0x4000 + n) for a, b in textos):
                self.falha("kit sem CLASTEXT", onde, f"classe {cl}, kit {n}")
            for tabela, porque in (("DUALCLAS", None), ("ABCLASRQ", None), ("THIEFSCL", 4)):
                t = self.tab(tabela)
                if porque is not None and cl != porque:
                    continue
                if t and tabela == "THIEFSCL" and nome.upper() not in [x.upper() for x in t.col] and nome.upper() not in t.d:
                    self.falha("ladrao sem pontos por nivel", onde, "falta em THIEFSCL")
        for i, v in ids.items():
            if len(v) > 1:
                self.falha("numero de kit repetido", ", ".join(v), hex(i))

    # --- progressao numerica ----------------------------------------------------------------------------------
    def sobe(self, tabela, linha, v, cresce, onde):
        for i in range(1, len(v)):
            if v[i] is None or v[i - 1] is None:
                continue
            if (v[i] < v[i - 1]) if cresce else (v[i] > v[i - 1]):
                self.falha("numero anda para tras", f"{tabela} {linha}", f"{onde} {i}: {v[i - 1]} -> {i + 1}: {v[i]}")

    def confere_numeros(self):
        t = self.tab("XPLEVEL")
        for n, v in t.lin:
            x = [num(a) for a in v]
            x = x[:next((i for i, a in enumerate(x) if a is None or a < 0), len(x))]
            for i in range(2, len(x)):
                if x[i] <= x[i - 1] and x[i - 1] != 0:
                    self.falha("XP nao cresce", f"XPLEVEL {n}", f"nivel {i}: {x[i - 1]} -> {i + 1}: {x[i]}")
        t = self.tab("THAC0")
        for n, v in t.lin:
            self.sobe("THAC0", n, [num(a) for a in v], False, "nivel")
        for s in ("SAVEWAR", "SAVEPRS", "SAVEROG", "SAVEWIZ", "SAVEMONK"):
            t = self.tab(s)
            for n, v in t.lin if t else ():
                self.sobe(s, n, [num(a) for a in v], False, "nivel")
        for s in sorted({n for n, ty in self.k.r if ty == DOISDA and n.startswith("MXSPL")} | {n[:-4] for n in self.k.ov if n.startswith("MXSPL") and n.endswith(".2DA")}):
            if s == "MXSPLWIS":
                continue
            t = self.tab(s)
            for c in range(max((len(v) for _, v in t.lin), default=0)):
                self.sobe(s, f"circulo {c + 1}", [num(v[c]) if c < len(v) else 0 for _, v in t.lin], True, "nivel")
        for n in sorted(set(VIDA.values()) | {"HPBARB", "HPDD"}):
            t = self.tab(n)
            if not t:
                self.falha("tabela que falta", n, "vida")
                continue
            for lin, v in t.lin:
                if len(v) < 3 or any(num(x) is None for x in v[:3]):
                    self.falha("vida mal escrita", n, f"nivel {lin}: {v}")

    # --- poderes ----------------------------------------------------------------------------------------------
    def magia(self, n, onde, dado):
        """poder dado ou aplicado: existe, abre, e nao aponta para nada que falte"""
        if not self.tem(n, SPL):
            self.falha("poder que nao existe", onde, n)
            return
        b = self.k.pega(n, SPL)
        nome = struct.unpack_from("<i", b, 8)[0]
        oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
        if nh == 0:
            self.falha("poder vazio", onde, f"{n} sem habilidade")
            return
        if dado:
            if not self.texto(nome):
                self.falha("poder sem nome", onde, f"{n} nome {nome}")
            if not self.texto(struct.unpack_from("<i", b, 0x50)[0]):
                self.falha("poder sem descricao", onde, n)
            ic = b[oh + 4:oh + 12].rstrip(b"\0").split(b"\0")[0].decode("latin1")
            if not ic or not self.tem(ic, BAM):
                self.falha("poder sem icone", onde, f"{n} icone '{ic}'")
        niveis = [struct.unpack_from("<H", b, oh + 40 * i + 0x10)[0] for i in range(nh)]
        if niveis != sorted(niveis):
            self.falha("poder com niveis fora de ordem", onde, f"{n} {niveis}")
        for i in range(nh):
            ne, pe = struct.unpack_from("<HH", b, oh + 40 * i + 0x1E)
            for j in range(pe, pe + ne):
                p = oe + 48 * j
                if p + 48 > len(b):
                    self.falha("poder cortado", onde, f"{n} efeito {j}")
                    break
                op, res = struct.unpack_from("<H", b, p)[0], b[p + 0x14:p + 0x1C].split(b"\0")[0].decode("latin1").upper()
                t = SPL if op in (146, 147, 148, 171, 172, 232, 326) else ITM if op in (111, 122, 123, 112) else CRE if op == 151 else None
                if t and res and not self.tem(res, t):
                    self.falha("poder aponta para o que falta", onde, f"{n} efeito {op} -> {res}")

    def confere_poderes(self):
        tabelas = collections.defaultdict(list)
        for n, d in self.kits():
            if d["ABILITIES"] != "*":
                tabelas[d["ABILITIES"].upper()].append(d["ROWNAME"])
        for n in {x for x, t in self.k.r if t == DOISDA} | {x[:-4] for x in self.k.ov if x.endswith(".2DA")}:
            if re.fullmatch(r"CLAB[A-Z]{2}01", n):
                tabelas[n].append("classe pura")
        vistos = set()
        for n, donos in sorted(tabelas.items()):
            t = self.tab(n)
            if not t:
                continue
            for linha, v in t.lin:
                for i, x in enumerate(v):
                    if not x.strip("*") or x == "0":
                        continue
                    m = re.fullmatch(r"(GA|AP|FA|FS)_(\S{1,8})", x, re.I)
                    onde = f"{n} ({', '.join(donos)}) nivel {i + 1}"
                    if not m:
                        self.falha("celula que o motor nao entende", onde, x)
                    elif (n, m[2]) not in vistos:
                        vistos.add((n, m[2]))
                        self.magia(m[2].upper(), onde, m[1].upper() == "GA")
            larg = max((len(v) for _, v in t.lin), default=0)
            if larg < 40 and larg:
                self.falha("tabela de poderes curta", f"{n} ({', '.join(donos)})", f"{larg} niveis")

    def confere_alto_nivel(self):
        abr = self.tab("LUABBR")
        for n, v in abr.lin:
            if v[0] == "*":
                continue
            t = self.tab("LU" + v[0].upper())
            if not t:
                self.falha("tabela de alto nivel que falta", n, "LU" + v[0])
                continue
            for lin, x in t.lin:
                d = dict(zip(t.col, x))
                a = d.get("ABILITY", "*")
                m = re.fullmatch(r"(GA|AP)_(\S{1,8})", a, re.I)
                if a in ("*", "****", ""):
                    continue
                onde = f"LU{v[0].upper()} linha {lin}"
                if not m:
                    self.falha("celula que o motor nao entende", onde, a)
                    continue
                if (onde, a) not in self.memo:
                    self.memo[onde, a] = 1
                    self.magia(m[2].upper(), onde, m[1].upper() == "GA")
                    for c in ("ICON", "STRREF"):
                        if c == "ICON" and d.get(c, "*") != "*" and not self.tem(d[c], BAM):
                            self.falha("poder sem icone", onde, f"{a} icone {d[c]}")
                    for c in ("PREREQUISITE", "EXCLUDED_BY"):
                        q = d.get(c, "*")
                        if q != "*" and not any(dict(zip(t.col, y)).get("ABILITY", "").upper() == q.upper() for _, y in t.lin):
                            self.falha("requisito que nao esta na tabela", onde, f"{a}: {c} {q}")
                    lo, hi = num(d.get("MIN_LEV")), num(d.get("MAX_LEVEL"))
                    if lo is not None and hi is not None and lo > hi:
                        self.falha("faixa de nivel invertida", onde, f"{a}: {lo} a {hi}")

    def mudou(self):
        """{tabela: [(linha, coluna, original, agora)]} das tabelas numericas de classe"""
        out = {}
        for n in ("XPLEVEL", "XPCAP", "THAC0", "SAVEWAR", "SAVEPRS", "SAVEROG", "SAVEWIZ", "SAVEMONK", "HPWAR", "HPPRS", "HPROG", "HPWIZ", "HPMONK", "HPBARB", "PROFS", "PROFSMAX",
                  "BACKSTAB", "LAYHANDS", "MXSPLBRD", "MXSPLDRU", "MXSPLPAL", "MXSPLPRS", "MXSPLRAN", "MXSPLSHM", "MXSPLSRC", "MXSPLWIZ", "MXSPLDD", "HPCONBON", "CLSWPBON", "WSPECIAL", "WSPATCK",
                  "THIEFSCL", "THIEFSKL", "SKILLDEX", "SKILLRAC", "MONKFIST", "DUALCLAS", "ABCLASRQ", "TURNLVL", "SNEAKATT"):
            a, b = self.tab(n, True), self.tab(n)
            if a and b:
                x = [(lin, a.col[c] if c < len(a.col) else c, v[c], b.v(lin, c)) for lin, v in a.lin for c in range(len(v)) if b.v(lin, c) != v[c]]
                if x:
                    out[n] = x
        return out

    def tudo(self):
        self.confere_kits()
        self.confere_numeros()
        self.confere_poderes()
        self.confere_alto_nivel()
        return self.achados


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--mudou", action="store_true")
    a = ap.parse_args(argv)
    x = Auditoria(a.jogo)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.is_file() else {}
    porque = lambda f: next((m for p, m in motivos.items() if re.search(p, " | ".join(f))), None)  # noqa: E731
    todos = x.tudo()
    sem = [f for f in todos if not porque(f)]
    linhas = []
    for tipo, n in collections.Counter(f[0] for f in sem).most_common():
        linhas += [f"## {tipo} ({n})", *(f"- {o}: {q}" for t, o, q in sem if t == tipo), ""]
    linhas.append(f"{len(sem)} defeito(s) sem motivo; {len(todos) - len(sem)} com motivo escrito em docs/progressao-motivos.json")
    if a.mudou:
        for n, v in x.mudou().items():
            linhas += [f"## {n}: {len(v)} celulas diferentes do original", *(f"- {l} {c}: {p} -> {q}" for l, c, p, q in v[:12])]
    print("\n".join(linhas))
    if a.md:
        a.md.write_text("# Progressao das classes e kits (P139, P141)\n\nGerado por `ferramentas/auditar_progressao.py`. Nao editar a mao.\n\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
