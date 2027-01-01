#!/usr/bin/env python3
"""itens_repetidos.py - P394 e P195: 100% dos .itm do jogo, comparados pelos efeitos de dentro, com quem usa cada um e a decisao proposta. So le.

Dois itens sao IGUAIS quando tem a mesma regra (tipo, marcas, quem pode usar, atributo minimo, pericia, pilha, peso, encanto, cada ataque e cada efeito, seguindo a
cadeia do feitico, do .eff e do item que ele cria) e o MESMO nome. Preco, sabedoria para identificar, icone, desenho, cor e som ficam a parte e sao ditos na linha.
  repetido     mesma regra e mesmo nome (ou os dois sem nome)
  outro-nome   mesma regra e nomes diferentes: so se le, para achar o que e copia com outro nome
Item sem efeito, ataque nem armadura (livro, chave, carta) nao tem regra que comparar: conta o nome E o texto.
Quem usa: loja, recipiente, bau, ficha, roteiro, conversa, feitico, item, efeito (.eff), tabela, tela, motor. "cita" = roteiro ou conversa so procura; "tira" = so o apaga; "nota" = catalogo ou tabela de propriedade.
Decisao de cada item: fica (motivo) | junta (em qual) | sai. Item de mod que traz historia ou missao (HISTORIA) nunca sai nem se junta em outro; item que roteiro ou conversa
procura pelo nome tambem fica. O que o programa nao decide vem de docs/itens-repetidos-motivos.json.
Efeito SEM FUNCAO = o que o motor nunca aplica ou que aplicado nao muda nada (regras em `sem_funcao`, codigos do IESDP: gibberlings3.github.io/iesdp/opcodes/bgee.htm).
Uso: python3 ferramentas/itens_repetidos.py JOGO [--md docs/ITENS-REPETIDOS.md] [--json ARQ] [--motivos ARQ]     (~20 s, 5 processos)
Saida 0 = nada a juntar nem a apagar, nenhum efeito sem funcao e nenhum texto que prometa a mais em item que se use ou que nao seja do jogo comprado; 1 = falta
"""
import argparse
import collections
import json
import multiprocessing
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga  # noqa: E402
import faixas_certas  # noqa: E402
import feiticos_repetidos as fr  # noqa: E402
import habilidades_originais as h  # noqa: E402
import itens_historia  # noqa: E402
import itens_inacabados  # noqa: E402
import itens_presos  # noqa: E402
from decidir_itens import ARMAS  # noqa: E402
from gemeas import DE, IRMA  # noqa: E402
from itens_orfaos import SORTEIOS  # noqa: E402
from lojas_itens import ler_sto, res  # noqa: E402
from origem_override import TIPOS  # noqa: E402
from rastro_mods import Historia  # noqa: E402
from unicos_repetidos import entregas_bcs, entregas_dlg, itens_cre, textos_dlg  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
MOTIVOS = RAIZ / "docs/itens-repetidos-motivos.json"
VISUAL = h.VISUAL
DE_ITEM = {111, 112, 122, 123, 143, 180, 255}  # o recurso e outro item
TIRA = {112, 123, 180}
# catalogo, guia, texto de idioma e tabela de propriedade: citam o item, nao o entregam
SO_NOTA = {"m_uvited.lua", "m_uvitzb.lua", "m_uvguia.lua", "tooltip", "itemexcl", "item_use"}
IDIOMA = re.compile(r"l_\w+\.lua$")
# mods que trazem historia, missao, lugar ou gente: o que eles puseram nao sai (ordem do P394)
HISTORIA = {"eet", "eet_end", "iwd1_eet", "iwd2_eet", "iwd_eet_end", "itens_iwd", "ub", "c#endlessbg1", "arestorationp", "dw_lanthorn"}
MUNICAO = {5, 14, 31}
ARMADURA = {2, 3, 4, 7, 10, 12, 41, 47, 49, 53, *range(60, 69), 72}  # veste e protege mesmo sem efeito escrito

# --- efeitos sem funcao ---------------------------------------------------------------------------------------------------------------------------------------
VAZIOS = {110, 113, 118, 121, *range(347, 360), 364}  # IESDP: "This opcode has no effect" ou "Unused"
SOMA = {1, 6, 10, 15, 19, 21, 22, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 44, 49, 54, 59, 73, 84, 85, 86, 87, 88, 89, 90, 91, 92, 95, 97, 126, 166, 167, 176, 262, 275,
        276, 277, 278, 284, 285, 286, 288, 289, 305, 306, 325}  # IESDP: tipo 0 = soma o valor; valor 0 nao muda nada (o 23, moral, fica fora: com 0 e 0 ele devolve a moral a 10)
