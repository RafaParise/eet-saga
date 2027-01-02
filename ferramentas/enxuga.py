#!/usr/bin/env python3
"""enxuga.py - P389 e P392, componente 2750: quem usava a copia de um feitico passa a usar o que ficou, e a copia sai da override. So le o jogo.

As decisoes sao as de docs/repetidos-motivos.json (feiticos_repetidos.py). Cada nome so troca onde o motor le um FEITICO:
  ficha (conhecidos, memorizados, efeitos), item, feitico e .eff (recurso do efeito, fora os que pedem item, criatura ou desenho), tabela, e roteiro ou conversa so dentro de acao ou gatilho de feitico.
Item ou criatura de mesmo nome nao muda. Efeito que ficaria duas vezes igual so para barrar, ou que so barra um feitico que saiu, sai tambem.
Fica na pasta, sem ninguem usar, a copia que mora no .bif comprado e a que um save ou personagem exportado dele cita.
Uso: python3 ferramentas/enxuga.py montar JOGO PASTA [--saves PASTA...]      PASTA/override = arquivos mudados; PASTA/enxuga.tph = as acoes do WeiDU; PASTA/enxuga.json = a lista
     python3 ferramentas/enxuga.py conferir JOGO [--saves PASTA...]          saida 0 = nada a trocar nem a tirar
Saida 2 = achou uso que nao sabe trocar, e nao escreveu nada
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
import feiticos_repetidos as fr  # noqa: E402
import nomes_nos_saves as ns  # noqa: E402
from origem_override import TIPOS  # noqa: E402

SAVES = [*Path.home().glob(".local/share/Baldur*"), *Path.home().glob("Documentos/Baldur*")]
SO_LINHA = {"hidespl"}  # tabela em que a linha E o feitico: a do que saiu some, porque trocar o nome esconderia o que ficou
NUMERADO = {"sppr": 1, "spwi": 2, "spin": 3, "spcl": 4}


class NaoSei(Exception):
    pass


def numero(n):
    return NUMERADO[n[:4]] * 1000 + int(n[4:]) if n[:4] in NUMERADO and re.fullmatch(r"\d{3}", n[4:]) else None


def campo(n):
    return n.upper().encode("latin1").ljust(8, b"\0")


# --- quem fica -----------------------------------------------------------------------------------------------------------------------------------------------
def trocas(r, motivos, bif=frozenset()):
    """{sai: fica}. Grupos que se tocam sao um so; fica o que tem nome e icone para mostrar e, entre esses, o do jogo comprado"""
    b, usa, pai = r["base"], r["usa"], {}

    def raiz(n):
        while pai.get(n, n) != n:
            n = pai[n]
        return n

    chefes = set()
    for g in r["gemeos"] + r["visual"]:
        d = fr.decisao(g, motivos, b, usa)
        if d and d.startswith("junta: "):
            chefes.add(d[7:])
            for n in [n for n in g if n not in motivos.get("nome_proprio", {})]:
                pai[raiz(n)] = raiz(d[7:])
    conjuntos = collections.defaultdict(set)
    for n in list(pai):
        conjuntos[raiz(n)].add(n)
    out = {}
    for c in conjuntos.values():
        fica = min(c, key=lambda n: (not b.nome(n), bool(b.nome(n)) and not fr.nome8(b.spl[n][0x3A:0x42]), n not in bif, n not in chefes, n))
        out |= {n: fica for n in c if n != fica}
    return out


def so_dos_vivos(muda, vivo):
    """(trocas que valem, copias que ninguem vivo da)"""
    mortos = muda.keys() - vivo
    return {n: q for n, q in muda.items() if n not in mortos}, mortos


# --- efeitos -------------------------------------------------------------------------------------------------------------------------------------------------
def pede_feitico(op, p2):
    return op not in fr.NAO_FEITICO | fr.POR_EFF and not (op == 214 and p2 == 0)


def lista(efs, muda, fora):
    """a lista de efeitos (blocos de 48) ja trocada, sem os que saem"""
    out, sobram = [], set(muda.values())
    for e in efs:
        op, p2 = struct.unpack_from("<H", e)[0], struct.unpack_from("<i", e, 8)[0]
        n = fr.nome8(e[20:28])
        if pede_feitico(op, p2):
            if n in fora and op in fr.BARRA:
                continue
            if n in muda:
                e = e[:20] + campo(muda[n]) + e[28:]
            if op in fr.BARRA and (n in muda or n in sobram) and any(o[:20] + campo(fr.nome8(o[20:28])) + o[28:] == e[:20] + campo(fr.nome8(e[20:28])) + e[28:] for o in out):
                continue
        out.append(e)
    return out


def com_efeitos(d, passo, muda, fora, regra=None):
    """item (passo 0x38) ou feitico (0x28): refaz as listas e os indices. regra(lista de efeitos) = outra conta no lugar da dos feiticos (enxuga_itens.py)"""
    regra = regra or (lambda efs: lista(efs, muda, fora))
    oh, nh, oe = struct.unpack_from("<IHI", d, 0x64)
    d, donos = bytearray(d), []
    ig, ng = struct.unpack_from("<HH", d, 0x6E)
    donos.append((0x70, 0x6E, ig, ng))
    for i in range(nh):
        p = oh + passo * i
        q, k = struct.unpack_from("<HH", d, p + 0x1E)
        donos.append((p + 0x1E, p + 0x20, k, q))
    total = max([k + q for _, _, k, q in donos], default=0)
    if oe + 48 * total > len(d):
        raise NaoSei("efeito alem do fim do arquivo")
    blocos = [bytes(d[oe + 48 * i:oe + 48 * i + 48]) for i in range(total)]
    novas = [regra(blocos[k:k + q]) for _, _, k, q in donos]
    if all(n == blocos[k:k + q] for n, (_, _, k, q) in zip(novas, donos)):
        return bytes(d)
    if sum(q for *_, q in donos) == total and oe + 48 * total == len(d) and oe >= oh + passo * nh:  # o caso comum: listas sem sobreposicao, no fim do arquivo
        corpo, i = b"", 0
        for (pq, pk, _, _), n in sorted(zip(donos, novas), key=lambda x: x[0][2]):
            struct.pack_into("<H", d, pq, len(n))
            struct.pack_into("<H", d, pk, i)
            corpo, i = corpo + b"".join(n), i + len(n)
        return bytes(d[:oe]) + corpo
    if any(len(n) != q for n, (*_, q) in zip(novas, donos)):
        novas = [[e if (x := regra([e])) in ([e], []) else x[0] for e in blocos[k:k + q]] for _, _, k, q in donos]  # forma rara: troca no lugar e nao tira nenhum
    for (_, _, k, _), n in zip(donos, novas):
        for i, e in enumerate(n):
            d[oe + 48 * (k + i):oe + 48 * (k + i) + 48] = e
    return bytes(d)


def eff(d, muda, base=8):
    """.eff solto, ou o bloco de 264 da ficha (sem os 8 da assinatura: base 0)"""
    op, p2 = struct.unpack_from("<I", d, base + 8)[0], struct.unpack_from("<i", d, base + 0x18)[0]
    n = fr.nome8(d[base + 0x28:base + 0x30])
    return d[:base + 0x28] + campo(muda[n]) + d[base + 0x30:] if n in muda and pede_feitico(op, p2) else d


def ficha(d, muda):
    if len(d) < 0x2D4:
        return d
    d = bytearray(d)
    ko, kn, _, _, mo, mn = struct.unpack_from("<6I", d, 0x2A0)
    for o, k in ((ko, kn), (mo, mn)):
        for p in range(o, o + 12 * k, 12):
            if (n := fr.nome8(d[p:p + 8])) in muda:
                d[p:p + 8] = campo(muda[n])
    o, n = struct.unpack_from("<II", d, 0x2C4)
    for i in range(n):
        if d[0x33] == 1:
            p = o + 264 * i
            d[p:p + 264] = eff(bytes(d[p:p + 264]), muda, 0)
        else:
            p = o + 48 * i
            d[p:p + 48] = lista([bytes(d[p:p + 48])], muda, frozenset())[0]
    return bytes(d)


# --- texto ---------------------------------------------------------------------------------------------------------------------------------------------------
def tabela(nome, d, muda):
    def um(m):
        t = m[0].decode("latin1")
        p, n = re.fullmatch(r"((?:AP_|GA_)?)(.*)", t, re.I | re.S).groups()
        return (p + muda[n.lower()].upper()).encode("latin1") if n.lower() in muda else m[0]
    linhas = d.splitlines(keepends=True)
    if nome in SO_LINHA:
        return b"".join(x for x in linhas if not (y := x.split()) or y[0].decode("latin1").lower() not in muda)
    return b"".join(re.sub(rb"\S+", um, x) for x in linhas)


def roteiro(d, muda, acoes, gatilhos):
    por_numero = {numero(n): q for n, q in muda.items() if numero(n)}

    def com(quais):
        def um(m):
            tipo = quais.get(int(m[1]))
            if not tipo:
                return m[0]
            i, s = int(m[3]), m[5]
            if s and "s" in tipo and s.decode("latin1").lower() in muda:
                s = muda[s.decode("latin1").lower()].upper().encode("latin1")
            elif not s and "i" in tipo and i in por_numero:
                q = por_numero[i]
                if numero(q):
                    i = numero(q)
                elif "s" in tipo:
                    i, s = 0, q.upper().encode("latin1")
                else:
                    raise NaoSei(f"o gatilho {int(m[1])} so aceita feitico com numero, e {q} nao tem")
            return m[1] + m[2] + str(i).encode() + m[4] + b'"' + s + b'"' + m[6]
        return um
    d2 = d.replace(b"\r\n", b"\n")
    novo = fr.GATILHO.sub(com(gatilhos), fr.ACAO.sub(com(acoes), d2))
    return d if novo == d2 else novo


def falado(t, muda, simbolo):
    """um pedaco de roteiro dentro da conversa; simbolo = {feitico: nome no SPELL.IDS}"""
    t = re.sub(r'(\w*spell\w*RES\(\s*")([^"]+)(")', lambda m: m[1] + (muda[m[2].lower()].upper() if m[2].lower() in muda else m[2]) + m[3], t, flags=re.I)
    velhos = {}
    for n in muda:
        if numero(n):
            velhos[str(numero(n))] = n
            if n in simbolo:
                velhos[simbolo[n]] = n

    def linha(m):
        def um(x):
            n = velhos.get(x[0].upper())
            if not n:
                return x[0]
            if not numero(muda[n]):
                raise NaoSei(f"conversa cita {n} por numero, e {muda[n]} nao tem")
            return simbolo.get(muda[n], str(numero(muda[n])))
        return re.sub(r"(?<![\"\w])\w+(?![\"\w(])", um, m[0])
    return re.sub(r"\w*spell\w*(?<!res)\([^\r\n]*", linha, t, flags=re.I)


def conversa(d, muda, simbolo, troca=None):
    troca = troca or (lambda t, m: falado(t, m, simbolo))
    out, fim, tocados = bytearray(d), b"", []
    for po, pn in ((0x18, 0x1C), (0x20, 0x24), (0x28, 0x2C)):
        o, n = struct.unpack_from("<I", d, po)[0], struct.unpack_from("<I", d, pn)[0]
        for i in range(n):
            a, k = struct.unpack_from("<II", d, o + 8 * i)
            t = d[a:a + k].decode("latin1")
            if (novo := troca(t, muda)) != t:
                struct.pack_into("<II", out, o + 8 * i, len(d) + len(fim), len(novo))
                fim += novo.encode("latin1")
                tocados.append((a, a + k))
    usados = {(a, a + k) for po, pn in ((0x18, 0x1C), (0x20, 0x24), (0x28, 0x2C)) for i in range(struct.unpack_from("<I", d, pn)[0]) for a, k in [struct.unpack_from("<II", out, struct.unpack_from("<I", d, po)[0] + 8 * i)]}
    for a, z in tocados:
        if not any(x < z and a < y for x, y in usados):
            out[a:z] = b" " * (z - a)  # o texto velho, que ninguem mais aponta: sem isto o leitor ainda acha o nome antigo
    return bytes(out) + fim


# --- o jogo inteiro ------------------------------------------------------------------------------------------------------------------------------------------
def citados(pastas):
    """nomes que os saves e os personagens exportados dele citam"""
    out = set()
    for p in pastas:
        for s in ns.saves([p]):
            out |= ns.do_save(s)
        for c in p.rglob("*.[cC][hH][rR]"):
            out |= ns.nomes(c.read_bytes())
    return out


def planejar(jogo, motivos, saves):
    r = fr.levantar(jogo)
    motivos = fr.por_uso(motivos, r)
    b, l, usa = r["base"], r["base"].l, r["usa"]
    bif = {n for n, t in l.jogo.recursos if t == TIPOS["spl"]}
    muda = trocas(r, motivos, bif)
    if faltam := {q for q in muda.values()} - b.spl.keys():
        raise NaoSei(f"o que ficaria nao existe: {sorted(faltam)}")
    fora = {n for n, m in motivos.get("soltos", {}).items() if m.startswith("sai") and n in b.spl and n not in r["vivo"]} - set(muda.values())
    if usados := [n for n, m in motivos.get("soltos", {}).items() if m.startswith("sai") and n in r["vivo"]]:
        raise NaoSei(f"marcados para sair, e alguem usa: {usados}")
    # copia que ninguem vivo da: a faxina que a tira (321, 206...) mira so ela e sai junto. Trocar o nome faria a faxina levar o que ficou (31/12: UVLIMPA x UVLBAT, todo ladrao perdeu o ataque a mais)
    muda, mortos = so_dos_vivos(muda, r["vivo"])
    fora |= mortos
    guardados = citados(saves)
    apaga = {n for n in fora | muda.keys() if n not in bif and n not in guardados}
    pecas = apaga & fr.pecas_de(b, fora - apaga)  # o que uma copia sem uso, que fica na pasta, ainda chama
    apaga -= pecas
    acoes, gatilhos = (fr.assinaturas(l.ler(n, "ids").decode("latin1")) for n in ("action", "trigger"))
    simbolo = {}
    for x in re.finditer(r"^\s*(\d+)\s+(\S+)", l.ler("spell", "ids").decode("latin1"), re.M):
        k = int(x[1])
        simbolo.setdefault(f"{ {v: c for c, v in NUMERADO.items()}.get(k // 1000, '?') }{k % 1000:03d}", x[2].upper())
    donos = collections.defaultdict(set)
    for n in fora | muda.keys():
        for tipo, dono in usa.get(n, ()):
            if tipo in ("projetil", "tela", "motor", "biblioteca") and not montado(l, n, dono):
                donos[tipo].add((n, dono))
            elif tipo == "numero":
                pass  # numero solto que nao esta em acao nem gatilho de feitico: coordenada, tempo
            elif tipo == "barra":  # item, ficha ou feitico: o levantamento nao diz qual
                for ext in ("spl", "itm", "cre"):
                    donos[ext].add(dono)
            else:
                donos[{"ficha": "cre", "item": "itm", "feitico": "spl", "tabela": "2da", "roteiro": "bcs", "conversa": "dlg"}.get(tipo, tipo)].add(dono)
    if resto := donos["projetil"] | donos["motor"] | donos["biblioteca"] | {x for x in donos["tela"] if isinstance(x, tuple)}:
        raise NaoSei(f"uso que nao sei trocar: {sorted(resto, key=str)}")
    faz = {"cre": lambda n, d: ficha(d, muda), "itm": lambda n, d: com_efeitos(d, 0x38, muda, fora & apaga), "spl": lambda n, d: com_efeitos(d, 0x28, {a: q for a, q in muda.items() if a != n}, fora & apaga), "2da": lambda n, d: tabela(n, d, muda),
           "bcs": lambda n, d: roteiro(d, muda, acoes, gatilhos), "bs": lambda n, d: roteiro(d, muda, acoes, gatilhos), "dlg": lambda n, d: conversa(d, muda, simbolo), "eff": lambda n, d: eff(d, muda)}
    donos["eff"], donos["bs"] = set(b.eff), donos["bcs"]
    novos = {}
    for ext, f in faz.items():
        for n in donos[ext] - (apaga if ext == "spl" else set()):
            d = (p.read_bytes() if (p := l.over.get(f"{n}.bs")) else b"") if ext == "bs" else l.ler(n, ext)
            if len(d) < 0x72 and ext in ("spl", "itm", "eff"):
                continue
            try:
                if d and (x := f(n, d)) != d:
                    novos[f"{n}.{ext}"] = x
            except NaoSei as e:
                raise NaoSei(f"{n}.{ext}: {e}") from e
    return {"r": r, "troca": muda, "fora": sorted(fora), "apaga": sorted(apaga), "novos": novos, "nos_saves": sorted((fora | muda.keys()) & guardados - bif), "no_bif": sorted((fora | muda.keys()) & bif), "pecas": sorted(pecas)}


def montado(l, n, dono):
    """True = o uso na tela ou no programa e so um nome feito por pedacos (string.format('UVT%s%02X')) ou o item de mesmo nome, e nao este feitico"""
    p = l.over.get(dono)
    if dono.endswith((".c", ".txt")):
        return False
    if not p:
        return True  # o programa do jogo: 'SPWI%d%02d', que vem do SPELL.IDS
    return n not in set(re.findall(r"[a-z0-9#_!-]{3,8}", p.read_text(encoding="latin1").lower())) or f"{n}.itm" in l.over


def trocados(jogo, nome="enxuga", componente=2750):
    """{nome que saiu: nome que ficou} desta instalacao, para o conferidor que guarda nome de antes; vazio se o componente nao entrou"""
    log, feito = Path(jogo) / "WeiDU.log", Path(jogo) / f"univo_eet/{nome}/enxuga.json"
    troca = json.loads(feito.read_text())["troca"] if feito.exists() and log.exists() and f" #{componente} " in log.read_text(encoding="utf-8", errors="replace") else {}
    if componente == 2750:  # o 2870 junta outra vez, por cima (P390): quem pergunta pelo feitico quer o nome que ficou no fim
        depois = {n[:-4]: q for n, q in trocados(jogo, "enxuga_pacotes", 2870).items() if n.endswith(".spl")}
        troca = {n: depois.get(q, q) for n, q in troca.items()} | {n: q for n, q in depois.items() if n not in troca}
    return troca


def vagas(jogo):
    """{vaga de escolha: porta dela} que o 2870 criou nesta instalacao (P390); {} sem ele"""
    log, feito = Path(jogo) / "WeiDU.log", Path(jogo) / "univo_eet/enxuga_pacotes/enxuga.json"
    tem = feito.exists() and log.exists() and " #2870 " in log.read_text(encoding="utf-8", errors="replace")
    return json.loads(feito.read_text(encoding="utf-8"))["vagas"] if tem else {}


def nomes_velhos(jogo, nome="enxuga", componente=2750):
    """{nome que ficou: [os que ele substituiu]}: o que os jogos comprados e as fontes ainda chamam pelo nome de antes"""
    out = collections.defaultdict(list)
    for velho, novo in trocados(jogo, nome, componente).items():
        out[novo].append(velho)
    return dict(out)


def sairam(jogo, nome="enxuga", componente=2750):
    """os nomes que este componente tirou da override desta instalacao (juntados ou sem uso); vazio se nao entrou"""
    log, feito = Path(jogo) / "WeiDU.log", Path(jogo) / f"univo_eet/{nome}/enxuga.json"
    if not feito.exists() or not log.exists() or f" #{componente} " not in log.read_text(encoding="utf-8", errors="replace"):
        fora = set()
    else:
        fora = set(json.loads(feito.read_text())["apaga"])
    if componente == 2750:
        fora |= {n[:-4] for n in sairam(jogo, "enxuga_pacotes", 2870) if n.endswith(".spl")}
    elif componente == 2780:  # o 2870 tira tambem os .eff cujo dono saiu; o que ele TROCOU por outro nao entra: quem pergunta tem de achar o que ficou
        fora |= {n[:-4] for n in sairam(jogo, "enxuga_pacotes", 2870) - trocados(jogo, "enxuga_pacotes", 2870).keys() if n.endswith(".eff")}
    return fora


def escrever(pasta, p, nome, ext, l):
    """PASTA/override, enxuga.tph e enxuga.json"""
    grafia = lambda f: l.over[f].name if f in l.over else f  # noqa: E731
    shutil.rmtree(pasta / "override", ignore_errors=True)
    (pasta / "override").mkdir(parents=True)
    for f, d in p["novos"].items():
        (pasta / "override" / f).write_bytes(d)
    out = [f"// gerado por ferramentas/{nome}.py: nao editar a mao"]
    out += [f"COPY ~univo_eet/{nome}/override/{f}~ ~override/{grafia(f)}~" for f in sorted(p["novos"])]
    out += [f"DELETE ~override/{grafia(n + '.' + ext)}~" for n in p["apaga"]] + [f"DELETE ~override/{grafia(f)}~" for f in p.get("figuras", ())]
    out += [f"STRING_SET_EVALUATE {ref} ~{t}~" for ref, t in sorted(p.get("textos", {}).items())]
    (pasta / "enxuga.tph").write_text("\n".join(out) + "\n")
    (pasta / "enxuga.json").write_text(json.dumps({k: p[k] for k in ("troca", "fora", "apaga", "nos_saves", "no_bif")}, ensure_ascii=False, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=("montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--saves", type=Path, nargs="*", default=SAVES)
    ap.add_argument("--motivos", type=Path, default=fr.MOTIVOS)
    o = ap.parse_args(argv)
    if o.modo == "montar" and not o.pasta:
        ap.error("montar pede a PASTA")
    try:
        p = planejar(o.jogo, json.loads(o.motivos.read_text()), o.saves)
    except NaoSei as e:
        print(f"PAROU: {e}")
        return 2
    print(f"juntar {len(p['troca'])}, sem uso {len(p['fora'])}; tirar da override {len(p['apaga'])}; arquivos a mudar {len(p['novos'])} {dict(collections.Counter(f.rsplit('.')[-1] for f in p['novos']))}")
    print(f"ficam sem ninguem usar: {len(p['no_bif'])} no .bif comprado, {len(p['nos_saves'])} citados em save {p['nos_saves']}")
    print(f"ficam porque uma dessas as chama: {p['pecas']}")
    if o.modo == "conferir":
        for f in sorted(p["novos"])[:20]:
            print("  ainda usa a copia:", f)
        for n in p["apaga"][:20]:
            print("  ainda na override:", n)
        return int(bool(p["novos"] or p["apaga"]))
    escrever(o.pasta, p, "enxuga", "spl", p["r"]["base"].l)
    return 0


if __name__ == "__main__":
    sys.exit(main())
