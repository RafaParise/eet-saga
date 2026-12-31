#!/usr/bin/env python3
"""titulos.py - P385 a P388: a lista de título e toque dos seis e de cada recrutável, com toda fonte conferida no jogo. Só lê o jogo; nada é mudado nele.

Os dados moram em docs/titulos/titulos.json. Confere: todo recrutável do pdialog.2da está na lista, e ninguém a mais; o trecho citado está mesmo naquela fala; o poder que ele "já tem"
está em todas as fichas dele; título único e que cabe na tela; toque novo sempre com um ganho e uma perda (ou limite por dia); a página do livro tem aquele kit.
Uso: python3 ferramentas/titulos.py JOGO [--escrever]      (--escrever refaz docs/TITULOS-E-TOQUES.md)
Saída 0 = tudo confere; 1 = alguma fonte não confere.
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_recrutaveis as m  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
DADOS, DOC, BIOS = RAIZ / "docs/titulos/titulos.json", RAIZ / "docs/TITULOS-E-TOQUES.md", RAIZ / "docs/biografias"
LIVROS = Path.home() / ".cache/eet-livros"
RACA = {1: "humano", 2: "elfo", 3: "meio-elfo", 4: "anão", 5: "halfling", 6: "gnomo", 7: "meio-orc"}
CLASSE = {1: "mago", 2: "guerreiro", 3: "clérigo", 4: "ladrão", 5: "bardo", 6: "paladino", 8: "guerreiro e clérigo", 9: "guerreiro e ladrão", 11: "druida", 12: "mateiro",
          13: "mago e ladrão", 14: "clérigo e mago", 15: "clérigo e ladrão", 16: "guerreiro e druida", 19: "feiticeiro", 20: "monge", 21: "xamã"}
ESCOLA = {0x80: "conjurador", 0x200: "encantador", 0x400: "ilusionista", 0x800: "invocador", 0x1000: "necromante", 0x80000000: "mago desvairado"}
CABE = 26  # letras: o rótulo da classe tem 264 pontos, e o maior nome de hoje que cabe nele tem 25
COPIA = re.compile(r"e\d\d|a|.*dead")  # copia inimiga dentro dos Fossos e cadaver: tem o nome do recrutavel e nao entra na equipe
VEREDITOS = ("título", "título e toque", "muda a especialização", "fica")


def junto(t):
    return " ".join(t.split())


def levantar(l):
    """{recrutável: {nome, classes, poderes que estão em todas as fichas, quantas fichas}}"""
    kits = {int(x[0]): l.txt(int(x[3])) for x in map(str.split, l.ler("kitlist", "2da").decode("latin-1").splitlines()[3:]) if len(x) > 3 and x[0].isdigit() and x[3].isdigit()}
    out = {}
    for q, c, _i, _p in m.fichas(l):
        if COPIA.fullmatch(c):
            continue
        d = l.ler(c, "cre")
        k = struct.unpack_from("<I", d, 0x244)[0]
        k = (k & 0xFFFF) << 16 | k >> 16
        o, n = struct.unpack_from("<II", d, 0x2A0)
        inatos = {res(d[o + 12 * i:o + 12 * i + 8]).lower() for i in range(n)}
        kit = kits.get(k & 0xFFF) if k >> 12 == 4 and k & 0xFFF else ESCOLA.get(k)
        classe = CLASSE.get(d[0x273], f"classe {d[0x273]}") + (f" ({kit})" if kit else "")
        x = out.setdefault(q, {"nome": l.txt(struct.unpack_from("<I", d, 8)[0]), "classes": collections.Counter(), "poderes": inatos, "fichas": 0, "raca": RACA.get(d[0x272], "")})
        x["classes"][classe] += 1
        x["poderes"] &= inatos
        x["fichas"] += 1
    return out


def tem_perda(toque):
    """o toque não pode ser só ganho: ou traz um menos, ou é por dia, ou troca uma coisa por outra"""
    return bool(re.search(r"-\d|por dia|no lugar d", toque))


def pagina(livro):
    """título da página do livro, ou None se ela não foi lida"""
    sigla, num, _ = livro
    arq = next(iter(LIVROS.glob(f"*{sigla}*DD{num}*")), None)
    return arq.read_bytes().decode("cp1252", "replace") if arq else None


def conferir(dados, jogo, fala, poder=None, livro=pagina, bios=BIOS):
    ruim, rec = [], dados["recrutaveis"]
    ruim += [f"{q}: recrutável sem linha na lista" for q in sorted(set(jogo) - set(rec))] + [f"{q}: na lista, e não é recrutável" for q in sorted(set(rec) - set(jogo))]
    vistos = collections.Counter(x["titulo"] for x in [*rec.values(), *dados["seis"]] if x["titulo"])
    ruim += [f"título repetido: {t}" for t, n in vistos.items() if n > 1]
    ruim += [f"título não cabe ({len(t)} letras): {t}" for t in vistos if len(t) > CABE]
    for q, x in rec.items():
        if x["veredito"] not in VEREDITOS or (x["veredito"] == "fica") == bool(x["titulo"]):
            ruim.append(f"{q}: veredito '{x['veredito']}' não combina com o título '{x['titulo']}'")
        if x["titulo"] and not x["jogo"]:
            ruim.append(f"{q}: título sem fonte no jogo")
        if bool(x["toque"]) != (x["veredito"] in VEREDITOS[1:3]):
            ruim.append(f"{q}: toque e veredito não combinam")
        if x["toque"] and not (x["toque_de"] and tem_perda(x["toque"])):
            ruim.append(f"{q}: toque sem fonte ou só com ganho")
        ruim += [f"{q}: a fala {n} não diz \"{t}\"" for n, t in x["jogo"] if t not in junto(fala(n))]
        ruim += [f"{q}: {s} não está em todas as fichas" for s in x["ja_tem"] if q in jogo and s not in jogo[q]["poderes"]]
        if x["livro"] and x["livro"][2].lower() not in (livro(x["livro"]) or "").lower():
            ruim.append(f"{q}: a página {x['livro'][:2]} não foi lida ou não é de {x['livro'][2]}")
    for s in dados["seis"]:
        t = junto((bios / f"{s['ficha']}.txt").read_text(encoding="utf-8"))
        ruim += [f"{s['quem']}: a biografia não diz \"{x}\"" for x in s["trechos"] if x not in t]
        if max(map(len, (s["titulo"], s["outra"], s.get("terceira", "")))) > CABE:
            ruim.append(f"{s['quem']}: título não cabe")
    return ruim


def link(livro):
    return f"[{livro[2]}](https://regalgoblins.com/2erules/{livro[0]}/DD{livro[1]}.htm)" if livro else ""


def escrever(dados, jogo, nome_do_poder):
    rec = dados["recrutaveis"]
    conta = collections.Counter(x["veredito"] for x in rec.values())
    s = ["# Título e toque de cada um: a lista para o Rafael ler (P385 a P388)", "",
         "Gerado por `ferramentas/titulos.py JOGO --escrever` a partir de `docs/titulos/titulos.json`. **Proposta: nada disto está no jogo.**", "",
         f"São {len(rec)} recrutáveis e os seis: {conta['título']} só com título, {conta['título e toque']} com título e um toque novo, {conta['muda a especialização']} que muda a especialização, {conta['fica']} que ficam como estão.", "",
         "Regra: a classe de base fica. Quem já tem poder só dele desde o original recebe apenas o título. Todo toque novo traz um ganho e uma perda, ou só vale algumas rodadas por dia. **As contas de equilíbrio (P341) não foram feitas:** entram depois que ele escolher.", "",
         "## Os seis", "", "| Quem | Título | Outras opções | Por quê | No texto dele |", "|---|---|---|---|---|"]
    s += [f"| {x['quem']} | **{x['titulo']}** | {'; '.join(filter(None, [x['outra'], x['terceira']]))} | {x['porque']} | {'; '.join(chr(34) + t.replace(chr(34), chr(39)) + chr(34) for t in x['trechos'])} |" for x in dados["seis"]]
    s += ["", "O toque dos seis são os poderes do P370 e o feitiço do P378.", ""]

    def nome(q):
        return "Hexxat (a falsa)" if q == "ohhfak" else "Branwen" if q == "branwen" else "Wilson" if q == "wilson" else jogo[q]["nome"]

    def fonte(x):
        return "; ".join([f"fala {n}" for n, _ in x["jogo"]] + ([link(x["livro"])] if x["livro"] else []))

    for v, titulo in (("muda a especialização", "Muda a especialização"), ("título e toque", "Título e um toque novo")):
        s += [f"## {titulo}", "", "| Quem | Hoje | Título | Outra opção | Toque | De onde vem | Fonte |", "|---|---|---|---|---|---|---|"]
        s += [f"| {nome(q)} | {', '.join(jogo[q]['classes'])} | **{x['titulo']}** | {x['outra']} | {x['toque']} | {x['toque_de']}{'. ' + x['obs'] if x['obs'] else ''} | {fonte(x)} |" for q, x in sorted(rec.items()) if x["veredito"] == v] + [""]
    s += ["## Só o título", "", "| Quem | Hoje | Título | Outra opção | O que ele já tem de seu | Fonte |", "|---|---|---|---|---|---|"]
    s += [f"| {nome(q)} | {', '.join(jogo[q]['classes'])} | **{x['titulo']}** | {x['outra']} | {'. '.join(filter(None, [', '.join(nome_do_poder(p) for p in x['ja_tem']), x['obs']]))} | {fonte(x)} |" for q, x in sorted(rec.items()) if x["veredito"] == "título"]
    s += ["", "## Ficam como estão", ""] + [f"- **{nome(q)}:** {x['obs']}" for q, x in sorted(rec.items()) if x["veredito"] == "fica"]
    s += ["", (RAIZ / "docs/titulos/mods.md").read_text(encoding="utf-8").rstrip(), ""]
    return "\n".join(s)


def main(argv=None):
    a = argv or sys.argv[1:]
    l, dados = Leitor(Path(a[0])), json.loads(DADOS.read_text(encoding="utf-8"))
    jogo = levantar(l)
    ruim = conferir(dados, jogo, l.txt)
    print(*ruim, f"{len(jogo)} recrutáveis no jogo, {len(dados['recrutaveis'])} na lista, {sum(len(x['jogo']) for x in dados['recrutaveis'].values())} trechos conferidos; {len(ruim)} faltas", sep="\n")
    if "--escrever" in a and not ruim:
        DOC.write_text(escrever(dados, jogo, lambda p: l.txt(struct.unpack_from("<I", l.ler(p, "spl"), 8)[0])), encoding="utf-8")
        print(DOC)
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
