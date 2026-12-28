#!/usr/bin/env python3
"""documento_contrafeiticos.py - P179: escreve P179-CONTRAFEITICOS.md com o que cada contrafeitico tirou, em jogo, de cada feitico (le o quadro.json do provar_contrafeiticos.py). univo-core, 25/12/2026
Uso: python3 documento_contrafeiticos.py COPIA DESTINO_DA_PROVA [--saida ARQ]
Antes: provar_contrafeiticos.py COPIA DESTINO --so-comparar (todos os casos), que grava o quadro inteiro. Saida 0 = escrito; 2 = quadro incompleto."""
import argparse
import collections
import json
import sys
from pathlib import Path

import provar_contrafeiticos as c

GRUPOS = [("Dissipar", ["SPPR303", "SPWI302", "SPWI326", "SPCL231", "SPWI630"]), ("Tira proteções", ["SPWI321", "SPWI419", "SPWI513", "SPWI608", "SPWI704", "SPWI705", "SPWI805", "SPWI903"]),
          ("Tira ilusões", ["SPWI203", "SPPR309", "SPWI322", "SPWI515", "SPWI609", "SPPR505"]), ("Cura", ["SPPR403", "SPPR350", "ILMENDU"])]
ORDEM = [n for _, z in GRUPOS for n in z]
REGRA = {
    "SPPR303": "sorteio pelo nível", "SPWI302": "sorteio pelo nível; só em inimigos", "SPWI326": "sorteio pelo nível", "SPCL231": "sorteio com o dobro do nível do Inquisidor",
    "SPWI630": "tira tudo o que se dissipa de quem o lança", "SPWI321": "todas as proteções contra magia até o 5º nível", "SPWI419": "uma proteção contra magia até o 8º nível, a maior",
    "SPWI513": "todas as proteções específicas e de combate até o 9º nível", "SPWI608": "uma proteção contra magia até o 8º nível, a maior", "SPWI704": "uma proteção contra magia de qualquer nível, a maior",
    "SPWI705": "uma proteção contra magia até o 8º nível, a maior, por golpe", "SPWI805": "uma proteção contra magia de qualquer nível, a maior", "SPWI903": "todas as proteções contra magia",
    "SPWI203": "invisibilidade", "SPPR309": "invisibilidade", "SPWI322": "ilusões até o 3º nível", "SPWI515": "ilusões até o 5º nível e invisibilidade", "SPWI609": "todas as ilusões e invisibilidade",
    "SPPR505": "todas as ilusões e invisibilidade", "SPPR403": "paralisia, atordoamento, teia e lentidão", "SPPR350": "medo, encanto, loucura e confusão", "ILMENDU": "medo e doença"}


def casa(antes, depois):
    """S = saiu tudo; p = saiu parte; . = ficou; vazio = nao ha o que olhar"""
    return "" if not antes else "S" if not depois else "p" if depois < antes else "."


def documento(quadro, nomes):
    linhas = collections.defaultdict(list)
    for s in sorted({s for z in quadro.values() for s in z}):
        chave = tuple(casa(*quadro[k].get(s, (0, 0))) for k in ORDEM)
        if any(chave):
            linhas[chave].append(s)
    t = ["# P179: cada contrafeitiço contra cada feitiço, visto em jogo (25/12/2026)", "",
         f"{len(ORDEM)} contrafeitiços contra {sum(map(len, linhas.values()))} feitiços do jogador, dentro do jogo: antes e depois, lidos no save. Prova: `provar_contrafeiticos.py`; regra do motor no começo dela.", "",
         "**Como ler:** `S` saiu tudo, `p` saiu parte, `.` ficou, vazio = o efeito já tinha acabado. A mesma linha junta os feitiços que se comportam igual em todas as colunas. Quem lança é de nível 40 contra feitiço de nível 1: o Dissipar passa em 99 de 100.", "",
         "## O que cada um tira", "| Contrafeitiço | Tira |", "|---|---|", *(f"| {nomes(k)} (`{k.lower()}`) | {REGRA[k]} |" for k in ORDEM), "",
         "## Quem segura", "- **Desvio, Armadilha, Absorção e afins** seguram o Fender e perdem o nível dele (Desvio 12 vira 7); em zero, a proteção cai.",
         "- **Escudo de Feitiço** segura um contrafeitiço e cai.", "- **Imunidade: Abjuração** segura o Fender e não se gasta. O Golpe de Feitiço passa por ela.",
         "- **Ataque de Feitiço e Palavra Secreta** passam por essas proteções sem gastá-las: existem para tirá-las. Só o Escudo de Feitiço os segura.",
         "- **Dissipar:** um dado de 0 a 99 por alvo, o mesmo para todos os efeitos dele. O efeito sai se o dado passar de 50, menos 5 por nível acima dele ou mais 10 por nível abaixo: 49% com níveis iguais, 99% com dez acima, 9% com quatro abaixo, 0% com cinco abaixo.", "",
         "## Onde o texto do jogo diz outra coisa",
         "- **Dissipar e Remover Magia:** o texto promete chance mínima (1% em dois deles, 5% nos outros dois). Não existe: com 5 níveis a menos o dado precisaria passar de 100, e o maior é 99 (lido no executável, `CGameEffectList::RemoveAllEffects`, 0x1cd640). As 26 tentativas em jogo, todas falhas, combinam com isso, mas sozinhas não provariam: com 1% de chance, dariam zero em 77% das vezes.",
         "- **Escudo Antimagia:** o texto diz que tira surdez e imbecilidade. Tira tudo o que se dissipa de quem o lança, inclusive as próprias proteções que o Dissipar tiraria.",
         "- **Fender:** a lista do texto não cita Evasão, Evitar Morte, Sol Maior, Égide, Emoção: Fúria e Proteção contra o Bem em raio de 3 metros. Ele também tira esses.",
         "- **Detectar Ilusões, Oráculo e Visão Verdadeira:** tiram também Cegueira, Surdez, Assustar, Embaçar e Santuário, que são da escola da ilusão. O texto não cita.",
         "- **Fora isso,** todo feitiço que o texto cita pelo nome e que ainda durava na hora da leitura saiu em jogo.", "",
         "## O que sobra", "- Magia `spwi918`: o efeito que se renova sozinho some e volta; aparece como diferença em 8 colunas e não depende do contrafeitiço.", "- `ilmendu`: lançado em quem já o tem, renova o próprio som.", "",
         "## A tabela inteira", "| Feitiços | " + " | ".join(f"{nomes(k)} (`{k.lower()}`)" for k in ORDEM) + " |", "|---|" + "---|" * len(ORDEM)]
    for chave, ss in sorted(linhas.items(), key=lambda z: (-len(z[1]), z[1])):
        t.append(f"| {', '.join(f'{nomes(s)} (`{s.lower()}`)' for s in ss)} | " + " | ".join(chave) + " |")
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--saida", type=Path, default=Path(__file__).with_name("P179-CONTRAFEITICOS.md"))
    o = ap.parse_args(argv)
    quadro = json.loads((o.destino / "quadro.json").read_text())
    if falta := [k for k in ORDEM if not quadro.get(k)]:
        print("faltam no quadro:", " ".join(falta))
        return 2
    x = c.af.Feiticos(o.copia)
    o.saida.write_text(documento(quadro, lambda n: (c.nome(x, n) or "sem nome").replace("|", "/")), encoding="utf-8")
    print(o.saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
