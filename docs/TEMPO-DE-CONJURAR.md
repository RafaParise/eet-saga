# P340: o que encurta o tempo de conjurar (componente 2400)

**Regra:** tudo somado (item, magia, kit, talento) tira no máximo 1 das magias de tempo 2 a 5 e 2 das de tempo 6 ou mais. As de tempo 1 não mudam. Penalidade passa inteira.

**Fonte:** *Alacrity*, magia de mago de 3º nível, *Tome of Magic* (TSR, 1991), p. 24: https://regalgoblins.com/2erules/TM/DD04180.htm . "Nunca abaixo de 1" também está em *Spells & Magic* (clérigo) e *Faiths & Avatars* (Mystra).
**O que é nosso:** no livro é uma magia com duração; aqui a tabela dela vira o limite do total, inclusive dos itens permanentes. Nenhum livro lido tem item que encurte a conjuração, e o motor deixava a soma chegar a zero.

| Mago | Soma | Tempo que some, antes / depois | Magias que saem na hora, antes / depois |
|---|---|---|---|
| nível 10 | 2 (Sangue de Kossuth) | 57% / 27% | 53% / 11% |
| nível 20 | 4 (Traje de Vecna) | 70% / 26% | 61% / 7% |
| nível 20 | 7 (os dois e o Chapéu de Mago) | 92% / 26% | 83% / 7% |
| nível 30 | 7 | 91% / 25% | 79% / 5% |

Os 11, 7 e 5% são as magias que já têm tempo 0 sem item nenhum. É conta sobre as magias do jogo, não partida; em partida: `ferramentas/provar_pressa.py`.

**O que muda:** Traje de Vecna de 4 para 2 (fica com CA 5 e 10% de resistência à magia); a versão do Sangue de Kossuth que dava 4 e dizia 2 passa a dar 2; Agilidade Mental para em 2 no nível 12; o adivinho para em 2 no nível 8 (ia a 5); o paladino de Mystra vai de 3 para 2. Itens de 1 ficam em 1, e todos os textos dizem o limite.
**Quem segue a regra:** a equipe e quem está do lado dela. Inimigo não: a pressa do chefe é da criatura, e os sequenciadores do SCS usam "menos 10 por 1 segundo".
**Onde mora:** `ferramentas/pericias/pericias.c` (`demora_nova`), ligada por `override/uvpressa.txt`; sem a biblioteca, valem só os números novos dos itens.
Conferir: `python3 ferramentas/pressa_do_livro.py JOGO` (`--lista` mostra cada item).
