#!/usr/bin/env python3
"""cenas_frageis.py - P35/P82: cenas que ficam presas se UMA pessoa faltar (morta, dissipada, noutro lugar). So leitura (univo-core, 26/12/2026)

O caso-modelo e o ettin de ilusao da Floresta Selvagem (provado em partida). A cena liga o modo de cena, e quem o desliga e a conversa que UMA pessoa abre no fim. Sem ela, a barra nunca volta.
Fragil = a cena acaba em ActionOverride("X",StartDialog...) sem EndCutSceneMode() nela, X nao esta na equipe, nem a cena nem quem a chama cria X, e o bloco que a chama nao pergunta por X (morto, a vista, na area).
Uso: python3 cenas_frageis.py JOGO     ~1 min. Saida 0 = nenhuma; 1 = ha, uma por linha; 2 = nao mediu. E lista de SUSPEITAS: quem vai para o conserto e o que cair em partida.
"""
import argparse
import re
import sys
from pathlib import Path

import fixpack_vale as f

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
FALA = re.compile(r'ActionOverride\("([^"]+)",\s*(?:StartDialog\w*|StartDialogue\w*|Dialogue)\(')
CHAMA = re.compile(r'(?i)StartCutScene(?:Ex)?\("([^"]+)"')
CRIA = re.compile(r'(?i)CreateCreature\w*\("([^"]+)"')
EQUIPE = re.compile(r"(?i)^player\d$")


def blocos(texto):
    """[(condicoes, resposta)] de um roteiro desmontado"""
    return [(m[1], m[2]) for m in re.finditer(r"^IF$(.*?)^THEN$(.*?)^END$", texto, re.S | re.M)]


def fim(cena):
    """quem abre a conversa que encerra a cena, ou None: a ultima fala do ultimo bloco que tem uma, se nada depois (nem antes) desliga o modo de cena nem emenda outra cena"""
    if re.search(r"(?i)EndCutSceneMode\(\)", cena):
        return None
    ultimo = None
    for m in re.finditer(r'(?i)ActionOverride\("([^"]+)",\s*(?:StartDialog\w*|Dialogue\w*)\(|(?:^|\s)(StartCutScene(?:Ex)?\(|StartDialog\w*\(|MoveToArea\w*\(|LeaveArea\w*\()', cena):
        ultimo = m[1]
    return ultimo


def pergunta(cond, quem):
    """2 = a condicao falha se a pessoa faltar; 1 = so se ela tiver MORRIDO (!Dead e !StateCheck valem tambem para quem foi dissipado ou nunca esteve ali); 0 = nao pergunta"""
    q = re.escape(quem)
    if re.search(rf'(?i)(?<![!\w])(?:See|Detect|InMyArea|Exists|Range|IsValidForPartyDialogue|Name|InParty|StateCheck|CheckStat\w*|Allegiance|NumCreature\w*)\("{q}"', cond):
        return 2
    return int(bool(re.search(rf'(?i)!(?:Dead|StateCheck)\("{q}"', cond)))


def frageis(cenas, chamadas):
    """[(0 = nao pergunta por ela, 1 = so se morreu; quem chama, cena, pessoa)]. cenas = {nome: texto}; chamadas = [(onde, dono, condicao, cena, o que roda antes)]; dono = a pessoa dona do roteiro, que esta viva se ele roda"""
    out = []
    for onde, dono, cond, cena, antes in chamadas:
        quem = fim(cenas.get(cena, ""))
        if not quem or EQUIPE.match(quem) or quem.lower() == (dono or "").lower():
            continue
        if quem.lower() in {x.lower() for x in CRIA.findall(cenas[cena] + antes)} or pergunta(cond, quem) == 2:
            continue
        out.append((pergunta(cond, quem), onde, cena, quem))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    jogo = ap.parse_args(argv).jogo
    if not (jogo / "chitin.key").is_file():
        print(f"nao e um jogo: {jogo}")
        return 2
    sys.path.insert(0, str(EET))
    from lojas_itens import Leitor
    ler = Leitor(jogo)
    chamam, nomes = [], set()
    for n in ler.nomes("bcs"):
        try:
            d = ler.ler(n, "bcs")
        except FileNotFoundError:
            continue
        # StartCutScene 120, StartCutSceneEx 272 (action.ids); confere no texto
        if re.search(rb"(?:^|\s|AC\r?\n)(?:120|272)OB", d):
            chamam.append(n)
    textos = f.desmontar(jogo, chamam)
    chamadas = []
    for n, t in textos.items():
        for cond, resp in blocos(t):
            for c in CHAMA.findall(resp):
                nomes.add(c.lower())
                chamadas.append((n, n, cond, c.lower(), t if "CutSceneId(" in t else resp))  # numa cena, vale tudo o que ela criou antes de emendar a outra
    cenas = f.desmontar(jogo, sorted(nomes))
    fr = sorted(set(frageis(cenas, chamadas)))
    print(f"{len(chamam)} roteiros chamam {len(nomes)} cenas; {len(fr)} suspeitas")
    for p, onde, cena, quem in fr:
        print(f"{'so pergunta se morreu' if p else 'NAO pergunta'}: {onde} chama {cena}, que so acaba se {quem} falar")
    return int(bool(fr))


if __name__ == "__main__":
    sys.exit(main())
