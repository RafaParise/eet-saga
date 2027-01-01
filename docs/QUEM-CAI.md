# Quem cai: o paladino e o patrulheiro que perdem o título (P401, 01/01/2027)

As duas perguntas do Rafael (fala 94ae3ae0): o que as regras dão para compensar quem quiser fazer coisa errada, e se há habilidades que só os caídos têm.

## Resposta curta
1. **Compensar:** sim, pouco e pela regra. O caído vira guerreiro do mesmo nível. A queda não dá nível: a experiência que passar da de um guerreiro daquele nível se perde. Dali em diante ele sobe com menos experiência, 250 mil por nível alto, contra 300 mil do paladino e do patrulheiro. As proibições de item do kit acabam: o Arqueiro caído veste placas, o Cavaleiro caído atira.
2. **Habilidades só de caído:** sim para o paladino: o Guarda Negro (3.5), o Quebrador de Juramento (Baldur's Gate 3) e o Vindictive Bastard (Pathfinder 1, Antihero's Handbook p. 14, segundo o Duet; página não aberta por nós). Para o patrulheiro não achei nenhum.

## O que os livros e os jogos dizem

| Fonte | Paladino | Patrulheiro |
|---|---|---|
| 2ª edição, Player's Handbook ([Paladin](https://adnd2e.fandom.com/wiki/Paladin_(PHB)), [Ranger](https://adnd2e.fandom.com/wiki/Ranger_(PHB))) | "He is ever after a fighter [...] bound by the rules for fighters." O nível fica. **Não ganha especialização em arma**: "He does not gain the benefits of weapon specialization." | "Thereafter he is considered a Fighter of the same level." Perde a experiência que passar da do guerreiro do mesmo nível. Nada diz contra a especialização. |
| 3.5 ([Paladin](https://cayzle.com/3Esrd/paladin.html), [Blackguard](https://cayzle.com/3Esrd/blackguard.html)) | Perde magias e poderes, guarda armas e armaduras. Se virar Guarda Negro, ganha o que **só o ex-paladino** ganha, pelo nível que tinha: 1-2, destruir o bem 1 vez por dia; 3-4, cura pelas mãos em si ou no servo; 5-6, +1d6 furtivo; 7-8, invocar um monstro mau; 9-10, um morto-vivo companheiro; 11 ou mais, troca nível de paladino por nível de Guarda Negro. | "Alignment: Any", sem regra de queda (segundo o Duet; página não aberta por nós). |
| Baldur's Gate 3 ([Oathbreaker](https://bg3.wiki/wiki/Oathbreaker)) | **Quebrador de Juramento**, só de quem quebrou o juramento: sofrimento que dá dano por turno (1), controlar morto-vivo e presença apavorante (3), aura de ódio (7), magias próprias (3, 5 e 9). | Não achei queda do patrulheiro. |
| O próprio jogo (Baldur's Gate) | Tira os poderes e marca a ficha como "caído". Deixa o caído na tabela de experiência do título e com as proibições do kit. | O mesmo. |

Páginas de fã que transcrevem os livros: [Provável] para a letra exata; o sentido é o mesmo nas duas páginas da 2ª edição.

## O que entra nesta versão
- **O nível fica e a experiência se ajusta** à do guerreiro daquele nível, na hora da queda ("experience points are adjusted accordingly"). Exemplo: paladino no nível 16 com 2.420.000 fica no 16 com 2.249.999. Até o nível 12 o ajuste nunca passa do que o próprio título cobra por aquele nível; do 13 em diante passa, e o título só volta com experiência nova.
- **Tabela do guerreiro**, dali em diante, para quem tem a marca de caído, herói ou companheiro, e o número certo em "próximo nível" na tela de registro.
- **Fim das proibições de item do kit** enquanto estiver caído. A proibição pelo alinhamento continua.
- **O perdão das conversas do jogo** (`demson`, `garren`, `mairyn`) fica guardado: se a experiência ainda não paga o nível na tabela do título, um aviso diz isso, e o título volta sozinho quando pagar. O motor original tinha um defeito aqui: com a reputação abaixo de 10, subia a do paladino e não devolvia o título.
- **O título só volta quando a experiência já paga o nível na tabela dele.** Sem isso, cair, subir e voltar daria níveis de graça, e cair viraria o melhor caminho (lei do equilíbrio). Acima do nível 34 isso não acontece mais: o limite de 8 milhões de experiência não paga o 35 do paladino.

Onde: `ferramentas/virtude/virtude.c` (o motor) e `mods/univo_eet/lib/virtude.tph` (a volta). Prova em partida: `ferramentas/provar_queda.py` (cair, pedir cedo, pagar e recuperar) e `ferramentas/provar_caido.py` (quem já está caído).

## O que é regra do livro e o que é nosso
Na 2ª edição, o ato mau feito de propósito tira o título para sempre. A volta é regra do próprio Baldur's Gate, que mantivemos; a exigência de a experiência pagar o nível é nossa, pela lei do equilíbrio.

## O que não entra, e por quê
- **Maestria em arma (3 a 5 pontos):** o livro nega a especialização ao paladino caído. Ao patrulheiro não nega, mas os 2 pontos que ele já tem no jogo são a especialização da 2ª edição; do 3 em diante a regra é outra (não conferi a página) e fica fora.
- **Quebrador de Juramento e Guarda Negro do caído:** são classes, e a lista de classes desta versão está fechada (P150). Versão 2: P402 a P404.
- **Mudar a classe da ficha para guerreiro:** o título não poderia voltar, e as conversas que perguntam pela classe deixariam de reconhecer o personagem.