RECURSO = {**dict.fromkeys((146, 148, 326, 171, 232, 147, 361), ("spl",)), **dict.fromkeys((111, 122, 143, 255), ("itm",)), **dict.fromkeys((135, 151, 67), ("cre",)),
           **dict.fromkeys((177, 183, 272, 248, 249, 283), ("eff",))}  # sem o recurso, nada acontece
PROTEGE = {206, 318, 321, 324, 172, 112, 123, 180}  # contra algo pelo nome: se o nome nao existe em lugar nenhum, nao ha de que proteger nem o que tirar
MESMO = {101, 102, 206, 267, 296, 169, 318, 324, 142, 83, 180, 319}  # sim ou nao: a segunda copia igual nao soma
POR_IDS = {177: ("p1", "p2"), 178: ("p1", "p2"), 179: ("p1", "p2"), 219: ("p1", "p2"), 100: ("p1", "p2"), 283: ("p1", "p2"), 344: ("p1", "p2")}
IDS_FICHA = {3: (0x271, "general"), 4: (0x272, "race"), 5: (0x273, "class"), 7: (0x275, "gender"), 8: (0x27B, "align")}  # EA e SPECIFIC mudam em jogo: fora
ESTADO = {1, 20, 101, 126, 135}  # so valem enquanto duram


def existe(b, arq, valor):
    """alguma ficha do jogo e assim, ou o proprio jogador pode ser"""
    if arq == 8:  # alinhamento: 1, 2, 3 e 16, 32, 48 sao so uma das duas metades (ALIGN.IDS: MASK_*)
        return any((not valor & 15 or v & 15 == valor & 15) and (not valor & 240 or v & 240 == valor & 240) for v in b.fichas[8])
    return valor in b.fichas[arq] or arq == 5 and valor <= 21 or arq == 4 and valor in b.racas


def sem_funcao(b, e, *, ao_vestir=False):
    """o porque (classe, detalhe) de o efeito nunca agir ou nao mudar nada; None = tem funcao ou nao ha como afirmar"""
    op, r = e["op"], e["rec"].lower()
    if op in VAZIOS:
        return "codigo vazio", f"{op}"
    if e["prob"][0] > e["prob"][1]:
        return "chance impossivel", f"{op}: de {e['prob'][0]} a {e['prob'][1]}"
    if op not in faixas_certas.DADO | {332, 361} and e["dados"][0] and e["dados"][0] < e["dados"][1] and e["dados"][0] > 0:
        return "nivel impossivel", f"{op}: do {e['dados'][1]} ao {e['dados'][0]}"
    if op in SOMA and not e["p1"] and not e["p2"] or op == 0 and not e["p1"] and e["p2"] in (0, 1, 2, 4, 8):
        return "soma zero", f"{op}"
    if op in RECURSO:
        if op == 135 and not r:
            return None  # IESDP: sem criatura, o 135 desfaz a transformacao
        if not r or not any(r in b.tem[t] for t in RECURSO[op]):
            return "falta o recurso", f"{op} chama {r or '(nada)'}"
        if RECURSO[op] == ("spl",) and b.oque.get(r) == "nada" and op != 171:
            return "feitico vazio", f"{op} chama {r}"
    if op in PROTEGE and r and not any(r in t for t in b.tem.values()):
        return "nome que nao existe", f"{op} cita {r}"
    if op == 101 and e["p2"] in VAZIOS:
        return "codigo vazio", f"101 contra {e['p2']}"
    if op in POR_IDS and e["p2"] in IDS_FICHA and e["p1"] and not existe(b, e["p2"], e["p1"]):
        return "alvo que ninguem e", f"{op}: {IDS_FICHA[e['p2']][1]} {e['p1']}"
    if ao_vestir and e["tempo"] == 0 and not e["dur"] and op in ESTADO:
        return "acaba ao vestir", f"{op}"
    return None


def efeitos(d):
    """[(onde, efeito)]: onde = 'vestir' ou o numero do ataque"""
    oa, na, oe, ie, ne = struct.unpack_from("<IHIHH", d, 0x64)
    out = [("vestir", oe + 48 * (ie + k)) for k in range(ne)]
    for a in range(na):
        n, i = struct.unpack_from("<HH", d, oa + 56 * a + 0x1E)
        out += [(a, oe + 48 * (i + k)) for k in range(n)]
    return [(x, h.efeito(d, p)) for x, p in out if p + 48 <= len(d)]


def dobrados(lista):
    """os efeitos de sim ou nao que aparecem iguais duas vezes no mesmo lugar do item: [(onde, op)]"""
    c = collections.Counter((onde, e["op"], repr(sorted(e.items(), key=str))) for onde, e in lista if e["op"] in MESMO)
    return [(onde, op) for (onde, op, _), n in c.items() for _ in range(n - 1)]


