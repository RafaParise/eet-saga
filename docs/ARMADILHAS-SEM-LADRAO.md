# Armadilhas sem ladrão na equipe (P275)
26/12/2026. **Decisão do Rafael (26/12): A, dentro dos livros.** Nada foi mudado no jogo ainda. Motor provado e listas prontas em 26/12, à noite (fim deste arquivo): tabela de fontes APROVADA por ele em 27/12 (dito ao univo-core).

## O que os livros dizem
| Fonte | O que diz | Serve para |
|---|---|---|
| Player's Handbook (2ª ed.), p. 260, Find Traps | quem lança sabe se a armadilha é mágica ou mecânica, "but not its exact effect, nor how to disarm it" | **contra**: a magia sozinha não ensina a desarmar |
| Player's Handbook, p. 268, Glyph of Warding | a runa não cede a exame físico nem mágico, "though they can be dispelled by magic", e o ladrão de nível alto também a vence | **a favor**: Dissipar Magia desfaz a armadilha MÁGICA |
| Player's Handbook, p. 267, Dispel Magic | tira magia de criatura ou objeto; base 11 em 1d20, mais ou menos a diferença de nível | a chance, com número do livro |
| Sage Advice (revista Dragon) | "there is no hard and fast rule"; quem entende como a armadilha funciona "could have some chance to break it"; o ladrão leva vantagem grande | mecânica: permitido, a critério do mestre, sem número |
| Demihuman Deities (Forgotten Realms), Limited Thieving Skills | certos sacerdotes têm perícias de ladrão: 20 pontos por nível, no máximo 15 numa só (ex.: o de Brandobaris, halfling) | dom próprio de sacerdote: só os que o livro cita |
| Player's Handbook, anão | percebe armadilha de pedra (1 a 3 em 1d6); nada sobre desarmar | anão acha, não desarma |

Lido nas transcrições (adnd2e.fandom.com, regalgoblins.com, PDF do Demihuman Deities). O Sage Advice veio copiado num fórum (dragonsfoot.org, t=41065): o número da revista está por conferir.

## Como está o jogo hoje (candidata, lido nos arquivos)
- Acham: a magia Achar Armadilhas (`sppr205`), o pergaminho, a Vara de Detecção, o Símbolo de Sehanine, Penumbra e Cinismo +4, o poder `ohoord2` e a escolha de domínio `uvg53`. Só mostram.
- Desarmam: ladrão e kits, multiclasses de ladrão e **monge** (a perícia Achar Armadilhas do motor já desarma).
- Contagem bruta de armadilhas: BG1 232 no chão e 286 em baús; Dragonspear 106 e 51; BG2 e Trono 396 e 165; Icewind Dale 258 e 44; Icewind Dale II 155 e 88. Quase todas do chão são desarmáveis (10 não, no BG2 e Trono; 6 não, no Icewind Dale): essas ficam como o jogo quis.

## Escolha
**A (recomendada, dentro dos livros)**
1. Armadilha mágica já revelada: Dissipar Magia lançada nela a desarma, com a chance do livro.
2. Armadilha mecânica já revelada: quem a revelou por magia, pergaminho ou dom tenta desarmar, com chance baixa e menor que a de um ladrão do mesmo nível; se falhar, ela dispara, como já acontece com o ladrão. É regra da casa apoiada no Sage Advice: o número é nosso e fica escrito como nosso.
3. Os sacerdotes que o Demihuman Deities cita ganham a perícia do livro, se houver kit deles no jogo.

O ladrão continua o melhor: acha sem gastar magia, abre fechadura, rouba e arma as próprias armadilhas.

**B (como ele escreveu)**: quem acha desarma sempre. Mais simples, mas contraria a p. 260 e deixa a perícia do ladrão sem uso.

