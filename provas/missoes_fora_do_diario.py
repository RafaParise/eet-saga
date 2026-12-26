#!/usr/bin/env python3
"""missoes_fora_do_diario.py - missoes SEM registro no diario, que o missoes.py nao tem como ver (P184; univo-core, 26/12/2026). So leitura.

A lista vem do Duet (DUET-MISSOES-1 a 6: guias publicos) e e so pista. Aqui cada linha e conferida no jogo montado: quem da a missao existe com esse nome (em
ingles ou portugues), em que area esta e com que conversa. Servem para o guia: "certo" (na area que o guia diz) e "area do jogo"
(o nome inteiro, no mesmo jogo, em outra area: vale a do jogo). O resto sai com o motivo.
Uso: python3 missoes_fora_do_diario.py JOGO PASTA_DAS_MISSOES [--json ARQ] [--md ARQ]      Saida 0 = leu tudo; 2 = faltou arquivo ou linha
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

PREFIXO = {1: "bg", 2: "", 3: "", 4: "", 5: "id", 6: "iw"}
# areas de cada jogo na saga (as mesmas do matriz_mods.py da EET): fora da area do guia, a pessoa so vale se for do mesmo jogo
DO_JOGO = {1: r"bg\d|oh[123]", 2: r"bd\d", 3: r"ar[0-3]|oh[4-7]", 4: r"ar[4-6]", 5: r"id\d", 6: r"iw\d"}
# palavra de nome que nao identifica ninguem
COMUNS = set("the a an of in and to lord lady sir captain mage priest guard guards innkeeper merchant old man woman boy girl child commoner ghost spirit wizard thief master mistress "
             "de da do dos das um uma na no em com os as e ou porta escondida sob escada mercador clientes taverna dois duas mercenarios criaturas nos tanques lojista mestre porto menino pai morto".split())


CAMPOS = ("missao", "tipo", "area", "quem", "pede", "antes", "perde", "fonte", "grau")


def todas(texto):
    """linhas da tabela completa, cada uma com o lugar (o titulo ### de cima). A tabela curta do topo repete as mesmas e tem 5 colunas"""
    out, lugar = [], ""
    for l in texto.splitlines():
        if l.startswith("### "):
            lugar = l[4:].strip()
        c = [x.strip() for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))] if l.startswith("|") else []
        if len(c) >= len(CAMPOS) and not set(c[0]) <= set("-: ") and not c[1].lower().startswith("tipo"):
            out.append({**dict(zip(CAMPOS, c)), "lugar": lugar, "grau": c[8].strip("[]")})
    return out


def linhas(texto):
    return [x for x in todas(texto) if "sem di" in x["tipo"].lower()]


def perdidas(texto):
    return [x for x in todas(texto) if re.match(r"sim\b", x["perde"], re.I)]


def areas(texto, prefixo):
    """codigos de area citados, ja com o nome que tem na saga: AR4800 vira bg4800 no BG1 e id4800 no IWD1; intervalo AR1000-AR1006 vira todos"""
    out = set(re.findall(r"\b[A-Z]{2}\d{4}\b", texto))
    for l, a, b in re.findall(r"\b([A-Z]{2})(\d{4})\s*[-–]\s*(?=\1(\d{4})\b)", texto):
        if 0 <= int(b) - int(a) <= 60:
            out |= {f"{l}{n:04d}" for n in range(int(a), int(b) + 1)}
    return {(prefixo if prefixo and x[:2] == "AR" else x[:2].lower()) + x[2:] for x in out}


def palavras(quem):
    """nomes proprios de quem da a missao: fora do parentese, com maiuscula e que identificam alguem"""
    return [w for w in re.findall(r"[A-ZÀ-Ý][\w'’-]{2,}", re.sub(r"\(.*?\)", " ", quem)) if w.lower() not in COMUNS]


def procurar(linha, jogo, pessoas):
    """pessoas: [(nome ingles, area, criatura, conversa)]. Devolve (veredito, [(area, criatura, conversa, nome)])"""
    ps = palavras(linha["quem"]) or palavras(linha["missao"])
    if not ps:
        return "sem nome proprio", []
    quer = areas(linha["area"], PREFIXO[jogo])

    def tem(nome, junta):
        return junta(re.search(rf"\b{re.escape(w)}\b", nome, re.I) for w in ps)
    ali = [p for p in pessoas if p[1] in quer and tem(p[0], any)]
    perto = ali or [p for p in pessoas if re.match(DO_JOGO[jogo], p[1]) and tem(p[0], all)]
    achou = sorted({(a, c, d, n) for n, a, c, d in perto})
    if not achou:
        return "ninguem com esse nome", []
    if not any(d for _, _, d, _ in achou):
        return "sem conversa", achou
    return ("certo" if ali else "area do jogo"), achou


