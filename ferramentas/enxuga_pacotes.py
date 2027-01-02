#!/usr/bin/env python3
"""enxuga_pacotes.py - P390, segunda parte: junta os pacotes repetidos, separa um traço por pacote nas raças e sub-raças e corrige as fichas com número que não cabe. So le o jogo.

Quatro obras, todas lidas do jogo na hora (os grupos sao os do pacotes_de_resistencia.py e as decisoes as de docs/pacotes-motivos.json):
  vaga     a escolha com varias vagas (UVPM04/05/06) usa um pacote so. A vaga protege a pessoa das portas das outras vagas e abre o menu; o pacote chama a UVPORTAS, e so a porta da vaga aberta passa e tira o menu
  copia    grupo sem aviso na coluna Cuidado, e so entre arquivos que tambem tem a mesma aparencia e, quando a pessoa os lanca, o mesmo alcance, alvo, nome e icone
  traco    a raca ou sub-raca fica com o icone, a marca e a troca de raca; cada traco vira um pacote (UVTRC001...), dividido entre todas que o tem. O roteiro e a tabela da tela aplicam um por traco
  ficha    o byte de resistencia estourado; o que FALTA FONTE nao se mexe
Quem tira A pelo nome: se A virou varios, tira cada um; se ninguem vivo da A, a linha que tira A sai. Nunca troca de nome.
Uso: python3 ferramentas/enxuga_pacotes.py planejar JOGO           conta o que mudaria e diz por que cada grupo fica
     python3 ferramentas/enxuga_pacotes.py gerar JOGO PASTA        PASTA/override, PASTA/enxuga.tph e PASTA/enxuga.json; do jogo, PASTA so pode ser univo_eet/enxuga_pacotes
     python3 ferramentas/enxuga_pacotes.py conferir JOGO           saida 0 = nada a juntar, separar nem corrigir
Saida 2 = achou uso que nao sabe trocar, e nao escreveu nada. A soma de antes e depois e do soma_pacotes.py
"""
import argparse
import collections
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga as ex  # noqa: E402
import enxuga_itens as ei  # noqa: E402
import feiticos_repetidos as fr  # noqa: E402
import habilidades_originais as h  # noqa: E402
import itens_repetidos as ir  # noqa: E402
import pacotes_de_resistencia as pr  # noqa: E402
from origem_override import TIPOS  # noqa: E402

NOME, PORTAS, PORTA, TRACO = "enxuga_pacotes", "uvportas", "uvporta", "uvtrc"
RACA = re.compile(r"^(sr_|uvs_)|^uvogm3$")  # sub-racas, as dos companheiros e os tracos do ogro mago no nivel 3; as racas novas vem da tabela da tela
APARENCIA = {7, 8, 9, 50, 51, 52, 53, 65, 66, 114, 142, 155, 287, 295, 315, 339, 342}  # o que se ve enquanto dura
NA_HORA = {61, 138, 139, 140, 141, 174, 215}  # luz, som e mensagem de quando se recebe
DE_ITEM = re.compile(r"item|weapon|equip|^contains$", re.I)
LADO_A_LADO = {171, 178, 179, 219}  # varias linhas, um traco so: o poder tres vezes ao dia, o bonus contra cada raca inimiga


# --- efeitos crus --------------------------------------------------------------------------------------------------------------------------------------------
def efeito(op, alvo=1, p1=0, p2=0, tempo=1, rec=""):
    return struct.pack("<HBBiiBBiBB8siiiii", op, alvo, 0, p1, p2, tempo, 0, 0, 100, 0, ex.campo(rec) if rec else b"\0" * 8, 0, 0, 0, 0, 0)


def op_rec(e):
    return struct.unpack_from("<H", e)[0], fr.nome8(e[20:28])


def com_rec(e, n):
    return e[:20] + ex.campo(n) + e[28:]


def corpo(d):
    """(cabecalho com UMA habilidade, [efeitos]) de um feitico simples; None = tem efeito global, varias formas ou lista fora do fim"""
    oh, nh, oe = struct.unpack_from("<IHI", d, 0x64)
    if nh != 1 or struct.unpack_from("<H", d, 0x70)[0] or oe != oh + 0x28:
        return None
    q, k = struct.unpack_from("<HH", d, oh + 0x1E)
    return (d[:oe], [d[oe + 48 * i:oe + 48 * i + 48] for i in range(q)]) if k == 0 and len(d) == oe + 48 * q else None


def feitico(cab, efs):
    d = bytearray(cab)
    struct.pack_into("<HH", d, struct.unpack_from("<I", d, 0x64)[0] + 0x1E, len(efs), 0)
    return bytes(d) + b"".join(efs)


def calado(cab):
    """o cabecalho sem nome, descricao nem icone: o motor escreve o nome de cada feitico lancado no painel (01/01/2027: uma escolha dava nove vezes "Identificar")"""
    d = bytearray(cab)
    for o in (8, 12, 0x50, 0x54):
        struct.pack_into("<i", d, o, -1)
    d[0x3A:0x42] = bytes(8)
    return bytes(d)


