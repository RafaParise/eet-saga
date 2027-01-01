#!/usr/bin/env python3
"""regras_iguais.py - P86: as mesmas regras em todos os jogos da saga. So le.

No EET tudo roda num motor so; o que pode mudar de um jogo para outro sao as tabelas que o campaign.2da troca por campanha e os tres roteiros do mundo. Confere:
  1 cada coluna do campaign.2da: ou e a mesma em todos, ou esta em DA_HISTORIA (motivo escrito), ou aponta tabelas que a parte 2 compara. Coluna nova que mude reprova
  2 CLASTEXT e RACETEXT de cada jogo: mesmas linhas, e nome e descricao iguais aos da saga (componente 2860); a biografia e de cada jogo
  3 REPUTATION: a mesma tabela (Black Pits nao tem reputacao)
  4 nenhum texto do jogo com sobra de variavel do instalador ("uvsper2 sper04uv_t%%", 01/01/2027)
  5 regra nossa (bloco que cita uv...) no roteiro do mundo de um jogo esta nos outros dois, fora DO_LUGAR (motivo escrito)
Uso: python3 ferramentas/regras_iguais.py JOGO      (~5 s)   Saida 0 = iguais
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

DA_HISTORIA = {
    "ICON": "desenho da tela de escolha", "INTERDIA": "conversas entre companheiros", "MUSIC": "musica", "TBPPARTY": "equipe pronta", "PDIALOG": "conversas de quem entra e sai", "SAVE_DIR": "pasta dos saves",
    "STARTARE": "onde comeca", "STARTPOS": "onde comeca", "STWEAPON": "armas de quem comeca por ali", "25STWEAP": "armas de quem comeca por ali", "WORLDMAP": "mapa do mundo", "INTRO_MOVIE": "filme",
    "KEEP_POWERS": "poderes que quem importa traz", "INTERACT": "conversas entre companheiros", "YEARS": "calendario", "WORLDSCRIPT": "roteiro do mundo: parte propria de cada jogo",
}
TEXTOS = {"CLASTEXT": ("LOWER", "DESCSTR", "MIXED", "BRIEFDESC", "FALLEN_NOTICE"), "RACETEXT": ("NAME", "DESCSTR", "UPPERCASE")}
MUNDO = ("baldur", "baldur25", "bdbaldur")  # BG1, BG2 e os dois Icewind Dale; Trono; Dragonspear
NOSSO = re.compile(rb'"(?:GLOBAL|LOCALS)?(uv\w+)', re.I)
DO_LUGAR = {"uv_tem_": "entrega numa loja ou lugar que so existe naquele jogo", "uvvirt": "segue um ato de reputacao que o roteiro original daquele jogo ja traz"}
SOBRA = re.compile(rb"uv_\w*%|%uv_?\w+|%%")


def tabela(l, nome):
    """(colunas, {linha: {coluna: valor}})"""
    t = [x.split() for x in (l.ler(nome.lower(), "2da") or b"").decode("latin1").splitlines()]
    if len(t) < 3:
        return [], {}
    return t[2], {r[0].upper(): dict(zip(t[2], r[1:])) for r in t[3:] if r}


def conferir(l, falas):
    ruins = []
    cols, jogos = tabela(l, "campaign")
    if not jogos:
        return ["campaign.2da nao foi lido"]
    for c in dict.fromkeys(cols):
        valores = {v[c].upper() for v in jogos.values() if c in v and v[c] != "*"}
        if len(valores) > 1 and c not in DA_HISTORIA and c not in TEXTOS:
            ruins.append(f"campaign.2da {c}: muda de jogo para jogo sem motivo escrito: {sorted(valores)}")
    for c, colunas in TEXTOS.items():
        _, saga = tabela(l, c)
        if not saga:
            ruins.append(f"{c}.2da nao foi lido")
        for t in sorted({v[c].upper() for v in jogos.values() if v.get(c, "*") != "*"} - {c}):
            _, dele = tabela(l, t)
            ruins += [f"{t}: falta a linha {x}" for x in sorted(set(saga) - set(dele))] + [f"{t}: a linha {x} so existe nele" for x in sorted(set(dele) - set(saga))]
            for x in saga.keys() & dele.keys():
                dif = [k for k in colunas if int(saga[x].get(k, -1)) > 0 and saga[x][k] != dele[x].get(k)]
                if dif:
                    ruins.append(f"{t} {x}: {', '.join(dif)} diferente da saga")
    ruins += [f"texto {i} com sobra do instalador: {m[0][:40]!r}" for i, x in enumerate(falas) for m in [SOBRA.search(x[1])] if m]
    return ruins + do_mundo({w: l.ler(w, "bcs") or b"" for w in MUNDO})


def do_mundo(roteiros):
    blocos = {w: {x.split(b"\nCR")[0] for x in re.split(rb"(?:^|\n)CR\n", d)[1:]} for w, d in roteiros.items()}
    ruins = [f"{w}.bcs vazio" for w, b in blocos.items() if not b]
    for b in sorted(set().union(*blocos.values())):
        nomes = sorted({x.decode("latin1").lower() for x in NOSSO.findall(b)})
        onde = [w for w in blocos if b in blocos[w]]
        if nomes and len(onde) < len(blocos) and not all(n.startswith(tuple(DO_LUGAR)) for n in nomes):
            ruins.append(f"regra so em {', '.join(onde)}: {' '.join(nomes)[:80]}")
    return ruins


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    j = Path(sys.argv[1])
    r = conferir(Leitor(j), q.ler_tlk(next((j / "lang").glob("pt_[bB][rR]")) / "dialog.tlk")[1])
    print(f"{len(r)} diferenca(s) de regra entre os jogos", *r[:40], sep="\n  ")
    sys.exit(bool(r))