def pessoas_do_jogo(jogo):
    sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    import lojas_itens as li
    import missoes as m
    l = li.Leitor(jogo)
    en = li.ler_tlk(Path(jogo) / "lang/en_US/dialog.tlk")
    onde, _rot, ator = m.lugares(l)
    do_ator = {(a, c): d for d, xs in ator.items() for a, c in xs}
    dlgs, out = set(l.nomes("dlg")), []
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] != b"CRE V1.0" or c not in onde:
            continue
        # o texto dos mods (os dois Icewind Dale entre eles) so existe no arquivo em portugues
        nomes = {t[i].strip() for t in (en, l.tlk) for i in struct.unpack_from("<ii", d, 8) if 0 < i < len(t)}
        fala = li.res(d[0x2CC:0x2D4])
        for a in onde[c]:
            f = do_ator.get((a, c), fala)
            out += [(n, a, c, f if f in dlgs else "") for n in nomes if n]
    return out


NOME_JOGO = {1: "Baldur's Gate 1", 2: "Cerco à Lança do Dragão", 3: "Baldur's Gate 2", 4: "Trono de Bhaal", 5: "Icewind Dale 1", 6: "Icewind Dale 2"}


def documento_perdidas(pasta, pessoas, jogo):
    """o que fechar antes de seguir, por jogo e lugar, na ordem do guia"""
    t = ["# Antes de seguir: missões que se perdem para sempre (P184)", "",
         f"Gerado por `missoes_fora_do_diario.py --perdidas`. A pessoa e a área foram conferidas em `{jogo}`; o momento em que a missão se perde vem de guias dos jogos originais e NÃO foi provado na saga, "
         "onde a viagem entre os jogos pode deixar voltar a alguns lugares.", ""]
    conta = {}
    for n in range(1, 7):
        xs = perdidas((pasta / f"DUET-MISSOES-{n}.md").read_text(encoding="utf-8"))
        conta[n] = len(xs)
        t += [f"## {NOME_JOGO[n]} ({len(xs)})", ""]
        for lugar in dict.fromkeys(x["lugar"] for x in xs):
            t += [f"### {lugar}", "", "| Missão | Com quem | Área no jogo | Quando se perde | Grau do guia |", "|---|---|---|---|---|"]
            for x in xs:
                if x["lugar"] == lugar:
                    v, onde = procurar(x, n, pessoas)
                    ar = ", ".join(sorted({o[0].upper() for o in onde})[:4]) if v in ("certo", "area do jogo") else "não conferida"
                    t.append(f"| {x['missao']} | {x['quem']} | {ar} | {re.sub(r'^sim[,:;]? *', '', x['perde'], flags=re.I) or 'não diz'} | {x['grau']} |")
            t.append("")
    return "\n".join(t), conta


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("pasta", type=Path)
    p.add_argument("--json", type=Path)
    p.add_argument("--md", type=Path)
    p.add_argument("--perdidas", type=Path, help="grava a lista do que se perde para sempre, por lugar")
    a = p.parse_args(argv)
    pessoas = pessoas_do_jogo(a.jogo)
    if a.perdidas:
        texto, conta = documento_perdidas(a.pasta, pessoas, a.jogo.name)
        a.perdidas.write_text(texto, encoding="utf-8")
        print("perdidas:", conta, "total", sum(conta.values()), "| com area conferida:", sum(ln.startswith("| ") and "não conferida" not in ln and "Quando se perde" not in ln for ln in texto.splitlines()))
    out, falta = [], False
    for n in range(1, 7):
        arq = a.pasta / f"DUET-MISSOES-{n}.md"
        xs = linhas(arq.read_text(encoding="utf-8")) if arq.is_file() else []
        falta |= not xs
        for x in xs:
            v, onde = procurar(x, n, pessoas)
            out.append({**x, "arquivo": n, "veredito": v, "onde": onde})
        c = collections.Counter(o["veredito"] for o in out if o["arquivo"] == n)
        print(f"MISSOES-{n}: {len(xs)} linhas; " + ", ".join(f"{k} {q}" for k, q in c.most_common()))
    print("total:", len(out), dict(collections.Counter(o["veredito"] for o in out)))
    if a.json:
        a.json.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.md:
        t = ["# Missões fora do diário, conferidas no jogo (P184)", "", f"Gerado por `missoes_fora_do_diario.py` em `{a.jogo.name}`. A lista é do Duet (guias públicos); pessoa, área e conversa são do jogo.", ""]
        for v in dict.fromkeys(o["veredito"] for o in sorted(out, key=lambda o: ("certo", "area do jogo").index(o["veredito"]) if o["veredito"] in ("certo", "area do jogo") else 9)):
            t += [f"## {v}", "", "| Missão | Área no jogo | Conversa | O que pede | Quando se perde | Grau do guia |", "|---|---|---|---|---|---|"]
            for o in out:
                if o["veredito"] == v:
                    ar = ", ".join(sorted({x[0].upper() for x in o["onde"]})[:4]) or o["area"]
                    t.append(f"| {o['missao']} | {ar} | {', '.join(sorted({x[2] for x in o['onde'] if x[2]})[:4])} | {o['pede']} | {o['perde']} | {o['grau']} |")
            t.append("")
        a.md.write_text("\n".join(t), encoding="utf-8")
    return 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