# --- o texto e o efeito ---------------------------------------------------------------------------------------------------------------------------------------
SALVA = {"morte": 33, "vara": 34, "petrifica": 35, "sopro": 36, "feiti": 37}
LINHAS = [(re.compile(r"Classe de Armadura:? ([+-]\d+)$"), lambda m: {(0, 0, int(m[1]))}),
          (re.compile(r"Jogadas de Salvamento:? \+(\d+)$"), lambda m: {(325, 0, int(m[1]))}),
          (re.compile(r"Salvamento contra (\w+?)(?:s|ço)?:? \+(\d+)$"), lambda m: {(op, 0, int(m[2])) for k, op in SALVA.items() if m[1].lower().startswith(k)}),
          (re.compile(r"Pontos de Vida(?: Máximos)?:? \+(\d+)$", re.I), lambda m: {(18, 0, int(m[1]))}),
          (re.compile(r"Resistência a Dano Físico:? \+(\d+)%"), lambda m: {(op, 0, int(m[1])) for op in (86, 87, 88, 89)}),
          (re.compile(r"Resistência à Magia:? \+(\d+)%"), lambda m: {(166, 0, int(m[1]))})]


def todos_os_efeitos(b, efs, fundo=3):
    """os efeitos e os de dentro de cada .eff e feitico que eles chamam"""
    out = list(efs)
    if fundo:
        for e in efs:
            r = e["rec"].lower()
            if e["op"] in fr.POR_EFF and r in b.eff:
                out += todos_os_efeitos(b, [b.eff[r]], fundo - 1)
            elif e["op"] in (146, 148, 326, 232) and r in b.magia:
                m = b.magia[r]
                out += todos_os_efeitos(b, m["globais"] + [x for *_, es in m["niveis"] for x in es], fundo - 1)
    return out


def texto_sem_efeito(b, n):
    """[linha] da descricao que promete um bonus que nenhum efeito do item da, nem somado, nem pelo feitico que ele lanca. Conta por excesso: na duvida, nao acusa"""
    descricao = b.l.txt(struct.unpack_from("<i", b.itm[n], 0x54)[0]).replace("\r", "")
    if struct.unpack_from("<H", b.itm[n], 0x1C)[0] == 38 or re.search(r"Combate: .*PACA|Encontrar Demônio Serviçal", descricao):
        return []  # a ficha do familiar escrita no item dele
    achados, efs = [], todos_os_efeitos(b, [e for _, e in b.efs[n]])
    tem = collections.defaultdict(set)
    for e in efs:
        tem[e["op"]] |= {abs(e["p1"]), abs(e["p2"])}
    for op in list(tem):
        soma = sum(e["p1"] for e in efs if e["op"] == op)
        tem[op] |= {abs(soma)}
    for s in descricao.split("\n"):
        s = s.strip(" -–•")
        for rx, quer in LINHAS:
            if m := rx.search(s) if rx.pattern.startswith("Resist") else rx.match(s):
                q = quer(m)
                # salvamento geral tambem vale como os cinco; CA tambem se da pela CA base (tipo 16) e por tipo de dano
                if q and not any(abs(v) in tem[op] or op in SALVA.values() and abs(v) in tem[325] or op == 325 and all(abs(v) in tem[x] for x in SALVA.values()) for op, _, v in q):
                    achados.append(s)
    return achados


# --- a base ---------------------------------------------------------------------------------------------------------------------------------------------------
class Itens(fr.Base):
    def __init__(self, jogo):
        super().__init__(jogo)
        self.pasta = jogo
        self.itm = {n: d for n in self.l.nomes("itm") if len(d := self.l.ler(n, "itm")) >= 0x72 and d[:4] == b"ITM "}
        self.efs = {n: efeitos(d) for n, d in self.itm.items()}
        self.tem = {"spl": set(self.spl), "itm": set(self.itm), "eff": set(self.eff), "cre": set(self.l.nomes("cre"))}
        self.oque = {n: fr.faz(self, n) for n in self.spl}
        self.linhas = set(itens_presos.linhas_de_sorteio(self.l))
        self.lojas = set(self.l.nomes("sto"))
        self.racas = {int(x[1]) for x in re.finditer(r"^\S+\s+(\d+)\s", self.l.ler("racetext", "2da").decode("latin1"), re.M)} | set(range(1, 8))
        self.fichas = collections.defaultdict(set)
        for n in self.tem["cre"]:
            d = self.l.ler(n, "cre")
            if d[:8] == b"CRE V1.0":
                for k, (p, _) in IDS_FICHA.items():
                    self.fichas[k].add(d[p])

    def nome_itm(self, n):
        i, g = struct.unpack_from("<i", self.itm[n], 0xC)[0], struct.unpack_from("<i", self.itm[n], 8)[0]
        return self.l.txt(i) or self.l.txt(g)

    def texto_itm(self, n):
        return self.l.txt(struct.unpack_from("<i", self.itm[n], 0x54)[0]) or self.l.txt(struct.unpack_from("<i", self.itm[n], 0x50)[0])


