#!/usr/bin/env python3
"""racas_jogaveis.py - P111, P112: docs/RACAS-JOGAVEIS.md a partir de docs/racas-jogaveis.json (numeros do livro). Saida 1 = numero sem fonte ou modelo que falta.

Uso: python3 ferramentas/racas_jogaveis.py JOGO [--md docs/RACAS-JOGAVEIS.md]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_aparencias as g  # noqa: E402

DADOS = Path(__file__).resolve().parent.parent / "docs" / "racas-jogaveis.json"
# raca: (corpos novos de gerar_corpos.py, corpos de monstro do proprio jogo, que ficam a escolha)
MODELOS = {"orc": ((0x61C0, 0x61C1), (0xE800, 0xE820, 0xE840)), "goblin": ((0x61C2, 0x61C3), (0xE400, 0xE410)), "ogro": ((0x61C4, 0x61C5), (0x9000,)), "meio-ogro": ((0x61CE, 0x61CF), (0x7000,)), "ogro mago": ((0x61D0, 0x61D1, 0x62D0, 0x62D1), (0x2200,)),
           "hobgoblin": ((0x61C6, 0x61C7), (0x8100,)), "kobold": ((0x61C8, 0x61C9), (0x8200,)), "gnoll": ((0x61CA, 0x61CB), (0x8000,)), "bugbear": ((0x61CC, 0x61CD), (0xE267, 0xE266)),
           "pixie": ((0x61D2, 0x61D3), ()), "homem-lagarto": ((0x61D4, 0x61D5), (0xE500, 0xE510, 0xE520)), "minotauro": ((0x61D6, 0x61D7, 0x62D6, 0x62D7), (0xE070,))}


NA_CRIACAO = """
## Na criação de personagem (componente 2 do univo_aparencia)

Instala e confere: `ferramentas/gerar_racas.py`. Prova em jogo: `provar_racas_novas.py` (números) e `prova_criacao_iwd2.sh JOGO PASTA racaR-C` (clicando). Os números saem desta mesma tabela.

- As doze entram na lista de raças, depois do meio-orc. Para o motor são humanas até a pessoa chegar ao jogo; aí ela recebe a raça verdadeira (o número de RACE.IDS), os atributos e o resto. Vale para todos os criados da equipe, não só o protagonista.
- **Atributos**: a nota rolada mais o ajuste, cortada na faixa do livro ("o que passar do máximo pode ser baixado até o limite"). A tela mostra a conta. Um ogro comporta 73 pontos e o jogo nunca rola menos de 75: sempre se perde algum.
- **Classes**: a lista só mostra as do livro. O ogro mago só tem tendências leais.
- **Aplicado**: vida extra, CA natural, infravisão, ajuste de ladrão (bolsos, fechaduras, armadilhas, furtividade, esconder), -1 no ataque sob o sol (orc, goblin, kobold), -4 e -2 do ogro e do meio-ogro contra gnomos e anões, dobro da experiência e poderes por nível do ogro mago; dano como criatura grande (componente 2110, pela raça do alvo) e, pelo tamanho, -1 no ataque e na armadura (SRD 3.5, Size Modifiers; componente 2540, P341) para gnoll, bugbear, meio-ogro, ogro, ogro mago e minotauro.
- **O motor não tem**: ouvir, escalar e ler; voo; metamorfose em bípede comum; multiclasse guerreiro/xamã e xamã/ladrão; bônus de surpresa do bugbear; detectar construção.
- **Poderes da pixie**: Invisibilidade, Conhecer Tendência, Confusão pelo toque e Dissipar Magia como mago de 8º nível, uma vez por dia cada. No livro ela é invisível o tempo todo; aqui é uma vez por dia, porque nenhuma raça pode ser obrigatória (P341). Ficam de fora, porque o motor não tem: ilusão com som, Luzes Dançantes, ESP, voo e mudar de forma.
- **Ataque natural**: o homem-lagarto e o minotauro têm um botão que troca a arma da mão pelas garras e cauda (3 ataques de 1d4: a média do livro é 1d3, 1d3 e 1d6) ou pela cabeçada (1 ataque de 2d6), e outro que recolhe. Fonte dos dados: Player's Option: Skills & Powers.
- **Minotauro**: imune a Labirinto e +3 na moral. Ficam de fora: +3 contra medo mágico, faro e bônus de surpresa.
- **Homem-lagarto**: ficam de fora o nado, o fôlego, a pele que precisa ser molhada e o andar 6 (o motor não cumpriu mudança pequena de passo, medido em 30/12/2026).
- **Decisão**: o nível máximo por classe do livro fica escrito aqui e NÃO é aplicado, como o jogo já faz com anões, elfos e halflings.
- **Não feito**: +1 dos gnomos contra kobolds e dos anões contra hobgoblins; quem é exportado da criação sem entrar no jogo sai como humano.
"""


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("--md", type=Path)
    o = p.parse_args(argv)
    d, f, falta = json.loads(DADOS.read_text(encoding="utf-8")), g.Fonte(o.jogo), []
    linhas = [f"# Raças jogáveis novas (P111, P112)\n\nGerado por `ferramentas/racas_jogaveis.py`. Fonte dos números: {d['fonte']}.\n",
              "| Raça | " + " | ".join(d["ordem_atributos"]) + " | Mínimo a máximo | Classes e nível máximo | Multiclasses | CA | Vida extra no nível 1 | Outros |\n|" + "---|" * 13]
    for n, r in d["racas"].items():
        for campo in ("ca", "vida_nivel_1"):
            if r[campo] is None:
                falta.append(f"{n}: {campo} sem fonte")
        novos, velhos = MODELOS[n]
        if not novos:
            falta.append(f"{n}: sem corpo próprio com equipamento à vista")
        falta += [f"{n}: modelo {m:#x} não existe no jogo" for m in (*novos, *velhos) if f.ini(m) is None]
        linhas.append(f"| {n} | " + " | ".join(f"{a:+d}" if a else "0" for a in r["ajuste"]) + " | " + ", ".join(f"{a} a {b}" for a, b in zip(r["min"], r["max"])) + " | "
                      + ", ".join(f"{c} {v}" for c, v in r["niveis"].items()) + " | " + ", ".join(r["multi"]) + f" | {r['ca'] or 'conferir'} | {r['vida_nivel_1'] if r['vida_nivel_1'] is not None else 'conferir'} | "
                      + "; ".join(r["outros"] + ([r["divergencia"]] if "divergencia" in r else [])) + " |")
    linhas += ["\n## Ladrão: ajuste por raça (tabela 14 do livro, em %)\n", "| Raça | " + " | ".join(d["ordem_ladrao"]) + " |\n|" + "---|" * 9]
    linhas += [f"| {n} | " + " | ".join(f"{v:+d}" if v else "0" for v in r["ladrao"]) + " |" for n, r in d["racas"].items() if r["ladrao"]]
    linhas += [NA_CRIACAO]
    linhas += ["\n## O que falta\n", *(f"- {x}" for x in falta)]
    if o.md:
        o.md.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(*falta, f"{len(falta)} pendencia(s) em {len(d['racas'])} racas", sep="\n")
    return int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())
