# Armadilhas sem ladrão na equipe (P275)
26/12/2026. **Decisão do Rafael (26/12): A, dentro dos livros.** Nada foi mudado no jogo ainda.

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