def limpo(t):
    return re.sub(r"\W+", " ", t.lower()).strip()


def regra(b, n, cspl, citm, *, visual):
    """tudo o que muda a conta do jogo num item; com visual=True, tambem luz, cor e som dos efeitos. Bolsa abre a loja do MESMO nome: o nome e parte da regra,
    e a linha de sorteio tambem: o motor troca o item pelo que a tabela da na linha de mesmo nome"""
    d = b.itm[n]

    def rec(e):
        r, op = e["rec"].lower(), e["op"]
        if op in fr.POR_EFF:
            e2 = b.eff.get(r)
            return ("eff", um(e2)) if e2 else ("sem", r)
        if r == n and (op in DE_ITEM or op in PROTEGE or op in VISUAL):
            return "@eu"
        if op in DE_ITEM:
            return ("itm", citm.get(r, r))
        return r if op in fr.NAO_FEITICO else ("spl", cspl[r]) if r in cspl else r

    def um(e):
        return e["op"], e.get("alvo"), rec(e), tuple(sorted((k, str(v)) for k, v in e.items() if k not in ("op", "alvo", "rec")))

    cat, onde = struct.unpack_from("<H", d, 0x1C)[0], collections.defaultdict(list)
    if cat not in ARMAS | ARMADURA | MUNICAO and all(e["op"] in VISUAL for _, e in b.efs[n]):
        visual = True  # tintura, chapeu de cor: a cor E a funcao dele
    for x, e in b.efs[n]:
        if visual or e["op"] not in VISUAL:
            onde[x].append(um(e))
    oa, na = struct.unpack_from("<IH", d, 0x64)
    ataques = []
    for a in range(na):
        c = d[oa + 56 * a:oa + 56 * a + 56]
        ataques.append((c[:4], c[0xC:0x1E], c[0x22:0x2C], c[0x32:0x38], tuple(sorted(onde[a], key=repr))))
    troca = res(d[0x10:0x18])  # o item que sobra quando este se gasta
    registro = cat == 36 and n in b.lojas or n in b.linhas or any(re.fullmatch(k + r"\d\d", n) for k in itens_presos.POR_NUMERO)
    return n if registro else "", d[0x18:0x22], d[0x24:0x34], d[0x38:0x3A], d[0x4C:0x50], d[0x60:0x64], "@eu" if troca == n else troca, tuple(sorted(onde["vestir"], key=repr)), tuple(ataques)


def classes(b, cspl, *, visual):
    """{item: numero da regra}, refinado ate parar (item que cria item)"""
    classe, antes = dict.fromkeys(b.itm, 0), 0
    while True:
        ids = {}
        nova = {n: ids.setdefault((classe[n], regra(b, n, cspl, classe, visual=visual)), len(ids)) for n in b.itm}
        if len(ids) == antes:
            return nova
        classe, antes = nova, len(ids)


def tem_regra(b, n):
    d = b.itm[n]
    return bool(b.efs[n]) or struct.unpack_from("<H", d, 0x68)[0] > 0 or struct.unpack_from("<H", d, 0x1C)[0] in ARMADURA


def diferencas(b, g):
    """o que, fora da regra, nao e igual no grupo"""
    campos = {"preco": lambda d: d[0x34:0x38], "saber": lambda d: d[0x42:0x44], "icone": lambda d: res(d[0x3A:0x42]), "desenho": lambda d: d[0x22:0x24],
              "golpe": lambda d: tuple(d[(o := struct.unpack_from("<I", d, 0x64)[0]) + 56 * a + 0x2C:o + 56 * a + 0x32] for a in range(struct.unpack_from("<H", d, 0x68)[0]))}
    out = [k for k, f in campos.items() if len({f(b.itm[n]) for n in g}) > 1]
    if len({limpo(b.texto_itm(n)) for n in g}) > 1:
        out.append("texto")
    return out


