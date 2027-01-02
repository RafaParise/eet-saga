#!/usr/bin/env python3
"""kits_iwd2.py - P96 do EET: os kits do Icewind Dale 2 têm, na saga, os poderes e os números do IWD2? (só lê; 24/12/2026)

Origem, tudo do jogo dele: CLABCL01 a 09 (poder e nível de cada divindade), os SPIN*.SPL, LISTDOMN (magias de domínio), ALIGNMNT e o texto do kit.
A conversão da 3ª para a 2ª edição, com o motivo de cada uma, está em kits-iwd2-conversoes.json.
Duração: o arquivo do IWD2 traz um número fixo mesmo quando o texto diz "por nível" (vale para as magias comuns também); vale o texto.
Confere: (1) poder com o número convertido em toda forma da magia; (2) o que o kit perdeu da classe pura sem o IWD2 mandar;
(3) alinhamento que o IWD2 aceita e a saga não; (4) magias de domínio. Talos, Helm, Lathander, Tempus e Lua Negra são kits também do BG2
ou do IWD1: neles só se confere (1) e (4), porque as desvantagens são do original de lá.

  kits_iwd2.py JOGO [--iwd2 PASTA] [--md ARQ] [--json ARQ] [--dominios ARQ]
--dominios escreve os pares desta instalação para o dominios_iwd2.tpa do univo_eet (gerar de novo a cada instalação: o número da magia pode mudar).
Saída: 0 tudo certo; 1 falta alguma coisa; 2 não deu para ler.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import habilidades_originais as h  # noqa: E402

CONVERSOES = h.EET / "docs/kits-iwd2-conversoes.json"
# kit na saga: (nome no ALIGNMNT do IWD2, coluna do LISTDOMN, tabela CLABCL, classe pura na saga; "" = desvantagem é do BG2 ou IWD1)
KITS = {"OHILMATER": ("CLERIC_ILMATER", "CIL", "clabcl01", "clabpr01"), "LATHANDER": ("CLERIC_LATHANDER", "CLA", "clabcl02", ""),
        "OHSELUNE": ("CLERIC_SELUNE", "CSE", "clabcl03", "clabpr01"), "HELM": ("CLERIC_HELM", "CHE", "clabcl04", ""),
        "OHOGHMA": ("CLERIC_OGHMA", "COG", "clabcl05", "clabpr01"), "OHTEMPUS": ("CLERIC_TEMPUS", "CTE", "clabcl06", ""),
        "OHBANE": ("CLERIC_BANE", "CBA", "clabcl07", "clabpr01"), "OHMASK": ("CLERIC_MASK", "CMA", "clabcl08", "clabpr01"),
        "TALOS": ("CLERIC_TALOS", "CTA", "clabcl09", ""), "PL_ILMATER": ("PALADIN_ILMATER", "", "", "clabpa01"),
        "PL_HELM": ("PALADIN_HELM", "", "", "clabpa01"), "PL_MYSTRA": ("PALADIN_MYSTRA", "", "", "clabpa01"),
        "OLD_ORDER": ("MONK_OLD_ORDER", "", "", "clabmo01"), "BROKEN_ONES": ("MONK_BROKEN_ONES", "", "", "clabmo01"), "DARK_MOON": ("MONK_DARK_MOON", "", "", "")}
PURA = {"clabpr01": "CLERIC", "clabpa01": "PALADIN", "clabmo01": "MONK"}
SEM_EXPULSAR = "spcl235"  # efeito 144: apaga o botão de expulsar mortos-vivos
VAZIO = "spin970"  # enchimento das CLABCL: poder que não existe


def valor(x, n):
    """'6n' -> 6 vezes o nível; '60' -> 60; '*' -> qualquer"""
    if x == "*":
        return None
    return int(x[:-1]) * n if isinstance(x, str) and x.endswith("n") else int(x)


def do_item(fonte, nome):
    """efeitos do 1º golpe de um item, no formato de numeros()"""
    d = fonte.ler(nome, "itm")
    if not d or len(d) < 0x72:
        return frozenset()
    ho, hn, eo = struct.unpack_from("<IHI", d, 0x64)
    if not hn:
        return frozenset()
    n, ini = struct.unpack_from("<HH", d, ho + 0x1E)
    return frozenset((e["op"], e["p1"], e["p2"], e["dur"], e["prob"], e["dados"], e["save"], e["bonus"]) for e in (h.efeito(d, eo + 48 * (ini + i)) for i in range(n)))


def formas(fonte, nome, arma):
    """[(nível mínimo, regras)]; com arma=True, as regras são as do item que a magia põe na mão"""
    if not arma:
        return [(c[0] if c else 1, r) for c, r in h.numeros(fonte, nome)]
    d = fonte.ler(nome, "spl")
    return [(n, do_item(fonte, e["rec"])) for n, _, efs in h.magia(d)["niveis"] for e in efs if e["op"] == 111] if d else []


def cumpre(regra, dur, nivel, efeitos):
    alvo = valor(dur, nivel)
    return all(any(r[-8:-5] == (op, valor(a, nivel), b) and (alvo is None or r[-5] == alvo) for r in efeitos) for op, a, b in regra)


def achar(conv, final, tab):
    """(resposta, recurso) de um poder convertido na tabela do kit: tem | outro número (mesmo nome) | falta"""
    for forma, rec in tab:
        fs = formas(final, rec, conv.get("arma")) if forma == conv["forma"] else []
        if fs and any(all(cumpre(r, conv["dur"], n, ef) for n, ef in fs) for r in (conv["regra"], conv.get("ou")) if r):
            return "tem", rec
    if any(rec == conv.get("homonimo") for _, rec in tab):
        return "outro número", conv["homonimo"]
    return "falta", ""


def perdas(base, tab):
    """[(recurso, níveis)] que a classe pura dá e o kit não; mais o expulsar mortos-vivos apagado"""
    out = []
    for k_, niveis in sorted(base.items()):
        tem = list(tab.get(k_, []))
        falta = [n for n in niveis if not (n in tem and not tem.remove(n))]
        if falta and len(tab.get(k_, [])) < len(niveis):
            out.append((k_[1], falta))
    if ("AP", SEM_EXPULSAR) in tab and ("AP", SEM_EXPULSAR) not in base:
        out.append((SEM_EXPULSAR, tab[("AP", SEM_EXPULSAR)]))
    return out


def alinhamentos(texto):
    ls = [x.split() for x in texto.splitlines() if x.split()]
    return {x[0]: {c for c, v in zip(ls[2], x[1:]) if v == "1"} for x in ls[3:]}


def dominios(texto):
    """{coluna: [(nível, magia)]} da LISTDOMN; linha com ** está desligada no próprio IWD2"""
    ls = [x.split() for x in texto.splitlines() if x.split()]
    out = {c: [] for c in ls[2][:-1]}
    for x in ls[3:]:
        for c, v in zip(ls[2][:-1], x[1:-1]):
            if v != "0" and not x[-1].startswith("*"):
                out[c].append((int(v), x[-1].lower()))
    return {c: sorted(v) for c, v in out.items()}


def copia(p):
    """nome da cópia de sacerdote de uma magia de mago: spwi507 -> uvw507 (por que cópia: dominios_iwd2.tph)"""
    return "uvw" + p[4:]


def do_menu(fonte, ps):
    """a magia que entra no menu: a de sacerdote se houver; Identificar vira o poder do 1º remendo; senão a cópia da de mago"""
    if "spwi110" in ps:
        return "uvk2285"
    tipo = {p: struct.unpack_from("<H", fonte.ler(p, "spl"), 0x1C)[0] for p in ps}
    s = [p for p in ps if tipo[p] == 2]
    if s:
        return s[0]
    if not (ps[0].startswith("spwi") and tipo[ps[0]] == 1):
        raise ValueError(f"{ps[0]} não é magia de sacerdote nem de mago")
    return copia(ps[0])


def menus(final, dom, pares):
    """[(kit, menu, nível do clérigo, [magias])]: nível N de magia chega no nível 2N-1 de clérigo; o que está por criar (P93) fica fora"""
    out = []
    for i, (kit, (_, col, _, _)) in enumerate([x for x in KITS.items() if x[1][1]], 1):
        for nv in range(1, 10):
            ms = [do_menu(final, pares[m]) for n, m in dom[col] if n == nv and pares.get(m)]
            if ms:
                out.append((kit, f"uvg{i}{nv}", 2 * nv - 1, list(dict.fromkeys(ms))))
    return out


CITA = {206, 318, 321, 324}  # proteção e remoção: quem cita a original tem de citar a cópia


def efeitos(d, ext):
    """[(efeito, recurso, os outros bytes)] de magia, item ou criatura"""
    if ext == "cre":
        if len(d) < 0x2D4:
            return []
        eo, n = struct.unpack_from("<II", d, 0x2C4)
        tam, po, pr = (264, 8, 40) if d[0x33] == 1 else (48, 0, 20)
        fim = min(eo + n * tam, len(d))
    elif len(d) < 0x72:
        return []
    else:
        eo, tam, po, pr, fim = struct.unpack_from("<I", d, 0x6A)[0], 48, 0, 20, len(d)
    return [(struct.unpack_from("<H", d, e + po)[0], h.texto(d[e + pr:e + pr + 8]).lower(), bytes(d[e:e + pr] + d[e + pr + 8:e + tam])) for e in range(eo, fim - tam + 1, tam)]


def deve_citar(nome, ext, d, copias):
    """{(efeito, original)} que o arquivo cita e que precisa valer para a cópia; na criatura o 321 só age quando ela aparece"""
    return {(o, r) for o, r, _ in efeitos(d, ext) if r in copias and o in ({206} if ext == "cre" else CITA) and (o == 321 or r != nome)}


def copias_de(ms):
    """{original: cópia}"""
    return {"spwi" + m[3:]: m for x in ms for m in x[3] if m.startswith("uvw")}


def citam(leitor, copias):
    """[(arquivo, efeito, original)] do jogo inteiro; a cópia da magia herda o que a original cita"""
    out = []
    for ext in ("spl", "itm", "cre"):
        for n in sorted({x.lower() for x in leitor.nomes(ext)}):
            d = leitor.ler(n, ext)
            if not d:
                continue
            c = sorted(deve_citar(n, ext, d, copias))
            out += [(f"{n}.{ext}", o, r) for o, r in c]
            if ext == "spl" and n in copias:
                out += [(f"{copias[n]}.spl", o, r) for o, r in c]
    return out


def dados_tph(ms, cita):
    """o dominios_dados.tph"""
    copias = copias_de(ms)
    t = ["// Gerado por kits_iwd2.py --dominios; não editar à mão. Vale só para a instalação lida.", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uvg_copia BEGIN"]
    t += [f"  ~{de}~ => ~{para}~" for de, para in sorted(copias.items())]
    t += ["END", "// arquivo, efeito, original => cópia", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uvg_cita BEGIN"]
    t += [f"  ~{a}~, ~{o}~, ~{r}~ => ~{copias[r]}~" for a, o, r in cita]
    t += ["END", "// kit, menu, nível do clérigo, 1ª magia => 2ª magia", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uvg_menu BEGIN"]
    t += [f"  ~{k}~, ~{m}~, ~{n}~, ~{p[0]}~ => ~{p[1] if len(p) > 1 else ''}~" for k, m, n, p in ms]
    return "\n".join([*t, "END"]) + "\n"


def dado(final, tab, pares):
    """o kit dá alguma das magias como poder (igual em conteúdo) ou num menu de escolha (efeito 214)?"""
    alvo = {final.conteudo(p) for p in pares}
    for forma, rec in tab:
        if forma != "GA":
            continue
        if final.conteudo(rec) in alvo or any(h.mesmos_numeros(final, p, final, rec) for p in pares):
            return rec
        d = final.ler(rec, "spl")
        for e in [e for _, _, f in h.magia(d)["niveis"] for e in f if e["op"] == 214] if d else []:
            lista = {c.lower() for x in h.linhas(final.ler(e["rec"], "2da")) for c in x}
            if lista & set(pares) or "spwi110" in pares and "uvk2285" in lista:
                return rec
            for p in pares:  # a cópia só vale com o tipo de sacerdote e os mesmos números
                c = copia(p)
                if c in lista and (x := final.ler(c, "spl")) and x[0x1C] == 2 and h.mesmos_numeros(final, p, final, c):
                    return rec
    return ""


def armas(texto, kit, pura):
    """[(arma, kit, classe pura)] onde o kit pode menos"""
    ls = [x.split() for x in texto.splitlines() if x.split()]
    a, b = ls[2].index(kit) + 1, ls[2].index(pura) + 1
    return [(x[0], int(x[a]), int(x[b])) for x in ls[3:] if len(x) > max(a, b) and int(x[a]) < int(x[b])]


def duplas(texto, kit, pura):
    """[classe] com que a classe pura pode ser dupla e o kit não; [] se o kit não tem linha própria"""
    ls = [x.split() for x in texto.splitlines() if x.split()]
    t = {x[0]: x[1:] for x in ls[3:]}
    return [c for c, a, b in zip(ls[2], t[kit], t[pura]) if a < b] if kit in t and pura in t else []


def das_fichas(kit, tabela, magia, trocas):
    """o que falta ao kit e das fichas? O poder novo da classe pura e so dela (o kit tem a ficha dele), e o do jogo que a ficha DESTE kit trocou nao se perdeu"""
    return cl.dono("GA_" + magia) is not None or magia.upper() in trocas.get(tabela, {})


def medir(iwd2, final, conv, pares, nomes, trocas=()):
    """{kit: {...}}; iwd2 e final são Fonte; pares = {magia do IWD2: [arquivos na saga]}"""
    txt = lambda f, n: (f.ler(n, "2da") or b"").decode("latin-1")  # noqa: E731
    clabs, trocas = h.kits(final.ler("kitlist", "2da")), dict(trocas)
    al2, al, dom = alinhamentos(txt(iwd2, "alignmnt")), alinhamentos(txt(final, "alignmnt")), dominios(txt(iwd2, "listdomn"))
    out = {}
    for kit, (origem, col, clabcl, pura) in KITS.items():
        tab = h.poderes(final.ler(clabs[kit], "2da")) if kit in clabs else {}
        r = {"poderes": [], "nao_da": [], "perdas": [], "armas": [], "duplas": [], "alinhamento": sorted(al2[origem] - al.get(kit, set())), "dominio": [], "sem conversao": []}
        do_kit = [n for n, c in conv.items() if kit in c["kit"].split()]
        # poder da CLABCL que ninguém converteu: não pode passar calado
        dados = {n for (_, n) in h.poderes(iwd2.ler(clabcl, "2da"))} - {VAZIO} if clabcl else set()
        r["sem conversao"] = sorted(n for n in dados - set(do_kit) if iwd2.conteudo(n) not in {iwd2.conteudo(x) for x in do_kit if ":" not in x})  # o Oghma cita o mesmo poder com dois nomes
        for n in do_kit:
            if "nao_da" in conv[n]:
                r["nao_da"].append(n)
            else:
                r["poderes"].append((n, *achar(conv[n], final, tab)))
        if pura:
            r["perdas"] = [x for x in perdas(h.poderes(final.ler(pura, "2da")), tab) if not das_fichas(kit, clabs.get(kit), x[0], trocas)]
            r["armas"] = armas(txt(final, "weapprof"), kit, PURA[pura])
            r["duplas"] = duplas(txt(final, "dualclas"), kit, PURA[pura])
        for nivel, m in dom.get(col, []):
            ps = pares.get(m, [])
            r["dominio"].append((nivel, m, nomes.get(m, m), ps, dado(final, tab, ps) if ps else ""))
        base = {x[1] for x in h.poderes(final.ler(pura, "2da"))} if pura else set()
        r["a mais"] = sorted({x[1] for x in tab} - base - {p[2] for p in r["poderes"] if p[1] == "tem"} - {d[4] for d in r["dominio"] if d[4].startswith("uvg")} - {"cdhlysym", SEM_EXPULSAR}) if pura else []
        out[kit] = r
    return out


def contar(m):
    """{assunto: quantos faltam}"""
    return {"poder": sum(p[1] != "tem" for r in m.values() for p in r["poderes"]), "perda": sum(len(r["perdas"]) + len(r["armas"]) + len(r["duplas"]) for r in m.values()),
            "alinhamento": sum(len(r["alinhamento"]) for r in m.values()), "dominio": sum(not d[4] for r in m.values() for d in r["dominio"] if d[3]),
            "sem conversao": sum(len(r["sem conversao"]) for r in m.values())}


def tabela(m, conv, base):
    t = ["# Kits do Icewind Dale 2: original, conversão e o que a saga tem (P96)", "", f"Gerado por `kits_iwd2.py`; não editar à mão. Base lida: `{base}`.", "",
         "## Poderes", "", "| Kit | Poder | IWD2 | 2ª edição | Por quê | Na saga |", "|---|---|---|---|---|---|"]
    for kit, r in m.items():
        for n, resp, rec in r["poderes"]:
            c = conv[n]
            t.append(f"| {kit} | {c['nome']} (`{n}`) | {c['original']} | {c['convertido']} | {c['motivo'] or 'igual'} | **{resp}** {f'(`{rec}`)' if rec else ''} |")
    t += ["", "## O que não se converte", "", "| Kit | Poder | IWD2 | Motivo |", "|---|---|---|---|"]
    t += [f"| {c['kit']} | {c['nome']} | {c['original']} | {c['nao_da']} |" for c in conv.values() if "nao_da" in c]
    t += ["", "## Desvantagens que o IWD2 não tem", "", "| Kit | Perdeu da classe pura | Arma com menos pontos | Classe dupla proibida |", "|---|---|---|---|"]
    t += [f"| {k} | {'; '.join(f'`{p}` nível {n[0]}' + (f' e mais {len(n) - 1}' if len(n) > 1 else '') for p, n in r['perdas']) or '-'} | "
          f"{'; '.join(f'{a} {x} em vez de {y}' for a, x, y in r['armas']) or '-'} | {', '.join(r['duplas']) or '-'} |" for k, r in m.items() if r["perdas"] or r["armas"] or r["duplas"]]
    t += ["", "## Alinhamento que o IWD2 aceita e a saga não", ""] + [f"- {k}: {', '.join(r['alinhamento'])}" for k, r in m.items() if r["alinhamento"]]
    t += ["", "## Poderes do mod que o IWD2 não tem (saem no 1370 os sem fonte, P199)", ""] + [f"- {k}: {', '.join(f'`{x}`' for x in r['a mais'])}" for k, r in m.items() if r["a mais"]]
    t += ["", "## Magias de domínio (1 por dia em cada nível, à escolha entre as duas)", "", "| Kit | Nível | Magia | Na saga existe como | O kit dá |", "|---|---|---|---|---|"]
    t += [f"| {k} | {n} | {nome} (`{x}`) | {', '.join(f'`{p}`' for p in ps) or '**por criar (P93)**'} | {f'`{q}`' if q else 'não'} |" for k, r in m.items() for n, x, nome, ps, q in r["dominio"]]
    return "\n".join(t) + "\n"


def abrir(jogo, pasta):
    """(Fonte do IWD2, Fonte da saga, {magia do IWD2: pares}, {magia: nome em inglês})"""
    sys.path.insert(0, str(h.EET / "ferramentas"))
    import magias_iwd2 as mi  # noqa: PLC0415
    from conferir_magias import ensinadas, levantar, magias  # noqa: PLC0415
    from eet_ptbr import ler_tlk  # noqa: PLC0415
    from lojas_itens import Leitor  # noqa: PLC0415
    from origem_override import TIPOS  # noqa: PLC0415
    from usos_uma_vez import sem_guarda  # noqa: PLC0415
    l, j = sem_guarda(Leitor(jogo)), mi.JogoIwd2(pasta)  # o 2970 poe uma marca entre a tabela e o poder
    over = {p.name.lower(): p for d in Path(pasta).iterdir() if d.name.lower() == "override" for p in d.iterdir()}
    en, m, por_nome = ler_tlk(jogo / "lang/en_US/dialog.tlk"), magias(l), {}
    for n in m:
        i = struct.unpack_from("<i", l.ler(n, "spl"), 8)[0]
        if 0 <= i < len(en) and en[i].strip():
            por_nome.setdefault(mi.norm(en[i]), []).append(n)
    tem, _ = levantar(m, ensinadas(l))
    cruz = mi.cruzar(mi.do_iwd2(pasta), m, (tem[1] | tem[2]) - mi.escondidas(l), por_nome, mi.nossas(l.ler("spell", "ids").decode("latin-1")))
    ler2 = lambda n, e: over[f"{n}.{e}"].read_bytes() if f"{n}.{e}" in over else j.conteudo(n, TIPOS[e])  # noqa: E731
    return h.Fonte(ler2), h.Fonte(lambda n, e: l.ler(n, e) or None), {x[0]: x[4] for x in cruz if x[3] in ("nome", "par", "equivale")}, {x[0]: x[1] for x in cruz}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--iwd2", type=Path, default=h.EET / "Icewind Dale 2")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--dominios", type=Path)
    a = ap.parse_args(argv)
    conv = json.loads(CONVERSOES.read_text())
    try:
        iwd2, final, pares, nomes = abrir(a.jogo, a.iwd2)
        if a.dominios:
            ms = menus(final, dominios(iwd2.ler("listdomn", "2da").decode("latin1")), pares)
            from lojas_itens import Leitor  # noqa: PLC0415,F811
            cita = citam(Leitor(a.jogo), copias_de(ms))
            a.dominios.write_text(dados_tph(ms, cita))
            print(f"{len(ms)} menus, {sum(len(x[3]) for x in ms)} magias, {len(copias_de(ms))} cópias, {len({x[0] for x in cita})} arquivos citam as originais")
            return 0
        from lojas_itens import Leitor  # noqa: PLC0415
        l = Leitor(a.jogo)
        m = medir(iwd2, final, conv, pares, nomes, cl.no_lugar(l) if cl.instalado(l) else {})
    except (OSError, ValueError, KeyError) as e:
        print("não deu para ler:", repr(e))
        return 2
    if a.md:
        a.md.write_text(tabela(m, conv, a.jogo.name))
    if a.json:
        a.json.write_text(json.dumps(m, ensure_ascii=False, indent=0))
    c = contar(m)
    print(f"{len(m)} kits do IWD2; falta:", ", ".join(f"{k} {v}" for k, v in c.items()), "| magias de domínio por criar no P93 (não reprovam):", sum(not d[3] for r in m.values() for d in r["dominio"]))
    for kit, r in m.items():
        print(f"{kit}:", "; ".join(f"{conv[n]['nome']} {resp}" for n, resp, _ in r["poderes"]) or "sem poder próprio", "| perdeu", r["perdas"], r["armas"], r["duplas"],
              "| alinhamento", r["alinhamento"], "| domínio dado", sum(bool(d[4]) for d in r["dominio"]), "de", len(r["dominio"]), r["sem conversao"] or "")
    return int(any(c.values()))


if __name__ == "__main__":
    sys.exit(main())
