# A volta dos poderes de filho de Bhaal (P224)

Pedido: recuperar os poderes que o Irenicus leva no Spellhold, se a história, os livros e as regras derem uma forma.

## O que se perde e quando
- São os seis poderes dos sonhos do BG1 (`SPIN101` a `SPIN106`). As tabelas `DRMTXT2` a `DRMTXT7` dão um por sonho, conforme a reputação, em pares: cada poder aparece no máximo **duas vezes**. [Certo: tabelas da cópia]
- Só o Spellhold tira (`CUT41I`, magia `LOSE_ALL`): "Perde todos os poderes de Bhaal." (fala 50672). A cena fica como no original (decisão do Rafael, 25/12/2026).

## A alma volta quando Irenicus cai no Inferno
| Fala | O que diz |
|---|---|
| 54823 | Na morte dele na Árvore da Vida a alma **não** volta: cai para longe do mundo mortal e arrasta o protagonista |
| 5743 | Capítulo 7: "Ele ainda tem minha alma, e talvez esse seja o motivo pelo qual fui arrastado para o Inferno" |
| 6426 | No Inferno: os testes "me aproximaram da recuperação de minha alma" |
| 68362 | Imoen, no Trono de Bhaal: "desde que você recuperou tua alma de Irenicus" |

No roteiro o instante é um só: `HELLSLAY.BCS` põe `DefeatedJon` = 1 quando ele cai, e `AR2900.BCS` segue dali para a cena final. (`AR2906.BCS` tem o mesmo bloco, mas nenhuma área o usa.)

## O que é original e o que é dedução nossa
- **Original:** a alma volta ali. [Certo: falas acima]
- **Dedução nossa:** os seis poderes voltam junto com ela. O jogo original não devolve; nenhum mod nem regra achada devolve (uma busca só, 25/12/2026, não exaustiva). [Certo: nenhum roteiro do jogo os dá de novo]
- O Trono de Bhaal dá os poderes próprios dele, que não mudam.

## Como foi feito (componente 1340, `mods/univo_eet/lib/alma_volta.tph`)
1. **A conta, na chegada a Brynnlaw** (`CUT41C` e `CUT41D`): a história já descansa a equipe ali. Gasta-se um uso de cada poder; se ainda sobra um cheio, eram dois; e descansa de novo. O jogador não vê nada.
2. **A devolução, no instante da derrota**: `AR2900` dá de volta exatamente o que foi contado e zera a conta no mesmo passo.
3. Nenhuma cena e nenhuma fala mudam.

Medido no motor em 25/12/2026, e é o que obriga a esse desenho:
- `HaveSpellRES` só vê poder com uso cheio; `HaveKnownSpellRES` vê também o já gasto. Nenhum dos dois conta quantos.
- Numa cena aberta pelo próprio Player1 com `StartCutSceneEx(cena,TRUE)`, as condições de cada bloco valem para ele; aberta pelo console, não.
- `RemoveSpellRES` marca **um** uso como gasto; não apaga o poder.
- Na ficha gravada, a repetição só aparece nas magias memorizadas (0x2B0); nas conhecidas (0x2A0) cada poder vem uma vez.

## Limite
Save que já passou de Brynnlaw sem este componente não tem a conta e não recebe nada de volta.

Prova: `python3 ferramentas/provar_alma.py COPIA DESTINO --base SAVE` (saída 0).