## Antes de implementar (nada disto foi testado)
- O motor deixa um não ladrão desarmar? Provar em cópia: ação de roteiro de desarmar dada a um clérigo, e desligar a armadilha por roteiro.
- Separar mágica de mecânica: o arquivo da área não diz; sai do roteiro de cada armadilha (que magia ela lança). Lista por programa, 100%, com as duvidosas à parte.
- Baú e porta têm armadilha própria: tratar os três casos.
- Experiência ao desarmar: a mesma do ladrão, uma vez só.
- Listar todas as fontes de achar (magias, itens, kits, raças), uma por linha com sim ou não, e mostrar a ele.

## Provado no motor (univo-core, 26/12, em partida: `provar_desarme.py`, saída 0)
- O motor não confere classe: um clérigo desarma chão, baú e porta se a perícia Achar Armadilhas dele der. Só o botão da barra é do ladrão.
- Conta: perícia + 1d10 contra a dificuldade da armadilha; 100 = nunca. Falhou, ela dispara. A experiência vem uma vez só (17 pontos nas da prova, divididos pela equipe).
- O motor NÃO exige que ela já esteja revelada: essa parte da regra tem de ser do componente. Alvo fora da área derruba o jogo.
- A própria armadilha se desliga por roteiro, sem dado e sem experiência: é o caminho do Dissipar Magia.

## As armadilhas, por programa (`ferramentas/armadilhas.py JOGO`)
Mágica = lança feitiço com nome. Mecânica = dardo, flecha, lâmina, veneno ou ácido. Duvidosa = cenário e cena, vistas uma a uma: ninguém desarma por aqui. Nenhuma = não lança nada (alarme de roubo, conversa, porta).
Dificuldade 100 = o jogo quis que ninguém desarme, nem o ladrão: fica assim.

| Jogo | magica | mecanica | duvidosa | nenhuma |
|---|---|---|---|---|
| BG1 | 185 (+44 de dificuldade 100) | 54 | 0 (+11 de dificuldade 100) | 62 (+289 de dificuldade 100) |
| BG2 | 229 (+12 de dificuldade 100) | 75 (+7 de dificuldade 100) | 12 | 182 (+108 de dificuldade 100) |
| BP | 12 | 7 | 2 | 2 (+1 de dificuldade 100) |
| IWD1 | 140 (+7 de dificuldade 100) | 85 (+6 de dificuldade 100) | 3 | 112 (+8 de dificuldade 100) |
| IWD2 | 96 (+107 de dificuldade 100) | 43 (+34 de dificuldade 100) | 12 (+1 de dificuldade 100) | 166 (+83 de dificuldade 100) |
| SoD | 66 (+1 de dificuldade 100) | 36 | 1 (+4 de dificuldade 100) | 37 (+31 de dificuldade 100) |
| ToB | 47 (+1 de dificuldade 100) | 12 | 14 | 58 (+9 de dificuldade 100) |
| fora | 0 | 1 | 0 | 1 |

## Quem acha, e quem passa a poder tentar (`ferramentas/fontes_armadilha.py JOGO`): APROVADA em 27/12
| Fonte | O que faz hoje | Tenta desarmar? | Motivo |
|---|---|---|---|
| Achar Armadilhas (clérigo; também pelo domínio e na escolha de poderes) | revela em volta | **sim** | regra A, item 2: revelou, conhece o lugar e o tipo |
| Pergaminho Achar Armadilhas | revela | **sim** | é a mesma magia |
| Achar Armadilhas da ordem de clérigo (`ohoord2`) | revela | **sim** | dom próprio, mesmo efeito |
| Vara de Detecção de Armadilha | revela | **sim** | a mesma magia, por carga |
| Símbolo de Sehanine Lunarco | revela | **sim** | a mesma magia, no item |
| Cinismo +4 (espada) | revela | **sim** | a mesma magia, no item |
| Penumbra (`cdgloom`) | revela | **sim** | a mesma; hoje não há onde consegui-la no jogo |
| Visão do Cão da Lua | revela | **não** | é criatura evocada, sem mãos |
| Ladrão e kits, multiclasses de ladrão, monge | perícia do motor | já desarmam | nada muda |
| Poção de Percepção, Poção de Poder, Óleo das Segundas Chances, magia e pergaminho Sorte, Emoção: Esperança | somam na perícia | **não** | melhoram quem já tem o ofício; não o ensinam |
| Trevo, Pé de Coelho, Cimitarra da Sorte, Amuleto do Harpista Mestre, Anel de Senso de Perigo, Espectroscópios Jansen, Cinturão de Gond, Cinto do Ladino Astuto, Arco de Corinth, Ferramenta Múltipla de Belib | somam na perícia | **não** | o mesmo |
| Drow, duergar, svirfneblin, goblin, halfling (bônus de raça) | somam na perícia | **não** | o mesmo; o livro dá ao anão perceber, não desarmar |
| Dissipar Magia (as versões de mago e de clérigo) | nada em armadilha | **só a mágica**, já revelada | Player's Handbook, p. 267 e 268 |