# --- quem usa -------------------------------------------------------------------------------------------------------------------------------------------------
def quem_usa(b):
    """{item: {(tipo, dono)}}"""
    usa, l, tem = collections.defaultdict(set), b.l, b.itm

    def poe(i, tipo, dono):
        if i in tem:
            usa[i].add((tipo, dono))

    for n in l.nomes("sto"):
        d = l.ler(n, "sto")
        if d[:8] == b"STORV1.0":
            tipo, _, v = ler_sto(d)
            for i, _, _ in v:
                poe(i, "recipiente" if tipo == 5 else "loja", n)
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            q, o = struct.unpack_from("<H", d, 0x76)[0], struct.unpack_from("<I", d, 0x78)[0]
            for k in range(q):
                poe(res(d[o + 20 * k:o + 20 * k + 8]), "bau", n)
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            for i, _ in itens_cre(d)[0]:
                poe(i, "ficha", n)
            for e in fr.efeitos_ficha(d):
                if e["op"] in DE_ITEM:
                    poe(e["rec"].lower(), "tira" if e["op"] in TIRA else "ficha", n)
    for tipo, lista in (("feitico", {n: m["globais"] + [e for *_, es in m["niveis"] for e in es] for n, m in b.magia.items()}),
                        ("item", {n: [e for _, e in v] for n, v in b.efs.items()}), ("efeito", {n: [e] for n, e in b.eff.items()})):
        for n, efs in lista.items():
            for e in efs:
                if e["op"] in DE_ITEM and not (tipo == "item" and e["rec"].lower() == n):
                    poe(e["rec"].lower(), "tira" if e["op"] in TIRA else tipo, n)
    for n, d in b.itm.items():
        if (r := res(d[0x10:0x18])) != n:
            poe(r, "item", n)
    for ext, tipo, da in (("bcs", "roteiro", lambda d: entregas_bcs(d.decode("latin-1"))), ("dlg", "conversa", lambda d: entregas_dlg(textos_dlg(d)))):
        for n in l.nomes(ext):
            d = l.ler(n, ext)
            entrega = da(d)
            for x in {x.decode("latin1").lower() for x in re.findall(rb'"([^"\s]{1,8})"', d)} & tem.keys() | entrega:
                poe(x, tipo if x in entrega else "cita", n)
    for n in l.nomes("2da"):
        for x in set(re.findall(r"[^\s*,]+" if n in SORTEIOS or n in itens_presos.POR_NUMERO.values() else r"\S+", l.ler(n, "2da").decode("latin1").lower())):
            poe(x, "nota" if n in SO_NOTA else "tabela", n)
    montados = set()  # nome feito por pedacos: string.format('JL#P%s%03d', ...) usa a familia inteira
    for n, p in l.over.items():
        if n.endswith((".lua", ".menu")) and not IDIOMA.match(n):
            t = p.read_text(encoding="latin1").lower()
            for x in set(re.findall(r"""["']([a-z0-9#_!-]{1,8})["']""", t)):
                poe(x, "nota" if n in SO_NOTA else "tela", n)
            montados |= {(x, n) for x in re.findall(r"""["']([a-z0-9#_!-]{3,7})%""", t)}
    for x, n in montados:
        for i in tem:
            if i.startswith(x):
                poe(i, "tela", n)
    for p in sorted(Path(b.pasta).glob("*")):
        if p.is_file() and (p.suffix in (".so", ".exe") or not p.suffix) and p.stat().st_size > 10000:
            for x in set(re.findall(rb"[a-z0-9#_!-]{4,8}(?=\0)", p.read_bytes().lower())):
                poe(x.decode(), "motor", p.name)
    return usa


def alcancados(usa):
    """quem alguem que existe usa, seguindo item que cria item; quem so e citado ou apagado nao conta"""
    vivos = {n for n, q in usa.items() if any(t not in ("item", "cita", "tira", "nota") for t, _ in q)}
    filhos = collections.defaultdict(set)
    for n, q in usa.items():
        for t, dono in q:
            if t == "item":
                filhos[dono].add(n)
    fila = list(vivos)
    while fila:
        for f in filhos[fila.pop()] - vivos:
            vivos.add(f)
            fila.append(f)
    return vivos


def origens(b):
    """{item: 'BG2' (veio no .bif do jogo comprado) ou o mod que o criou}"""
    hist, bif = Historia(b.pasta), {n for n, t in b.l.jogo.recursos if t == TIPOS["itm"]}
    return {n: "BG2" if n in bif else hist.passos[t[0][0]][0] if (t := hist.toques.get(n + ".itm")) and t[0][1] is None else "sem registro" for n in b.itm}


# --- decisao --------------------------------------------------------------------------------------------------------------------------------------------------
def move(b, n):
    return bool(b.itm[n][0x18] & 4)


def vista(r, n):
    """o que se ve da peca: desenho no corpo, luz e som, e o icone de quem pode ir para a mochila"""
    d = r["base"].itm[n]
    return d[0x22:0x24], r["tudo"][n], res(d[0x3A:0x42]) if move(r["base"], n) and r["base"].nome_itm(n) else ""