# --- vaga ----------------------------------------------------------------------------------------------------------------------------------------------------
def porta_de(vagas):
    """{vaga: porta}"""
    if len(vagas) > 9:
        raise ex.NaoSei("mais de nove vagas")
    return {v: f"{PORTA}{i}" for i, v in enumerate(sorted(vagas), 1)}


def abre_vaga(efs, eu, portas):
    """a vaga, antes do menu: esquece a protecao que outra vaga aberta deixou, e se protege das portas que nao sao a dela"""
    return [efeito(321, rec=v) for v in sorted(portas)] + [efeito(206, p1=-1, tempo=9, rec=p) for v, p in sorted(portas.items()) if v != eu] + efs


def folha(efs, vagas):
    """o pacote unico: no lugar de tirar o menu de uma vaga, chama as portas"""
    out, chamou = [], False
    for e in efs:
        if op_rec(e)[0] == 172 and op_rec(e)[1] in vagas:
            if not chamou:
                out.append(efeito(146, p1=1, p2=1, rec=PORTAS))
            chamou = True
        else:
            out.append(e)
    return out


def vagas_do_grupo(l, v):
    """{codigo: vaga que ele tira do menu}"""
    out = {}
    for p in v:
        c = corpo(l.ler(p["codigo"], "spl"))
        tira = {r for o, r in map(op_rec, c[1]) if o == 172} if c else set()
        if len(tira) != 1:
            raise ex.NaoSei(f"{p['codigo']}: esperava um menu so, e tira {sorted(tira)}")
        out[p["codigo"]] = tira.pop()
    return out


def de_vaga(l, v):
    """cada arquivo do grupo tira UM menu (172 num feitico que abre escolha, 214), e nem todos o mesmo? Juntado como copia comum, escolher numa vaga tiraria o menu
    de outra, e o da vaga usada ficaria para sempre (leva 21: o inimigo predileto do patrulheiro, UVRN03 a 06)"""
    menus = set()
    for p in v:
        c = corpo(l.ler(p["codigo"], "spl")) if p["ext"] == "spl" else None
        tira = {r for o, r in map(op_rec, c[1]) if o == 172} if c else set()
        menu = corpo(l.ler(min(tira), "spl")) if len(tira) == 1 and l.ler(min(tira), "spl") else None
        if not menu or not any(op_rec(e)[0] == 214 for e in menu[1]):
            return False
        menus |= tira
    return len(menus) > 1


# --- copia ---------------------------------------------------------------------------------------------------------------------------------------------------
def so_passivo(g, p):
    """so chega por tabela de classe (AP_) ou por outro feitico que o aplica: alcance, alvo, nome e icone nunca aparecem"""
    for t, k in p["quem"]:
        if t == "tabela":
            if b"GA_" + p["codigo"].upper().encode() in g.l.ler(k, "2da").upper():
                return False
        elif t == "feitico":
            m = g.spl(k)[1]
            if any(e["op"] == 171 and e["rec"] == p["codigo"] for e in m["globais"] + [x for *_, y in m["niveis"] for x in y]):
                return False
        elif t not in ("numero", "motor") and not (t == "tela" and ex.montado(g.l, p["codigo"], k)):
            return False
    return True


def jeito(g, p, passivo):
    """[(o que e, valor)] do que o conferir_pacotes.py deixa passar e a pessoa veria"""
    n, ext = p["codigo"], p["ext"]
    if ext == "eff":
        return []
    d = g.l.ler(n, ext)
    m = {"globais": g.item(n)["veste"], "niveis": []} if ext == "itm" else g.spl(n)[1]
    efs = m["globais"] + [x for *_, y in m["niveis"] for x in y]
    ve = lambda ops, *c: tuple(sorted(repr(tuple(e[k] for k in ("op", "p1", "p2", "rec", *c))) for e in efs if e["op"] in ops))  # noqa: E731
    out = [("a aparência", ve(APARENCIA))]
    if ext == "itm":
        return out + [("a trava do item ou quem pode usá-lo", d[0x18:0x22].hex() + d[0x29:0x30:2].hex())]
    out.append(("a luz, o som ou a mensagem de quando se recebe", ve(NA_HORA - {140})))
    if not passivo:
        out += [("o alvo do efeito", tuple(sorted({e["alvo"] for e in efs if e["op"] not in h.VISUAL and e["op"] not in fr.BARRA}))), ("o alcance, o alvo, a velocidade ou o projétil", repr([c for _, c, _ in m["niveis"]])),
                ("onde se pode lançar", struct.unpack_from("<I", d, 0x18)[0] >> 8 & 0x3F), ("o nome, o ícone ou o texto", (g.nome_spl(n), fr.nome8(d[0x3A:0x42]), g.l.txt(struct.unpack_from("<i", d, 0x50)[0])))]
    return out


