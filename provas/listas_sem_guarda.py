#!/usr/bin/env python3
"""listas_sem_guarda.py - P165 da EET: acha no ui.menu a lista que dá erro de Lua quando se clica fora das linhas.

Uso: python3 listas_sem_guarda.py JOGO|ui.menu     só lê. Saída 0 = nenhuma lista nossa sem guarda; 1 = há; 2 = uso errado
O motor manda 0 na variável da lista quando o clique cai abaixo da última linha, e chama a ação antes de mouseoverRow existir
quando o clique cai na borda (vistos em partida em 27/12: s36, sub-raça; s33, conversa). Guarda = "if TABELA[var] then", "local v = TABELA[var]" com "if v", ou "(mouseoverRow or 0)".
NÃO prova que a tela faz o que devia, nem vê o erro que está dentro de uma função chamada pela ação."""
import re
import sys
from pathlib import Path

# menus que a interface nossa não troca: vêm assim do jogo e da LeUI. A ação para no erro, a tela segue e nada se perde.
HERDADAS = {"CHARACTER_SCRIPT", "CHARACTER_SOUND", "START_CAMPAIGN_SELECT", "MOVIES", "CONNECTION", "MULTIPLAYER"}
PEDACO = re.compile(r'`[^`]*`|"[^"]*"|\'[^\']*\'|//[^\n]*|--[^\n]*|\{|\}|\w+')


def blocos(texto):
    """(nome, início, fim) de cada bloco entre chaves, sem contar as que estão em texto ou em Lua"""
    pilha, ultima = [], None
    for m in PEDACO.finditer(texto):
        s = m.group()
        if s == "{":
            pilha.append((ultima, m.start()))
        elif s == "}" and pilha:
            yield (*pilha.pop(), m.end())
        elif re.match(r"\w", s):
            ultima = s


def sem_guarda(codigo, var):
    """por que esta ação quebra num clique fora das linhas; None = não quebra"""
    if re.search(r"\bmouseoverRow\s*[-+*/<>]", codigo):
        return "conta com mouseoverRow, que pode não existir"
    for m in re.finditer(r"([\w.]+)\[\s*" + re.escape(var) + r"\s*\]\s*[.\[]", codigo):
        inteiro = re.escape(m[1]) + r"\[\s*" + re.escape(var) + r"\s*\]"
        antes = codigo[:m.start()] + " "
        apelido = re.search(r"\blocal\s+(\w+)\s*=\s*" + inteiro + r"\s*\n", antes)
        guardada = r"\b(if|and)\s+(" + inteiro + (r"|" + apelido[1] if apelido else "") + r")\s+(then|and)\b"
        limite = r"\b" + re.escape(var) + r"\s*>\s*#" + re.escape(m[1]) + r"\b.*\bthen\s+return\b"
        if not re.search(guardada, antes) and not re.search(limite, antes):
            return f"lê {m[1]}[{var}] sem ver se a linha existe"
    return None


def achados(texto):
    """[(menu, linha, ação, motivo)]"""
    todos = list(blocos(texto))
    menus = [(a, b, (re.search(r"\bname\s+[\"']([^\"']+)", texto[a:b]) or ["", "?"])[1]) for n, a, b in todos if n == "menu"]
    saida = []
    for nome, a, b in todos:
        var = re.search(r"\bvar\s+[\"']?(\w+)", texto[a:b]) if nome == "list" else None
        if not var:
            continue
        menu = next((n for x, y, n in menus if x <= a < y), "?")
        for q in re.finditer(r"\b(action\w*)\s*(\"[^\"]*\"|'[^']*')", texto[a:b]):
            if motivo := sem_guarda(q[2], var[1]):
                saida.append((menu, texto.count("\n", 0, a + q.start()) + 1, q[1], motivo))
    return saida


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    p = Path(argv[0])
    if p.is_dir():
        p = next((x for x in (p / "override").iterdir() if x.name.lower() == "ui.menu"), p)
    if not p.is_file():
        print(f"sem ui.menu em {argv[0]}")
        return 2
    texto = p.read_text(encoding="utf-8", errors="replace")
    listas = sum(n == "list" for n, *_ in blocos(texto))
    if not listas:
        print("nenhuma lista lida: arquivo errado?")
        return 2
    tudo = achados(texto)
    nossas = [x for x in tudo if x[0] not in HERDADAS]
    for menu, linha, acao, motivo in nossas:
        print(f"SEM GUARDA {menu} l.{linha} {acao}: {motivo}")
    print(f"{listas} listas, {len(nossas)} sem guarda, {len(tudo) - len(nossas)} herdadas do jogo (só sujam o registro)")
    return int(bool(nossas))


if __name__ == "__main__":
    sys.exit(main())