def quem_fica(grupo, r):
    """o nome que sobra: do jogo original, depois da historia, depois quem tem uso, quem chega a mao do jogador, o mais usado e o mais curto"""
    return min(grupo, key=lambda n: (r["origem"][n] != "BG2", r["origem"][n] not in HISTORIA, n not in r["vivo"],
                                      not any(t in ("loja", "bau", "recipiente", "roteiro", "conversa") for t, _ in r["usa"].get(n, ())), -len(r["usa"].get(n, ())), len(n), n))


def por_padrao(n, tabela):
    return next((m for p, m in tabela.items() if re.fullmatch(p, n)), None)


def protegido(n, r, motivos):
    """o motivo de o item nunca sair nem virar outro, ou None"""
    if m := por_padrao(n, motivos.get("fica", {})):
        return m
    if n in IRMA:
        return "irmã de duas mãos da bastarda: o motor troca uma pela outra"
    if n in DE:
        return "cópia que o componente 1970 põe à venda no resto da saga, com o porquê no texto"
    if r["origem"][n] in HISTORIA:
        return f"veio com a história ({r['origem'][n]})"
    if r["origem"][n] == "sem registro":
        return "nenhum mod registrou que o criou: não dá para provar que não é de história"
    return "roteiro ou conversa procura este nome" if n in r["procurado"] else None


def decidir_solto(n, r, motivos):
    """ninguem o usa: fica se protegido ou se o P109 ou o P339 ja escreveram o motivo; senao sai"""
    if m := protegido(n, r, motivos) or r["ja_decidido"](n):
        return "fica", m
    return "sai", "ninguém o usa; mora no .bif do jogo comprado, já fora de tudo" if r["origem"][n] == "BG2" else "ninguém o usa: apagar da override"


def decidir(grupo, r, motivos):
    """{item: (fica|junta|sai, porque ou em quem)} de um grupo repetido"""
    vistas, out, chefe = collections.defaultdict(list), {}, quem_fica(grupo, r)
    for n in grupo:
        vistas[vista(r, n)].append(n)
    for v in vistas.values():
        dono = quem_fica(v, r)
        for n in v:
            if n not in r["vivo"]:
                out[n] = decidir_solto(n, r, motivos)
            elif n == dono:
                out[n] = "fica", "é o nome que sobra" if n == chefe else "outro desenho, luz ou som da mesma peça"
            else:
                out[n] = ("fica", m) if (m := protegido(n, r, motivos)) else ("junta", dono)
    return out


def decidir_todos(r, motivos):
    """{item: (decisao, porque)} de 100% dos .itm"""
    out = {}
    for g in r["repetidos"]:
        out |= decidir(g, r, motivos)
    for n in r["base"].itm.keys() - out.keys():
        out[n] = ("fica", "usado, e nenhum outro é igual") if n in r["vivo"] else decidir_solto(n, r, motivos)
    return out


def do_efeito(classe, detalhe, item, motivos):
    return next((m for p, m in motivos.get("efeitos", {}).items() if re.fullmatch(p, f"{classe}|{detalhe}|{item}")), None)


