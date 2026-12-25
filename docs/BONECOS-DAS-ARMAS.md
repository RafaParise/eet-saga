# Que boneco cada arma leva na mão (P120, 24/12/2026)
Medido na cópia por `ferramentas/corpos_armas.py JOGO` (só armas que se largam; compara o conteúdo do conjunto dos corpos altos, WQL). 1151 armas, 737 pares de ícone e boneco, 19 bonecos diferentes.

| Boneco | Tipos de arma que o usam | Itens | Ícones diferentes | Mesmo conteúdo que |
|---|---|---|---|---|
| DD | adaga 106 | 106 | 68 | - |
| S1 | espada longa, bastarda, katana 93 | 93 | 54 | S0 |
| AX | machado 82 | 82 | 51 | - |
| HB | alabarda 49, machado 31, martelo 1 | 81 | 50 | - |
| BW | arco 69 | 69 | 44 | BS |
| S2 | espada longa, bastarda, katana 68 | 68 | 43 | - |
| WH | martelo 74 | 74 | 41 | - |
| SS | espada curta 71, adaga 2, espada longa, bastarda, katana 1 | 74 | 41 | - |
| CB | besta 56 | 56 | 41 | - |
| SC | espada longa, bastarda, katana 40 | 40 | 31 | - |
| SP | lança 40, cajado 1 | 41 | 28 | - |
| QS | cajado 45 | 45 | 28 | Q2 Q3 Q4 |
| S0 | espada longa, bastarda, katana 42 | 42 | 27 | S1 |
| CL | maça 40 | 40 | 27 | M2 MC MS |
| SL | funda 32 | 32 | 25 | - |
| MC | maça 35, estrela da manhã 1, cajado 1 | 37 | 23 | CL M2 MS |
| MS | estrela da manhã 41 | 41 | 20 | CL M2 MC |
| FL | mangual 35 | 35 | 20 | F0 F1 F3 |
| BS | arco 16 | 16 | 15 | BW |
| S3 | espada longa, bastarda, katana 17 | 17 | 11 | - |
| FS | espada longa, bastarda, katana 10, adaga 1 | 11 | 8 | - |
| Q3 | cajado 8 | 8 | 7 | Q2 Q4 QS |
| Q2 | cajado 9 | 9 | 6 | Q3 Q4 QS |
| F3 | mangual 5 | 5 | 5 | F0 F1 FL |
| GS | cajado 10 | 10 | 5 | - |
| F0 | mangual 5 | 5 | 5 | F1 F3 FL |
| Q4 | cajado 5 | 5 | 5 | Q2 Q3 QS |
| M2 | maça 4 | 4 | 3 | CL MC MS |
| F1 | mangual 3 | 3 | 3 | F0 F3 FL |
| F2 | espada curta 1, espada longa, bastarda, katana 1 | 2 | 2 | - |

## O que isso diz
- Certo o que o Rafael viu: longa (S1) e bastarda (S0) são o mesmo desenho; clava (CL), maça (MC, M2) e estrela da manhã (MS) também; arco curto e longo, os cajados e os manguais idem.
- O item aponta duas letras (ITM 0x22). Letras novas dão boneco novo; a arma muda de cor por efeito do item.

## Provado na cópia (24/12/2026, `ferramentas/provar_letras.py`, fotos em `~/Jogos/_fotos-provas/letras` e `letras2`)
- O motor ACEITA letras que não conhece: item com Z1 desenha os arquivos `WQLZ1*`, e no inventário `WPLZ1INV`. Cada arma pode ter boneco próprio.
- Arma maior cresce a partir do CABO. Ampliada em volta do pé, ela flutua longe da mão (foto).

## Regras do desenho (pedidos de 24/12)
- Uma coisa só: ícone, figura do inventário e boneco do mapa mostram o mesmo item.
- Ordem das fontes: descrição e história originais do item, depois os dados dele (peso, força exigida, penalidade), depois o ícone. Ícone que contradiz o texto também se refaz; o texto original não muda.
- Item gigante com penalidade tem tamanho de gigante, com a mão no cabo.

## Caminho (o que ainda é hipótese)
1. FEITO: letras novas aceitas (acima).
2. O quadro antigo dá a pose (cabo, ponta, o que a mão esconde); o ícone dá a forma e as cores. Girar e encurtar o ícone nessa pose, quadro a quadro.
3. Prova pequena com cinco: longa, bastarda, clava, maça e estrela da manhã. Só depois as outras, por ícone.
4. Fazer para cada altura de corpo (WQS, WQM, WQN, WQL) e para a mão esquerda. As poses são as mesmas do P117 (mão e arma) e dos corpos novos (P119): um gerador só.
- Tamanho: um conjunto inteiro de armas de uma altura tem uns 12 MB comprimidos; medir na prova de cinco antes de prometer os 737.
