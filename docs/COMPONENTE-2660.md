# Componente 2660: os itens próprios dos seis e o monte deles no Black Pits 1 (P379 a P382)

Escrito pela parise-linux em 31/12/2026, no ramo `trab-objetos`. Quem liga no `univo_eet.tp2` é a EET.

## Como ligar
Antes de montar (os ícones saem do desenho do jogo e ficam fora do git): `python3 ferramentas/gerar_itens_da_equipe.py COPIA`

Lugar: depois do 730, do 2610 e do 2670, antes do 2590 e do 1690, com as seis fichas já em `characters/`.

```
BEGIN @1661 DESIGNATED 2660 LABEL ~univo_eet-itens-da-equipe~
REQUIRE_PREDICATE GAME_IS ~eet~ @2
REQUIRE_COMPONENT ~univo_eet/univo_eet.tp2~ ~730~ @3
REQUIRE_PREDICATE FILE_EXISTS ~univo_eet/itens_da_equipe/uv1estr.bam~ @3
LOAD_TRA ~univo_eet/itens_da_equipe/textos.tra~

INCLUDE ~univo_eet/lib/itens_da_equipe.tph~
```

O número `@1661` do texto é sugestão: conferir se está livre no `setup.tra`.

## Conferir
| O quê | Comando | Saída certa |
|---|---|---|
| Os 41 itens, as fichas, os montes e o roteiro | `itens_da_equipe_certos.py COPIA` | 0 |
| O monte contra as perícias | `monte_da_equipe.py COPIA --instalado` | 0 |
| Em partida: qual monte aparece | `provar_monte_da_equipe.py COPIA DESTINO` | 0, e olhar as fotos |
| Em partida: tudo vestido | `provar_itens_da_equipe.py COPIA DESTINO` | 0, e olhar as fotos |
| Em partida: dos Fossos ao Baldur's Gate, vestidos | `provar_fossos_da_equipe.py COPIA DESTINO` | 0, e olhar as fotos |

## Como funciona
- **Quem são os seis:** a ficha pronta ganha a variável `UVSEIS` (1 a 6). A `UVBIO` não serve sozinha: o roteiro do mundo a zera ao entregar a biografia. O nome na tela não conta. **Quem rodar o `equipe_padrao.py` depois do 2660 apaga a marca**; o conferente acusa.
- **Os montes:** os dois ficam gravados na `oh9310`, no mesmo ponto, e o dos seis nasce desligado. Com os seis na equipe, em qualquer ordem, o roteiro da área desliga o do 730 e liga o deles no mesmo passo, uma vez só. Com qualquer outra equipe nada muda.
- **Os itens:** base, estatísticas e cores saem do jogo na hora de instalar; só nome, história e efeito são nossos. Preço 0: o preço de tabela das bases soma 4.669, e o monte viraria ouro na loja.
- **Kits (P385):** cada dono usa os seus itens com o kit de hoje e sem kit nenhum. As proibições de kit das bases ficaram: 0x4 e 0x8 (guerreiros) e 0x20000. Título novo sobre a classe de hoje não esbarra nelas.
- **Passagens, em partida (31/12):** Fossos para a Fortaleza da Vela, 41 de 41 no mesmo lugar do corpo; ida e volta aos dois Icewind Dale, 36 de 36 (cinco dos seis). Nenhum dobrado.
- **Passagens:** só some item citado pelo nome numa lista, e nenhum roteiro, conversa ou tabela cita os 41.

## Fora do 2660, para a EET decidir
- **O faxineiro da arena come peças do monte do 730, hoje.** Depois da primeira luta o `bpgarb.bcs`, do jogo original, apaga do chão uma `dagg01`, `blun01`, `sw1h07`, `staf01`, `bow05` e `arow01`. No save da prova sumiram quatro peças do 730. No monte dos seis, só uma pilha de flechas corre o risco, se ficar no chão depois da luta.
- **Black Pits 2 (1240):** continua com o arsenal comum para todos. O pedido só fala do 1. Os itens próprios que chegarem lá seguem a regra da história (a cena que tira o equipamento).
