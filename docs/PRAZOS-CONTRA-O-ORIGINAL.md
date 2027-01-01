# Prazo do arquivo contra o jogo comprado (P154, 31/12/2026)

Só leitura, na leva 19, sobre os feitiços com diferença de duração do `textos-de-todos.json`. Nada foi lançado em jogo. Rodada do Icewind Dale 2 = 7 s. "Usa" = fichas e roteiros que citam o código, sem dizer se a luta chega a lançá-lo.

## O original concorda com o prazo curto: o arquivo é que está errado (3)

| Feitiço | Original comprado | Arquivo | Texto antigo | Usa | Se corrigir |
|---|---|---|---|---|---|
| `iwwi620` Vigor Troll | IWD2 `spwi620`: 140 s (20 rodadas); IWD1 `spwi632`: 2 turnos | sem fim | 2 turnos | 3 fichas (53malavo, 61izbela, 61prisi1), 3 roteiros | o inimigo para de regenerar: luta mais fácil |
| `iwpr111` Perdição | IWD2 `sppr111`: 1 minuto por nível | 1200 s em todo nível | 1 turno | 45 fichas, 28 roteiros | o -1 na equipe acaba antes: mais fácil |
| `iwin968` Invocação de Monstro III | IWD2 `spin968`: 3 rodadas + 1 por nível | sem fim | 2 rodadas + 1 por nível | 0 fichas, 1 roteiro (63isaic1) | a criatura chamada vai embora: mais fácil |

**CORRIGIDOS no componente 2820 (01/01/2027, com o sim do Rafael: "pode consertar os prazos dos feitiços").** Vigor Troll: 20 rodadas (2 turnos). Perdição: 1 turno por nível, do 1º ao 30º. Invocação de Monstro III: 3 rodadas + 1 por nível, do 1º ao 30º. Conta-se em rodadas e turnos, não em segundos: a rodada do Icewind Dale 2 tem 7 s, a daqui 6. O texto sai junto. Para quem lança acima do 20º nível a Perdição passa a durar MAIS que os 1200 s de antes (no 24º, 1440 s); das 45 fichas, são 14 acima do 20º.

Confere: `prazos_originais.py JOGO` sai 0. Em partida: `provar_prazos_originais.py`. As 6 de prazo igual em todo nível (abaixo) seguem sem mexer.

## O original também é sem prazo: fica (2)

`idpr398` Convocar Homens-lagarto e `idpr399` Convocar Trolls: no IWD1 comprado, `sppr328` e `sppr329`, de mesmo nome, são sem prazo e trazem o mesmo texto errado. Usa: highsumm e d4hisum.

## Sem origem achada, ou de mod: fica (3)

- `idwi599` Animar os Mortos: não há `spwi599` no IWD1 nem no IWD2; só o nome coincide com o `spcl106` (8 horas). Usa: roteiro udlich1.
- `bplyksum` Animar os Mortos (9999 s): de mod; usa: roteiro llyrk.
- `dw#clone` Simulacro: peça do SCS; usa: roteiros bg0516 e ppjon.

## Prazo igual em todo nível, onde o IWD2 cresce por nível (6)

`iwpr428`, `iwpr524`, `iwpr729`, `iwwi223`, `iwwi610`, `iwwi719`. O número é próximo do que o original dá em nível alto (do 15º ao 24º), e sobra para quem lança em nível baixo. Não conferi o nível de quem usa. Mesma regra: mexe na luta.

## Arquivo igual ao do BG2 comprado, com o texto errado lá também

`demochm`, `senspisu`, `spin114`, `spin115`, `spin116`, `spin704`, `spwi943`: o texto é que muda.