def partes_iguais(g, v):
    """([[pacotes que se juntam]], [o que separa os outros])"""
    passivo = all(so_passivo(g, p) for p in v if p["ext"] == "spl")
    usados = [p for p in v if p["quem"]] or v[:1]
    por, sinais = collections.defaultdict(list), {p["codigo"]: jeito(g, p, passivo) for p in v}
    for p in usados:
        por[repr(sinais[p["codigo"]])].append(p)
    maior = max(por.values(), key=len)
    maior += [p for p in v if p not in usados]  # copia que ninguem usa: sai com qualquer aparencia
    a = sinais[maior[0]["codigo"]]
    return [x for x in por.values() if len(x) > 1], sorted({k for p in usados for (k, x), (_, y) in zip(sinais[p["codigo"]], a) if x != y})


def fica(g, v):
    """o nome que o programa do jogo ou uma biblioteca nossa chama nunca sai; no resto, a regra da primeira parte. Sem uso nao pode ser o que fica"""
    preso = [p for p in v if any(t in ("motor", "biblioteca") for t, _ in p["quem"])]
    if len(preso) > 1:
        raise ex.NaoSei(f"dois nomes presos no programa: {[p['codigo'] for p in preso]}")
    return pr.fica(preso or [p for p in v if p["quem"]] or v)["codigo"]


def donos_dos_itens(g):
    """({ficha: {itens}}, {roteiro ou conversa: {fichas}}, {nome no roteiro: {fichas}})"""
    tem, roda, chama = {}, collections.defaultdict(set), collections.defaultdict(set)
    for n in g.tem["cre"]:
        d = g.l.ler(n, "cre")
        if d[:8] != b"CRE V1.0" or len(d) < 0x2D4:
            continue
        o, q = struct.unpack_from("<II", d, 0x2BC)
        tem[n] = {fr.nome8(d[o + 20 * k:o + 20 * k + 8]) for k in range(q)}
        for p in (0x248, 0x250, 0x258, 0x260, 0x268, 0x2CC):
            roda[fr.nome8(d[p:p + 8])].add(n)
        chama[d[0x280:0x2A0].split(b"\0")[0].decode("latin1").lower().strip()].add(n)
    return tem, roda, chama


PEDACO = re.compile(rb"(?<=AC\n)\d+OB\n.*?AC\n|(?<=TR\n)\d+ [^\n]*OB\n.*?TR\n", re.S)


def briga(g, v, onde):
    """roteiro ou conversa que procura, da ou tira A de quem tem B: com um nome so, passaria a achar o B"""
    nomes, (tem, roda, chama) = {p["codigo"] for p in v}, onde
    for tipo, dono in sorted({q for p in v for q in p["quem"] if q[0] in ("roteiro", "conversa")}):
        d = g.l.ler(dono, "bcs" if tipo == "roteiro" else "dlg").replace(b"\r\n", b"\n")
        for t in PEDACO.findall(d) if tipo == "roteiro" else re.findall(rb"[^\r\n]+", d):
            cita = {x.decode("latin1").lower() for x in re.findall(rb'"([^"]*)"', t)}
            for a in cita & nomes:
                for c in roda[dono].union(*(chama[x] for x in cita - {a, ""} if x in chama)):
                    if b := (tem[c] & nomes) - {a}:
                        return f"{dono} cita {a} e {c} tem {sorted(b)[0]}"
    return ""


# --- traco ---------------------------------------------------------------------------------------------------------------------------------------------------
def novas(l):
    """as racas novas: o feitico que a tabela da tela (M_UVRACD.lua) manda aplicar"""
    p = l.over.get("m_uvracd.lua")
    return sorted({x.lower() for x in re.findall(r"\bmagia = '(\w+)'", p.read_text(encoding="latin1"))}) if p else []


def mesma_grafia(e):
    """o motor nao separa grafia, e em quem da um poder (171) o nivel do efeito (byte 3) so serve a quem barra feitico por nivel: "uvdluz" e "UVDLUZ", e SRFFIRE com nivel 0 e com nivel 1, davam dois pacotes do mesmo traco (01/01/2027).
    Fica o nivel 0, que nenhuma protecao por nivel barra. Os parametros nao se tocam."""
    return (e[:3] + b"\0" if op_rec(e)[0] == 171 else e[:4]) + e[4:20] + e[20:28].upper() + e[28:]


def sem_dono(uso, sai, ficam=()):
    """{.eff cujo uso inteiro era de feitico ou item que sai}: os 84 uvrn04*.eff sobravam na pasta depois do 2870 (01/01/2027)"""
    tipo = {"feitico": "spl", "item": "itm"}
    return {n for n, q in uso.items() if q and n not in ficam and all((k, tipo.get(t)) in sai for t, k in q)}


