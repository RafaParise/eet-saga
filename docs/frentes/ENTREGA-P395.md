# ENTREGA: P395, guia das habilidades de cada monstro (31/12/2026)

## O que foi feito
- `ferramentas/guia_monstros.py` (novo, só lê o jogo) e `ferramentas/test_guia_monstros.py` (novo, 6 testes).
- `docs/GUIA-MONSTROS.md` (gerado, 2,9 MB): 104 raças, 1.978 tipos (raça + classe + nome na tela), 6.070 fichas, 1.221 poderes. Lido de `~/Jogos/_prova-final`, que não mudou durante o trabalho (último arquivo: 31/12, 13h06).
- Cada tipo traz: resistências (ficha mais o que veste), resistência à magia, imunidades, o que está sempre ligado, ataques com o efeito do golpe, poderes (da ficha e do roteiro) e a linha **Para ser ele**, com o que pôr num personagem: raça, corpo, itens, arma e efeitos com número. *Muda em* diz o que as outras fichas do mesmo tipo têm de diferente.
- No fim do guia: itens que os monstros vestem, roteiros com mais de 12 poderes e a tabela dos poderes (código, nome, como se usa, o que faz). O passo a passo para montar o personagem está no começo.
- Reaproveitado: `habilidades_originais`, `poderes_de_criaturas`, `feiticos_iguais`, `defesa_por_tipo`, `lojas_itens`, `passivas_tabela`, `catalogo-pt.json`. O significado de cada efeito é o do IESDP (endereço no guia).

## Como conferir
| Comando (de dentro da pasta) | Saída de hoje |
|---|---|
| `python3 ferramentas/guia_monstros.py ~/Jogos/_prova-final --conferir docs/GUIA-MONSTROS.md` | saída 0; tudo em 0: efeito sem tradução, poder sem explicação, ficha fora do guia, guia desatualizado |
| `python3 ferramentas/guia_monstros.py ~/Jogos/_prova-final --provar docs/GUIA-MONSTROS.md` | saída 0; 1.978 tipos montados só com o texto do guia, 0 diferem do monstro |
| `cd ferramentas && python3 -m pytest -q test_guia_monstros.py` | 6 passed |
| `python3 ferramentas/guia_monstros.py ~/Jogos/_prova-final --ver ghoul` | o bloco de um tipo na tela |

O `--provar` usa o meu leitor dos dois lados: prova que o guia basta, não que o leitor está certo. Por isso cruzei as resistências físicas com `balanco_armas.resistencias`: 6.058 de 6.070 iguais. Abri 6 das 12 diferentes: em 5, a outra ferramenta não soma o efeito gravado na ficha nem a arma da mão; na `hightort`, ela parece contar as vagas de item rápido, e não segui até o fim. Também li uns 15 poderes ao lado da descrição do jogo.

## O que falta para o P395 fechar
1. **Ver em partida** um monstro montado como personagem só pelo guia (aqui era proibido abrir o jogo). A receita entra numa cópia da ficha de um personagem com `--ver FICHA --montar docs/GUIA-MONSTROS.md BASE.cre SAIDA.cre`. O arquivo montado foi relido pelo programa, mas nunca carregado no jogo. A classe, o nível, a vida e o nome da base ficam.
2. **Gerar de novo na versão final**: `--md docs/GUIA-MONSTROS.md` leva uns 10 s. Quando a `_prova-final` for atualizada, o `--conferir` passa a sair 1 até isso ser feito.
3. `FONTES-MONSTROS-DEFESAS` do Duet não foi usado (não havia aviso de liberado). O guia diz o que o jogo FAZ, não se bate com o livro.

## Limites do guia
- O que é fixo no programa do jogo, fora de ficha, item, feitiço e roteiro, não aparece.
- Poder "pelo roteiro" = ação que lança sem a magia na ficha. O guia não diz em que condição o roteiro lança.
- Não entram: perícias de arma, salvamento somado por efeito (o número da ficha está lá) e marcas internas sem efeito de luta.
- Estados do jogo aparecem com o número e o nome em inglês do `SPLSTATE.IDS`.
- 75 poderes não têm nome no jogo; aparecem como "(sem nome no jogo)", com o que fazem.

## Achados para outros pedidos (não mexi em nada)
- `SPIN974` Explosão Psiônica: o texto diz 5 rodadas de atordoamento, o arquivo faz 60 segundos, 10 rodadas (P154). **Resolvido 31/12 (`consertos_guia.tph`):** 60 s já vêm dos dois jogos comprados; o texto passa a 10 rodadas. Livro: 3d4 (https://www.completecompendium.com/appendix/mindflay/).
- `SPIN788` Prender a Alma: o texto diz que não há salvamento; o arquivo dá salvamento contra morte com -5 (P154). **Resolvido 31/12 (`consertos_guia.tph`):** no jogo comprado não há salvamento; o SCS o dá de propósito (readme, "Spellcasting Demiliches"). O texto passa a dizer.
- Efeito 292 (imune a golpe pelas costas) gravado com chance 0 a 0 em 1.603 fichas de monstro (1.687 no jogo todo). FALTA FONTE de o jogo respeitar a chance em efeito de ficha; se respeitar, a imunidade quase nunca vale. O guia não a conta nessas fichas e avisa no começo. **Respondido 31/12 (P391, em partida):** efeito preso na ficha ignora a chance; 0 a 0 agiu 600 de 600. A imunidade vale.
- 10 fichas têm resistência a eletricidade gravada como 128, que em um byte com sinal vira -128%. Parece erro de quem escreveu (P390). **Resolvido 31/12 (`consertos_guia.tph`):** o motor lê com sinal. São 22 bytes em 19 fichas, as 10 e mais 9 do Icewind Dale.
