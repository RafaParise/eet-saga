#!/usr/bin/env python3
"""objetos_das_biografias.py - P379, P380 e P382: todo objeto citado nas 6 biografias tem decisao escrita, e os itens propostos cabem na lei do equilibrio (so le).

Como o "100%" se prova: cada palavra dos seis textos esta em palavras-de-objeto.txt ou em palavras-sem-objeto.txt (lidas uma a uma). Palavra nova reprova ate alguem a ler.
Cada mencao a uma palavra de objeto tem de cair dentro de um trecho do objetos.json, que diz: item (vira item unico), existe (o jogo ja tem), monte (vai no chao do Black Pits) ou fora, com o motivo.
Com JOGO tambem confere os itens propostos (docs/objetos/itens.json): a base existe e o dono pode usa-la, cada peca tem no maximo UM efeito e uma fonte, capacete nao da bonus nenhum,
nenhum item COMUM do mesmo tipo e melhor que o nosso (P382) e o nosso nunca passa de um item magico (P341).
Uso: python3 ferramentas/objetos_das_biografias.py [JOGO] [--md docs/OBJETOS-DAS-BIOGRAFIAS.md]     saida 0 = certo; 1 = o que falta
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS, TEXTOS = RAIZ / "docs/objetos", RAIZ / "docs/biografias"
QUEM = {"OBBLADE": "Rafael", "OCTOTEMI": "Elowen", "ODSHADOW": "Valkyrja", "OEPRIEST": "Astrid", "OFSORCER": "Kaira", "OGBERSER": "Bodil"}
DECISOES = ("item", "existe", "monte", "fora")
CLASSE = {2: 11, 3: 7, 4: 22, 5: 6, 11: 30, 19: 18}  # classe da ficha -> bit de "nao pode usar" do item (0x1E)
RACA = {1: 27, 2: 23, 3: 25, 4: 24, 5: 26, 6: 28, 7: 31}
VISUAL = {7}  # efeito que so pinta
ENFEITE = VISUAL | {142, 318, 319, 177, 179, 272}  # icone, proibicao de uso e golpe contra um tipo de criatura: nao entram na comparacao
SEM_CRITICO = 0x2000000  # marca do item de cabeca que NAO protege de golpe critico
MAGICO = 0x40
PARTES = {0: "metal", 1: "menor", 2: "maior", 4: "couro", 5: "armadura"}  # parte pintada (o resto do lugar da cor por 16)
VESTE = ("arma", "sem bônus", "capacete", "peça")  # o que se compara com o comum do mesmo tipo
FORA_DO_COMUM = {  # sem marca de magia no jogo, mas com nome proprio, material de monstro ou encomenda: nao sao item comum
    "bow01": "proibido a bardo no jogo; so guerreiro", "z0bowc02": "o mesmo", "ulbow1a": "Forca minima de gigante, custa Classe de Armadura", "uvj244": "copia do anterior",
    "orrshld": "e +3 no nome", "z1shldts": "nome proprio, do IWD2", "helm35": "Elmo Espelhado: nome proprio",
    **dict.fromkeys(("z0boot15", "z0brac18", "z0helm19", "z0boot14", "z0brac17", "z0helm18"), "pele de monstro, feita de encomenda por 700 a 1000 pecas"),
}


def palavras(texto):
    return [(m[0], m.start()) for m in re.finditer(r"[a-zà-ÿ]+", texto.lower())]


def faltas(textos, objetos, com, sem, itens):
    """o que falta nos textos: palavra nao lida, mencao sem decisao, trecho que nao existe, item sem dono"""
    citados = set()
    if com & sem:
        yield f"palavra nas duas listas: {sorted(com & sem)}"
    for n, texto in textos.items():
        coberto = set()
        for objeto, decisao, para, trechos in objetos["fichas"].get(n, []):
            if decisao not in DECISOES or not para or not trechos:
                yield f"{n}: {objeto}: decisao, motivo ou trecho em falta"
            if decisao == "item":
                citados.add(para)
                if itens.get(para, {}).get("dono") != n:
                    yield f"{n}: {objeto}: o item {para} nao esta no itens.json com este dono"
            for t in trechos:
                k = texto.find(t)
                if k < 0 or texto.count(t) > 1:
                    yield f"{n}: {objeto}: trecho {'repetido' if k >= 0 else 'nao esta no texto'}: {t!r}"
                coberto |= set(range(k, k + len(t))) if k >= 0 else set()
        for p, i in palavras(texto):
            if p in com and i not in coberto:
                yield f"{n}: objeto sem decisao: {p!r} em {texto[max(0, i - 30):i + 30]!r}"
            elif p not in com and p not in sem:
                yield f"{n}: palavra que ninguem leu: {p!r}"
    for k, x in itens.items():
        if "trecho" in x and textos[x["dono"]].count(x["trecho"]) != 1:
            yield f"{k}: o trecho nao esta (uma vez) no texto: {x['trecho']!r}"
        elif "trecho" not in x and k not in citados:
            yield f"item sem trecho nas biografias: {k}"
    yield from (f"{QUEM[n]}: {q} capacete(s)" for n in textos if (q := sum(x["dono"] == n and x["tipo"] == "capacete" for x in itens.values())) != 1)


def efeitos(d):
    """[(codigo, valor, parametro)] que o item da a quem o veste"""
    o, = struct.unpack_from("<I", d, 0x6A)
    i0, n = struct.unpack_from("<HH", d, 0x6E)
    return [(struct.unpack_from("<H", d, o + 48 * i)[0], *struct.unpack_from("<ii", d, o + 48 * i + 4)) for i in range(i0, i0 + n)]


def ler_chr(d, ficha, kits):
    """(classe, raca, bits do kit, {numero da pericia: pontos}, forca)"""
    f = ficha(d[struct.unpack_from("<I", d, 0x28)[0]:])
    c, prof = f.cab, {}
    for e in f.efeitos:
        if struct.unpack_from("<I", e, 8)[0] == 233:
            pontos, qual = struct.unpack_from("<II", e, 0x14)
            prof[qual] = pontos
    return c[0x273], c[0x272], kits.get(struct.unpack_from("<I", c, 0x244)[0] >> 16 & 0xFFF, 0), prof, c[0x238]


def barrado(d, pessoa):
    """por que esta pessoa nao pode usar o item ('' = pode)"""
    classe, raca, kit, _, forca = pessoa
    uso, = struct.unpack_from("<I", d, 0x1E)
    do_kit = d[0x29] << 24 | d[0x2B] << 16 | d[0x2D] << 8 | d[0x2F]
    if uso >> CLASSE[classe] & 1:
        return "classe"
    return "raca" if uso >> RACA[raca] & 1 else "kit" if do_kit & kit else "forca" if d[0x26] > forca else ""


def medida(d, x=None):
    """{nome: valor} do que o item faz por quem o usa, tudo no sentido 'maior e melhor'; x = a nossa proposta sobre ele"""
    m, x = {}, x or {}
    o, n = struct.unpack_from("<IH", d, 0x64)
    if n:
        p = o  # o primeiro golpe
        lados, dados = d[p + 0x16], d[p + 0x18]
        m = {"ataque": struct.unpack_from("<h", d, p + 0x14)[0] + x.get("soma", 0), "dano": dados * (lados + 1) / 2 + struct.unpack_from("<h", d, p + 0x1A)[0], "rapidez": -struct.unpack_from("<H", d, p + 0x12)[0]}
    for op, valor, qual in [*efeitos(d), *([x["efeito"]] if "efeito" in x else [])]:
        if op not in ENFEITE:
            m[f"{op}/{qual}"] = m.get(f"{op}/{qual}", 0) + valor
    return m


def melhor(a, b):
    """a e pelo menos igual a b em tudo e maior em algo"""
    return all(a.get(c, 0) >= b.get(c, 0) for c in {*a, *b}) and any(a.get(c, 0) > b.get(c, 0) for c in {*a, *b})


def tipo_de(d):
    """o que se troca por ele: categoria, pericia da arma e se ela se atira (a de arremesso gasta-se: e municao); fora de arma, so a categoria"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    return struct.unpack_from("<H", d, 0x1C)[0], d[0x31] if n else 0, bool(n) and d[o] == 2