def separar(g, n):
    """(cabecalho, base, [(chave, efeitos)]) de um pacote de raca, ou None se ja e um traco so com a base, ou se nao tem traco. chave = o mesmo traco, com o mesmo valor, em qualquer raca"""
    c = corpo(g.spl(n)[0])
    if not c:
        raise ex.NaoSei(f"{n}: mais de uma forma, ou efeito global")
    base, por, guarda = [], collections.OrderedDict(), []
    for e in c[1]:
        x = h.efeito(e, 0)
        if x["op"] in (318, 324) and x["rec"] == n:  # dali em diante so vale para quem nao cai nesta condicao
            guarda.append(e)
        elif not g.tracos([x], n):
            if guarda and x["op"] not in h.VISUAL:
                raise ex.NaoSei(f"{n}: efeito {x['op']} depois da condicao, e nao e traco")
            base.append(e)
        else:
            k = (x["op"], x["rec"]) if x["op"] == 171 else (x["op"],) if x["op"] in LADO_A_LADO else (101, pr.tipo_do(x)) if x["op"] == 101 else (x["op"], x["p2"], x["rec"])
            por.setdefault((k, tuple(guarda)), []).append(e)
    if any(op_rec(e)[0] == 321 for e in base) or not por:  # o conserto dos companheiros (UVS_N*): tira e devolve na ordem, inteiro
        return None
    if not base:
        raise ex.NaoSei(f"{n}: nada ficaria no arquivo da raca")
    igual = mesma_grafia
    peca = lambda gu, efs: [com_rec(e, "@eu") for e in gu] + sorted(map(igual, efs))  # noqa: E731
    return c[0], base, [tuple(peca(gu, efs)) for (_, gu), efs in por.items()]


def prontos(g, ps, muda):
    """{efeitos: pacote que ja existe e faz so aquele traco}: um que ninguem tira pelo nome, que nao se barra e que nao vai sair"""
    out = {}
    for p in ps:
        if p["ext"] == "spl" and not p["tirado_por"] and not p["barra_a_si"] and p["codigo"] not in muda and not RACA.match(p["codigo"]) and not p["codigo"].startswith(("uvn", "uvp", "uvq")) and p["quem"] and (c := corpo(g.spl(p["codigo"])[0])):
            out.setdefault(tuple(sorted(c[1])), p["codigo"])
    return out


def aplica_um_por_traco(d, partes):
    """roteiro: depois de cada ApplySpellRES da raca, um por traco"""
    crlf, d2 = b"\r\n" in d, d.replace(b"\r\n", b"\n")
    for n, ps in partes.items():
        cita = re.compile(rb'"' + re.escape(n.encode()) + rb'"', re.I)
        bloco = re.compile(rb'(?<=AC\n)160OB\n(?:(?!AC\n)[^\n]*\n){5}[^\n"]*"' + re.escape(n.encode()) + rb'" ?"" ?AC\n', re.I)
        quantos = len(cita.findall(d2))
        d2, fez = bloco.subn(lambda m: b"AC\n".join([m[0], *(cita.sub(b'"' + p.upper().encode() + b'"', m[0]) for p in ps)]), d2)
        if fez != quantos:
            raise ex.NaoSei(f"{n} aplicado de um jeito que nao sei repetir ({fez} de {quantos})")
    return d2.replace(b"\n", b"\r\n") if crlf else d2


LUA_DA_TELA = "local a = { 'ApplySpellRES(\"' .. r.magia .. '\",Myself)' }"
LUA_TRACOS = LUA_DA_TELA + "\n  for _, t in ipairs(r.tracos or {}) do a[#a + 1] = 'ApplySpellRES(\"' .. t .. '\",Myself)' end -- um pacote por traco (enxuga_pacotes.py)"


def so_ladrao(n, t):
    """o nome so aparece na tabela da tela como ajuste de ladrao de uma raca?"""
    n = re.escape(n)
    return len(re.findall(rf"(?i)\bladrao = '{n}'", t)) == len(re.findall(rf"(?i)\b{n}\b", t)) > 0


def tela(nome, t, partes, troca=()):
    if nome == "m_uvracd.lua":
        t = re.sub(r"\bladrao = '(\w+)'", lambda m: f"ladrao = '{troca[m[1].lower()].upper()}'" if m[1].lower() in troca else m[0], t)
        return re.sub(r"\bmagia = '(\w+)',(?! tracos)", lambda m: m[0] + (" tracos = { " + ", ".join(f"'{p.upper()}'" for p in partes[m[1].lower()]) + " }," if m[1].lower() in partes else ""), t)
    if LUA_TRACOS in t:
        return t
    if t.count(LUA_DA_TELA) != 1:
        raise ex.NaoSei("M_UVRACA.lua: a linha que aplica a raca mudou")
    return t.replace(LUA_DA_TELA, LUA_TRACOS)


