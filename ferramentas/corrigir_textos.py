#!/usr/bin/env python3
"""corrigir_textos.py - conserta erros de traducao e digitacao nos textos pt-BR do jogo JA INSTALADO (P46, 24/12/2026).

As trocas ficam em traducao/correcoes_tlk.json (trecho errado, trecho certo, por que). Vale para o dialog.tlk e o dialogf.tlk;
so muda o trecho, nunca a posicao nem o resto do texto. Troca tambem os textos inteiros de traducao/restos_ingles.json (P19: o que o jogador ve e
sobrou em ingles), achados pela impressao digital do ingles. As biografias da equipe dele (P97) sao escritas por ele: voltam sempre letra por letra ao .bio. Rodar de novo nao muda nada. O instalar_mods.py chama no fim.

  python3 ferramentas/corrigir_textos.py PASTA_DO_JOGO [--aplicar | --desfazer | --conferir]     (--desfazer so volta os trechos)
Saidas: 0 certo; 1 (--conferir) sobrou erro ou a correcao nao esta no jogo; 2 nao deu para rodar.
"""
import argparse
import bisect
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402
import instalar_mods as I  # noqa: E402

LISTA = Path(__file__).resolve().parent.parent / "traducao" / "correcoes_tlk.json"


def trocas(arq=LISTA):
    pares = [(a, b) for a, b, _ in json.loads(Path(arq).read_text(encoding="utf-8"))["trocas"]]
    for a, b in pares:
        if a in b:
            raise ValueError(f"troca que se repete sozinha: {a!r}")
    return pares


RESTOS = LISTA.with_name("restos_ingles.json")


def digital(bruto):
    return hashlib.sha1(bruto.replace(b"\r\n", b"\n").strip()).hexdigest()[:16]


def restos(arq=RESTOS):
    return json.loads(Path(arq).read_text(encoding="utf-8"))["textos"]


def traduzir_restos(entradas, lista):
    """(entradas novas, [(posicao, 'texto em ingles', comeco do portugues)])"""
    out, feitas = [], []
    for i, (cab, bruto) in enumerate(entradas):
        pt = lista.get(digital(bruto)) if len(bruto) > 2 else None
        if pt:
            bruto = entradas[int(pt[1:])][1] if pt[0] == "=" else pt.encode()
            feitas.append((i, "(em ingles)", bruto[:50].decode("utf-8", "ignore")))
        out.append((cab, bruto))
    return out, feitas


def corrigir(entradas, pares):
    """(entradas novas, [(posicao, errado, certo)])."""
    bytes_ = [(a.encode(), b.encode()) for a, b in pares]
    out, feitas = [], []
    for i, (cab, bruto) in enumerate(entradas):
        for (a, b), (ta, tb) in zip(bytes_, pares):
            if a in bruto:
                bruto = bruto.replace(a, b)
                feitas.append((i, ta, tb))
        out.append((cab, bruto))
    return out, feitas


def so_se_houver(arq=LISTA):
    """[(errado, certo)] de texto que so existe com os nossos componentes: troca igual, mas a falta dele numa versao mais velha nao e erro"""
    return [tuple(x[:2]) for x in json.loads(Path(arq).read_text(encoding="utf-8")).get("so_se_houver", [])]


def presas(arq=LISTA):
    """[(titulo, errado, certo)]: trocas que so valem no texto cuja 1a linha e o titulo (numeros de magia, comuns demais para trocar no jogo todo)"""
    return [tuple(x[:3]) for x in json.loads(Path(arq).read_text(encoding="utf-8")).get("no_texto", [])]


def corrigir_presas(entradas, regras):
    out, feitas = [], []
    for i, (cab, bruto) in enumerate(entradas):
        titulo = bruto.replace(b"\r\n", b"\n").split(b"\n", 1)[0].strip()
        for t, a, b in regras:
            # o novo pode conter o velho ("4,5 m" dentro de "14,5 m" nao; "Raio de 4 m" em "Raio de 4 metros" sim): so troca se o novo ainda nao esta la
            if titulo == t.encode() and a.encode() in bruto and b.encode() not in bruto:
                bruto = bruto.replace(a.encode(), b.encode())
                feitas.append((i, f"{t}: {a}", b))
        out.append((cab, bruto))
    return out, feitas


