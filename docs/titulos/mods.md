## Os mods que já fizeram isto (P388)

Lidos em 31/12/2026, no texto dos autores e, onde se diz, no instalador. Nenhum foi baixado para o jogo nem executado.

| Mod | O que faz | Bate com os livros? | Serve? |
|---|---|---|---|
| [NPC Kitpack 5](https://gibberlings3.github.io/Documentation/readmes/readme-npckit.html), Idobek, 07/09/2018 | Sarevok com kit Deathbringer; Korgan "Battlerager"; Mazzy "Truesword of Arvoreen"; Minsc só com o título "Rashemaar Ranger"; Edwin "Red Wizard"; Anomen com kit conforme o Teste | O autor diz que não achou fonte oficial para o Deathbringer: o kit é invenção dele. O Battlerager vem do livro dos anões; o Truesword, do Demihuman Deities, onde é kit de clérigo | **As ideias, sim; o código, não:** a licença proíbe redistribuir sem o sim do autor. O Minsc e o Edwin dele são exatamente "nome sem mudar a classe" |
| [The Artisan's Kitpack](https://forums.beamdog.com/discussion/comment/1086451), TheArtisan, 2019 em diante ([repositório](https://github.com/TheArtisanBG/The-Artisan-s-Kitpack), última mudança em 31/05/2026) | Em julho de 2019: o furioso anão aparece como "Battlerager", e o Montaron pode ser Assassino ou Guerreiro e Assassino. **São os dois exemplos do Rafael** | O nome do anão, sim: está na descrição do próprio kit | Sem licença no repositório: só a ideia. No instalador de hoje não achei os dois itens. O resto refaz classes inteiras e fica fora |
| [Battlerager para o Korgan](https://forums.beamdog.com/discussion/87705), Greener, agosto de 2023 | Kit completo adaptado do livro dos anões | Em parte: a fúria do livro não distingue amigo de inimigo | Não: muda poder, e o pedido é o nome |
| [NPC_EE](https://github.com/UnearthedArcana/NPC_EE), última mudança em 03/09/2026 | Deixa escolher classe e kit de cada companheiro, inclusive kit em multiclasse | Não se propõe a isso | Não: muda a classe, e não tem licença no repositório |

O Sarevok do jogo já traz o essencial sem mod: a história dele o chama de "Arauto da Morte", e o golpe Deathbringer Assault é o "Ataque Portador da Morte".

## Para quem for pôr no jogo

- **Dá para trocar o nome por pessoa sem gastar kit.** A tela mostra a classe por `characters[currentID].class` no `ui.menu` (linhas 280, 791 e 20954 da `_prova-2660b`), por `characters[id].class` na dica da 5304 e por `char.class` na 147. Lido no arquivo, não testado em jogo. A sub-raça (740) já faz o mesmo na linha 147, com `zzSubraceString`.
- **Sarevok, P386:** o chefe usa a classe 129 (`SAREVOK` no `class.ids`), e o jogável a 2, guerreiro. Igualar a classe do chefe à do jogável mexe na luta final; igualar só o título não mexe em nada. Proposta: só o título.
- **Quem muda de título no caminho:** Anomen, pelo Teste. Conferir o Dorn, pela missão do patrono.
- **O que esta lista não prova:** que o título aparece na ficha, na subida de nível e depois das passagens, e que os toques não desequilibram.
