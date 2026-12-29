#!/usr/bin/env python3
"""conferir_itens_do_norte.py - P289, a metade que so le: o componente dos itens do Norte fez o que o Rafael aprovou em docs/ITENS-DO-NORTE.md? (univo-core, 27/12/2026)
  - a lista e a APROVADA: o programa da EET, no jogo SEM o componente, da os mesmos itens, lojas e encomendas do documento;
  - o que se vende e uma COPIA (uvnNNN, tabela no .tph; desenho da EET, 27/12): o original fica byte a byte igual, porque no Norte a frase seria anacronica;
  - a copia: texto original letra por letra e a frase dele no FIM; nome, preco e poderes iguais; efeito que cita o proprio item cita a copia; mesma linha em ITEMEXCL e TOOLTIP;
  - encomenda: sem copia, e loja nenhuma da saga passa a vende-la.
A venda em si (so depois da volta, so o que nao veio) e em partida: provar_itens_do_norte.py, quando o .tph existir.
Uso: python3 conferir_itens_do_norte.py SEM COM [--tph ARQ] [--so-lista]      SEM = copia sem o componente; COM = com ele. --so-lista confere so o primeiro ponto
--outra-versao: SEM e de uma montagem anterior; a copia se compara com o original de COM (28/12: 19 alarmes falsos de itens que OUTRO componente mudou)
Saida 0 = tudo certo; 1 = lista os defeitos
"""
import argparse
import re
import struct
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path.insert(0, str(EET / "ferramentas"))
import itens_do_norte as norte  # noqa: E402
from lojas_itens import Leitor, ler_sto  # noqa: E402

DOC = EET / "docs/ITENS-DO-NORTE.md"
CITA = {111, 112, 122, 123, 143, 318, 324}  # efeitos que dao, tiram ou protegem um item pelo nome; o 318 e o 324 falam da magia, quando ha uma com esse nome
DESC = 0x54  # descricao do item identificado, no ITM
LINHA = re.compile(r"^\| .*?\(`([a-z0-9_#!-]+)`\) \| [^|]+ \| [^|]+ \| ([^|]+) \|", re.M | re.I)


def aprovado(texto):
    """({item: nome da loja}, {encomendas}) do documento"""
    fora = texto.split("## Fora: feitos por encomenda")[1].split("\n## ")[0]
    casas = dict(re.findall(r"^\| (?:BG1|SoD|BG2|ToB) \| (.+?) \(`(\w+)`\) \|", texto, re.M))
    vende = {i.lower(): casas.get(loja.strip(), loja.strip()) for i, loja in LINHA.findall(texto.split("## Fora: feitos por encomenda")[1])}
    return vende, set(re.findall(r"\(`(\w+)`\)", fora))


def lista(out, doc):
    """defeitos: o programa e o documento aprovado nao dizem o mesmo"""
    vende, fora = doc
    agora = {x["arquivo"]: x["loja"] for x in out if x["loja"]}
    r = [f"{i}: aprovado e fora da lista de agora" for i in sorted(vende.keys() - agora.keys())] + [f"{i}: na lista de agora e nao aprovado" for i in sorted(agora.keys() - vende.keys())]
    r += [f"{i}: aprovado em {vende[i]}, agora em {agora[i]}" for i in sorted(vende.keys() & agora.keys()) if vende[i] != agora[i]]
    e = {x["arquivo"] for x in out if x["encomenda"]}
    return r + [f"{i}: encomenda no documento ou no programa, nao nos dois" for i in sorted(fora ^ e)]


def descricao(l, d):
    return l.txt(struct.unpack_from("<i", d, DESC)[0])


def ataques_e_efeitos(d):
    """posicoes dos 8 bytes de nome em cada efeito do ITM que cita um item"""
    ho, hn, fo = struct.unpack_from("<IHI", d, 0x64)
    gi, gn = struct.unpack_from("<HH", d, 0x6E)
    n = max([gi + gn] + [sum(struct.unpack_from("<HH", d, ho + 0x38 * k + 0x1E)) for k in range(hn)])
    return [fo + 48 * k + 20 for k in range(n) if struct.unpack_from("<H", d, fo + 48 * k)[0] in CITA]


def copias(texto):
    """{original: cópia} da tabela do .tph: uma linha por item, ~uvn001 amaunat 1557~ (cópia, original, numero da frase)"""
    return {o.lower(): c for c, o in re.findall(r"(?m)^\s*~(uv\w\d{3}) (\S+) \d+~", texto)}