def relatorio(r, dec, motivos):
    b, usa = r["base"], r["usa"]
    limpa = lambda t, k=40: re.sub(r"\s+", " ", t)[:k].replace("|", "/")  # noqa: E731
    curta = lambda v, k=10: " ".join(v[:k]) + (f" e mais {len(v) - k}" if len(v) > k else "")  # noqa: E731
    quem = lambda n: ", ".join(f"{t} {k}" for t, k in sorted(collections.Counter(t for t, _ in usa.get(n, ())).items())) or "ninguém"  # noqa: E731

    def frase(g):
        por = collections.defaultdict(list)
        for n in g:
            d, q = dec[n]
            por[f"junta em {q}" if d == "junta" else d if q == "é o nome que sobra" else f"{d}: {q}"].append(n)
        return "; ".join(f"{k} ({curta(v)})" if k != "fica" else f"fica {v[0]}" for k, v in sorted(por.items(), key=lambda x: x[0] != "fica"))

    c = collections.Counter(d for d, _ in dec.values())
    out = ["# Itens repetidos, sem função ou mal escritos (P394 e P195)", "",
           "Gerado por `ferramentas/itens_repetidos.py JOGO --md`; não editar à mão. Os motivos moram em `docs/itens-repetidos-motivos.json`. **Proposta: nada foi aplicado no jogo.**", "",
           f"{len(b.itm)} itens lidos, 100% com decisão: {c['fica']} ficam, {c['junta']} se juntam em outro, {c['sai']} saem.", "",
           "- **Repetido:** a mesma regra (tipo, quem usa, ataques e efeitos, seguindo o feitiço e o `.eff` que ele chama) e o mesmo nome. Arma natural de criatura não tem nome que se veja: conta só a regra.",
           "- **Item de mod que traz história ou missão nunca sai nem vira outro:** " + ", ".join(sorted(HISTORIA)) + ".",
           "- **Quem usa:** quantas lojas, baús, fichas, roteiros, conversas; `cita` é quem só procura, `nota` é catálogo ou tabela de propriedade.", ""]
    muda = [g for g in r["repetidos"] if any(dec[n][0] != "fica" for n in g)]
    for titulo, lista in (("Grupos em que algo muda", muda), ("Grupos em que tudo fica, com o motivo", [g for g in r["repetidos"] if g not in muda])):
        out += [f"## {titulo} ({len(lista)})", "", "| Itens | Nome | Quem usa o que sobra | Difere em | Decisão |", "|---|---|---|---|---|"]
        for g in lista:
            q = quem_fica(g, r)
            out.append(f"| {curta(g)} | {limpa(b.nome_itm(q)) or '(sem nome)'} | {q}: {quem(q)} | {', '.join(diferencas(b, g)) or 'nada'} | {frase(g)} |")
        out.append("")
    out += [f"## Mesma regra com outro nome ({len(r['outro_nome'])})", "", "Cada um tem nome próprio: ficam, porque nenhum é melhor que o outro e o nome é a história da peça.", "", "| Itens | Nomes |", "|---|---|"]
    out += [f"| {curta(g)} | {limpa(' / '.join(sorted({b.nome_itm(n) for n in g})), 160)} |" for g in r["outro_nome"]]
    em_grupo = {n for g in r["repetidos"] for n in g}
    fora = sorted(n for n, (d, _) in dec.items() if d == "sai" and n not in em_grupo)
    out += ["", f"## Ninguém usa e sai ({len(fora)}, fora os dos grupos acima)", "", "| Item | Nome | Veio de | Decisão |", "|---|---|---|---|"]
    out += [f"| {n} | {limpa(b.nome_itm(n)) or '(sem nome)'} | {r['origem'][n]} | sai: {dec[n][1]} |" for n in fora]
    ficam = collections.defaultdict(list)
    for n, (d, q) in dec.items():
        if d == "fica" and n not in r["vivo"] and n not in em_grupo:
            ficam[q].append(n)
    out += ["", f"## Ninguém usa e fica, com o motivo ({sum(map(len, ficam.values()))})", "", "| Itens | Motivo |", "|---|---|"]
    out += [f"| {curta(sorted(v))} | {q.replace('|', '/')} |" for q, v in sorted(ficam.items(), key=lambda x: (-len(x[1]), x[0]))]
    out += ["", f"## Efeitos sem função ({sum(map(len, r['sem'].values()))})", "", "O código do efeito é o do IESDP (gibberlings3.github.io/iesdp/opcodes/bgee.htm).", "", "| Por que não age | Efeito | Item | Nome | Proposta |", "|---|---|---|---|---|"]
    out += [f"| {k} | {det} | {n} | {limpa(b.nome_itm(n)) or '(sem nome)'} | {do_efeito(k, det, n, motivos) or 'FALTA DECIDIR'} |" for (k, det), v in sorted(r["sem"].items()) for n in v]
    out += ["", f"## O texto promete e nenhum efeito dá ({len(r['texto'])})", "", "Só bônus de armadura, salvamento, vida máxima, dano físico e magia; peso, dano, acerto e velocidade são do `auditar_itens_texto.py`.", "", "| Item | Nome | Linha do texto | Proposta |", "|---|---|---|---|"]
    out += [f"| {n} | {limpa(b.nome_itm(n))} | {limpa('; '.join(x), 100)} | {motivos.get('texto', {}).get(n, 'FALTA DECIDIR')} |" for n, x in sorted(r["texto"].items())]
    return "\n".join(out) + "\n"


def regra_so(b):
    return classes(b, fr.classes(b, visual=False), visual=False)


def regra_e_luz(b):
    return classes(b, fr.classes(b, visual=True), visual=True)


def da_historia(b):
    return set(itens_historia.levantar(b.l))


def _um(k):
    return _um.partes[k](_um.base)


def juntos(b, *partes):
    """as partes demoradas ao mesmo tempo, cada uma num processo que herda a base ja lida"""
    _um.base, _um.partes = b, partes
    with multiprocessing.get_context("fork").Pool(len(partes)) as p:
        return p.map(_um, range(len(partes)), chunksize=1)


