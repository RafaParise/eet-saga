#!/usr/bin/env python3
"""classes_do_livro.py - P319, P322: os poderes das fichas (poderes_do_livro.py) viram feiticos, linhas de tabela de nivel e texto da classe. Componente 2190.

Uso: python3 ferramentas/classes_do_livro.py montar JOGO DESTINO     grava em DESTINO os .spl, os .2da dos menus e o poe.tph (o JOGO so e lido)
     python3 ferramentas/classes_do_livro.py conferir JOGO           0 = todo poder da lista esta na tabela da classe, com o feitico e o texto certos
Como funciona:
  - poder que vale sempre: um feitico por degrau, dado de novo em TODO nivel, que tira o degrau anterior e poe o total. Recruta e save antigo acertam ao subir, e nada soma duas vezes.
  - poder nato: GA_ em cada nivel que da um uso. Escolha: um menu do proprio motor (efeito 214).
  - classe sem kit (PURAS): as mesmas tabelas valem para o guerreiro/mago; ali o poder passa por uma pergunta de classe (326 com a linha CLASS=n da splprot).
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import poderes_do_livro as pl  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PURAS = {"CLERIC": ("clabpr01", 3), "THIEF": ("clabth01", 4), "FIGHTER": ("clabfi01", 2), "RANGER": ("clabrn01", 12)}
CODIGO = {"DIVINER": "DV", "ABJURER": "AB", "CONJURER": "CJ", "ENCHANTER": "EN", "ILLUSIONIST": "IL", "INVOKER": "IV", "NECROMANCER": "NC", "TRANSMUTER": "TR", "TOTEMIC_DRUID": "TD",
          "BEAST_FRIEND": "BF", "RANGER": "RN", "FERALAN": "FE", "STALKER": "ST", "OLD_ORDER": "OO", "BROKEN_ONES": "BO", "CLERIC": "CL", "THIEF": "TH", "FIGHTER": "FI", "DWARVEN_DEFENDER": "DD",
          "KENSAI": "KE", "WIZARD_SLAYER": "WS", "BEASTMASTER": "BM", "SHAPESHIFTER": "SS", "DRAGON_DISCIPLE": "DS", "BARBARIAN": "BB", "BERSERKER": "BK",
          "PALADIN": "PA", "CAVALIER": "CA", "INQUISITOR": "IN", "UNDEAD_HUNTER": "UH", "BLACKGUARD": "BG", "PL_HELM": "PH", "PL_ILMATER": "PI", "PL_MYSTRA": "PM", "BARD": "BA", "BLADE": "BL", "JESTER": "JE",
          "SKALD": "SK", "ASSASIN": "AS", "BOUNTY_HUNTER": "BH", "SWASHBUCKLER": "SW", "SHADOWDANCER": "SH", "MONK": "MO", "DARK_MOON": "DM", "SUN_SOUL": "SU"}
SEM_KIT = {"PALADIN": "clabpa01", "BARD": "clabba01", "MONK": "clabmo01"}  # classe sem multiclasse: a tabela ja e so dela
AREAS = {"UVMA30": (510, 0xC0), "UVMI30": (510, 0x40), "UVMAVIS": (448, 0xC0)}  # raio (510 = 9 m; 448 = a vista) e quem pega: 0xC0 = so aliados, 0x40 = so inimigos
LINHAS = {"NIVEL>n": ("UVNIVEL>n", "34", "-1", "3"), "NIVEL<=n": ("UVNIVEL<=n", "34", "-1", "0")}  # splprot: stat 34 = LEVEL
TITULO = "Poderes dos livros (Univo):"
MAXIMO = 50
DESENHO = {50, 61, 139, 141, 142, 174, 215, 321}  # figura, som e fala: nao vao na copia dos efeitos de uma magia


class Montagem:
    def __init__(self, l):
        self.l, self.spl, self.menus, self.nomes, self.areas, self.linhas = l, {}, {}, {}, set(), {}
        self.eff, self.feitos = {}, {}
        prot = [x.split() for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:] if x.split()]
        self.prot = {re.sub(r"^\d+_", "", w[0]): i for i, w in enumerate(prot)}
        self.novas = []
        for linha in LINHAS.values():
            if linha[0] not in self.prot:
                self.prot[linha[0]] = len(prot) + len(self.novas)
                self.novas.append(linha)
        ids = [x.split() for x in l.ler("projectl", "ids").decode("latin1").splitlines()]
        self.projetil = {w[1].upper(): int(w[0], 0) + 1 for w in ids if len(w) == 2 and re.fullmatch(r"\d+|0x[0-9a-fA-F]+", w[0])}

    def magia(self, nome):
        b = self.l.ler(nome.lower(), "spl")
        if len(b) < 0x9A:
            raise SystemExit(f"falta a magia {nome}")
        return b

    def efeitos_de(self, spl, dur):
        b = self.magia(spl)
        h, _, e = struct.unpack_from("<IHI", b, 0x64)
        n, i = struct.unpack_from("<HH", b, h + 0x1E)
        out = []
        for k in range(i, i + n):
            x = bytearray(b[e + 48 * k:e + 48 * k + 48])
            if x[12] in (0, 1, 9) and struct.unpack_from("<H", x)[0] not in DESENHO:
                x[2], x[12], x[13] = 2, 9 if dur is None else 0 if dur else 1, 0
                struct.pack_into("<I", x, 14, dur or 0)
                out.append(bytes(x))
        return out

    def efeito(self, e, eu, irmaos, antes, base):
        """[48 bytes] de um Ef"""
        if isinstance(e.op, str) and e.op[0] == "=":
            b, nome = self.magia(e.op[1:]), e.op[1:].upper().encode().ljust(8, b"\0")
            q, i = struct.unpack_from("<HH", b, struct.unpack_from("<I", b, 0x64)[0] + 0x1E)
            o = struct.unpack_from("<I", b, 0x6A)[0]
            fxs = [b[o + 48 * k:o + 48 * k + 48] for k in range(i, i + q)]
            return [x[:20] + eu.upper().encode().ljust(8, b"\0") + x[28:] if x[20:28].upper() == nome else x for x in fxs if struct.unpack_from("<H", x)[0] != (e.p1 or -1)]
        if isinstance(e.op, str):
            return self.efeitos_de(e.op, e.dur)
        if e.res in ("**", "-"):
            return [y for r in (irmaos if e.res == "**" else antes) for y in self.efeito(e._replace(res=r), eu, irmaos, antes, base)]
        res = eu if e.res == "*" else e.res if isinstance(e.res, str) else self.chamado(e.res, eu, base, e.op)
        p2 = self.prot[LINHAS[e.p2][0]] if isinstance(e.p2, str) else e.p2
        b = bytearray(48)
        struct.pack_into("<HBBiiBBi", b, 0, e.op, e.alvo, 0, e.p1, p2, 9 if e.dur is None else 0 if e.dur else 1, e.mr, e.dur or 0)
        b[18] = e.prob
        b[20:28] = res.upper().encode().ljust(8, b"\0")
        struct.pack_into("<IIIiI", b, 28, *e.dado, *e.salva, e.esp)
        return [bytes(b)]

    def chamado(self, r, eu, base, op):
        """o nome do que um efeito chama: [efeitos] e Area direta = feitico; Golpe e Area no 272 = .eff"""
        if isinstance(r, pl.Golpe):
            fim = [pl.ef(321, res=eu, dur=0, alvo=9)] if r.uma else []  # 9 = quem bateu
            return self.arquivo_eff(326, self.sub([*r.efs, *fim], base), base)
        if isinstance(r, pl.Area):
            s = self.sub(r.efs, base, r.projetil, r.hostil)
            return s if op == 146 else self.arquivo_eff(146, s, base)
        return self.sub(r, base)

    def arquivo_eff(self, op, nome, base):
        """EFF V2 que aplica o feitico `nome` em quem o recebe"""
        if (op, nome) not in self.feitos:
            b = bytearray(272)
            b[:8] = b[8:16] = b"EFF V2.0"
            struct.pack_into("<II", b, 0x10, op, 2 if op == 326 else 1)
            struct.pack_into("<iiIIHH", b, 0x1C, 0, 0 if op == 326 else 1, 1, 0, 100, 0)
            b[0x30:0x38] = nome.upper().encode().ljust(8, b"\0")
            n = self.livre(base)
            self.eff[n] = bytes(b)
            self.feitos[op, nome] = n
        return self.feitos[op, nome]

    def sub(self, efs, base, proj=1, hostil=False):
        """o feitico que outro chama; o mesmo conteudo da o mesmo nome"""
        vazio = b"@" * 8
        corpo = b"".join(y for e in efs for y in self.efeito(e, "@" * 8, (), (), base))
        if (base, corpo, proj) not in self.feitos:
            n = self.livre(base)
            self.spl[n] = (cabeca([(1, corpo.replace(vazio, n.upper().encode().ljust(8, b"\0")))], proj=self.numero(n, proj), marcas=0x2004000 | (0x400 if hostil else 0)), base)
            self.feitos[base, corpo, proj] = n
        return self.feitos[base, corpo, proj]

    def numero(self, eu, proj):
        """o numero do projetil; o de area nossa que ainda nao existe entra na instalacao"""
        if isinstance(proj, str) and proj.startswith("UV"):
            self.areas.add((eu, proj))
            return self.projetil.get(proj, 1)
        if isinstance(proj, str):
            b = self.magia(proj)
            return struct.unpack_from("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 0x26)[0]
        return proj

    def livre(self, base):
        letras = "abcdefghijklmnopqrstuvwxyz0123456789"
        return next(base + s for s in [*letras, *(x + y for x in letras for y in letras)] if base + s not in self.spl and base + s not in self.eff)

    def copia(self, eu, base, nome, p):
        """a magia do jogo como poder nato"""
        b = bytearray(self.magia(nome))
        b[0x1C:0x1E] = b"\4\0"
        struct.pack_into("<I", b, 0x34, 1)
        struct.pack_into("<I", b, 0x18, struct.unpack_from("<I", b, 0x18)[0] | 0x2000000)  # vale em silencio: nao e reza nem formula
        h, n = struct.unpack_from("<IH", b, 0x64)
        for k in range(n):
            b[h + 40 * k + 2] = 4
            struct.pack_into("<H", b, h + 40 * k + 18, p.vel)
        self.spl[eu] = (bytes(b), base)

    def feitico(self, eu, base, forma, p, irmaos=(), alvo=None):
        """o feitico de uma forma(n): um cabecalho por nivel em que algo muda"""
        if isinstance(forma, str):
            self.copia(eu, base, forma, p)
            return
        degraus, ultimo = [], None
        for n in range(1, MAXIMO + 1):
            corpo = b"".join(y for e in forma(n) for y in self.efeito(e, eu, irmaos, (), base))
            if corpo != ultimo:
                degraus.append((n, corpo))
                ultimo = corpo
        icone, proj = self.magia(p.icone), self.numero(eu, p.projetil)
        marcas = 0x2004000 | (0x400 if p.hostil else 0)
        figura = icone[struct.unpack_from("<I", icone, 0x64)[0] + 4:][:8]
        self.spl[eu] = (cabeca(degraus, p.alvo if alvo is None else alvo, p.alcance, proj, p.vel, marcas, icone[0x3A:0x42], figura), base)

    def linha(self, kit, celulas):
        """celulas: {nivel: [celula]}; uma linha da tabela por uso repetido no mesmo nivel"""
        for k in range(max(map(len, celulas.values()))):
            self.linhas.setdefault(kit, []).append({n: c[k] for n, c in celulas.items() if len(c) > k})

    def porta(self, nome, kit, base):
        """classe sem kit: o AP_ que so entrega a quem e so daquela classe"""
        classe = PURAS.get(kit, (0, 0))[1]
        if not classe:
            return nome
        g = self.livre(base)
        self.spl[g] = (cabeca([(1, b"".join(self.efeito(pl.ef(326, classe, self.prot["CLASS=n"], 0, nome), g, (), (), base)))]), base)
        return g

    def poder_sempre(self, base, p):
        niveis = sorted(p.niveis)
        todos = [base + "abcdefghijklmnop"[k] for k in range(len(niveis))]
        for t in todos:
            self.spl[t] = (b"", base)
        total, celulas = [], {}
        for k, n in enumerate(niveis):
            novo = p.niveis[n]
            novo = [pl.ef(novo)] if isinstance(novo, str) else novo
            total = novo[1:] if novo[0].res == "-" else [*total, *novo]  # "-": o degrau troca o anterior, em vez de somar
            efs = [pl.ef(321, res=t, dur=0) for t in todos] + junta(total)
            self.spl[todos[k]] = (cabeca([(1, b"".join(y for e in efs for y in self.efeito(e, todos[k], (), (), base)))]), base)
            g = self.porta(todos[k], p.kit, base)
            for m in range(n, niveis[k + 1] if k + 1 < len(niveis) else MAXIMO + 1):
                celulas[m] = ["AP_" + g.upper()]
        self.linha(p.kit, celulas)

    def vazio(self, base, titulo):
        n = self.livre(base)
        self.spl[n], self.nomes[n] = (b"", base), titulo
        return n

    def poder(self, i, p):
        base = eu = f"uv{CODIGO[p.kit].lower()}{i:02d}"
        if p.jeito == "texto":
            return
        if p.jeito == "usos":
            self.linha(p.kit, {n: ["GA_" + p.forma.upper()] for n in p.niveis})
            return
        if p.jeito == "sempre":
            self.poder_sempre(base, p)
            return
        self.spl[eu], self.nomes[eu] = (b"", base), p.titulo
        volta = [pl.ef(171, res="*", dur=0, alvo=1)] if p.livre else []  # a vontade: usar devolve o uso
        if p.jeito == "menu":
            faixas = p.forma if isinstance(p.forma[0][0], int) else [(1, p.forma)]
            listas = [(k, [self.vazio(base, t) for t, *_ in ops]) for k, ops in faixas]
            todos = [s for _, nomes in listas for s in nomes]
            for (_, nomes), (_, ops) in zip(listas, faixas):
                for s, (_, forma, *mais) in zip(nomes, ops):
                    self.feitico(s, base, forma, p._replace(**(mais[0] if mais else {})), todos)
            for k, (_, nomes) in enumerate(listas):
                self.menus[base + "_" + "xyz"[k]] = nomes
            self.feitico(eu, base, lambda n: [pl.ef(214, 0, 0, 0, base + "_" + "xyz"[max(k for k, (de, _) in enumerate(listas) if n >= de or not k)], alvo=1), *volta],
                         p._replace(projetil=1, hostil=False), alvo=pl.SI)
        else:
            self.feitico(eu, base, p.forma if isinstance(p.forma, str) else lambda n: [*p.forma(n), *volta], p)
            if p.troca and p.troca[1]:  # poder do jogo que cresceu: nome e descricao sao os dele
                velho, b = self.magia(p.troca[0]), bytearray(self.spl[eu][0])
                b[8:12], b[0x50:0x54] = velho[8:12], velho[0x50:0x54]
                self.spl[eu] = (bytes(b), base)
                del self.nomes[eu]
        g = "GA_" + eu.upper()
        if p.kit in PURAS:
            da = self.livre(base)
            self.spl[da] = (cabeca([(1, b"".join(self.efeito(pl.ef(171, 0, 0, 0, eu), da, (), (), base)))]), base)
            g = "AP_" + self.porta(da, p.kit, base).upper()
        celulas = {}
        for n in p.niveis:
            celulas.setdefault(n, []).append(g)
        self.linha(p.kit, celulas)


def junta(efs):
    """efeitos iguais, fora o valor, viram um so: +1 e +1 = +2"""
    out = []
    for e in efs:
        k = next((i for i, x in enumerate(out) if e.op not in (101, 206, 232) and x._replace(p1=0) == e._replace(p1=0)), None)
        if k is None:
            out.append(e)
        elif e.op == 1:  # ataques por rodada: 6 = meio, 7 = um e meio...
            meios = [2 * x.p1 if x.p1 < 6 else 2 * (x.p1 - 6) + 1 for x in (out[k], e)]
            out[k] = out[k]._replace(p1=sum(meios) // 2 + 6 * (sum(meios) % 2))
        else:
            out[k] = out[k]._replace(p1=out[k].p1 + e.p1)
    return out


def cabeca(degraus, alvo=5, alcance=1, proj=1, vel=0, marcas=0x2004000, livro=b"\0" * 8, icone=b"\0" * 8):
    """um .spl nato: degraus = [(nivel minimo, efeitos em bytes)]"""
    s = bytearray(0x72)
    s[:8] = b"SPL V1  "
    struct.pack_into("<II", s, 8, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IH", s, 0x18, marcas, 4)
    struct.pack_into("<I", s, 0x34, 1)
    s[0x3A:0x42] = livro
    struct.pack_into("<II", s, 0x50, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IHI", s, 0x64, 0x72, len(degraus), 0x72 + 40 * len(degraus))
    n = 0
    for nivel, corpo in degraus:
        h = bytearray(40)
        h[0], h[2], h[12] = 1, 4, alvo
        h[4:12] = icone
        struct.pack_into("<HHH", h, 14, alcance, nivel, vel)
        struct.pack_into("<HH", h, 0x1E, len(corpo) // 48, n)
        struct.pack_into("<H", h, 0x26, proj)
        n += len(corpo) // 48
        s += h
    return bytes(s + b"".join(c for _, c in degraus))


def tabelas(l):
    """{kit: (tabela, strref da descricao)}, da kitlist e da clastext do jogo"""
    out = {k: [t, None] for k, t in ({k: t for k, (t, _) in PURAS.items()} | SEM_KIT).items()}
    for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]:
        w = x.split()
        if len(w) > 5 and w[4].isdigit() and w[1] not in out:
            out[w[1]] = [w[5].lower(), int(w[4])]
    for x in l.ler("clastext", "2da").decode("latin1").splitlines()[3:]:
        w = x.split()
        if w and (w[0] in PURAS or w[0] in SEM_KIT) and out[w[0]][1] is None:
            out[w[0]][1] = int(w[4])
    return {k: tuple(v) for k, v in out.items()}


def fichas():
    return json.loads((RAIZ / "docs/fichas-classes.json").read_text(encoding="utf-8"))["classes"]


def da_ficha(f, kit, nome):
    return next((x for x in f[kit]["poderes"] if x["nome"] == nome), None) or next(x for x in f["DIVINER"]["poderes"] if x["nome"] == nome)  # Foco mental: a ficha do adivinho vale para todo mago


def regra(f, kit, nome):
    return da_ficha(f, kit, nome)["regra"].replace(" Vale para todo mago.", "")


def texto(f, kit):
    nomes = [(da_ficha(f, kit, p.nome)["nivel"], p.nome) for p in pl.PODERES if p.kit == kit]
    linhas = [f"- Nível {n}: {nome}. {regra(f, kit, nome)}" for n, nome in sorted(nomes, key=lambda x: x[0])]
    if any(p.troca and not p.troca[1] for p in pl.PODERES if p.kit == kit) and any(d.startswith("Não tem") for d in f[kit]["desvantagens"]):  # o que saiu para o poder novo entrar
        linhas += ["Em troca:"] + ["- " + re.sub(r" \([^()]*C\d+\)", "", d) for d in f[kit]["desvantagens"] if d.startswith("Não tem")]
    return TITULO + "\n" + "\n".join(linhas)


def montar(l):
    m, conta = Montagem(l), {}
    for p in pl.PODERES:
        conta[p.kit] = conta.get(p.kit, 0) + 1
        m.poder(conta[p.kit], p)
    return m


def tph(m, l, pasta):
    f, t = fichas(), tabelas(l)
    out = ["// gerado por ferramentas/classes_do_livro.py montar: nao editar"]
    out += [f"APPEND ~splprot.2da~ ~{m.prot[n[0]]}_{' '.join(n)}~ UNLESS ~{n[0]}~" for n in m.novas]
    for pro, (raio, marca) in AREAS.items():
        if pro not in m.projetil:
            arq = f"{pasta}/{pro.lower()}.pro"
            out.append(f"COPY_EXISTING ~invis10.pro~ ~{arq}~\n  WRITE_LONG 0x200 {marca}\n  WRITE_SHORT 0x204 {raio}\n  WRITE_SHORT 0x206 {raio}\n  WRITE_SHORT 0x21a 0\nADD_PROJECTILE ~{arq}~")
    kit_de = {c.lower(): k for k, c in CODIGO.items()}
    for n, (_, base) in m.spl.items():
        x = f"COPY ~{pasta}/{n}.spl~ ~override~"
        if n in m.nomes:
            kit = kit_de[base[2:4]]
            nome = [p.nome for p in pl.PODERES if p.kit == kit][int(base[4:6]) - 1]
            x += f"\n  SAY NAME1 ~{m.nomes[n]}~\n  SAY UNIDENTIFIED_DESC ~{nome.upper()}\n\n{regra(f, kit, nome)}~"
        for eu, pro in m.areas:
            if eu == n and pro not in m.projetil:
                x += f"\n  READ_SHORT 0x68 uv_n\n  FOR (uv_i = 0; uv_i < uv_n; ++uv_i) BEGIN WRITE_SHORT (0x72 + 0x28 * uv_i + 0x26) {pro.lower()} END"
        out.append(x)
    out += [f"COPY ~{pasta}/{n}.2da~ ~override~" for n in m.menus] + [f"COPY ~{pasta}/{n}.eff~ ~override~" for n in m.eff]
    for kit, linhas in m.linhas.items():
        tab, ref = t[kit]
        cols = max(len(x.split()) for x in l.ler(tab, "2da").decode("latin1").splitlines()[3:])
        x = f"COPY_EXISTING ~{tab}.2da~ ~override~\n  COUNT_2DA_COLS uv_col\n  PATCH_IF uv_col != {cols} BEGIN PATCH_FAIL ~classes_do_livro: {tab} com %uv_col% colunas, esperava {cols}~ END"
        for p in pl.PODERES:
            if p.kit == kit and p.troca:
                x += f"\n  REPLACE_TEXTUALLY CASE_INSENSITIVE ~[GA][AP]_{p.troca[0]}~ ~****~"
        for i, li in enumerate(linhas):
            x += f"\n  COUNT_2DA_ROWS uv_col uv_lin\n  INSERT_2DA_ROW uv_lin uv_col ~UVLIVRO{i} " + " ".join(li.get(n, "****") for n in range(1, cols)) + "~"
        out.append(x)
        out.append(f"""ACTION_GET_STRREF {ref} uv_antes
