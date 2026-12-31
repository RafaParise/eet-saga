#!/usr/bin/env python3
"""criaturas_originais.py - P21/P138: as criaturas do Icewind Dale 1 voltam aos numeros do IWD:EE original (decisao do Rafael, 24/12/2026)

  criaturas_originais.py JOGO [--json SAIDA]     simula: diz o que mudaria (so le); SAIDA fora do git
  criaturas_originais.py JOGO --aplicar          grava no override; o que havia vai para JOGO/.criaturas-antes
  criaturas_originais.py JOGO --conferir         sai 0 se nada falta voltar (so le)
  criaturas_originais.py JOGO --desfazer         volta o que ninguem mexeu depois
  criaturas_originais.py JOGO --conferir-contas  refaz as contas do cdtweaks 3010 e do SCS 5900 em TODA criatura que eles tocaram e compara (so le)

Volta so o que o iwd1_eet mudou: experiencia, vida, CA, TAC0, ataques, salvaguardas, resistencias, atributos, niveis e as armas na mao.
Por cima do original refaz as camadas que FICAM, na ordem da instalacao: vida maxima (cdtweaks 3010) e TAC0/salvaguardas/esqueletos (SCS 5900).
Cada numero so e trocado se o de hoje for exatamente "o do mod + camadas"; se outra mao passou por ali, fica como esta e aparece na lista.
Nao mexe em roteiro, dialogo, nome, animacao, magia, vestes, mochila nem nas tabelas de sorteio (RND*). Rodar de novo nao muda nada.
"""
import argparse
import collections
import hashlib
import json
import os
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga  # noqa: E402
import triar_criaturas as t  # noqa: E402

ITM, IDS, DA2 = 0x3ED, 0x3F0, 0x3F4
# (campo, endereco, formato de UM numero, quantos)
NUMEROS = [("experiencia", 0x14, "<i", 1), ("vida atual", 0x24, "<H", 1), ("vida", 0x26, "<H", 1), ("CA natural", 0x46, "<h", 1), ("CA", 0x48, "<h", 1),
           ("CA por tipo de golpe", 0x4A, "<h", 4), ("TAC0", 0x52, "<b", 1), ("ataques", 0x53, "<B", 1), ("salvaguardas", 0x54, "<B", 5),
           ("resistencias", 0x59, "<b", 11), ("niveis", 0x234, "<B", 3), ("atributos", 0x238, "<B", 7)]
MAO = range(9, 13)              # os quatro lugares de arma
GUARDA = ".criaturas-antes"
SECOES = (0x2A0, 0x2A8, 0x2B0, 0x2B8, 0x2BC, 0x2C4)


