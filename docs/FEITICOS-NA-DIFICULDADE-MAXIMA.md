# Feitiços que a dificuldade máxima anula (P181, 25/12/2026)

Os saves do Rafael estão em Legado de Bhaal (`BD_NIGHTMARE_MODE` = 1).

## O que a dificuldade faz [Certo: lido no binário, `CGameSprite::NightmareUpgrade` e `Unmarshal`]
- Vale para quem NÃO é da equipe e não tem a bandeira 22 da ficha ("ignora o pesadelo"). Quem entra na equipe volta ao normal (`AddCharacterToParty`).
- **Nível de cada classe + 12** (de verdade, na ficha: não é "só em algumas contas"), vida × 3 + 80 (invocado do lado do jogador: × 2 + 20), salvaguardas −5, TAC0 −5, CA melhor.
- O teto de nível dos feitiços compara com o nível já somado (`CGameEffect::CheckAdd` usa `GetMaximumLevel`). Um kobold de nível 1 vira 13: o Dormir, que pega até o 4, nunca funciona. O teto de vida (Palavras de Poder) sofre o mesmo com a vida.

## A regra
O livro conta DADOS DE VIDA da criatura. O kobold continua sendo um kobold: a dificuldade é invenção do motor, não regra. Então o feitiço adaptado pega as MESMAS criaturas da dificuldade normal, e nenhuma a mais. Salvaguarda, resistência e imunidade não mudam.

## Conserto escolhido
1. Marca (estado de feitiço novo, efeito 328) em toda ficha sem a bandeira 22 cujo maior nível original é até 12. Quem tem a marca E nível 13 ou mais foi inchado: não precisa perguntar a dificuldade, e na normal nada muda.
2. Cada efeito com teto de nível até 12 ganha um gêmeo com a faixa + 12, só para quem tem a marca e não é da equipe (nível subido de verdade não conta).
3. Teto de vida (Palavras de Poder, Símbolo da Morte): o gêmeo usa vida × 3 + 80.
4. Save já começado não tem a marca nas criaturas das áreas visitadas: vale para partida nova.

## Quantos são (medido na versão final)
66 feitiços com teto de nível (53 com nome) e 11 com teto de vida: `Dormir`, `Ordem`, `Jato de Cores`, `Nuvem Assassina`, `Feitiço da Morte`, `Caos`, `Palavra Sagrada` e `Profana`, `Grande Grito`, `Jato Prismático`, `Controlar Mortos-vivos`, `Redemoinho`, `Tempestade da Vingança`, Palavras de Poder e outros. FALTA: a mesma conta nos ITENS (varinhas) e nos .eff, e a decisão de um por um.

