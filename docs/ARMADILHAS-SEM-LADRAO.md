# Armadilhas sem ladrão na equipe (P275)
26/12/2026. **Decisão do Rafael (26/12): A, dentro dos livros.** Nada foi mudado no jogo ainda. Motor provado e listas prontas em 26/12, à noite (fim deste arquivo): falta ele aprovar a tabela de fontes.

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

## Quem acha, e quem passa a poder tentar (`ferramentas/fontes_armadilha.py JOGO`): APROVAR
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

## Desenho para montar (26/12/2026, 22h50; lido no executável, NADA escrito nem provado em partida)
Biblioteca própria `ferramentas/desarme/desarme.c` (LD_PRELOAD, no molde do `convidados.c`, sem tocar nele) mais o componente 1800.
1. **Quem revela ganha a tentativa.** Cada fonte com "sim" na tabela dá a quem a usa, enquanto durar, a habilidade "Desarmar armadilha revelada" (efeito 171, tirada pelo 172) e a perícia do momento (efeito 91). O dado, o disparo na falha e a experiência única continuam do motor (`CGameSprite::RemoveTraps`, 0x4464a0).
2. **O alvo.** A habilidade leva o efeito 265 (gravar variável) com nome reservado. A biblioteca desvia `CGameEffectSetGlobal::ApplyEffect` (0x1b9870): ali chegam quem lançou, o ponto e o nível. Nome reservado: procura a armadilha mais perto do ponto, armada, revelada, de dificuldade abaixo de 100 e mecânica; põe a ação numa fila que o Lua lê e manda. Outro nome: segue o original.
3. **Dissipar Magia.** O mesmo efeito 265, com outro nome, em cada versão da magia: a armadilha MÁGICA revelada mais perto do ponto se desliga sozinha (`ActionOverride` nela mesma, já provado), sem experiência. Chance do livro: 11 em 1d20, mais ou menos a diferença de nível. Falhou, nada acontece.
4. **Mágica ou mecânica** sai do `armadilhas.py` para um arquivo de texto por área e nome, que a biblioteca lê. Sem a linha: não mexe.
5. **Campos conferidos no baú:** dificuldade de desarmar 0x962, armada 0x964, revelada 0x966. Os do chão e da porta estão no mesmo `RemoveTraps` (0x446b7e e 0x446bc0): ler antes.
6. **Números nossos, a dizer como nossos:** perícia do não ladrão = 10 + 3 por nível, no máximo 60 (menos que o ladrão que cuida dela); nível da armadilha mágica = o menor nível que lança aquele feitiço.
7. Alvo fora da área derruba o jogo: a biblioteca só devolve alvo da área de quem lançou, e confere de novo na hora de mandar.
Correção: o roteiro PODE saber que uma armadilha foi achada (gatilho `Detected()`, 0x54), ao contrário do que o bloco 90 dizia; não foi usado porque obrigaria a mexer em perto de 1.800 roteiros.
Prova: `provar_desarme.py` (univo-core) como molde: clérigo com a magia desarma mecânica revelada; não desarma sem revelar, nem mágica; Dissipar desfaz a mágica e não a mecânica; ladrão igual a antes; sem a biblioteca, o jogo abre e nada muda.