def tira_todos(efs, partes, mortos, eu):
    """quem tirava A pelo nome: tira tambem cada pedaco de A; se ninguem vivo da A, a linha sai"""
    out = []
    for e in efs:
        op, r = op_rec(e)
        if op in fr.BARRA and r in mortos and r != eu:
            continue
        out += [e] + ([com_rec(e, p) for p in partes[r]] if op in fr.BARRA and r in partes and r != eu else [])
    return out


# --- item em roteiro -----------------------------------------------------------------------------------------------------------------------------------------
def de_item(ids):
    """numeros das acoes ou gatilhos que recebem item"""
    return {int(m[1], 0) & 0x3FFF for m in re.finditer(r"^\s*(\w+)\s+(\w+)\(", ids, re.M) if m[1][0].isdigit() and DE_ITEM.search(m[2])}


def item_no_roteiro(d, muda, acoes, gatilhos):
    d2 = d.replace(b"\r\n", b"\n")

    def um(m):
        n = int(re.match(rb"\d+", m[0])[0]) & 0x3FFF
        if n not in (gatilhos if b"TR\n" in m[0] else acoes):
            return m[0]
        return re.sub(rb'"([^"]*)"', lambda q: b'"' + muda[x].upper().encode() + b'"' if (x := q[1].decode("latin1").lower()) in muda else q[0], m[0])
    novo = PEDACO.sub(um, d2)
    return d if novo == d2 else novo.replace(b"\n", b"\r\n") if b"\r\n" in d else novo


def item_na_conversa(t, muda):
    return re.sub(r'\b(\w*(?:item|weapon|equip)\w*|contains)(\s*\()([^)]*)', lambda m: m[1] + m[2] + re.sub(r'"([^"]*)"', lambda q: f'"{muda[q[1].lower()].upper()}"' if q[1].lower() in muda else q[0], m[3]), t, flags=re.I)


# --- o jogo inteiro ------------------------------------------------------------------------------------------------------------------------------------------
def fichas(l, dados):
    """({ficha: {lugar: valor certo}}, [(ficha, campo) sem fonte])"""
    out, sem = collections.defaultdict(dict), []
    for x in dados:
        for n in x["fichas"]:
            d = l.ler(n, "cre")
            if len(d) > 0x2D4 and struct.unpack_from("<b", d, x["lugar"])[0] == x["esta"]:
                if "FALTA FONTE" in x["fonte"]:
                    sem.append((n, x["campo"]))
                else:
                    out[n][x["lugar"]] = x["certo"]
    return out, sem


