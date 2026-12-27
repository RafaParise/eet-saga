# Limite de criaturas evocadas (P270, 26/12/2026)

**Decisão do Rafael (26/12): o limite fica como está, 5 comuns e 1 celestial.** Nada muda no `SUMMLIMT.2DA`.

## O que os livros dizem
- AD&D 2ª edição: sem teto geral; cada magia diz quantas criaturas traz. [Provável: fórum e wiki; o Livro do Jogador não foi conferido]
- 3.5 (SRD): sem teto geral; cada magia diz quantas, e criatura evocada não evoca outra. [Certo]

## O que cada jogo diz
| Jogo | Limite | Como se sabe |
|---|---|---|
| BG:EE, limpo e em português | 5 e 1 | [Certo] lido no `SUMMLIMT.2DA` das instalações daqui |
| EET (BG1, SoD, BG2, ToB, IWD1 e IWD2 no mesmo motor) | 5 e 1 | [Certo] lido na versão final e nas cópias |
| BG1 de 1998 | nenhum | [Provável] fóruns; veio com o motor do BG2 |
| BG2 e ToB de 2000/2001 | 5; o celestial veio com o ToB | [Provável] fóruns |
| Icewind Dale EE, sozinho | **6** e 1 | [Certo] lido em 27/12 no `SUMMLIMT.2DA` da instalação daqui. Na saga o Vale roda no motor do BG2 e fica com 5: uma criatura a menos |
| IWD1 de 2000 | as fontes brigam: sem limite, ou 6 com o Heart of Winter | [Provável] fóruns |
| IWD2 de 2002 | um relato só diz 6 | [Palpite] não há tabela para ler |

O "seis" do readme do Tweaks Anthology não é o que a tabela da EET diz.
**A decisão de 26/12 foi tomada antes de se ler o 6 do Icewind Dale EE; vale até ele dizer outra coisa.**
Fontes: `DUET-COMPANHEIROS-REGRAS.md`, parte (a), e `DUET-EVOCADOS.md` (27/12; no kit, em `duet/entregas/eet/`), com a ligação de cada fórum.

## O freio de cada magia, no livro
O livro não tem teto porque cada magia já traz o seu: quantas criaturas vêm e por quanto tempo.
| Magia | Quantas | Freio | Grau |
|---|---|---|---|
| Evocar Monstros II (2ª edição) | 1d6 de 2º nível | somem quando mortos | Provável, wiki |
| Evocar Monstros VI (2ª edição) | 1 a 3 | demoram até 3 minutos para chegar | Provável, wiki que cita o Livro do Jogador, p. 190 |
| Conjurar Elemental (2ª edição) | 1 | cada tipo só uma vez por dia; 1 turno por nível; risco de perder o controle | Provável, blog |
| Conjurar Animais (2ª edição) | dados de vida somados até o dobro do nível | 2 rodadas por nível | Provável, wiki |
| Evocar Monstros I e II (3.5) | 1, ou 1d3 mais fracas | 1 rodada por nível | Certo, d20srd |

## Como o motor conta (lido no executável em 26/12)
`CGameEffectSummon` (efeito 67, também quando chamado pelo 177) e `CGameEffectRandomSummon` (magias que sorteiam o monstro) fazem a mesma conta:
1. Só olha o limite se quem evoca é da equipe ou imagem de alguém dela. **Inimigo não tem limite.**
2. Comuns: aliados com gênero SUMMONED (6) ou SUMMONED_DEMON (9), presentes numa área. Chegou a 5, recusa e avisa.
3. Celestiais: aliados de gênero 5 com animação 0x7F3B ou 0x7F3C (deva e planetário). Chegou a 1, recusa DEVAGOOD, PLANGOOD, DEVAEVIL e PLANEVIL.
4. O celestial não gasta vaga dos comuns, mas **com 5 comuns em campo ele também é recusado**: evocar o celestial primeiro.
5. Familiar e companheiro novo: nunca usar gênero 6 nem 9, senão gastam vaga.

## Medido em jogo
`ferramentas/provar_evocados.py COPIA DESTINO`: a equipe tenta 2 celestiais e 9 comuns; um inimigo evoca 8.
Resultado em 26/12, 16h56, numa cópia (`_prova-p169t`), com a tabela instalada: **saída 0**.

| Quem | Tentou | Ficaram |
|---|---|---|
| Equipe, comuns | 9 | 5 |
| Equipe, celestiais | 2 | 1 |
| Inimigo, comuns | 8 | 8 |

O jogo seguiu a 30 quadros por segundo, sem parada. Não medido em jogo: o celestial recusado com 5 comuns em campo (item 4), que é só leitura do executável.
Falta repetir na versão final.