Sacerdotes com perícia de ladrão (Demihuman Deities): falta conferir quais têm kit no jogo.

## Como ficou montado (26/12/2026, 23h55; troca o desenho das 22h50)
Componente **1800** (`mods/univo_eet/lib/desarme.tph`) e biblioteca `ferramentas/desarme/desarme.c`, que o lançador põe no jogo ao lado da dos convidados. Sem Lua e sem mexer em roteiro.
1. **Quem revela ganha cinco tentativas**, por 210 segundos: Achar Armadilhas (`sppr205`), a da ordem de clérigo (`ohoord2`) e a Vara. Pergaminho, Símbolo de Sehanine, Cinismo e Penumbra lançam a própria `sppr205`. O Cão da Lua não.
2. **Desarmar Armadilha Revelada:** escolhe um ponto; vale a armadilha MECÂNICA revelada mais perto, até 120 pontos dela. O personagem recebe a ordem de desarmar do próprio motor, contra o objeto certo.
3. **A chance é 1d100 contra a perícia, como no livro:** 10% mais 3% por nível, no máximo 60% (número nosso). A conta do motor (perícia + 1d10 contra a dificuldade) daria chance zero na maioria: 12% de alcance no Icewind Dale 2. Quem já tem perícia maior segue na conta do motor.
4. **Dissipar Magia** (`sppr303`, `spwi326`): a armadilha MÁGICA revelada mais perto se desliga, sem experiência: 1d20, 11 ou mais, somada a diferença de nível; 20 sempre passa e 1 sempre falha. Remover Magia não vale.
5. **Tabela** `override/uvarmad.txt`, feita por `desarme.py montar JOGO`: 1.038 armadilhas (293 mecânicas, 745 mágicas). Dificuldade 100, duvidosa ou sem linha: ninguém mexe. Uma fica fora por nome repetido (`id9714`, `trap`).
6. **Conferir:** `python3 ferramentas/desarme.py conferir JOGO`. **Partida:** `ferramentas/provar_desarme_magia.py`.
Campos no motor (armada; a dificuldade 2 bytes antes, a revelada 2 depois): chão 0x5c0, baú 0x964, porta 0x648. No efeito: ponto do alvo 0x88 e 0x8c, nível de quem lança 0xc8. Listas de objetos da área: 0xc30, 0xc68, 0xca0; nome da área 0x204.

## Sacerdote de Mask (item A.3, componente 2130): provado numa cópia em 29/12/2026
- +15% por nível em Encontrar Armadilhas, até +95%, mais os ajustes de raça e Destreza. Em partida, no nível 8, humano de Destreza 18: a biblioteca usou 105 (95 + 5 + 5), e o clérigo comum segue com 10% mais 3% por nível.
- **Como o motor soma bônus permanente de perícia** (lido no executável, `CRuleTables::GetSkillBonusValue`): efeito 59, 90, 91, 92, 275, 276 ou 277 com tempo 9 não vai direto à perícia; é multiplicado pela coluna da classe ou do kit em `thiefscl.2da`. Coluna 0 apaga o bônus sem avisar. Com tempo 2 (item vestido), soma direto.
- Por isso o +5% de esconder-se, silêncio e punga, prometido na descrição do kit, nunca valeu: conserta-se no mesmo componente. `pericia_de_mask.py` varre todos os kits e classes: era o único caso.