def planejar(jogo, motivos, saves):
    g = pr.Pacotes(jogo)
    l, ps = g.l, pr.medir(g, json.loads(pr.ORIGEM.read_text(encoding="utf-8")) if pr.ORIGEM.exists() else {})[0]
    por_nome = {(p["ext"], p["codigo"]): p for p in ps}
    racas = [n for n in sorted(g.tem["spl"]) if RACA.match(n)] + [n for n in novas(l) if n in g.tem["spl"]]
    muda, vaga, ficam, onde = {"spl": {}, "itm": {}, "eff": {}}, {}, {}, None
    for v in pr.grupos(ps):
        v = [p for p in v if p["codigo"] not in racas]  # a raca se separa, e o traco dela passa a ser dividido ali
        for livres in pr.dividido(v, motivos)[1] if len(v) > 1 else []:
            nomes, ext = [p["codigo"] for p in livres], livres[0]["ext"]
            if any((f := pr.familia(p, motivos)) and f.get("junta") for p in livres) or de_vaga(l, livres):
                por = collections.defaultdict(list)
                for p in livres:
                    por[repr(jeito(g, p, False))].append(p)
                iguais = [x for x in por.values() if len(x) > 1]
                vaga |= vagas_do_grupo(l, [p for x in iguais for p in x])
                porque = [f"{x[0]['codigo']} mostra outro texto e outro ícone na tela da escolha; os das outras vagas viram um" for x in por.values() if len(x) == 1]
            elif avisos := pr.avisos(livres):
                iguais, porque = [], avisos
            else:
                iguais, porque = partes_iguais(g, livres)
                porque = [f"entre eles difere {' e '.join(porque)}"] if porque else []
            if ext == "itm" and iguais:
                onde = onde or donos_dos_itens(g)
                if b := next(filter(None, (briga(g, x, onde) for x in iguais)), ""):
                    iguais, porque = [], [b]
            for x in iguais:
                q = fica(g, x)
                muda[ext] |= {p["codigo"]: q for p in x if p["codigo"] != q}
            if porque:
                ficam[",".join(n for n in nomes if n not in muda[ext])] = "; ".join(porque)  # so os que ficam: com o grupo inteiro, a decisao esconderia os que ainda se juntam

    # um traco por pacote
    base, pecas = {}, {}
    for n in racas:
        if s := separar(g, n):
            base[n], pecas[n] = feitico(s[0], s[1]), (s[0], s[2])
    tiram = collections.defaultdict(set)  # {raca: quem a tira ou barra pelo nome}
    for n in g.tem["spl"]:
        if s := g.spl(n):
            for e in s[1]["globais"] + [x for *_, y in s[1]["niveis"] for x in y]:
                if e["op"] in fr.BARRA and e["rec"] in pecas and e["rec"] != n:
                    tiram[e["rec"]].add(n)
    ja, tirados = prontos(g, ps, muda["spl"]), set(tiram)
    if fora := {n: q for n in pecas if (q := set(por_nome.get(("spl", n), {}).get("tirado_por", ())) - tiram[n])}:
        raise ex.NaoSei(f"raca tirada por quem nao e feitico: {fora}")
    tirados = {n for n in tiram if tiram[n]}
    todos = collections.defaultdict(list)
    for n, (_, xs) in pecas.items():
        for x in xs:
            todos[x].append(n)
    usados = {n for n in g.tem["spl"] if n.startswith(TRACO)}
    if usados and pecas:
        raise ex.NaoSei(f"ja ha pacotes {TRACO.upper()}, e ainda ha raca por separar: {sorted(pecas)[:5]}")
    novos, nome_da_peca, conta = {}, {}, 0
    for x, quem in sorted(todos.items(), key=lambda t: (h.efeito(t[0][-1], 0)["op"], t[0])):
        pronto = ja.get(tuple(sorted(x))) if not set(quem) & tirados else None  # quem e tirado pelo nome so usa pedaco novo: o pronto pode vir de outro lugar, e sairia junto
        if not pronto:
            conta += 1
            pronto = f"{TRACO}{conta:03d}"
            novos[f"{pronto}.spl"] = feitico(pecas[quem[0]][0], [com_rec(e, pronto) if op_rec(e)[1] == "@eu" else e for e in x])
        nome_da_peca[x] = pronto
    partes = {n: [nome_da_peca[x] for x in xs] for n, (_, xs) in pecas.items()}
    novos |= {f"{n}.spl": d for n, d in base.items()}

    # quem sai
    guardados, vivos = ex.citados(saves), {(p["ext"], p["codigo"]) for p in ps if p["quem"]}
    bif = {(n.lower(), {v: k for k, v in TIPOS.items()}.get(t)) for n, t in l.jogo.recursos}
    mortos = {n for n in muda["spl"] if ("spl", n) not in vivos}
    troca = {n: q for n, q in muda["spl"].items() if n not in mortos}
    sai = {(n, e) for e, m in muda.items() for n in m}
    orfaos = {(n, "eff") for n in sem_dono(pr.uso_de_itens_e_eff(g)[1], sai, muda["eff"].values())} - sai
    apaga = sorted(f"{n}.{e}" for n, e in sai | orfaos if (n, e) not in bif and n not in guardados)

    # as vagas
    raizes = set(vaga.values())
    portas = porta_de(raizes) if raizes else {}
    if portas:
        if ocupado := [n for n in (PORTAS, *portas.values()) if n in g.tem["spl"]]:
            raise ex.NaoSei(f"nome ocupado: {ocupado}")
        cab = calado(corpo(l.ler(min(vaga), "spl"))[0])
        novos[f"{PORTAS}.spl"] = feitico(cab, [efeito(146, p1=1, p2=1, rec=p) for p in sorted(portas.values())])
        novos |= {f"{p}.spl": feitico(cab, [efeito(321, rec=v), efeito(172, rec=v)]) for v, p in portas.items()}
    ler = lambda f: novos[f] if f in novos else l.over[f].read_bytes() if f.endswith((".bs", ".lua")) and f in l.over else b"" if f.endswith(".bs") else l.ler(*f.rsplit(".", 1))  # noqa: E731
    mexe = lambda f, faz: novos.__setitem__(f, x) if (d := ler(f)) and (x := faz(d)) != d else None  # noqa: E731
    for v in portas:
        if not (c := corpo(l.ler(v, "spl"))):
            raise ex.NaoSei(f"{v}: a vaga nao e um feitico simples")
        novos[f"{v}.spl"] = feitico(c[0], abre_vaga(c[1], v, portas))
    for n in sorted(vaga.keys() - {n for n, _ in sai}):
        c = corpo(l.ler(n, "spl"))
        novos[f"{n}.spl"] = feitico(c[0], folha(c[1], raizes))

    # quem usa
    acoes, gatilhos = (fr.assinaturas(l.ler(n, "ids").decode("latin1")) for n in ("action", "trigger"))
    ia, ig = (de_item(l.ler(n, "ids").decode("latin1")) for n in ("action", "trigger"))
    simbolo, it = {}, muda["itm"]
    for x in re.finditer(r"^\s*(\d+)\s+(\S+)", l.ler("spell", "ids").decode("latin1"), re.M):
        k = int(x[1])
        simbolo.setdefault(f"{ {v: c for c, v in ex.NUMERADO.items()}.get(k // 1000, '?') }{k % 1000:03d}", x[2].upper())
    donos, tabela_da_tela = collections.defaultdict(set), l.over["m_uvracd.lua"].read_text(encoding="latin1") if "m_uvracd.lua" in l.over else ""
    for ext, m in muda.items():
        for n in m:
            for t, k in por_nome[ext, n]["quem"]:
                if t == "numero" or t == "tela" and (ex.montado(l, n, k) or k == "m_uvracd.lua" and ext == "spl" and so_ladrao(n, tabela_da_tela)):
                    continue
                if t not in ("ficha", "item", "feitico", "tabela", "roteiro", "conversa"):
                    raise ex.NaoSei(f"{n}.{ext} usado por {t} {k}")
                donos[{"ficha": "cre", "item": "itm", "feitico": "spl", "tabela": "2da", "roteiro": "bcs", "conversa": "dlg"}[t]].add(k)
            for k in por_nome[ext, n]["tirado_por"]:
                donos["spl"].add(k), donos["itm"].add(k)
    donos["spl"] |= set().union(*(tiram[n] for n in tirados))
    if it:
        nomes = re.compile(rb"(?i)(?<![a-z0-9_#!-])(?:" + b"|".join(re.escape(n.encode()) for n in it) + rb")(?![a-z0-9_#!-])")
        for ext in ("sto", "are", "2da", "eff"):
            donos[ext] |= {n for n in l.nomes(ext) if nomes.search(l.ler(n, ext))}
    saem = {f"{n}.{e}" for n, e in sai}
    lista = lambda eu, item=False: lambda efs: ex.lista(tira_todos([com_rec(e, it[op_rec(e)[1]]) if op_rec(e)[0] in ir.DE_ITEM and op_rec(e)[1] in it else com_rec(e, muda["eff"][op_rec(e)[1]]) if op_rec(e)[0] in fr.POR_EFF and op_rec(e)[1] in muda["eff"] else e for e in efs], partes, mortos, eu), {a: q for a, q in troca.items() if a != eu}, frozenset())  # noqa: E731
    solto = lambda d: d[:0x30] + ex.campo(it[x]) + d[0x38:] if struct.unpack_from("<I", d, 0x10)[0] in ir.DE_ITEM and (x := fr.nome8(d[0x30:0x38])) in it else ex.eff(d, troca)  # noqa: E731
    faz = {"cre": lambda n: lambda d: ex.ficha(ei.ficha(d, it), troca), "itm": lambda n: lambda d: ex.com_efeitos(d, 0x38, {}, set(), lista(n)), "spl": lambda n: lambda d: ex.com_efeitos(d, 0x28, {}, set(), lista(n)), "eff": lambda n: solto,
           "sto": lambda n: lambda d: ei.nas_vagas(d, *struct.unpack_from("<II", d, 0x34), 28, it), "are": lambda n: lambda d: ei.nas_vagas(d, struct.unpack_from("<I", d, 0x78)[0], struct.unpack_from("<H", d, 0x76)[0], 20, it),
           "2da": lambda n: lambda d: ei.tabela(n, ex.tabela(n, d, troca), it), "bcs": lambda n: lambda d: item_no_roteiro(ex.roteiro(d, troca, acoes, gatilhos), it, ia, ig),
           "dlg": lambda n: lambda d: ex.conversa(ex.conversa(d, troca, simbolo), it, {}, item_na_conversa)}
    faz["bs"], donos["bs"] = faz["bcs"], set(donos["bcs"])
    for ext, f in faz.items():
        for n in sorted(donos[ext]):
            if f"{n}.{ext}" not in saem and (ext not in ("spl", "itm", "eff") or n in g.tem[ext]):
                mexe(f"{n}.{ext}", f(n))

    # as racas em quem as aplica
    if partes:
        cita = re.compile(rb'(?i)"(' + b"|".join(re.escape(n.encode()) for n in partes) + rb')"')
        for ext in ("bcs", "dlg"):
            for n in l.nomes(ext):
                if m := {x.decode().lower() for x in cita.findall(l.ler(n, ext))}:
                    if ext == "dlg":
                        raise ex.NaoSei(f"a conversa {n} aplica {sorted(m)}")
                    for f in (f"{n}.bcs", f"{n}.bs"):
                        mexe(f, lambda d, m=m: aplica_um_por_traco(d, {k: partes[k] for k in sorted(m)}))
        if set(partes) & set(novas(l)):
            for f in ("m_uvracd.lua", "m_uvraca.lua"):
                mexe(f, lambda d, f=f: tela(f, d.decode("latin1"), partes).encode("latin1"))
    if any(so_ladrao(n, tabela_da_tela) for n in troca):
        mexe("m_uvracd.lua", lambda d: tela("m_uvracd.lua", d.decode("latin1"), {}, troca).encode("latin1"))
    certo, sem_fonte = fichas(l, motivos.get("estouro", []))
    for n, c in certo.items():
        mexe(f"{n}.cre", lambda d, c=c: bytes(c.get(i, b) if i in c else b for i, b in enumerate(d)))
    return {"l": l, "troca": {f"{n}.{e}": q for e, m in muda.items() for n, q in sorted(m.items()) if n not in mortos or e != "spl"}, "fora": sorted(f"{n}.spl" for n in mortos), "apaga": apaga, "novos": novos, "partes": partes, "vagas": portas,
            "fichas": {n: {str(k): v for k, v in c.items()} for n, c in sorted(certo.items())}, "sem_fonte": sem_fonte, "ficam": ficam, "de_vaga": len(vaga),
            "nos_saves": sorted(f"{n}.{e}" for n, e in sai if n in guardados and (n, e) not in bif), "no_bif": sorted(f"{n}.{e}" for n, e in sai if (n, e) in bif)}