OUTER_PATCH ~%uv_antes%~ BEGIN
  uv_p = INDEX_BUFFER (CASE_SENSITIVE EXACT_MATCH ~{TITULO}~)
  PATCH_IF uv_p > 0 BEGIN READ_ASCII 0 uv_antes (uv_p) END
END
OUTER_PATCH ~%uv_antes%~ BEGIN
  uv_p = BUFFER_LENGTH
  WHILE uv_p > 0 AND (BYTE_AT (uv_p - 1) = 10 OR BYTE_AT (uv_p - 1) = 13 OR BYTE_AT (uv_p - 1) = 32) BEGIN uv_p -= 1 END
  READ_ASCII 0 uv_antes (uv_p)
END
STRING_SET_EVALUATE {ref} ~%uv_antes%

{texto(f, kit)}~""")
    return "\n\n".join(out) + "\n"


def gravar(jogo, destino):
    l = Leitor(jogo)
    m = montar(l)
    destino.mkdir(parents=True, exist_ok=True)
    ja = set(l.nomes("spl")) & set(m.spl)
    if ja:
        raise SystemExit(f"nomes ja usados no jogo: {sorted(ja)[:8]}")
    for n, (b, _) in m.spl.items():
        (destino / f"{n}.spl").write_bytes(b)
    for n, b in m.eff.items():
        (destino / f"{n}.eff").write_bytes(b)
    for n, irmaos in m.menus.items():
        (destino / f"{n}.2da").write_text("2DA V1.0\n****\n ResRef Type\n" + "".join(f"{i} {s.upper()} 3\n" for i, s in enumerate(irmaos)), encoding="ascii")
    (destino / "poe.tph").write_text(tph(m, l, "univo_eet/classes"), encoding="utf-8")
    return m


def so_efeitos(b):
    e = struct.unpack_from("<I", b, 0x6A)[0]
    return [b[i:i + 48] for i in range(e, len(b), 48)]


def conferir(l):
    m, t, f, ruim = montar(l), tabelas(l), fichas(), []
    for kit, linhas in m.linhas.items():
        tab = l.ler(t[kit][0], "2da").decode("latin1").upper()
        vistas = {tuple(x.split()[1:1 + MAXIMO]) for x in tab.splitlines()}
        ruim += [f"{kit}: falta a linha de {next(iter(li.values()))} em {t[kit][0]}" for li in linhas if tuple(li.get(n, "****") for n in range(1, MAXIMO + 1)) not in vistas]
        ruim += [f"{kit}: {p.troca[0]} continua na tabela" for p in pl.PODERES if p.kit == kit and p.troca and f"_{p.troca[0]}" in tab]
        if texto(f, kit) not in l.txt(t[kit][1]):
            ruim.append(f"{kit}: a descricao nao tem os poderes dos livros")
    for n, (b, _) in m.spl.items():
        no = l.ler(n, "spl")
        if len(no) < 0x72 or so_efeitos(no) != so_efeitos(b):
            ruim.append(f"{n}.spl: falta ou e outro")
    ruim += [f"{n}.eff: falta ou e outro" for n, b in m.eff.items() if l.ler(n, "eff") != b]
    return ruim


def main(a):
    if len(a) == 3 and a[0] == "montar":
        m = gravar(Path(a[1]), Path(a[2]))
        print(len(pl.PODERES), "poderes,", len(m.spl), "feiticos,", len(m.menus), "menus,", len(m.linhas), "classes e kits")
        return 0
    if len(a) == 2 and a[0] == "conferir":
        ruim = conferir(Leitor(Path(a[1])))
        print(*ruim[:40] or [f"{len(pl.PODERES)} poderes no lugar"], sep="\n")
        return int(bool(ruim))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