def levantar(jogo):
    b = Itens(jogo)
    usa, regra_, tudo, historia, origem = juntos(b, quem_usa, regra_so, regra_e_luz, da_historia, origens)
    procurado = historia | {n for n, q in usa.items() if any(t == "cita" for t, _ in q)}
    g, nomes = collections.defaultdict(list), collections.defaultdict(list)
    for n in b.itm:
        com_regra = tem_regra(b, n)
        g[regra_[n], limpo(b.nome_itm(n)) if move(b, n) or not com_regra else "", "" if com_regra else limpo(b.texto_itm(n))].append(n)
        if com_regra and move(b, n):
            nomes[regra_[n]].append(n)
    fora = collections.defaultdict(list)
    for n, v in b.efs.items():
        for onde, e in v:
            if x := sem_funcao(b, e, ao_vestir=onde == "vestir"):
                fora[x].append(n)
        for _, op in dobrados(v):
            fora["dobrado", str(op)].append(n)
    texto = {n: x for n in b.itm if move(b, n) and (x := texto_sem_efeito(b, n))}
    inacabados, a_venda = (json.loads((RAIZ / "docs" / x).read_text(encoding="utf-8")) for x in ("itens-inacabados.json", "venda-fora.json"))
    return {"base": b, "usa": usa, "ja_decidido": lambda n: itens_inacabados.motivo(n, inacabados["motivos"]) or a_venda.get(n), "vivo": alcancados(usa), "origem": origem, "procurado": procurado, "tudo": tudo, "sem": fora, "texto": texto,
            "repetidos": sorted(sorted(v) for v in g.values() if len(v) > 1),
            "outro_nome": sorted(sorted(v) for v in nomes.values() if len({limpo(b.nome_itm(n)) for n in v}) > 1)}


def o_que_falta(r, dec, guardados=frozenset()):
    """{porque: [itens]}. Fora da conta: o que ninguem usa e so mora no .bif comprado, e a copia que fica porque um save dele a cita"""
    parado = lambda n: r["origem"][n] == "BG2" and n not in r["vivo"]  # noqa: E731
    out = {"junta": sorted(n for n, (d, _) in dec.items() if d == "junta" and n not in guardados),
           "sai": sorted(n for n, (d, _) in dec.items() if d == "sai" and r["origem"][n] != "BG2" and n not in guardados),
           "sem funcao": sorted({n for v in r["sem"].values() for n in v if not parado(n)}), "texto": sorted(n for n in r["texto"] if not parado(n))}
    return {k: v for k, v in out.items() if v}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--motivos", type=Path, default=MOTIVOS)
    ap.add_argument("--saves", type=Path, nargs="*", default=enxuga.SAVES)
    o = ap.parse_args(argv)
    r = levantar(o.jogo)
    b = r["base"]
    motivos = json.loads(o.motivos.read_text(encoding="utf-8")) if o.motivos.exists() else {}
    dec = decidir_todos(r, motivos)
    c = collections.Counter(d for d, _ in dec.values())
    aberto = [n for (k, det), v in r["sem"].items() for n in v if not do_efeito(k, det, n, motivos)] + [n for n in r["texto"] if n not in motivos.get("texto", {})]
    print(f"{len(b.itm)} itens, {len(r['vivo'])} usados, {len(dec)} com decisao: {dict(c)}")
    print(f"  sai da override {sum(d == 'sai' and r['origem'][n] != 'BG2' for n, (d, _) in dec.items())}, so no .bif {sum(d == 'sai' and r['origem'][n] == 'BG2' for n, (d, _) in dec.items())}")
    print(f"repetidos: {len(r['repetidos'])} grupos, {sum(any(dec[n][0] != 'fica' for n in g) for g in r['repetidos'])} em que algo muda; mesma regra com outro nome: {len(r['outro_nome'])}")
    print(f"efeitos sem funcao: {sum(map(len, r['sem'].values()))} {dict(collections.Counter(k for (k, _), v in r['sem'].items() for _ in v))}")
    print(f"texto que promete o que nenhum efeito da: {len(r['texto'])}; sem proposta escrita: {len(aberto)}")
    if o.json:
        o.json.write_text(json.dumps({"decisao": dec, "repetidos": r["repetidos"], "outro_nome": r["outro_nome"], "sem": [[*k, v] for k, v in r["sem"].items()], "texto": r["texto"], "origem": r["origem"],
                                      "usa": {n: sorted(q) for n, q in r["usa"].items()}, "nomes": {n: b.nome_itm(n) for n in b.itm}}, ensure_ascii=False), encoding="utf-8")
    if o.md:
        o.md.write_text(relatorio(r, dec, motivos), encoding="utf-8")
    falta = o_que_falta(r, dec, enxuga.citados(o.saves))
    print(f"falta: {falta or 'nada'}")
    return int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())
