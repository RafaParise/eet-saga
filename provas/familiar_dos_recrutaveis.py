#!/usr/bin/env python3
"""familiar_dos_recrutaveis.py - P254, P256, P257, P264: quem dos recrutaveis pode ter familiar ou animal companheiro, pela ficha e pelas regras, e qual (so le o jogo; pc-linux, 26/12/2026)

Alcance de cada um, tirado do jogo e nunca digitado:
  lanca       a classe lanca magia de mago e a escola dele nao proibe Encontrar Familiar (SPWI123)
  habilidade  a classe ou o kit da a habilidade SPCL342 (Mestre das Feras)
  pergaminho  nao lanca magia de mago; so chegaria la por Usar Qualquer Item (efeito 302): nao comeca com familiar (P256)
  animal      druida ou patrulheiro: animal companheiro (P264), pela regra do docs/COMPANHEIROS.md da EET (Amizade Animal, empatia do patrulheiro)
  nao         nem isso
A escolha (P257) mora em familiar-dos-recrutaveis.json: escolhido, dois outros, razao, onde aparece e as falas ou biografias que a sustentam.
Cada fala citada e conferida no dialog.tlk: numero e trecho. So vale texto original (numero abaixo de ORIGINAL).
Uso: python3 familiar_dos_recrutaveis.py JOGO [--md ARQ]      saida 1 = recrutavel sem veredito, escolha que falta ou sobra, fala que nao confere
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

import magias_iguais as g

sys.path.insert(0, str(g.EET / "ferramentas"))
from lojas_itens import Leitor, res  # noqa: E402
import missoes  # noqa: E402
import missoes_com_recrutavel as mr  # noqa: E402

ESCOLHAS = Path(__file__).with_name("familiar-dos-recrutaveis.json")
MAGIA, HABIL, PERG = "spwi123", "spcl342", "scrl6d"
ORIGINAL = 271404  # os 71404 textos do primeiro jogo com Dragonspear entram na EET somados a 200000; dali em diante e texto de mod
# nome: (modelo no motor, e um dos oito do jogo). Os novos dependem do P237 e de ver o modelo em jogo
FAMILIARES = {"Pseudodragão": (None, True), "Dragão Fada": (None, True), "Furão": (None, True), "Coelho": ("0x7F17", True), "Gato": ("0xC100", True),
              "Diabrete": ("0x7F03", True), "Mephit do Pó": (None, True), "Quasit": (None, True),
              "Pardal": ("0xD400", False), "Pássaro canoro": ("0xD400", False), "Corvo": ("0xD300", False), "Falcão": ("0xD000", False), "Esquilo": ("0xC400", False),
              "Hamster": ("0xC300", False), "Rato": ("0xC300", False), "Morcego": ("0xC000", False), "Cobra": ("0x7F13", False), "Aranha pequena": ("0x7F2F", False)}
# animal companheiro: modelo no motor. Regra do livro: animal comum, inteligencia 1 a 4, ate 2 dados de vida por nivel
ANIMAIS = {"Lobo": "0x7B00", "Cão de caça": "0x7400", "Cão de guerra": "0x7401", "Urso-negro": "0x7200", "Urso-pardo": "0x7201", "Pantera": "0x7F0A", "Leopardo": "0x7F0B", "Javali": "0xE27F",
           "Águia": "0xD000", "Falcão": "0xD000", "Corvo": "0xD300"}
VOAM = {"Águia", "Falcão", "Corvo"}  # modelo de ave: ninguem viu andar ao lado do dono
# conversas que chamam JoinParty e nao sao de recrutavel da saga
SEM_DONO = {"multig": "personagem criado no grupo", "multij": "personagem criado no grupo", "obe": "tutorial", "obetb": "tutorial", "xxxxxxx": "fala antiga de Mazzy, que já está na lista"}
CORPO = {"e31", "e32", "e33", "e34", "e35", "e36", "cebear01"}  # sosias e forma de urso: tem o nome de roteiro, nao entram na equipe


def ids(l, n):
    return {int(x[0], 0): x[1].upper() for t in (l.ler(n, "ids") or b"").decode("latin-1").splitlines() if len(x := t.split()) == 2 and re.match(r"0x[\da-f]+$|\d+$", x[0], re.I)}


def efeitos(d, ini):
    return [(struct.unpack_from("<H", d, i)[0], res(d[i + 0x14:i + 0x1C])) for i in range(ini, len(d) - 47, 48)]


def regras(l):
    """o que o jogo manda: escola proibida, classes que lancam magia de mago, kits que dao a habilidade, classes que chegam a Usar Qualquer Item"""
    s = l.ler(MAGIA, "spl")
    qualquer = {n for n in l.nomes("spl") if (d := l.ler(n, "spl")) and len(d) > 0x72 and any(o == 302 for o, _r in efeitos(d, struct.unpack_from("<I", d, 0x6A)[0]))}
    dao, livres = {}, set()
    for n in l.nomes("2da"):
        t = (l.ler(n, "2da") or b"").decode("latin-1").lower()
        if n.startswith("clab") and HABIL in t:
            dao[n] = next(x.strip()[:60] for x in t.splitlines() if HABIL in x)
        if n.startswith("lu") and any(q in t for q in qualquer):
            livres.add(n[2:])
    abrev = {x[0].upper(): x[1].lower() for t in l.ler("luabbr", "2da").decode("latin-1").splitlines()[3:] if len(x := t.split()) > 1}
    kits = {}
    for t in l.ler("kitlist", "2da").decode("latin-1").splitlines()[3:]:
        x = t.split()
        if len(x) > 8 and x[8].lower().startswith("0x"):
            kits[int(x[8], 16)] = (x[1].upper(), x[5].lower())
    return {"proibe": struct.unpack_from("<I", s, 0x1E)[0], "habilidade": dao, "abrev": abrev, "livres": livres, "kits": kits, "classes": ids(l, "class")}


def alcance(classe, kit, r):
    """(alcance, motivo) pela classe e pelo kit"""
    partes = set(classe.split("_"))
    nome, clab = r["kits"].get(kit, ("", ""))
    if clab in r["habilidade"]:
        return "habilidade", f"o kit {nome} ganha a habilidade {HABIL.upper()}"
    if partes & {"MAGE", "SORCERER", "BARD"}:
        if kit < 0x4000 and kit & r["proibe"]:
            return "nao", f"a escola {nome} proíbe a magia"
        return "lanca", "a classe lança magia de mago de 1º nível e a escola não a proíbe"
    if partes & {"DRUID", "RANGER"}:
        return "animal", "druida ou patrulheiro: animal companheiro pelas regras"
    if classe == "SHAMAN":
        return "nao", "xamã lida com espíritos, que não controla; Amizade Animal é de druida e patrulheiro"
    if r["abrev"].get(classe) in r["livres"]:
        return "pergaminho", "não lança magia de mago; só leria o pergaminho com Usar Qualquer Item"
    return "nao", "não lança magia de mago nem chega a Usar Qualquer Item"


def fichas(l, gente, r):
    """{pessoa: [(ficha, classe, kit, alcance, motivo, magia ou habilidade ja na ficha, pergaminho na mochila)]}"""
    out = {q: [] for q in gente}
    for c in sorted(l.nomes("cre")):
        d = l.ler(c, "cre")
        if d[:8] != b"CRE V1.0" or c in CORPO or (q := res(d[0x280:0x2A0])) not in out:
            continue
        k = struct.unpack_from("<I", d, 0x244)[0]
        kit = k >> 16 | (k & 0xFFFF) << 16
        kit = kit & 0xFFFF if kit & 0xFFFF else kit
        classe = r["classes"].get(d[0x273], str(d[0x273]))
        ko, kn = struct.unpack_from("<II", d, 0x2A0)
        io, ni = struct.unpack_from("<II", d, 0x2BC)
        sabe = {res(d[ko + 12 * i:ko + 12 * i + 8]) for i in range(kn)} & {MAGIA, HABIL}
        leva = any(res(d[io + 20 * i:io + 20 * i + 8]) == PERG for i in range(ni))
        out[q].append((c, classe, r["kits"].get(kit, ("sem kit", ""))[0], *alcance(classe, kit, r), bool(sabe), leva))
    return out


def veredito(fs):
    """o melhor alcance entre as fichas da pessoa (Imoen comeca ladra e vira maga)"""
    ordem = ["habilidade", "lanca", "animal", "pergaminho", "nao"]
    return min((f[3] for f in fs), key=ordem.index) if fs else ""


def sem_dono(l, dlg, gente):
    """conversas com JoinParty que nao casam com ninguem da lista: a prova de que a lista e de 100%"""
    out = []
    for n in sorted(l.nomes("dlg")):
        if n in dlg or n in SEM_DONO or n[:2] in ("tt", "tb"):
            continue
        if not any(re.search(r"(?<!\w)JoinParty\w*\(", re.sub(r'ActionOverride\([^)]*JoinParty\w*\(', "", t[3]), re.I) for t in mr.transicoes(l.ler(n, "dlg"))):
            continue
        base = re.sub(r"(25)?[apbj]?_?$", "", re.sub(r"^b(d(?=[a-z]{3})|(?=anomen))", "", n))
        if not any(q.startswith(base[:5]) or base.startswith(q[:5]) for q in gente):
            out.append(n)
    return out


def julgar(verd, esc, texto):
    """lista do que esta errado; texto(numero) -> fala"""
    ruim = [f"{q}: sem veredito" for q, v in verd.items() if not v]
    tem = {q for q, v in verd.items() if v in ("lanca", "habilidade", "animal")}
    ruim += [f"{q}: pode ter companheiro e falta a escolha" for q in sorted(tem - set(esc))]
    ruim += [f"{q}: tem escolha e não pode começar com companheiro" for q in sorted(set(esc) - tem)]
    for q, e in esc.items():
        for n, trecho in e.get("fontes", []):
            if n >= ORIGINAL or trecho.lower() not in " ".join((texto(n) or "").split()).lower():
                ruim.append(f"{q}: a fala {n} não é original ou não diz \"{trecho}\"")
        if "sem" in e:  # pode, mas fica sem: só com motivo e fonte
            if len(e["sem"]) < 40 or not e.get("fontes"):
                ruim.append(f"{q}: fica sem companheiro e falta o motivo ou a fonte")
            continue
        tres, lista = [e.get("familiar"), *e.get("outros", [])], ANIMAIS if verd.get(q) == "animal" else FAMILIARES
        if len(tres) != 3 or len(set(tres)) != 3 or not set(tres) <= set(lista):
            ruim.append(f"{q}: precisa de um escolhido e dois outros, da lista dele")
        elif lista is ANIMAIS:
            if tres[0] in VOAM and tres[1] in VOAM:
                ruim.append(f"{q}: ave escolhida pede um animal de chão como primeira reserva")
        elif not FAMILIARES[tres[0]][1] and not FAMILIARES[tres[1]][1]:
            ruim.append(f"{q}: escolhido novo pede um dos oito do jogo como primeira reserva")
        if len(e.get("razao", "")) < 40 or not e.get("aparece") or not e.get("fontes"):
            ruim.append(f"{q}: falta razão, lugar ou fonte")
    return ruim


def documento(verd, fs, esc, onde, r):
    nome = {"lanca": "lança", "animal": "animal companheiro", "habilidade": "habilidade", "pergaminho": "só pergaminho", "nao": "não alcança"}
    todos = [q for q in sorted(verd) if q in esc]
    tem, animais, sem = [q for q in todos if verd[q] != "animal"], [q for q in todos if verd[q] == "animal" and "sem" not in esc[q]], [q for q in todos if "sem" in esc[q]]
    ap = lambda q: esc[q].get("nome", q.capitalize())  # noqa: E731
    com = sum(f[5] for x in fs.values() for f in x)
    s = ["# O familiar ou o animal de cada recrutável (P254, P256, P257, P264): lista para o Rafael aprovar antes de instalar", "",
         "Gerado por `familiar_dos_recrutaveis.py`; não editar à mão. As escolhas moram em `familiar-dos-recrutaveis.json`.", "",
         f"**{len(verd)} recrutáveis na saga: {len(tem)} podem começar com familiar, {len(animais)} com animal companheiro, {len(sem)} ficam sem por escolha, {sum(v == 'pergaminho' for v in verd.values())} só chegariam lá por pergaminho e {sum(v == 'nao' for v in verd.values())} não alcançam a magia.** "
         "Nada foi instalado.", "",
         "## O que falta decidir", "",
         f"1. **Fichas com a magia ou a habilidade hoje: {com}.** A lista lê o pedido assim: quem tem classe que lança a magia começa com o familiar; quem não lança e só leria o pergaminho, não. "
         "Pela leitura mais dura (mago sem a magia no livro também dependeria do pergaminho), ninguém teria familiar.",
         "2. **Pôr a magia no livro dos escolhidos.** Proposta: sim. Sem ela, o familiar existiria fora da regra e, se morresse, o dono não teria como chamar outro.",
         "3. **A lista abaixo.** Trocar é mudar uma linha.",
         *(f"{i}. **{ap(q)}.** {esc[q]['aberto']}" for i, q in enumerate((q for q in todos if "aberto" in esc[q]), 4)), "",
         "## Escolhas", "", "| Quem | Familiar | Outros pensados | Por quê | Onde aparece | Áreas em que a ficha já está |", "|---|---|---|---|---|---|"]
    for q in tem:
        e = esc[q]
        novo = "" if FAMILIARES[e["familiar"]][1] else " (novo)"
        s.append(f"| {ap(q)} | **{e['familiar']}**{novo}{' (em aberto)' if 'aberto' in e else ''} | {', '.join(e['outros'])} | {e['razao']} | {e['aparece']} | {', '.join(sorted({a for f in fs[q] for a in onde.get(f[0], ())}))} |")
    s += ["", "## Animais companheiros (P264)", "", "| Quem | Animal | Outros pensados | Por quê | Onde aparece | Áreas em que a ficha já está |", "|---|---|---|---|---|---|"]
    for q in animais:
        e = esc[q]
        s.append(f"| {ap(q)} | **{e['familiar']}** | {', '.join(e['outros'])} | {e['razao']} | {e['aparece']} | {', '.join(sorted({a for f in fs[q] for a in onde.get(f[0], ())}))} |")
    s += ["", "Ave (corvo, falcão, águia): o modelo existe, mas ninguém o viu andar ao lado do dono; se não servir, vale o primeiro dos outros, que é sempre de chão.", "",
          "Podem ter e ficam sem, pela história:", ""] + [f"- **{ap(q)}:** {esc[q]['sem']}" for q in sem]
    s += ["", "## Notas", "", "`(novo)` = não é um dos oito do jogo: depende do P237 e de o modelo servir em jogo, o que ainda não foi visto. Se não servir, vale o primeiro dos outros, que é sempre um dos oito.", "",
          "## Falas e biografias que sustentam a escolha", "", "Número do texto no `dialog.tlk`, só textos originais; o programa confere cada trecho.", ""]
    for q in todos:
        s.append(f"- **{ap(q)}:** " + "; ".join(f"“{t}” ({n})" for n, t in esc[q]["fontes"]))
    s += ["", "## Todos os recrutáveis e a regra", "",
          f"Fonte da regra, em arquivo do jogo: `{MAGIA.upper()}.SPL` (magia de mago, 1º nível; escolas proibidas no campo 0x1E = {r['proibe']:#x}, só o adivinho), `KITLIST.2DA` com "
          f"`{', '.join(x.upper() for x in sorted(r['habilidade']))}.2DA` (Mestre das Feras ganha `{HABIL.upper()}`), druida e patrulheiro pela tabela do `docs/COMPANHEIROS.md` da EET, `LUABBR.2DA` e as `LU*.2DA` (quem chega a Usar Qualquer Item, efeito 302). "
          "A página do Livro do Jogador da 2ª edição não foi conferida.", "",
          "| Quem | Classe e kit nas fichas | Alcance | Motivo |", "|---|---|---|---|"]
    for q in sorted(verd):
        cl = sorted({f"{f[1]}" + ("" if f[2] in ("sem kit", "TRUECLASS", "") else f" ({f[2]})") for f in fs[q]})
        s.append(f"| {ap(q) if q in esc else q} | {', '.join(cl)} | {nome[verd[q]]} | {next(f[4] for f in fs[q] if f[3] == verd[q])} |")
    s += ["", "Quem só lê pergaminho, ou virar mago durante o jogo, ganha familiar se o Rafael lançar a magia com ele (P256): é o caminho do componente 770, sem nada a mais.", ""]
    return "\n".join(s)


def levantar(l):
    dlg, gente = mr.recrutaveis(l)
    r = regras(l)
    fs = fichas(l, gente, r)
    return dlg, gente, r, fs, {q: veredito(x) for q, x in fs.items()}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("jogo", type=Path)
    a.add_argument("--md", type=Path)
    a = a.parse_args()
    l = Leitor(a.jogo)
    dlg, gente, r, fs, verd = levantar(l)
    esc = json.loads(ESCOLHAS.read_text(encoding="utf-8"))
    ruim = julgar(verd, esc, l.txt) + [f"{n}: conversa que põe alguém na equipe e não está na lista" for n in sem_dono(l, dlg, gente)]
    modelos = ids(l, "animate")
    ruim += [f"{n}: o motor não tem o modelo {m}" for n, (m, _o) in [*FAMILIARES.items(), *((n, (m, 0)) for n, m in ANIMAIS.items())] if m and int(m, 16) not in modelos]
    for v in ("lanca", "habilidade", "animal", "pergaminho", "nao"):
        q = sorted(x for x in verd if verd[x] == v)
        print(f"{v}: {len(q)}  {' '.join(q)}")
    print("fichas que já têm a magia ou a habilidade:", sum(f[5] for x in fs.values() for f in x), "| com o pergaminho na mochila:", sum(f[6] for x in fs.values() for f in x))
    print(*ruim, sep="\n")
    if a.md:
        a.md.write_text(documento(verd, fs, esc, missoes.lugares(l)[0], r), encoding="utf-8")
    print(f"{len(verd)} recrutáveis, {len(ruim)} problema(s)")
    return 1 if ruim else 0


if __name__ == "__main__":
    sys.exit(main())