# ---------- as camadas que ficam ----------
def vida_maxima(b, nome=""):
    """cdtweaks 3010 (max_hp_creatures.tpa), sem o 3008: devolve (vida atual, vida)"""
    atual, maxima = struct.unpack_from("<HH", b, 0x24)
    if nome.upper() == "RIFTCR04" or not atual or not maxima or struct.unpack_from("<I", b, 0x20)[0] & 0xF40:
        return atual, maxima
    c, n1, n2, n3 = b[0x273], b[0x234], b[0x235], b[0x236]
    kit, marcas = struct.unpack_from("<I", b, 0x244)[0], struct.unpack_from("<I", b, 0x10)[0]
    um, dois, tres, div = (8, 50, 0), (0, 0, 0), (0, 0, 0), 1    # (dado, ultimo nivel com dado, vida fixa depois)
    if c in (1, 13, 19):
        um = (6 if kit == 0x4023 else 4, 10, 1)
    elif c in (2, 6, 7, 8, 9, 10, 12, 16, 17):
        um = (12 if (c == 2 and kit == 0x40000000) or kit == 0x4022 else 10, 9, 3)
    elif c in (3, 11, 14, 15, 18, 20, 21):
        um = (8, 9, 2)
    elif c in (4, 5):
        um = (6, 10, 1)
    if c in (10, 17):
        dois, tres, div = (4, 10, 1), (6, 10, 2) if c == 10 else (8, 9, 2), 3
    elif c in (7, 8, 9, 13, 14, 15, 16, 18):
        dois = (6, 10, 2) if c in (9, 13, 15) else (4, 10, 1) if c in (7, 14) else (8, 9, 2) if c in (8, 16) else (10, 9, 3)
        if marcas & 0x1F8:                                       # classe dupla
            if (c in (7, 8, 9, 16) and marcas & 8) or (c in (14, 15, 18) and marcas & 0x20) or (c == 13 and marcas & 0x10):
                if c in (7, 8, 9, 16) and kit in (0x40000000, 0x4022):
                    um = (12, *um[1:])
                dois, n2 = (dois[0], max(dois[1] - n1, 0), dois[2]), max(n2 - n1, 0)
            else:
                um, n1 = (um[0], max(um[1] - n2, 0), um[2]), max(n1 - n2, 0)
        else:
            div = 2
    nova = sum(min(n, ate) * dado + max(n - ate, 0) * fixo for n, (dado, ate, fixo) in ((n1, um), (n2, dois), (n3, tres))) // div
    if nova <= maxima:
        return atual, maxima
    return (nova * atual * 100 // maxima + 50) // 100, nova


def ler_ids(txt):
    """{numero: primeiro simbolo}"""
    out = {}
    for linha in txt.splitlines():
        p = linha.split()
        if len(p) >= 2 and p[0][:1].isdigit():
            out.setdefault(int(p[0], 0), p[1].lower())
    return out


def ler_2da(txt):
    """{linha: {coluna: inteiro}}, em minusculas"""
    ls = [q.split() for q in txt.splitlines() if q.strip()]
    return {p[0].lower(): {c.lower(): int(v) for c, v in zip(ls[2], p[1:]) if v.lstrip("-").isdigit()} for p in ls[3:]}


class Tabelas:
    """as do jogo que o SCS 5900 consulta"""
    SALVA = {"mage": "wiz", "sorcerer": "wiz", "fighter": "war", "paladin": "war", "ranger": "war", "cleric": "prs", "druid": "prs", "shaman": "prs",
             "thief": "rog", "bard": "rog", "monk": "monk"}

    def __init__(s, texto):
        s.classe = ler_ids(texto("CLASS", IDS))
        s.tac0 = {k: s.cheia(v, 20) for k, v in ler_2da(texto("THAC0", DA2)).items()}
        s.salva = {}
        for q in set(s.SALVA.values()):
            d = ler_2da(texto(f"SAVE{q}".upper(), DA2))
            s.salva[q] = [s.cheia(d[x], 20) for x in ("death", "wands", "poly", "breath", "spell")]

    @staticmethod
    def cheia(linha, v):
        out = {}
        for n in range(1, 51):
            v = linha.get(str(n), v)
            out[n] = v
        return out


def scs(b, tab):
    """general_creature_patch do SCS 5900, na parte dos numeros: nunca piora TAC0 nem salvaguarda"""
    b = bytearray(b)
    if b[0x235] == 30 and b[0x234] <= 15:
        b[0x235] = 1
    simbolo = tab.classe.get(b[0x273], "?")                    # classe sem simbolo (0): sem tabela de TAC0, salvaguarda de guerreiro
    partes = [(p, b[0x234 + i]) for i, p in enumerate(simbolo.split("_")) if p]
    v = [tab.tac0[p][min(max(n, 1), 21)] for p, n in partes if p in tab.tac0]
    b[0x52] = min(b[0x52], min(v) if v else max(20 - b[0x234], 0))
    for i in range(5):
        b[0x54 + i] = min([b[0x54 + i], 20] + [tab.salva[tab.SALVA.get(p, "war")][i][min(max(n, 1), 40)] for p, n in partes])
    if simbolo in ("skeleton", "skeleton_warrior"):
        for o, m in ((0x5A, 100), (0x5B, 100), (0x5F, 100), (0x60, 100), (0x62, 50), (0x63, 50)):
            b[o] = max(b[o], m)
    return bytes(b)


def camadas(b, tab, nome=""):
    b = bytearray(b)
    struct.pack_into("<HH", b, 0x24, *vida_maxima(b, nome))
    return scs(b, tab)


# ---------- numeros ----------
def pedacos():
    for c, o, f, n in NUMEROS:
        for i in range(n):
            yield c, o + i * struct.calcsize(f), f


# numero que um conserto nosso mudou de proposito e que por acaso e igual ao que o Stratagems poria: nao volta ao original
DE_PROPOSITO = {("AD3SKLM", "TAC0"): "componente 1560: o esqueleto do Devorador de Almas nasce com 3 dados de vida, e nao 1 (conserto do proprio Fixpack)"}


def numeros(original, mod, hoje, tab, nome=""):
    """(CRE novo, trocas [[campo, endereco, de, para]], outra mao [[campo, endereco, esperado, hoje, original]])"""
    misto = bytearray(mod)
    for _, o, f in pedacos():
        misto[o:o + struct.calcsize(f)] = original[o:o + struct.calcsize(f)]
    esperado, alvo = camadas(mod, tab, nome), camadas(misto, tab, nome)
    novo, trocas, outra = bytearray(hoje), [], []
    for c, o, f in pedacos():
        e, a, h = (struct.unpack_from(f, x, o)[0] for x in (esperado, alvo, hoje))
        if e == a or h == a or (c == "salvaguardas" and h == 5 > a):  # o 1610 sobe a 5 toda salvaguarda menor (Legado de Bhaal)
            continue
        if h != e or (nome.upper(), c) in DE_PROPOSITO:
            outra.append([c, o, e, h, a])
            continue
        struct.pack_into(f, novo, o, a)
        trocas.append([c, o, h, a])
    return bytes(novo), trocas, outra


# ---------- armas ----------
def lugares(b):
    """{lugar: (indice, item)} do que a criatura veste ou carrega"""
    s, i, n = struct.unpack_from("<3I", b, 0x2B8)
    out = {}
    for q in range(38):
        z = struct.unpack_from("<h", b, s + 2 * q)[0]
        if 0 <= z < n:
            out[q] = (z, t.res(b[i + 20 * z:i + 20 * z + 8]))
    return out


def por_arma(b, lugar, entrada):
    """a entrada de item (20 bytes) no lugar; se estava vazio, abre espaco na lista e empurra as secoes seguintes"""
    b, tem = bytearray(b), lugares(b)
    i, n = struct.unpack_from("<2I", b, 0x2BC)
    if lugar in tem:
        o = i + 20 * tem[lugar][0]
        b[o:o + 20] = entrada
        return bytes(b)
    fim = i + 20 * n
    b[fim:fim] = entrada
    for s in SECOES:
        v = struct.unpack_from("<I", b, s)[0]
        if v >= fim and s != 0x2BC:
            struct.pack_into("<I", b, s, v + 20)
    struct.pack_into("<I", b, 0x2C0, n + 1)
    struct.pack_into("<h", b, struct.unpack_from("<I", b, 0x2B8)[0] + 2 * lugar, n)
    return bytes(b)


def golpe(b):
    """o que faz a arma doer: (magia da arma, [dado, bonus, TAC0, tipo de dano] de cada ataque); None se o item nao ataca"""
    o, n = struct.unpack_from("<IH", b, 0x64)
    h = [(b[o + 56 * i + 0x18], b[o + 56 * i + 0x16], *struct.unpack_from("<h", b, o + 56 * i + 0x1A), *struct.unpack_from("<h", b, o + 56 * i + 0x14),
          b[o + 56 * i + 0x1C]) for i in range(n)]
    return (struct.unpack_from("<I", b, 0x60)[0], h) if h else None


def tem_efeito(b):
    return bool(struct.unpack_from("<H", b, 0x70)[0] or any(struct.unpack_from("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 56 * i + 0x1E)[0]
                                                         for i in range(struct.unpack_from("<H", b, 0x68)[0])))


def adaptar(b, modelo):
    """o ITM do IWD com os textos e desenhos da arma de monstro que a EET ja usa: os numeros de texto do IWD apontam para outra frase na EET"""
    b = bytearray(b)
    for o, n in ((0x08, 8), (0x3A, 8), (0x44, 8), (0x50, 8), (0x58, 8)):
        b[o:o + n] = modelo[o:o + n]
    return bytes(b)


def escolher(nome, iwd, eet, novos):
    """o nome, na EET, da arma igual a do IWD; se nao ha, registra em novos {nome: conteudo} a que tem de ir junto. None = nao sabe levar"""
    g = golpe(iwd(nome))
    for c in (nome, ("ID" + nome)[:8]):
        b = novos.get(c) or eet(c)
        if b and golpe(b) == g:
            return c
    if tem_efeito(iwd(nome)):
        return None
    c = nome if not eet(nome) else ("UO" + nome)[:8]
    if c != nome and (eet(c) or c in novos):                    # UO ja e nosso e e igual (golpe acima falhou): nao adivinhar
        return c if golpe(novos.get(c) or eet(c)) == g else None
    novos[c] = adaptar(iwd(nome), eet("S1-8"))
    return c


def armas(original, mod, hoje, equivalente, escolhe, golpe_eet, golpe_iwd):
    """(CRE novo, trocas, mantidas [[lugar, original, mod, hoje, motivo]])"""
    a, m, h = lugares(original), lugares(mod), lugares(hoje)
    io, novo, trocas, fica = struct.unpack_from("<I", original, 0x2BC)[0], hoje, [], []
    for q in MAO:
        u, v, w = (d.get(q, (0, ""))[1] for d in (a, m, h))
        if equivalente(v) == u:
            continue
        linha = [q, u, v, w]
        if u.startswith("RND") or v.startswith("RND"):
            fica.append(linha + ["tabela de sorteio, convertida pelo mod"])
        elif not u:
            fica.append(linha + ["arma a mais que o mod deu"])
        elif v and golpe_eet(v) == golpe_iwd(u):
            fica.append(linha + ["mesmos numeros, so o nome mudou"])
        else:
            c = escolhe(u)
            if c is None:
                fica.append(linha + ["o original tem efeito que esta EET nao tem"])
            elif w == c:
                continue
            elif w != v:
                fica.append(linha + ["outra mao trocou depois do mod"])
            else:
                z = io + 20 * a[q][0]
                novo = por_arma(novo, q, c.encode().ljust(8, b"\0") + original[z + 8:z + 20])
                trocas.append(["arma", q, w, c])
    return novo, trocas, fica


# ---------- gravar e voltar ----------
def sha(b):
    return hashlib.sha256(b).hexdigest()


def gravar(jogo, arquivos):
    """arquivos = {NOME.EXT: conteudo}. Guarda o que havia uma vez so, com o resumo do que foi posto"""
    ov, g = jogo / "override", jogo / GUARDA
    g.mkdir(exist_ok=True)
    f = g / "registro.json"
    reg = json.loads(f.read_text()) if f.exists() else {}
    tem = {p.name.upper(): p for p in ov.iterdir()}
    for nome, b in arquivos.items():
        p = tem.get(nome.upper(), ov / nome)
        if nome not in reg:
            if p.exists():
                (g / nome).write_bytes(p.read_bytes())
            reg[nome] = {"arquivo": p.name, "havia": p.exists()}
        reg[nome]["posto"] = sha(b)
        f.write_text(json.dumps(reg, indent=1))                 # o registro antes do arquivo: queda no meio nao perde a volta
        tmp = p.with_name(p.name + ".novo")
        tmp.write_bytes(b)
        os.replace(tmp, p)


def desfazer(jogo):
    """[(nome, motivo)] dos que nao voltaram"""
    g = jogo / GUARDA
    f = g / "registro.json"
    if not f.exists():
        return [("-", "nada aplicado aqui")]
    reg, ficou = json.loads(f.read_text()), []
    for nome, r in list(reg.items()):
        p = jogo / "override" / r["arquivo"]
        atual = sha(p.read_bytes()) if p.exists() else None
        volta = sha((g / nome).read_bytes()) if r["havia"] else None
        if atual not in (r["posto"], volta):
            ficou.append((nome, "alguem mexeu depois"))
            continue
        if r["havia"]:
            p.write_bytes((g / nome).read_bytes())
            (g / nome).unlink()
        elif p.exists():
            p.unlink()
        del reg[nome]
        f.write_text(json.dumps(reg, indent=1))
    if not reg:
        f.unlink()
        g.rmdir()
    return ficou


# ---------- o jogo ----------
class Fonte:
    def __init__(s, jogo):
        s.jogo, raiz = jogo, t.PROJETO / "Icewind Dale Enhanced Edition"
        s.iwd, s.eet, s.memo = t.a.K(raiz), t.a.K(jogo), {}
        s.iwd.ov = {}
        s.do_iwd = {q for q, k in s.iwd.r if k == ITM}
        s.tph = (jogo / "iwd1_eet/lib/_creatures.tph").read_text(encoding="utf-8", errors="replace")
        s.comp = t.componentes(jogo)
        s.tab = Tabelas(lambda n, k: s.eet.pega(n, k).decode("latin1"))

    def item(s, k, r):
        if (k, r) not in s.memo:
            try:
                s.memo[k, r] = (s.iwd if k == "iwd" else s.eet).pega(r, ITM)
            except KeyError:
                s.memo[k, r] = None
        return s.memo[k, r]

    def criaturas(s):
        """(nome na EET, original, logo depois do iwd1_eet, hoje)"""
        novo = t.renomeados(s.tph)
        for p in sorted((s.jogo / "iwd1_eet/creatures").iterdir()):
            n = p.stem.upper()
            if p.suffix.lower() == ".cre" and (n, t.CRE) in s.iwd.r:
                m = novo.get(n, n)
                hoje, ets = s.eet.pega(m, t.CRE), t.etapas(s.jogo, m, s.comp)
                yield m, s.iwd.ler(n, t.CRE), ets[0][1].read_bytes() if ets else hoje, hoje


def conferir_contas(s):
    """{componente: [criaturas, certas, primeiras erradas]}: a copia de antes, passada pela conta daqui, tem de dar a de depois.
    So valem as que nenhum componente fora destes dois mexeu no mesmo numero: compara com a proxima copia guardada, ou com a de hoje"""
    out = {}
    for i, (q, antes) in enumerate(s.comp):
        qual = "vida" if q.startswith("cdtweaks #3010 ") else "scs" if q.startswith("stratagems #5900 ") else None
        if not qual:
            continue
        certas, erros = 0, []
        for n, p in antes.items():
            a = p.read_bytes()
            depois = next((d[n].read_bytes() for _, d in s.comp[i + 1:] if n in d), None) or s.eet.pega(n, t.CRE)
            if a[:8] != b"CRE V1.0":
                continue
            if qual == "vida":
                ok = vida_maxima(a, n) == struct.unpack_from("<HH", depois, 0x24)
            else:
                c = scs(a, s.tab)
                ok = c[0x52] == depois[0x52] and c[0x54:0x59] == depois[0x54:0x59]
            certas += ok
            if not ok:
                erros.append(n)
        out[q] = [certas + len(erros), certas, erros]
    return out


def planejar(s):
    """({arquivo: conteudo}, {criatura: relatorio})"""
    novos, arquivos, rel = {}, {}, {}
    juntas = {n.upper(): q.upper() for n, q in enxuga.trocados(s.jogo, "enxuga_itens", 2770).items()}  # a arma repetida saiu: vale a igual que ficou no lugar dela

    def eet(r):
        return s.item("eet", juntas.get(r, r))

    def escolhe(u):
        c = escolher(u, lambda r: s.item("iwd", r), eet, novos)
        return juntas.get(c, c)

    def g(b):
        return golpe(b) if b else None
    for m, o, mod, hoje in s.criaturas():
        b, trocas, outra = numeros(o, mod, hoje, s.tab, m)
        b, mais, fica = armas(o, mod, b, lambda r: t.item(r, s.do_iwd), escolhe,
                              lambda r: g(eet(r)), lambda r: g(s.item("iwd", r)))
        if trocas or mais or outra or fica:
            rel[m] = {"trocas": trocas + mais, "outra mao": outra, "armas mantidas": fica}
        if b != hoje:
            arquivos[f"{m}.CRE"] = b
    return {**{f"{n}.ITM": b for n, b in novos.items()}, **arquivos}, rel


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    q = p.add_mutually_exclusive_group()
    q.add_argument("--aplicar", action="store_true")
    q.add_argument("--desfazer", action="store_true")
    q.add_argument("--conferir", action="store_true")
    q.add_argument("--conferir-contas", action="store_true")
    p.add_argument("--json", type=Path)
    a = p.parse_args(argv)
    jogo = a.jogo.resolve()
    if a.json and any((d / ".git").exists() for d in a.json.resolve().parents):
        print("RECUSADO: a saida leva dado do jogo comprado e nao pode ficar num repositorio")
        return 2
    if a.aplicar or a.desfazer:
        import trocar_final
        if m := trocar_final.abertos([jogo]):
            print("RECUSADO: pasta em uso:", *m)
            return 2
    if a.desfazer:
        ficou = desfazer(jogo)
        print("voltou tudo" if not ficou else "NAO voltaram:\n" + "\n".join(f"  {n}: {m}" for n, m in ficou))
        return bool(ficou)
    s = Fonte(jogo)
    if a.conferir_contas:
        r = conferir_contas(s)
        for q, (n, certas, erros) in r.items():
            print(f"{q[:60]}: {certas} de {n} iguais; erradas: {len(erros)} {' '.join(erros[:20])}")
        return int(not r or any(e for _, _, e in r.values()))
    arquivos, rel = planejar(s)
    cont = collections.Counter(c for r in rel.values() for c in {x[0] for x in r["trocas"]})
    print(f"{sum(n.endswith('.CRE') for n in arquivos)} criaturas mudam; armas que vao junto: {' '.join(n[:-4] for n in arquivos if n.endswith('.ITM')) or 'nenhuma'}")
    for c in [*dict.fromkeys(x[0] for x in NUMEROS), "arma"]:
        print(f"  {c:22}{cont[c]:5} criaturas")
    outra = collections.defaultdict(list)
    for m, r in rel.items():
        for c, _, e, h, o in r["outra mao"]:
            outra[c].append(f"{m} (mod {e}, hoje {h}, original {o})")
    for c, v in outra.items():
        print(f"outra mao em {c}, fica como esta: {len(v)}: {'; '.join(v[:12])}")
    for motivo, n in collections.Counter(x[4] for r in rel.values() for x in r["armas mantidas"]).most_common():
        print(f"arma mantida, {motivo}: {n}: " + " ".join(sorted({m for m, r in rel.items() for x in r['armas mantidas'] if x[4] == motivo})[:12]))
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.conferir:
        print(f"FALTA: {len(arquivos)} arquivo(s)" if arquivos else "nada falta voltar")
        return int(bool(arquivos))
    if not a.aplicar:
        print("simulacao: nada mudou")
        return 0
    gravar(jogo, arquivos)
    print(f"gravado. Voltar: python3 {Path(__file__).name} '{jogo}' --desfazer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