def partes(jogo):
    """{raca: [pacotes de traco]} de uma instalacao que ja levou o componente, para quem le o arquivo da raca (juiz_racas.py); {} antes dele"""
    log, p = Path(jogo) / "WeiDU.log", Path(jogo) / f"univo_eet/{NOME}/enxuga.json"
    # 01/01/2027: pergunta ao WeiDU.log; procurar uvtrc001.spl falhava na zero, que o gravou UVTRC001.spl, e as racas pareciam sem traco nenhum
    return json.loads(p.read_text(encoding="utf-8"))["partes"] if p.exists() and log.exists() and " #2870 " in log.read_text(encoding="utf-8", errors="replace") else {}


def com_tracos(acoes, ps):
    """as acoes de uma prova que aplica a raca pelo nome: depois de ApplySpellRES("RACA",quem), um por traco (ps = partes(jogo); {} antes do 2870)"""
    out = []
    for a in acoes:
        m = re.fullmatch(r'ApplySpellRES\("(\w+)",(.+)\)', a)
        out += [a, *(f'ApplySpellRES("{x.upper()}",{m[2]})' for x in ps.get(m[1].lower(), ()))] if m else [a]
    return out


def escrever(pasta, p):
    grafia = lambda f: p["l"].over[f].name if f in p["l"].over else f  # noqa: E731
    shutil.rmtree(pasta / "override", ignore_errors=True)
    (pasta / "override").mkdir(parents=True)
    for f, d in p["novos"].items():
        (pasta / "override" / f).write_bytes(d)
    out = [f"// gerado por ferramentas/{NOME}.py: nao editar a mao"] + [f"COPY ~univo_eet/{NOME}/override/{f}~ ~override/{grafia(f)}~" for f in sorted(p["novos"])] + [f"DELETE ~override/{grafia(f)}~" for f in p["apaga"]]
    (pasta / "enxuga.tph").write_text("\n".join(out) + "\n", encoding="utf-8")
    (pasta / "enxuga.json").write_text(json.dumps({k: v for k, v in p.items() if k not in ("l", "novos")}, ensure_ascii=False, indent=1), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=("planejar", "gerar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--saves", type=Path, nargs="*", default=ex.SAVES)
    ap.add_argument("--motivos", type=Path, default=pr.MOTIVOS)
    o = ap.parse_args(argv)
    if o.modo == "gerar" and (not o.pasta or o.pasta.resolve() != o.jogo.resolve() / "univo_eet" / NOME and o.jogo.resolve() in (o.pasta.resolve(), *o.pasta.resolve().parents)):
        ap.error(f"gerar pede uma PASTA fora do jogo, ou a do componente (univo_eet/{NOME})")
    try:
        p = planejar(o.jogo, json.loads(o.motivos.read_text(encoding="utf-8")), o.saves)
    except ex.NaoSei as e:
        print(f"PAROU: {e}")
        return 2
    c = collections.Counter(f.rsplit(".")[-1] for f in p["novos"])
    print(f"juntar {len(p['troca']) + len(p['fora'])} (vagas: {p['de_vaga']} arquivos em {len(p['vagas'])} vagas); racas separadas {len(p['partes'])} em {len({x for v in p['partes'].values() for x in v})} tracos; fichas {len(p['fichas'])}")
    print(f"tirar da override {len(p['apaga'])}; arquivos novos ou mudados {len(p['novos'])} {dict(c)}; ficam sem uso {len(p['no_bif'])} no .bif comprado e {len(p['nos_saves'])} citados em save")
    print(f"sem fonte, nao mexi: {p['sem_fonte']}; grupos que ficam: {len(p['ficam'])}")
    if o.modo == "planejar":
        print(*(f"  fica {k}: {v}" for k, v in p["ficam"].items()), sep="\n")
    if o.modo == "conferir":
        print(*[f"  a mudar: {f}" for f in sorted(p["novos"])[:20]], *[f"  a tirar: {f}" for f in p["apaga"][:20]], sep="\n")
        return int(bool(p["novos"] or p["apaga"]))
    if o.modo == "gerar":
        escrever(o.pasta, p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