def numeradas(arq=LISTA):
    """[(numero do texto, linha errada, linha certa)]: textos do jogo original, cujo numero nunca muda (descricao de item nao tem titulo)"""
    return [tuple(x[:3]) for x in json.loads(Path(arq).read_text(encoding="utf-8")).get("no_numero", [])]


def corrigir_numeradas(entradas, regras):
    out, feitas = list(entradas), []
    for i, a, b in regras:
        if i >= len(out):  # texto que so existe com os mods
            continue
        cab, bruto = out[i]
        linhas = bruto.split(b"\n")
        for n, l in enumerate(linhas):
            if l.strip(b" -\r") == a.encode():  # a linha inteira: "Peso: 1" nao pode casar com "Peso: 15"
                linhas[n] = l.replace(a.encode(), b.encode())
                feitas.append((i, a, b))
                break
        out[i] = (cab, b"\n".join(linhas))
    return out, feitas


NOMES = LISTA.with_name("nomes_no_texto.json")
ARTIGO = {"m": "o", "f": "a", "mp": "os", "fp": "as"}
CONTRAI = {"de": "d", "em": "n", "a": "", "por": "pel"}
PREP = {f + x: base for base, f in (("de", "d"), ("em", "n"), ("por", "pel")) for x in ("o", "a", "os", "as")} | {"ao": "a", "à": "a", "aos": "a", "às": "a"} | {x: x for x in ("de", "em", "por")}
FIRME = re.compile(r"\b(?:que|não|você|vocês|um|uma|os|com|para|seu|sua|por|do|da|dos|das|de|se|eu|ele|ela|em|na|nos|ao|aos|à|às|pelo|pela|é|está|são|foi|o|sobre|posso|onde|como|mais|isso|meu|minha|mas|até)\b|[ãõçáéíóúâêô]", re.I)


INGLES = re.compile(r"\b(?:the|and|you|your|is|are|was|to|with|for|this|that|now|by|from)\b", re.I)


def nomes(arq=NOMES):
    return [tuple(x) for x in json.loads(Path(arq).read_text(encoding="utf-8"))["nomes"]]


def _antes(palavra, genero):
    """a preposicao ou o artigo de antes do nome, no genero do nome em portugues"""
    p = palavra.lower()
    if genero == "0":  # nome sem artigo: "do Umbreterna" vira "de Umbreterna"
        novo = {"do": "de ", "no": "em ", "ao": "a ", "pelo": "por ", "o": ""}.get(p, palavra + " ")
    elif p in PREP:
        base, art = PREP[p], ARTIGO[genero]
        novo = (CONTRAI[base] + art if base != "a" else "à" + art[1:] if art[0] == "a" else "a" + art) + " "
    elif p in ("para", "até"):
        novo = f"{p} {ARTIGO[genero]} "
    else:
        novo = ARTIGO[genero] + " " if p in ("o", "os", "a", "as") else palavra + " "
    return novo[:1].upper() + novo[1:] if palavra[0].isupper() else novo


PROTEGE = ("Diário de Icewind Dale", "emblema de Icewind Dale")  # aqui e o titulo do jogo, como nos outros cinco diarios, nao o lugar