## A decidir com medida em jogo
- Dissipar Magia compara nível de conjurador, e o do inimigo também sobe 12: os efeitos dele quase não saem (P179).
- Expulsar mortos-vivos usa o nível somado e é do motor.
- [EE_Fixpack 270](https://github.com/Gibberlings3/EE_Fixpack/issues/270): salvaguarda abaixo de 4 vira 20 em vez de negativa.

## Como ficou montado: componente 1250 (univo-core, 25/12/2026)
Gerador, decisões e conferência: `ferramentas/gerar_dificuldade.py` (`listar`, `montar`, `conferir`) e `docs/feiticos-dificuldade.json` (98 arquivos com teto, cada um com decisão e motivo). O que mudou do desenho acima:
- **Quatro marcas, não uma** (nível original 0 a 11, 12 a 23, 24 a 35, 36 ou mais). "Inchada" = marca da faixa n E nível igual ou maior que 12 × (n + 1). Vale para qualquer nível: entram os tetos 14, 18 e 20 e as Palavras de Poder contra quem passa do 12.
- **O motor só soma 12 a nível que não seja zero** [Certo: `NightmareUpgrade`]. Recrutável fica sem marca (o motor desfaz o inchaço e a pessoa sobe de verdade), e por isso não é preciso perguntar se é da equipe.
- **Teto** [Certo: `CheckAdd`]: máximo diferente de zero recusa quem está acima; depois o mínimo recusa quem está abaixo. Mínimo maior que o máximo nunca age.
- **Palavras de Poder** [Certo]: vida atual menor que 60 (Matar), 30, 60 e 90 (Atordoar: 4d4, 2d4 e 1d4 rodadas) e 20 (Dormir: 30 s). Na sombra viram morte, atordoamento e sono comuns. Quem é imune só ao efeito 209 ganha imunidade à sombra.
- **Dissipar**: na sombra, o nível de quem lança vai escrito com 12 a mais, só contra quem é do outro lado. Inimigo contra inimigo já compara 12 com 12.
- Quem remove um feitiço pelo nome (321) remove a sombra também.
- **Ordem**: depois de tudo o que mexe em item, feitiço ou ficha (1280) e antes do 1200, porque escreve arquivos inteiros. Leva uns 8 minutos: são 10.596 fichas, uma a uma, pelo WeiDU.
- Fora, com motivo no JSON: 12 arquivos (troll caído, proteção de quem lança, faixa impossível que é sobra dos dados do dano).
- Vida zero-nível: 117 fichas têm nível 0; o nível delas não sobe, mas a vida sim. As Palavras de Poder continuam errando nelas.
FALTA: a prova em jogo (`ia/nucleo/entregas-eet/provar_dificuldade.py`) e os `.eff` com teto (die, death, stun): se o motor honra o teto deles, a mesma conta vale para a Lâmina Vorpal e outros.

## O desenho de partida (guardado como estava)
- **Condição "inchada"** = tem a marca E nível da 1ª classe (STATS 34) >= 13 E não é da equipe (EA diferente de 2). No SPLPROT só há OU (0x103) e a negação dele (0x104): fazer o E pela negação, com linha que cita linha (a 47 do jogo já faz isso).
- **Marca** = estado de feitiço livre (210 a 241 estão livres no SPLSTATE), efeito 328 em cada ficha sem a bandeira 22 com maior nível até 12: 8.410 das 10.870 fichas têm nível até 12, isentas são 253. Depois de todo componente que cria ficha.
- **Gêmeo S'** = cópia inteira de S (mesmas habilidades por nível, sem os efeitos de quem lança, projétil 1), com a faixa de nível + 12 em cada efeito que tenha faixa. Em S, no começo: 326 -> S' se inchada; depois 324 contra o próprio S se inchada. Quem não é inchado não percebe nada.
- Não mexer nos campos de quem os usa como dados: efeitos 12, 17, 18, 67, 127, 146, 148, 151, 331. Mínimo sem máximo num feitiço sem teto é sujeira de campo: deixar.
- Dentro de S', os efeitos 206, 318, 321 e 324 que citam S passam a citar S'. ATENÇÃO: os 324 do começo (elfo 90%, meio-elfo 30%, morto-vivo) têm de continuar valendo, e a chance sai UMA vez só.
- Item (Vara de Sono `wand08`, Vara de Nuvem Assassina `wand13`, `z0wand24`, `z0dartpd`, `mepsal`, `sw1p01`): S' é um feitiço novo com os efeitos da habilidade.
- **Palavras de Poder**: o limite está em dois lugares, no 324 com a linha 144 (vida: 20, 60, 90) e no próprio motor (Matar 60; Atordoar 30, 60 e 90; Dormir 20). Em S' o 324 vira vida × 3 + 80 (140, 260, 350) e o 209, 210 e 217 têm de ser trocados por efeitos comuns, porque o motor recusaria de novo.
- Teto acima de 12 (Aura de Desespero 18, Medo de Vampiro 14, Sopro 20): fica fora, com motivo a escrever; a marca não distingue.
- **Prova**: partida em Legado de Bhaal e outra normal; em cada uma, criaturas de nível original 1, 4, 5 e 12, um elfo, um morto-vivo e um da equipe com nível de verdade 13: cada feitiço da lista tem de pegar as mesmas nas duas. Antes (falha) e depois.
Leitores usados: a lista dos tetos se refaz lendo mínimo e máximo de nível (0x20 e 0x1C do efeito) nos .spl e .itm.
