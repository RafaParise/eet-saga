# P119: a figura do inventário de cada raça (24/12/2026)

**Era:** oito raças altas com o corpo do meio-orc e três baixas com o do gnomo, só a cabeça trocada (648 pares reprovados em `figuras.py`).

**Agora:** cada raça sai de OUTRO desenho do jogo, na estatura dela (`FIGURAS` em `gerar_corpos.py`). Troca = o clérigo veste o desenho do guerreiro e vice-versa; o ladrão, o do clérigo.

| Raça | Corpo de base | Largura x altura | Classe do desenho |
|---|---|---|---|
| orc | meio-orc (CO) | 1,06 x 0,98 | troca |
| hobgoblin | elfo (CE) | 1,12 x 1,07 | troca |
| gnoll | humano (CH) | 1,00 x 1,05 | troca |
| bugbear | halfling (CI), pele virada pelo | 1,26 x 1,40 | a mesma |
| meio-ogro | anão (CD), sem barba | 1,22 x 1,42 | troca |
| ogro | anão (CD), sem barba | 1,42 x 1,50 | a mesma |
| ogro mago | gnomo (CG) | 1,36 x 1,44 | a mesma |
| goblin | halfling (CI) | 0,84 x 0,90 | troca |
| kobold | gnomo (CG) | 0,76 x 0,80 | troca |

As mulheres usam o desenho feminino da mesma base, um pouco mais estreito.

**Arma, escudo e elmo crescem junto:** a figura da arma é `WP` + 3ª letra do `height_code` + código + `INV`. O jogo usa S, M, L, N e H; cada raça e sexo ganhou uma letra só dela, com as 64 figuras na mesma conta do corpo. Por isso a mão não sai do cabo.

**Conferir:** `corpos_racas.py JOGO` (corpo no mapa e figura; no portão de leitura do `provar_final.sh`). No modelo clássico do BG1, gnomo = anão e meio-orc = humano, como no original: motivo em `docs/figuras-motivos.json`.
