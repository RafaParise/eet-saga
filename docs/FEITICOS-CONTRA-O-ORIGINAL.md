# Quatro feitiços contra o jogo comprado (P154, 01/01/2027)

**Decidido (01/01/2027): o Rafael disse sim aos três** (Fúria Animal, Névoa da Morte, Abi-Dalzim). Feito no componente 2830 (`lib/feiticos_originais.tph`); confere `feiticos_originais.py` e `furia_animal.py`. De fora, com motivo: a morte de plantas e elementais da água no Abi-Dalzim (`#WILT`, específico 150), porque na saga esse número é dos githyanki. Os números do `iwpr517` e o Escudo de Lathander ficam.

Só leitura, na leva 20, contra o Icewind Dale 1 (EE) e o 2 comprados. Nada foi lançado em jogo. "Usa" = fichas e roteiros que citam o código. O sim do Rafael de 01/01 valeu para os três prazos do 2820, **não** para estes.

| Feitiço | Original | O nosso | Usa | Se igualar |
|---|---|---|---|---|
| `idwi019` Névoa da Morte (armadilha) | IWD1 `spwi030`: ácido de 4, 8 e 16 por rodada seguida na névoa; -2 de Força e Destreza por 1 rodada (salva contra Feitiço); passo a 50% | só o passo a 50%: **dano nenhum** | 3 roteiros: `d5t2019` (área id4005), `gnt2019` (id4003, id9714), `necchest` (id9705) | mais difícil |
| `idpr517` e `iwpr517` Fúria Animal: a loucura | IWD1 `sppr522` + `sppr522b`: 15 sorteios, um por rodada, de 0 a 5 em 100; quem é sorteado ataca todos por 1 rodada. IWD2 `sppr517`: 5% por rodada no texto | os 15 sorteios existem, mas chamam `idpr517b` e `iwpr517b`, que não existem: **nunca há loucura** | `idpr517`: Escamas de Ogien (`ogien`, `uvj120`), do jogador. `iwpr517`: 20sabrin, 61yaprie, 61yasumm e 3 roteiros | inimigo: um pouco mais fácil; quem veste as Escamas: um pouco mais difícil |
| `iwpr517` Fúria Animal: os números | IWD2 `sppr517`: +4 de Força, +4 de Constituição, passo a 120%, +2 nas salvaguardas | Força 21, +25 de vida, passo a 140%, +3 | os mesmos da linha de cima | mais fácil |
| `iwpr514` Escudo de Lathander | IWD2 `sppr514`: menos 3 de dano por golpe (corte, perfuração, esmagamento, fogo, frio, ácido, eletricidade), 2 rodadas | +15% às mesmas resistências, 2 rodadas | 61yaprie, 61yasumm e 1 roteiro | quase igual: empata em golpe de 20; abaixo disso o original protege mais, acima o nosso protege mais |

## O que proponho

1. **Loucura da Fúria Animal: consertada neste ramo** (`trab-tel-furia`), sem juntar. `lib/furia_animal.tph` copia o filho do original para os dois nomes e devolve a frase ao texto do `iwpr517`, que o 2800 tinha tirado. `ferramentas/furia_animal.py JOGO` confere. Falta o número do componente (depois do 2800) e ver em partida. O texto das Escamas de Ogien já promete os 5%.
2. **Névoa da Morte: defeito de conversão.** O `iwd1_eet` já traz o `IDWI019.SPL` assim. [Provável] ele copiou o arquivo do jogo antigo, em que o dano morava no projétil: o `spwi019` do IWD2 comprado também só tem a lentidão, e o texto dele promete 2d6 por rodada. Não consertei: endurece três armadilhas, e quem pergunta ao Rafael é a EET. O texto de hoje promete 8 de dano e morte de criatura chamada, que o arquivo não faz.
3. **Números do `iwpr517` e Escudo de Lathander:** ficam. São escolha de escala da conversão, e o texto do 2800 já diz o que o arquivo faz.

## Achado a mais

- `idwi805` Murchamento de Abi-Dalzim: no IWD1, `spwi812` dá 1d8 por nível, de 16d8 para cima, metade se salvar. O nosso dá 4d8 fixos, 2d8 deles com salvamento: bem mais fraco. Também vem assim no `iwd1_eet`. Usa: Kieran (`kieran`), Vaarglan (`vaarglan`, `vaarglnd`), os roteiros deles e o `necchest`. Igualar deixa essas lutas mais difíceis.
- Comparei os feitiços que os roteiros do IWD1 chamam com os que os mesmos roteiros chamam aqui: 941 dos 1182 comuns pareiam um a um. Nos outros 241, que os mods mudaram, olhei só os feitiços que não tinham aparecido nos pareados. Compara quais efeitos existem, não os números. Perderam dano ou penalidade na conversão: só os dois acima. A Névoa Corrosiva de Malavon (`idwi904`, 3d8 de ácido) é igual à do original.
- Efeito 333 chamando feitiço que não existe: em todo `.spl` e `.itm` da cópia (408 efeitos), só os dois da Fúria Animal.

## Mortalha de Chamas (`iwwi511`): leitura, não medida

O texto diz 5 rodadas. O arquivo pede 10 golpes, mas o efeito 321 o remove aos 30 s, e com um golpe por rodada cabem 5. Concorda com o IWD2 (`spwi511`: 5 rodadas, 3d6 por rodada, 1d6 em volta). Não foi medido em partida.
