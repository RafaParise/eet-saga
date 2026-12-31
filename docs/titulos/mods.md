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

- **O título na ficha já funciona, em cópia (31/12):** 18 placas em três partidas, fotos olhadas. A placa do alto mostra o título; a lista ao lado segue com a classe e os níveis. Nenhum kit gasto. A tela reconhece a pessoa pelo número da biografia, nunca pelo nome: um protagonista chamado "Xan" ficou com a classe dele.
  - Peças: `mods/univo_eet/lib/titulos.tph` e `titulos.lua` (gerada por `titulos_na_ficha.py JOGO`), 4 testes, `titulos_na_ficha.py JOGO --conferir` e `provar_titulos.py COPIA DESTINO`. **Componente 2720, aprovado por ele em 31/12; 24 placas certas em 4 partidas pelo instalador de verdade.** Lugar: depois do 2690, que cria o número da biografia dos seis.
  - Subida de nível: 44 de 44 companheiros, 1.100 fichas, do nível 1 ao 50, com o número certo (`titulos_na_ficha.py JOGO --saves PASTA`, nos saves da `recrutaveis-nivel`). Passagens: o número não muda dos Fossos ao Baldur's Gate nem na ida e volta aos dois Icewind Dale (Kivan e os seis, lido nos saves).
  - Saves antigos dele: ali a biografia dos seis foi escrita na tela e tem número do próprio save. A placa reconhece pela abertura do texto mais o primeiro nome. Sem o nome, os saves em que o Rafael ficou com a biografia da Bodil (P384) mostrariam o título dela; com ele, mostram a classe.
  - Limites: quem mudar a abertura da própria biografia volta a ver a classe; a tela de classe dupla continua com a classe; a dica do inventário foi trocada e não foi olhada.
- **Sarevok, P386:** o chefe usa a classe 129 (`SAREVOK` no `class.ids`), e o jogável a 2, guerreiro. Igualar a classe do chefe à do jogável mexe na luta final; igualar só o título não mexe em nada. Proposta: só o título.
- **Quem muda de título no caminho:** Anomen, pelo Teste. Conferir o Dorn, pela missão do patrono.
- **Sem prova ainda:** 34 dos 44 companheiros só foram conferidos pelo número, não olhados na tela; e falta a conta de equilíbrio dos toques.
