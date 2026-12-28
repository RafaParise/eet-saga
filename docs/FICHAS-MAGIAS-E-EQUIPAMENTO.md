# Fichas coerentes: magias, equipamento e capacetes (P58, P59, P60)

Medido em 23/12/2026 na EET-iwd logo depois do SCS (foto `eet-ANTES-nostalgia`), com `ferramentas/auditar_fichas.py`. Só conta ficha USADA (citada por área, roteiro, diálogo ou tabela):
9.199 fichas, 3.797 de gente com classe de jogador, 1.305 de classe de magia. A conta antiga (281 sem magia) somava fichas que o jogo não usa.

| Defeito | Antes | Depois (cópia) | Exceções escritas |
|---|---|---|---|
| Classe de magia sem magia nenhuma | 123 | 0 | 27 (cadáver, sonho, Imoen em cena, encapuzado, criança, prisioneiro) |
| Veste ou empunha o que não pode usar | 130 | 0 | 58 itens (marca do personagem, arma do deus, aparência de fantasma, cota drow) |
| Arco ou besta sem munição | 3 | 0 | 0 |
| Guerreiro de armadura ou hostil sem arma | ver nota | 0 | 4 |
| Capacete mais comum | helm01, 38%; desenho H0, 44% | helm08, 15%; desenho H5, 16% | medido já com o visual clássico (NostalgiaPack) |
| Escudo mais comum | shld01a, 16% | 16% | já variado: pequeno, médio, grande e broquel em 12 desenhos |

Nota: de 160 guerreiros sem arma, só entram na conta os de armadura ou hostis. Os outros são civil, escravo, criança, cadáver ou monge: ficam sem arma de propósito.
As exceções, com o motivo de cada uma, moram em `EXCECOES` no `auditar_fichas.py`.

## O que o mod faz
- 650 (`univo_eet-fichas-coerentes`): o item proibido vai para a MOCHILA da pessoa (continua no saque) e entra um equivalente permitido de encantamento próximo. O conjurador ganha magias na quantidade das tabelas do jogo
  (vida comum, defesa e luta) e o roteiro `uvmagia` num espaço de roteiro VAZIO: cura-se abaixo de 60% de vida e, com inimigo à vista, protege-se e ataca. Só magia de um alvo, para não acertar os vizinhos.
- 660 (`univo_eet-capacetes-variados`): o capacete comum sem poder troca só de forma, entre 5 desenhos escolhidos para equilibrar os 8 que existem. `helm22` não tem desenho no corpo (a pessoa aparecia sem capacete); também troca.
  O NostalgiaPack, instalado depois da 1ª medição, trocou os desenhos: a 1ª lista, de 10 arquivos, viraria só 5 formas. Medir sempre DEPOIS do último mod de visual.
- Lista gerada: `python3 ferramentas/gerar_fichas.py JOGO --aplicar`. O WeiDU só mexe em ficha que ainda está como na medição. Recrutáveis do BG1 e do Dragonspear ficam fora (componente 500); nos do BG2 só o DESENHO do capacete varia (P58), a proteção é a mesma.

## Prova (cópias `~/Jogos/_prova-fichas`, antes do visual clássico, e `~/Jogos/_prova-fichas-final`, foto de antes do `eet-end`)
- `conferir_fichas.py ANTES DEPOIS`: 575 fichas mudadas na 1ª e 517 na 2ª, 0 com perda de item, magia, roteiro, efeito ou atributo.
- Em jogo (`provar_fichas.py`): Edion Caradoc, mago 24 que não tinha magia nenhuma, lançou Pele de Pedra, Imagem de Espelho e Escudo ao ser atacado; guardas com capacetes diferentes na mesma foto.

## Preço e o que falta
- Cerca de 8 ladrões de cota de malha passam a couro cravejado +1: armadura 1 ou 2 pontos pior. É a regra da classe.
- FALTA: versão final (passo `univo-fichas` do instalador); P58: fotos de 3 grupos na versão final; P59: ver a seção abaixo;
  o auditor não vê restrição de kit nem efeito 319.

## P59: objetos do ofício (componente 690, 23/12/2026)
Quem não faz magia leva o que o ofício pede. Critério, em `OFICIOS` do `ferramentas/gerar_objetos.py`:
| Ofício | Leva |
|---|---|
| Guerreiro, paladino, soldado de Amn, Punho Flamejante, guarda da cidade, vigia de Candlekeep | 1 poção de cura; 2 do nível 9 em diante |
| Ladrão (e guerreiro/ladrão), patrulheiro, monge | a cura e 1 antídoto |
| Civil e qualquer adulto sem uma moeda | 3 a 32 moedas |
| Conjurador | magias (componente 650) |
- Só objeto comum e barato (75 e 100 moedas), para não virar mina de ouro. Novato (nível 1) não leva poção.
- Fora, com motivo: recrutável e aliado (o jogador decide), morto-vivo, construto, cadáver, preso, escravo, criança, figura encapuzada, Imoen em cena.
- [Certo, visto no save] o SCS 6100 já dá poções próprias (`dw#ptnNN`, que não caem no saque) quando a pessoa aparece; na ficha só se vê a marca `dw#rndNN`. Quem tem a marca E roteiro que bebe fica como está.
  Quem tem a marca e nenhum roteiro (ex.: o gladiador) carregava poção sem saber beber: ganha o `uvpocao`, num espaço de roteiro vazio.
- Medir: `gerar_objetos.py JOGO --conferir` (só lê; 0 = ninguém sem o que devia ter). Provar: `provar_objetos.py`.
- Armadilhas: jogo de comparação incompleto errava a conta calado (agora o gerador recusa); e a 1ª lista dava poção a cadáveres.