def corrigir_nomes(entradas, lista):
    """troca o nome em ingles que sobrou dentro de texto em portugues; texto sem portugues nenhum so muda se for o proprio nome (titulo)"""
    regras = []
    for en, pt, g in lista:
        antes = "" if g == "=" else r"(?:\b((?i:d[eoa]s?|em|n[oa]s?|a[os]?|aos|à|às|os|o|por|pel[oa]s?|para|até))( [\"“*']{0,2}| ))?" if g != "0" else r"(?:\b(do|no|ao|pelo|o)( ))"
        borda = r"\b" if en[0].isalnum() else ""
        regras.append((en.encode(), re.compile(antes + borda + re.escape(en) + (r"(?!\w)" if en[-1].isalnum() and not en.endswith("Fangs") else ""),
                                               re.I if g == "0" else 0), en, pt, g))
    out, feitas = list(entradas), []
    comeco, tudo = [0], b"\0".join(b for _, b in entradas)  # uma busca por nome no texto todo: 15 s viram 3
    for _, b in entradas:
        comeco.append(comeco[-1] + len(b) + 1)
    alvo = set()
    for chave in {r[0] for r in regras}:
        k = tudo.find(chave)
        while k >= 0:
            alvo.add(bisect.bisect_right(comeco, k) - 1)
            k = tudo.find(chave, comeco[bisect.bisect_right(comeco, k)])
    titulos = {r[2] for r in regras}
    for i in sorted(alvo):
        cab, bruto = entradas[i]
        texto = None
        for chave, rx, en, pt, g in regras:
            if chave not in bruto:
                continue
            if texto is None:
                texto = bruto.decode("utf-8", "surrogateescape")
                for n, t in enumerate(PROTEGE):
                    texto = texto.replace(t, f"\x01{n}\x01")
                if not FIRME.search(texto) and INGLES.search(texto) and texto.strip().strip('"') not in titulos:
                    break  # texto inteiro em ingles: e do restos_ingles.json, nao daqui

            def troca(m, pt=pt, g=g):
                if g == "=" or not m[1]:
                    return pt
                fim = m[2][1:]
                novo = _antes(m[1], g)
                if g == "0" and not novo and m[1][0].isupper():
                    return pt[0].upper() + pt[1:]
                return novo + fim + pt
            novo = rx.sub(troca, texto)
            if novo != texto:
                feitas.append((i, en, pt))
                texto = novo
        if texto is not None:
            for n, t in enumerate(PROTEGE):
                texto = texto.replace(f"\x01{n}\x01", t)
            out[i] = (cab, texto.encode("utf-8", "surrogateescape"))
    return out, feitas


CONCORDANCIA = LISTA.with_name("concordancia.json")


def corrigir_concordancia(entradas, pares):
    """artigo errado + palavra -> artigo certo, com fronteira de palavra ("um arma" nao toca em "um armazem"); a maiuscula do comeco fica"""
    certo = {(a, p): b for a, p, b in pares}
    acha = re.compile(r"(?<![\w-])(" + "|".join(sorted({a for a, _, _ in pares}, key=len, reverse=True)) + r") (" + "|".join(sorted({p for _, p, _ in pares}, key=len, reverse=True)) + r")(?![\w-])", re.I)
    out, feitas = [], []
    for i, (cab, bruto) in enumerate(entradas):
        def troca(m, i=i):
            b = certo.get((m[1].lower(), m[2].lower()))
            if not b:
                return m[0]
            novo = f"{b.capitalize() if m[1][0].isupper() else b} {m[2]}"
            feitas.append((i, m[0], novo))
            return novo
        texto = bruto.decode("utf-8", "surrogateescape")
        novo = acha.sub(troca, texto)
        out.append((cab, novo.encode("utf-8", "surrogateescape") if novo != texto else bruto))
    return out, feitas


# crase onde a gramatica nao deixa: antes de "uma", demonstrativo, pronome e verbo. As 116 da candidata lidas uma a uma em 26/12; "a uma hora" (relogio) fica, e frase em frances nao casa
CRASE = re.compile(r"(?<![\w-])([àÀ])(?= (?:est[ea]s?|ess[ea]s?|isto|isso|eles?|elas?|mim|ti|vocês?|nós|um|uma(?! hora\b)|alguém|ninguém|cada|qualquer|toda|todas|todo|todos|ajudar|dominar|ascender)(?![\w-]))")


def corrigir_crase(entradas):
    out, feitas = [], []
    for i, (cab, bruto) in enumerate(entradas):
        texto = bruto.decode("utf-8", "surrogateescape")
        novo = CRASE.sub(lambda m: "A" if m[1] == "À" else "a", texto)
        if novo != texto:
            feitas += [(i, texto[m.start():m.end() + 12], "sem crase") for m in CRASE.finditer(texto)]
        out.append((cab, novo.encode("utf-8", "surrogateescape") if novo != texto else bruto))
    return out, feitas


