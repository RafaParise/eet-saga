#!/usr/bin/env python3
"""provar_tela_criacao.py COPIA DESTINO --base SAVE [--racas 1,2] [--classes 11] [--so-comparar] - P206, numa COPIA: as classes e os kits que a tela de criacao MOSTRA, com foto, clicando.
Para cada raca (numero da linha na tela, 1 a 7: as racas novas vem depois e tem regra propria, a do livro): foto da lista de classes; entra em cada classe e fotografa a lista de kits. O proprio jogo anota o que pos na lista
(numero, texto e raca/classe da hora), e isso e conferido com a CLSRCREQ.2DA (classes) e as K_CLASSE_RACA.2DA (kits).
Saida 0 = tudo o que a tabela oferece apareceu, uma vez so; 1 = falta, sobra ou nome repetido; 2 = raca ou classe pedida que a partida nao chegou a mostrar.
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import folga  # noqa: E402
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402

EXTRA = r"""
function uvEntra() return '' end
function uvLista(o, t)
  local n = {}
  for _, v in ipairs(t or {}) do n[#n + 1] = tostring(v.id) .. '#' .. tostring(v.name) .. '#' .. Infinity_FetchString(v.name) end
  local r, k = chargen.races[currentChargenRace or 0], chargen.class[currentChargenClass or 0]
  local s = tostring(r and r.id) .. ' ' .. (o == 'kits' and tostring(k and k.id) or '-') .. ' <' .. table.concat(n, '|') .. '>'
  if s ~= uvUlt then uvUlt = s uvLog(o .. ' ' .. s) end
  return ''
end
"""
GANCHOS = {"name 'CHARGEN_CLASS'": "uvLista('classes', chargen.class)", "name 'CHARGEN_KIT'": "uvLista('kits', chargen.kit)"}


# pontos da tela de 800x600 do IWD2 na foto de 1280x720, como no prova_criacao_iwd2.sh; w = dentro da janela, linha = botao N da coluna, passo = etapa N da pagina
def c(x, y, s=1.0, q="clique"):
    return f"{q}:{160 + 1.2 * x:.0f},{1.2 * y:.0f} espera:{s}"


def w(x, y, s=1.0, q="clique"):
    return c(x + 252, y + 61, s, q)


def linha(n, s=0.8):
    return w(148, 52 + 35.2 * (n - .5), s)


def passo(n):
    return c(400, 129 + 35 * (n - 1), 1.5)


PRONTO, VOLTA = w(284, 501, 1.5), w(148, 501, 1.5)
NOVO = f"{f.MENU} clique:390,315 espera:4 clique:390,315 espera:7"


LINHAS = (2, 12, 6, 3, 11, 1, 4, 5, 19, 20, 21)  # numero da classe em cada linha da lista; as multiclasses vem depois e nao tem kit
OUTRA = "clique:640,674 espera:1.5"  # o Voltar da pagina: a raca escolhida so se troca voltando a etapa


def passos(racas, classes):
    out = [passo(1), w(148, 128), PRONTO, PRONTO]
    for r in racas:
        out += [passo(2), linha(r), f"foto:raca{r}", PRONTO, passo(3), f"log:UVREF.classes.{r}.", "espera:1", f"foto:r{r}-classes"]
        for i in classes:  # a foto espera o jogo anotar a lista: com a maquina cheia a espera fixa fotografava a tela anterior
            if LINHAS[i - 1] == 21:  # xama: a tabela so tem a propria classe, e o jogo pula a pagina de kits. Fica por ultimo: a classe ja sai escolhida
                out += [linha(i), f"foto:r{r}-c{i}", PRONTO, f"foto:r{r}-c{i}-depois"]
                return " ".join(out)
            out += [linha(i), PRONTO, f"log:UVREF.kits.{r}.{LINHAS[i - 1]}.", "espera:1", f"foto:r{r}-c{i}", VOLTA]
        out += [w(148, 200, 1, "desce"), f"foto:r{r}-classes-fim", VOLTA, OUTRA]  # a lista das multiclasses passa da janela
    return " ".join(out)


RACAS = {1: ("HUMAN", "H"), 2: ("ELF", "E"), 3: ("HALF_ELF", "HE"), 4: ("DWARF", "D"), 5: ("HALFLING", "HL"), 6: ("GNOME", "G"), 7: ("HALFORC", "HO")}
CLASSES = {1: ("MAGE", "M"), 2: ("FIGHTER", "F"), 3: ("CLERIC", "C"), 4: ("THIEF", "T"), 5: ("BARD", "B"), 6: ("PALADIN", "P"), 11: ("DRUID", "D"), 12: ("RANGER", "R"),
           19: ("SORCERER", "S"), 20: ("MONK", "MN"), 21: ("SHAMAN", "SH"), 7: ("FIGHTER_MAGE", ""), 8: ("FIGHTER_CLERIC", ""), 9: ("FIGHTER_THIEF", ""), 10: ("FIGHTER_MAGE_THIEF", ""),
           13: ("MAGE_THIEF", ""), 14: ("CLERIC_MAGE", ""), 15: ("CLERIC_THIEF", ""), 16: ("FIGHTER_DRUID", ""), 17: ("FIGHTER_MAGE_CLERIC", ""), 18: ("CLERIC_RANGER", "")}


def ler(log):
    """[(classes|kits, raca, classe ou None, [(id, strref, texto)])]"""
    out = []
    for o, r, k, n in re.findall(r"UVREF (classes|kits) (\w+) (-|\w+) <(.*)>", log):
        itens = [tuple(x.split("#", 2)) for x in n.split("|") if x.count("#") >= 2]
        if r.isdigit() and itens and (o == "classes" or k.isdigit()):
            out.append((o, int(r), int(k) if k.isdigit() else None, [(int(i), int(s), t) for i, s, t in itens]))
    return out


def tabela(pasta, nome):
    f = next((x for x in Path(pasta).iterdir() if x.name.upper() == nome + ".2DA"), None)
    return [x.split() for x in f.read_text(errors="replace").splitlines()[2:] if x.split()] if f else None


def julgar(visto, pasta):
    """lista de defeitos do que a tela mostrou contra as tabelas do override"""
    ruim = []
    req, lista = tabela(pasta, "CLSRCREQ"), {x[0]: x for x in tabela(pasta, "KITLIST")[1:]}
    for o, r, k, itens in visto:
        raca, sr = RACAS[r]
        onde = f"{raca} {CLASSES[k][0] if k else 'classes'}"
        ruim += [f"{onde}: '{t}' aparece {q} vezes" for t, q in Counter(t.lower() for _, _, t in itens).items() if q > 1]
        if o == "classes":
            col = req[0].index(raca) + 1
            quer = {x[0] for x in req[1:] if x[col] != "0"} & {n for n, _ in CLASSES.values()}
            tem = {CLASSES[i][0] if i in CLASSES else f"id {i}" for i, _, _ in itens}
            ruim += [f"{onde}: falta {x}" for x in sorted(quer - tem)] + [f"{onde}: sobra {x}" for x in sorted(tem - quer)]
            continue
        t = tabela(pasta, f"K_{CLASSES[k][1]}_{sr}")
        if t is None:
            ruim.append(f"{onde}: sem tabela de kits")
            continue
        quer, sobra = [x[1] for x in t[1:]], list(itens)
        for kit in quer:
            if kit == "0":
                continue
            achou = [i for i in sobra if str(i[1]) in lista[kit][2:4]]
            if achou:
                sobra.remove(achou[0])
            else:
                ruim.append(f"{onde}: falta o kit {lista[kit][1]}")
        if len(sobra) != quer.count("0"):  # o que resta tem de ser so a classe sem kit
            ruim.append(f"{onde}: sobra {[i[2] for i in sobra]}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--racas", type=lambda s: [int(x) for x in s.split(",")], default=[1])
    ap.add_argument("--classes", type=lambda s: [int(x) for x in s.split(",") if x], default=[1], help="'' = so a lista de classes")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        p.ENTRA = NOVO
        folga.rodar(p, o.copia, o.destino, {"tela": []}, {"tela": passos(o.racas, o.classes)}, base=o.base, ganchos=GANCHOS, extra=EXTRA)
    log = o.destino / "tela/jogo.log"
    visto = ler(log.read_text(errors="replace")) if log.is_file() else []
    for q, r, k, itens in visto:
        print(q, RACAS[r][0], CLASSES[k][0] if k else "", len(itens), ", ".join(t for _, _, t in itens))
    ruim = julgar(visto, o.copia / "override")
    racas, kits = {r for q, r, _, _ in visto if q == "classes"}, {(r, k) for q, r, k, _ in visto if q == "kits"}
    pede = len(o.racas) * sum(1 for i in o.classes if LINHAS[i - 1] != 21)
    falta = len(racas) < len(o.racas) or len(kits) < pede
    print(*(f"DEFEITO: {x}" for x in ruim), f"{len(racas)} de {len(o.racas)} raca(s) e {len(kits)} de {pede} lista(s) de kits vistas, {len(ruim)} defeito(s)", sep="\n")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