def faltas_da_comparacao(jogo, itens, gente):
    """P382 e P341: nenhum comum melhor que o nosso, e o nosso nunca acima de um magico"""
    comuns, magicos = {}, {}
    for n in jogo.nomes("itm"):
        d = jogo.ler(n, "itm")
        if len(d) < 0x72:
            continue
        marcas, encanto, saber = struct.unpack_from("<I", d, 0x18)[0], struct.unpack_from("<I", d, 0x60)[0], struct.unpack_from("<H", d, 0x42)[0]
        if marcas & MAGICO or encanto:
            magicos.setdefault(tipo_de(d), []).append(d)
            for op, valor, qual in efeitos(d):
                magicos[op, qual, "maior"] = max(valor, magicos.get((op, qual, "maior"), 0))
        elif not saber and marcas & 4 and not marcas & 1 and n not in FORA_DO_COMUM and not any(e[0] == 319 and e[2] == 11 for e in efeitos(d)):
            comuns.setdefault(tipo_de(d), []).append((n, d))
    for k, x in itens.items():
        d = jogo.ler(x["base"], "itm")
        if not d or x["tipo"] == "lembrança":
            continue
        nosso, t = medida(d, x), tipo_de(d)
        if struct.unpack_from("<I", d, 0x18)[0] & MAGICO and x["tipo"] in VESTE or struct.unpack_from("<I", d, 0x60)[0]:
            yield f"{k}: a base {x['base']} e magica"
        if x["tipo"] in VESTE:
            yield from (f"{k}: o comum {n} e melhor" for n, c in comuns.get(t, []) if not barrado(c, gente[x["dono"]]) and melhor(medida(c), nosso))
        if x["tipo"] == "arma" and not any(melhor(medida(c), nosso) for c in magicos.get(t, [])):
            yield f"{k}: nenhuma arma magica do tipo e melhor"
        if "efeito" in x and magicos.get((x["efeito"][0], x["efeito"][2], "maior"), 0) < x["efeito"][1]:
            yield f"{k}: nenhum item magico da tanto do efeito {x['efeito']}"