def corrigir_biografias(entradas, novas, feitas, bios):
    """(novas, feitas) com os textos dele iguais ao .bio, desfazendo o que qualquer troca fez neles agora ou antes. bios = {numero: bytes}"""
    novas, feitas = list(novas), [x for x in feitas if x[0] not in bios]
    for i, b in sorted(bios.items()):
        if i >= len(novas):
            raise ValueError(f"o registro da equipe aponta o texto {i}, que nao existe")
        novas[i] = (novas[i][0], b)
        if entradas[i][1] != b:
            feitas.append((i, "(biografia mexida)", b[:50].decode("utf-8", "ignore")))
    return novas, feitas


def biografias(pasta):
    """{numero do texto: biografia como o Rafael a escreveu}, do registro do equipe_padrao.py; vazio se a equipe nao esta no jogo"""
    import equipe_padrao as E
    if not (pasta / E.REGISTRO).is_file():
        return {}
    arqs = {p.name.upper(): p for p in (pasta / "characters").iterdir()}
    return {i: E.texto_bio(arqs[f"{n.upper()}.BIO"].read_bytes()) for n, i in E.ler_registro(pasta)[1].items()}


def onde_vigiar(pasta):
    """a pasta em que um WeiDU aberto atrapalha: a base inteira do jogo instalado, ou so a copia, se for _prova-* (ao lado dela moram as copias das outras sessoes; 30/12/2026)"""
    pasta = Path(pasta).resolve()
    return pasta if pasta.name.startswith("_prova-") else pasta.parent


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", type=Path)
    g = ap.add_mutually_exclusive_group()
    for x in ("--aplicar", "--desfazer", "--conferir"):
        g.add_argument(x, action="store_true")
    a = ap.parse_args(argv)
    lang = a.pasta / "lang/pt_BR"
    if not (lang / "dialog.tlk").is_file():
        print(f"NAO da: falta {lang / 'dialog.tlk'}")
        return 2
    if (a.aplicar or a.desfazer) and I.weidu_na_base(onde_vigiar(a.pasta)):
        print("NAO da: ha WeiDU aberto nesta base")
        return 2
    pares, regras, nums, mods = trocas(), presas(), numeradas(), so_se_houver()
    if a.desfazer:
        regras = [(t, b, x) for t, x, b in regras]
        nums = [(i, b, x) for i, x, b in nums]
        pares, mods = [(b, x) for x, b in pares], [(b, x) for x, b in mods]
    ruim, bios = 0, biografias(a.pasta)
    for nome in ("dialog.tlk", "dialogf.tlk"):
        if not (lang / nome).is_file():
            continue
        lingua, entradas = C.ler(lang / nome)
        novas, feitas = corrigir(entradas, pares + mods)
        novas, mais = corrigir_presas(novas, regras)
        feitas += mais
        novas, mais = corrigir_numeradas(novas, nums)
        feitas += mais
        if not a.desfazer:
            novas, mais = traduzir_restos(novas, restos())
            feitas += mais
            novas, mais = corrigir_nomes(novas, nomes())
            feitas += mais
            novas, mais = corrigir_concordancia(novas, json.loads(CONCORDANCIA.read_text(encoding="utf-8"))["pares"])
            feitas += mais
            novas, mais = corrigir_crase(novas)
            feitas += mais
        novas, feitas = corrigir_biografias(entradas, novas, feitas, bios)
        print(f"{nome}: {len(feitas)} trechos a trocar")
        for i, ta, tb in feitas if nome == "dialog.tlk" else ():
            print(f"  {i}: {ta!r} -> {tb!r}")
        if a.conferir:
            tudo = b"\0".join(b for _, b in entradas)
            faltam = [b for _, b in pares if b.encode() not in tudo]
            for f in faltam:
                print(f"  nao esta no jogo: {f!r}")
            ruim += len(feitas) + len(faltam)
        elif (a.aplicar or a.desfazer) and feitas:
            C.gravar(lang / nome, lingua, novas)
    if a.conferir:
        print(f"[{'FAIL' if ruim else 'PASS'}] {len(pares) + len(regras) + len(nums)} correcoes")
        return 1 if ruim else 0
    print("gravado" if a.aplicar or a.desfazer else "simulacao: nada gravado (use --aplicar)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
