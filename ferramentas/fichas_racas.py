#!/usr/bin/env python3
"""fichas_racas.py - P374: toda caracteristica das racas novas tem fonte, conversao e efeito do motor? Escreve docs/FICHAS-RACAS.md (so le o resto).

Dados: docs/fichas-racas.json (historia, poderes, o que ja esta no jogo) e docs/racas-jogaveis.json (os numeros do livro). Cada numero do segundo vira uma linha com fonte aqui; o que o texto livre dele diz (odio, poderes,
experiencia, tendencia, ataque natural, labirinto, moral) precisa de uma linha em "ja". Poder novo e proposta ate alguem trocar "hoje" para sim: a criacao de personagem so mostra o que o jogo tem.
Reprova: campo vazio, fonte sem link, edicao ou conversao desconhecida, historia com menos de tres fatos, raca sem linha do Baldur's Gate 3, sem papel, sem pena nenhuma, poder repetido, texto da criacao curto ou longo demais,
fato de depois de 1368 DR (o ano da saga) contado no texto.
Uso: python3 ferramentas/fichas_racas.py [--md]      saida 0 = nenhuma caracteristica sem fonte
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fichas_classes import CAMPOS, EDICOES  # noqa: E402

ATRIBUTOS = ("Força", "Destreza", "Constituição", "Inteligência", "Sabedoria", "Carisma")
LADRAO = ("furtar bolsos", "abrir fechaduras", "achar armadilhas", "mover-se em silêncio", "esconder-se")  # ouvir, escalar e ler o jogo nao tem
SOL = ("orc", "goblin", "kobold")
SRD_GRANDE = "https://www.d20srd.org/srd/monsters/ogre.htm"
PEDE = {"odio": r"^-\d no ataque contra", "poderes": r"1/dia", "experiencia": "dobro da experiencia", "tendencia": "so tendencias", "natural": "garras|cabecada", "labirinto": "labirinto", "moral": "moral"}
SAGA = 1368
TAMANHO = (300, 700)  # letras do texto da criacao


def linha(nome, regra, livro, motor, fonte, conversao="igual ao livro", edicao="2ª"):
    return {"nivel": 1, "nome": nome, "regra": regra, "edicao": edicao, "fonte": fonte, "livro": livro, "conversao": conversao, "motor": motor, "hoje": "sim"}


def dos_numeros(nome, r, pagina):
    """as linhas que saem dos numeros do livro, na ordem em que a criacao as mostra"""
    aj = ", ".join(f"{v:+d} {n}" for v, n in zip(r["ajuste"], ATRIBUTOS) if v)
    v = [linha("Atributos", f"{aj}." if aj else "Sem ajuste de atributo.", aj or "nenhum ajuste", "44, 15, 10, 19, 49 e 6", pagina),
         linha("Limites de atributo", "Atributos ao nascer, já com o ajuste: " + ", ".join(f"{n} {a} a {b}" for n, a, b in zip(ATRIBUTOS, r["min"], r["max"])) + ". O que passar do limite é cortado nele.", "mínimo e máximo por atributo", "o corte é feito na tela de criação", pagina)]
    if r["ca"] < 10:
        v.append(linha("Pequena e veloz" if nome == "pixie" else "Couro duro", f"Classe de armadura natural {r['ca']}.", f"CA natural {r['ca']}", "0, tipo 16 (valor base): não soma com armadura", pagina))
    if r["vida_nivel_1"]:
        v.append(linha("Corpo grande", f"{r['vida_nivel_1']} pontos de vida a mais no primeiro nível.", f"+{r['vida_nivel_1']} de vida no 1º nível", "18", pagina))
    if any("infravisao" in x for x in r["outros"]):
        v.append(linha("Infravisão", "Infravisão.", "infravisão de 60 pés", "63; o motor não limita a distância", pagina))
    if nome in SOL:
        v.append(linha("Olhos da noite", "-1 no ataque a céu aberto durante o dia.", next((x for x in r["outros"] if "sol" in x), ""), "roteiro que olha a hora e se a área é ao ar livre", pagina))
    if r["ladrao"] and (l := ", ".join(f"{x:+d}% {n}" for x, n in zip(r["ladrao"], LADRAO) if x)):
        v.append(linha("Jeito para ladrão", f"Como ladrão: {l}.", "tabela 14; ouvir, escalar e ler o jogo não tem", "92, 90, 91, 59 e 275", pagina))
    if any("criatura grande" in x for x in r["outros"]):
        v.append(linha("Tamanho grande", "Tamanho grande: -1 no ataque e na classe de armadura, e sofre o dano que as armas causam em criaturas grandes.", "Large size: -1 na armadura e no ataque; o livro de 1993 dá o dano de criatura grande", "278 e 0; o dano maior vem da raça do alvo", SRD_GRANDE, "igual ao SRD", "3.5"))
    return v


def tudo(nome, ficha, r):
    """(o que ja esta no jogo, o que e proposta), por nivel"""
    # os poderes antes do "ja": o componente 2460 procura o Couro escamoso do kobold colado nas classes, e sem isso o escreveria duas vezes
    ja = dos_numeros(nome, r, ficha["pagina"]) + [p for p in ficha["poderes"] if p["hoje"] == "sim"] + ficha["ja"]
    return ja, [p for p in ficha["poderes"] if p["hoje"] != "sim"]


def penas(r):
    """o que a raca paga: sem nada aqui, ela e melhor que o humano de graca"""
    v = [f"{x:+d} {n}" for x, n in zip(r["ajuste"], ATRIBUTOS) if x < 0]
    return v + [x for x in r["outros"] if re.search(r"^-\d|dobro da exp|criatura grande|movimento 6", x)]


def defeitos(d, numeros):
    fora = [f"{n}: sem ficha" for n in numeros if n not in d["racas"]] + [f"{n}: nao existe em racas-jogaveis.json" for n in d["racas"] if n not in numeros]
    for nome, f in d["racas"].items():
        if nome not in numeros:
            continue
        r = numeros[nome]
        ja, novos = tudo(nome, f, r)
        vistos = set()
        for p in ja + novos:
            onde = f"{nome}, {p.get('nome')}"
            fora += [f"{onde}: falta {k}" for k in CAMPOS if not str(p.get(k, "")).strip()]
            if not str(p.get("fonte", "")).startswith("https://"):
                fora.append(f"{onde}: fonte sem link")
            if p.get("edicao") not in EDICOES:
                fora.append(f"{onde}: edicao desconhecida")
            if p.get("nome") in vistos:
                fora.append(f"{onde}: repetido")
            vistos.add(p.get("nome"))
            fora += [f"{onde}: conversao {c} nao existe" for c in re.findall(r"\b[CR]\d+\b", p.get("conversao", "")) if c not in d["conversoes"]]
        fora += [f"{nome}, {p['nome']}: poder novo sem a conta do tamanho dele" for p in novos if not str(p.get("conta", "")).strip()]
        tem = {p.get("dado") for p in f["ja"]}
        fora += [f"{nome}: o livro fala de {k} e a ficha nao tem a linha" for k, e in PEDE.items() if any(re.search(e, x) for x in r["outros"]) and k not in tem]
        fora += [f"{nome}: fato da historia sem link" for h in f["historia"] if not h["fonte"].startswith("https://")]
        if len(f["historia"]) < 3:
            fora.append(f"{nome}: historia com menos de tres fatos")
        fora += [f"{nome}: falta {k}" for k in ("papel", "texto", "pagina") if not str(f.get(k, "")).strip()]
        if not TAMANHO[0] <= len(f["texto"]) <= TAMANHO[1]:
            fora.append(f"{nome}: texto da criacao com {len(f['texto'])} letras, fora de {TAMANHO[0]} a {TAMANHO[1]}")
        fora += [f"{nome}: {a} e depois da saga ({SAGA})" for h in [f["texto"], *(h["diz"] for h in f["historia"])] for a in re.findall(r"(?<![-\d.])\d{4}(?= DR)", h) if int(a) > SAGA]
        b = f.get("bg3") or {}
        fora += [f"{nome}: a linha do Baldur's Gate 3 sem {k}" for k in ("par", "diz", "veredito") if not str(b.get(k, "")).strip()]
        if not str(b.get("fonte", "")).startswith("https://bg3.wiki/"):
            fora.append(f"{nome}: a linha do Baldur's Gate 3 sem link do bg3.wiki")
        if not penas(r) and nome != "homem-lagarto":
            fora.append(f"{nome}: nao paga nada")
    return fora


def md(d, numeros):
    s = ["# Fichas das raças novas (P374)", "", "Gerado por `python3 ferramentas/fichas_racas.py --md`; não editar à mão. Dados: `docs/fichas-racas.json` e os números de `docs/racas-jogaveis.json`.",
         "**Proposta não é jogo:** só está no jogo o que diz *sim* na última coluna. O texto de cada raça é o que a criação de personagem mostra.", "", f"Livro de base: {d['livro']}", "",
         "Regra do Rafael para tudo: nada melhor que o resto nem obrigatório. Por isso cada raça ganha no máximo um poder novo, pequeno e com a conta escrita; ogro, meio-ogro e ogro mago, que já são fortes, não ganham nenhum.", "",
         "## Resumo", "", "| Raça | Poder novo proposto | Tamanho dele |", "|---|---|---|"]
    s += [f"| {n.capitalize()} | " + ("; ".join(f"**{p['nome']}**: {p['regra']}" for p in f["poderes"]) or "nenhum") + " | " + ("; ".join(p.get("conta", "") for p in f["poderes"]) or "já é forte") + " |" for n, f in d["racas"].items()]
    s += ["", "## Como se converte de uma edição para a outra", "", *(f"- **{k}.** {v}" for k, v in d["conversoes"].items())]
    for nome, f in d["racas"].items():
        ja, novos = tudo(nome, f, numeros[nome])
        s += ["", f"## {nome.capitalize()}", "", f["papel"], "", f"> {f['texto']}", "", "**Nos Reinos:**", *(f"- {h['diz']} ([fonte]({h['fonte']}))" for h in f["historia"]), "",
              f"**Baldur's Gate 3.** Par de lá: [{f['bg3']['par']}]({f['bg3']['fonte']}). O que dá: {f['bg3']['diz']}. {f['bg3']['veredito']}", "",
              "| Nível | Característica | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |", "|---|---|---|---|---|---|---|---|"]
        s += [f"| {p['nivel']} | {p['nome']} | {p['regra']} | [{EDICOES[p['edicao']]}]({p['fonte']}) | {p['livro']} | {p['conversao']} | {p['motor']} | {p['hoje'].replace('nao', 'não')} |" for p in sorted(ja + novos, key=lambda p: p["nivel"])]
        for titulo, v in (("Em aberto", [f"{p['nome']}: {p['em_aberto']}." for p in f["poderes"] if p.get("em_aberto")]), ("Ficou de fora", f["fora"])):
            if v:
                s += ["", f"**{titulo}:**", *(f"- {x}" for x in v)]
    return "\n".join(s) + "\n"


def carregar():
    le = lambda n: json.loads((RAIZ / "docs" / n).read_text(encoding="utf-8"))  # noqa: E731
    return le("fichas-racas.json"), le("racas-jogaveis.json")["racas"]


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    d, numeros = carregar()
    ruins = defeitos(d, numeros)
    print(*(f"DEFEITO {x}" for x in ruins), sep="\n", end="\n" if ruins else "")
    if "--md" in a and not ruins:
        (RAIZ / "docs/FICHAS-RACAS.md").write_text(md(d, numeros), encoding="utf-8")
    ja, novos = (sum(len(tudo(n, f, numeros[n])[i]) for n, f in d["racas"].items() if n in numeros) for i in (0, 1))
    print(f"{len(d['racas'])} racas, {ja} caracteristicas no jogo, {novos} propostas, {len(ruins)} defeitos")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