def itens(out, sem, com, de):
    """o original intacto; a copia igual a ele, fora a descricao (com a frase) e os efeitos que citam o proprio item"""
    r = []
    for x in out:
        o = x["arquivo"]
        a = sem.ler(o, "itm")
        if com.ler(o, "itm") != a:
            r.append(f"{o}: o original mudou")
        if not x["loja"]:
            r += [f"{o}: fora da venda e com copia {de[o]}"] if o in de else []
            continue
        if o not in de:
            r.append(f"{o}: a venda e sem copia")
            continue
        d = com.ler(de[o], "itm")
        if len(d) != len(a):
            r.append(f"{de[o]} ({o}): tamanho diferente")
            continue
        ma, md, magia = bytearray(a), bytearray(d), o in sem.nomes("spl")
        for p in ataques_e_efeitos(a):
            if ma[p:p + 8].split(b"\0")[0].decode("latin-1").lower() == o and not (magia and struct.unpack_from("<H", a, p - 20)[0] in (318, 324)):
                if md[p:p + 8].split(b"\0")[0].decode("latin-1").lower() != de[o]:
                    r.append(f"{de[o]} ({o}): um efeito ainda cita o original")
                ma[p:p + 8] = md[p:p + 8] = bytes(8)
        ma[DESC:DESC + 4] = md[DESC:DESC + 4] = bytes(4)
        if ma != md:
            r.append(f"{de[o]} ({o}): mudou alem da descricao e dos efeitos que o citam")
        ta, td = descricao(sem, a) or sem.txt(struct.unpack_from("<i", a, 0x50)[0]), descricao(com, d)
        if not td.startswith(ta):
            r.append(f"{de[o]} ({o}): o texto original mudou")
        elif td[len(ta):].strip() != x["frase"]:
            r.append(f"{de[o]} ({o}): no fim esta {td[len(ta):].strip()[:90]!r}, esperava a frase de {x['lugar']}")
    return r


def tabelas(sem, com, de):
    """as tabelas que conhecem o item pelo codigo: a copia tem a mesma linha do original (ITEMEXCL: o que nao se equipa junto; TOOLTIP: nome dos poderes)"""
    r = []
    for nome in ("itemexcl", "tooltip"):
        linhas = lambda l: {y[0].lower(): y[1:] for y in (z.split() for z in l.ler(nome, "2da").decode("latin-1").splitlines()[3:]) if y}  # noqa: E731
        a, d = linhas(sem), linhas(com)
        r += [f"{nome}: {de[o]} ({o}) sem a linha do original" for o in sorted(de.keys() & a.keys()) if d.get(de[o]) != a[o]]
    return r


# o mesmo unico com dois codigos (lidos no jogo em 27/12): quem ja tem um nao pode achar o outro a venda
# fora: zamul14z e bdamul24 (Amuleto de Protecao +1), generico desde o 965ce0b da EET: pode haver varios
GEMEOS = {"beltgon": "cdgond", "cdmyr": "myrloch", "cdmyst": "mystery", "z0ring97": "ring31", "z0robe99": "urobe1a", "zboot01z": "bdboot05", "zring02z": "bdring12"}


def gemeos(texto, de):
    """o .tph segura a venda por um de dois caminhos: conta o gemeo na volta (mesmo OR), ou toda venda da copia espera uv_ja_GEMEO = 0 e ha o bloco que a tira da loja com ele em 1"""
    blocos, r = re.findall(r"(?ms)^IF\b.*?^END", texto), []
    for a, b in GEMEOS.items():
        if a not in de:
            r.append(f"{a}: gemeo de {b} e sem copia")
            continue
        junto = any(f'PartyHasItem("{a}")' in x and f'PartyHasItem("{b}")' in x for x in blocos)
        ja, vende = f'"uv_ja_{b}","GLOBAL"', [x for x in blocos if re.search(rf'AddStoreItem\("\w+","{de[a]}"', x)]
        espera = vende and all(f"Global({ja},0)" in x for x in vende) and any(f"Global({ja},1)" in x and f'"{de[a]}",1)' in x and "RemoveStoreItem" in x for x in blocos)
        if not (junto or espera):
            r.append(f"{de[a]} ({a}): a venda nao olha o gemeo {b}")
    return r


def lojas(encomendas, sem, com):
    """encomenda que uma loja passou a vender"""
    r, havia = [], set(sem.nomes("sto"))
    for n in com.nomes("sto"):
        d = com.ler(n, "sto")
        if d[:8] == b"STORV1.0":
            antes = sem.ler(n, "sto") if n in havia else b""
            novos = {i for i, *_ in ler_sto(d)[2]} - ({i for i, *_ in ler_sto(antes)[2]} if antes[:8] == b"STORV1.0" else set())
            r += [f"{n}: vende a encomenda {i}" for i in sorted(novos & encomendas)]
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sem", type=Path)
    ap.add_argument("com", type=Path, nargs="?")
    ap.add_argument("--so-lista", action="store_true")
    ap.add_argument("--outra-versao", action="store_true")
    ap.add_argument("--tph", type=Path, default=EET / "mods/univo_eet/lib/itens_do_norte.tph")
    a = ap.parse_args(argv)
    if not a.com and not a.so_lista:
        ap.error("falta a copia COM o componente")
    sem = Leitor(a.sem)
    out, _ = norte.levantar(sem)
    ruim = lista(out, aprovado(DOC.read_text(encoding="utf-8")))
    if not a.so_lista:
        com = Leitor(a.com)
        texto = a.tph.read_text(encoding="utf-8")
        de = copias(texto)
        ruim += [f"copia {n} repetida" for n in {*de.values()} if [*de.values()].count(n) > 1]
        ruim += itens(out, com if a.outra_versao else sem, com, de) + tabelas(sem, com, de) + gemeos(texto, de) + lojas({x["arquivo"] for x in out if x["encomenda"]}, sem, com)
    print(*ruim[:60] or [f"{sum(bool(x['loja']) for x in out)} itens a venda e {sum(x['encomenda'] for x in out)} encomendas, como o Rafael aprovou"], sep="\n")
    if len(ruim) > 60:
        print(f"... e mais {len(ruim) - 60}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