def faltas_dos_itens(jogo, itens, gente):
    for k, x in itens.items():
        d = jogo.ler(x["base"], "itm")
        if not d:
            yield f"{k}: a base {x['base']} nao existe"
            continue
        if q := barrado(d, gente[x["dono"]]):
            yield f"{k}: {QUEM[x['dono']]} nao pode usar {x['base']} ({q})"
        if struct.unpack_from("<I", d, 0x18)[0] & 1:
            yield f"{k}: a base {x['base']} e irremovivel"
        if x["icone"] and not jogo.ler(x["icone"], "itm"):
            yield f"{k}: o icone vem de {x['icone']}, que nao existe"
        if x["tipo"] == "bônus":
            faltam = [c for c in ("efeito", "diz", "referencia", "fonte", "conta") if not x.get(c)]
            if faltam:
                yield f"{k}: falta {faltam}"
            elif not any(e[0] == 319 and e[2] == 11 for e in efeitos(jogo.ler(x["referencia"], "itm") or bytes(0x72))):
                yield f"{k}: a referencia {x['referencia']} nao e item de companheiro"
        elif x["tipo"] == "peça":
            if faltam := [c for c in ("efeito", "diz", "fonte", "conta") if not x.get(c)]:
                yield f"{k}: falta {faltam}"
            if r := [e for e in efeitos(d) if e[0] not in ENFEITE]:
                yield f"{k}: a base {x['base']} ja da {r}, seriam dois efeitos"
        elif x["tipo"] == "arma":
            if not (x.get("fonte") and x.get("conta")) or struct.unpack_from("<h", d, struct.unpack_from("<I", d, 0x64)[0] + 0x14)[0] + x.get("soma", 9) > 2:
                yield f"{k}: arma sem fonte ou com ataque acima da obra-prima"
        elif "efeito" in x or "soma" in x:
            yield f"{k}: {x['tipo']} com bonus"
        if x["tipo"] == "lembrança" and (r := [e for e in efeitos(d) if e[0] not in ENFEITE]):
            yield f"{k}: a base {x['base']} da bonus {r}"
        if "cores" in x and (r := sorted({PARTES[e[2] % 16] for e in efeitos(d) if e[0] == 7 and e[2] % 16 in PARTES} - set(x["cores"]))):
            yield f"{k}: a base pinta {r}, e os dados nao dizem a cor"
        if x["tipo"] == "capacete" and (r := [e for e in efeitos(d) if e[0] not in VISUAL]):
            yield f"{k}: a base {x['base']} da bonus {r}"
    for n in QUEM:
        if sum(x["dono"] == n and x["tipo"] == "bônus" for x in itens.values()) > 1:
            yield f"{QUEM[n]}: mais de um item com bonus de companheiro"
    yield from faltas_da_comparacao(jogo, itens, gente)


