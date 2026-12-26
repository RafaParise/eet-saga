# Estresse do recrutamento (P166)

Prova: `ferramentas/provar_estresse_recrutas.py`. Só ler de novo, sem abrir o jogo: `projetos.py rodar eet estresse-recrutas` (saída 0 = os seis jogos valem).

## O que ela faz

Uma partida por jogo da saga, dez recrutáveis em cada; as seis juntas passam por todos. A ordem é sorteada por uma semente, e a mesma semente repete a mesma lista:

- entrar com vaga, ou com a equipe cheia (abre "Remover membros" e sai um sorteado, às vezes o próprio recém-chegado);
- entrar dois de uma vez, sair, entrar e sair no mesmo instante, trocar os retratos de lugar;
- gravar a cada bloco de ordens e, no meio, recarregar e seguir.

Em cada save ela confere, pelo nome interno: ninguém sumiu nem se repetiu, no máximo seis na equipe, quem entrou está dentro, quem saiu está fora, e classe, kit, níveis, atributos e itens seguem os mesmos.

## Resultado

<!-- tabela -->
| Jogo (área) | Semente | Ordens | Pessoas | Trocas com a equipe cheia | Equipe em cada save | Resultado |
|---|---|---|---|---|---|---|
| Baldur's Gate (BG2700) | 166 | 44 | 10 | 39 | 1, 6, 5, 6, 6, 6 | certo |
| Siege of Dragonspear (BD1000) | 166 | 41 | 10 | 38 | 1, 5, 6, 6, 6, 6 | certo |
| Shadows of Amn (AR0300) | 166 | 37 | 10 | 45 | 2, 6, 5, 6, 6, 6 | certo |
| Throne of Bhaal (AR5500) | 166 | 41 | 10 | 47 | 1, 6, 6, 6, 6, 6 | certo |
| Icewind Dale (ID1000) | 166 | 38 | 10 | 45 | 1, 6, 6, 6, 6, 6 | certo |
| Icewind Dale 2 (IW1100) | 166 | 42 | 10 | 40 | 1, 6, 6, 6, 6, 6 | certo |
| Baldur's Gate (BG2700) | 167 | 40 | 10 | 43 | 1, 6, 6, 6, 6, 6 | certo |
| Shadows of Amn (AR0300) | 167 | 39 | 10 | 41 | 1, 6, 6, 6, 6, 6 | certo |
| Throne of Bhaal (AR5500) | 167 | 42 | 10 | 44 | 1, 6, 6, 6, 6, 6 | certo |
| Icewind Dale (ID1000) | 167 | 39 | 10 | 36 | 1, 6, 5, 6, 6, 6 | certo |
| Icewind Dale 2 (IW1100) | 167 | 38 | 10 | 49 | 1, 6, 6, 6, 6, 6 | certo |
<!-- /tabela -->

Os números variam de um save para outro porque a ordem sorteada tira e põe gente; o que a prova cobra é que cada save tenha exatamente quem devia ter. Rodado numa cópia da montagem, não na versão final.

## O que parecia defeito e não era

- **Nove quedas do jogo com a mesma pilha.** A prova mandava voltar, pelo console, quem ainda andava para casa. A pessoa entrava duas vezes na fila de espera do motor. Com a prova esperando a pessoa obedecer, nenhuma queda. Se o jogador consegue o mesmo falando com ela no caminho, quem responde é `provar_volta_no_caminho.py`.
- **Item que "sumiu" de quem morreu.** Cai no chão da área, como no original. A prova só aceita se o item estiver mesmo no chão.
- **Item que o roteiro da própria pessoa destrói** (o da Shar-Teel, ao entrar na equipe). É do original.
- **Gente que sumia em Amkethran (Throne of Bhaal).** A prova levava os recrutáveis do prólogo direto ao capítulo 21, e o roteiro do primeiro jogo apaga quem está fora da equipe depois do capítulo 13. No jogo, a história troca esse roteiro antes (Coroa de Cobre, `ar4000`, `ar4500`). A prova agora faz a mesma passagem e ninguém some.

- **Janela de "Remover membros" que não abria mais (Baldur's Gate, semente 167).** O protagonista, com 12 de vida, morreu numa briga entre recrutas; a tela de fim de jogo prende a equipe. A prova agora dá 400 de vida a ele.

## O que ela não prova

- Capítulos: fora o Throne of Bhaal, as partidas rodam no capítulo do prólogo, qualquer que seja o jogo da área.
- Conversas e missões de cada recrutável: aqui só se entra e se sai. As missões têm prova própria.
- Romance, brigas entre membros e reputação ao longo da campanha.