def documento(objetos, itens, jogo=None):
    m = objetos["motivos"]
    lin = ["# Os objetos das seis biografias (P379), os capacetes (P380) e o conjunto de cada um (P382): PROPOSTA", "",
           "Gerado por `ferramentas/objetos_das_biografias.py --md`. Não editar à mão: os dados estão em `docs/objetos/`. No jogo quem os põe é o componente 2660 (`lib/itens_da_equipe.tph`); confere: `itens_da_equipe_certos.py JOGO`.", "",
           "## Os itens propostos", "",
           "Cada um dos seis tem o seu conjunto. Arma: a melhor versão comum do tipo (obra-prima, +1 no ataque), sem ser mágica. Botas e braçais: um efeito simples cada. No máximo um item com bônus de companheiro por pessoa. O capacete não dá bônus a ninguém.",
           "O programa confere, item por item: nenhum comum do mesmo tipo é melhor, e sempre há um mágico que dá mais. Fonte de cada número na coluna; sem fonte, não entra (P341).", "",
           "Cores: o ícone de cada item sai de `icones_da_equipe.py`, com as cores da ficha do dono. No corpo, o item com `cores` usa as dele; arma ou escudo sem `cores` pinta cada parte com a cor da mesma parte da ficha.", "",
           "O monte do chão (P381) é calculado destes itens por `monte_da_equipe.py`; a lista pronta está em `docs/objetos/monte.json`.", "",
           "Ficaram fora da comparação, por não serem item comum: " + "; ".join(f"`{n}` ({m})" for n, m in FORA_DO_COMUM.items()) + ".", "",
           "| Dono | Item | Tipo | O que faz | Fonte | Conta | Base e ícone |", "|---|---|---|---|---|---|---|"]
    for x in itens.values():
        if x["tipo"] == "capacete":
            critico = "" if not jogo else "não protege de golpe crítico, como o diadema comum" if struct.unpack_from("<I", jogo.ler(x["base"], "itm"), 0x18)[0] & SEM_CRITICO else "protege de golpe crítico, como o capacete comum"
        faz = x.get("diz") or (critico if x["tipo"] == "capacete" else "+1 no ataque, da obra-prima" if x["tipo"] == "arma" else "o mesmo que a base" if x["tipo"] == "sem bônus" else "nada: lê-se")
        lin.append(f"| {QUEM[x['dono']]} | **{x['nome']}** | {x['tipo']} | {faz} | {x.get('fonte', '')} | {x.get('conta', '')} | `{x['base']}`, ícone {'de `' + x['icone'] + '`' if x['icone'] else 'desenhado aqui'}{', figura ' + x['figura'] if 'figura' in x else ''} |")
    lin += ["", "### Os textos", ""]
    lin += [f"**{x['nome']}** ({QUEM[x['dono']]})\n\n> " + x["descricao"].replace("\n", "\n> ") + "\n" for x in itens.values()]
    lin += ["## Todos os objetos citados", ""]
    for n, lista in objetos["fichas"].items():
        lin += [f"### {QUEM[n]}", "", "| Objeto | Decisão | Para onde vai, ou o motivo | Trechos |", "|---|---|---|---|"]
        for o, d, p, t in lista:
            para = itens[p]["nome"] if d == "item" else f"`{p}`" if d in ("existe", "monte") else m.get(p, p)
            lin.append(f"| {o} | {d} | {para} | {'; '.join(t)} |")
        lin.append("")
    return "\n".join(lin)


def ler():
    lista = lambda n: set((DADOS / n).read_text(encoding="utf-8").split())  # noqa: E731
    return ({f: (TEXTOS / f"{f}.txt").read_text(encoding="utf-8") for f in QUEM}, json.loads((DADOS / "objetos.json").read_text(encoding="utf-8")),
            lista("palavras-de-objeto.txt"), lista("palavras-sem-objeto.txt"), json.loads((DADOS / "itens.json").read_text(encoding="utf-8")))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    textos, objetos, com, sem, itens = ler()
    r, jogo = list(faltas(textos, objetos, com, sem, itens)), None
    if a.jogo:
        from lojas_itens import Leitor
        jogo = Leitor(a.jogo)
        gente = da_pasta(jogo, a.jogo)
        r += [f"sem a ficha {n}" for n in QUEM if n not in gente] or list(faltas_dos_itens(jogo, itens, gente))
    if a.md:
        a.md.write_text(documento(objetos, itens, jogo), encoding="utf-8")
    n = [d for lista in objetos["fichas"].values() for _, d, _, _ in lista]
    print(*r, f"{len(com) + len(sem)} palavras lidas; {len(n)} objetos ({', '.join(f'{n.count(d)} {d}' for d in DECISOES)}); {len(itens)} itens propostos{'' if jogo else ', NAO conferidos no jogo'}; {len(r)} falta(s)", sep="\n")
    return int(bool(r))


def da_pasta(jogo, pasta):
    from equipe_padrao import Ficha
    kits = {}
    for x in jogo.ler("kitlist", "2da").decode("latin-1").splitlines()[3:]:
        p = x.split()
        if len(p) > 8 and p[0].isdigit():
            kits[int(p[0])] = int(p[7], 16) if p[7].startswith("0x") else 0
    return {f.stem.upper(): ler_chr(f.read_bytes(), Ficha, kits) for f in (pasta / "characters").iterdir() if f.suffix.lower() == ".chr" and f.stem.upper() in QUEM}


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
