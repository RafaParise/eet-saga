# EET Saga: Baldur's Gate e Icewind Dale num jogo só

Baldur's Gate 1, Siege of Dragonspear, Baldur's Gate 2, Black Pits 1 e 2, Icewind Dale 1 e 2 numa única instalação, com a mesma equipe do começo ao fim, em português do Brasil e nativo no Linux.

Este repositório reúne os **mods**, as **ferramentas** e as **provas automáticas** escritos para isso, sobre a base do [EET](https://github.com/Gibberlings3/EET) (Enhanced Edition Trilogy) e do instalador [WeiDU](https://github.com/WeiDUorg/weidu).

> **Situação:** em desenvolvimento, com 106 de 198 pedidos concluídos. O estado de cada um está em [PEDIDOS.md](PEDIDOS.md), e o que mudou a cada dia, em [MUDANCAS.md](MUDANCAS.md).

## O que muda para quem joga

A lista completa, assunto por assunto, com o antes e o depois, está em **[DIFERENCAS.md](DIFERENCAS.md)**. Alguns exemplos:

- **Uma equipe, sete campanhas.** Itens, níveis, ouro e abates seguem do Black Pits ao Trono de Bhaal, com ida e volta ao Vale do Vento Gelado no meio.
- **O jogo avisa antes de fechar uma porta.** Um guia mostra as missões de cada lugar, e cada ponto sem volta diz o que se perde.
- **Nenhum companheiro some para sempre.** Quem brigava ou ia embora espera na estalagem.
- **O que os autores deixaram pronto e esquecido volta.** Armas, livros, feitiços e cenas que existiam nos arquivos e ninguém alcançava.
- **O texto diz a verdade.** Feitiços e itens descrevem o que de fato fazem.
- **Os detalhes de fã.** A flecha aparece na corda do arco, a clava do ettin tem tamanho de ettin, e o ícone é igual ao que está na mão do personagem.
- **Nada da história muda.** O que é novo se acrescenta; o que diverge tem o motivo escrito.

## O que há aqui

| Pasta ou página | Conteúdo |
|---|---|
| [`mods/univo_eet`](mods/univo_eet) | O mod principal: raças, kits, feitiços, itens, viagem entre os jogos, avisos e correções |
| [`mods/iwd2_ui`](mods/iwd2_ui) | A interface do Icewind Dale 2 refeita no motor das Enhanced Editions |
| [`mods/univo_aparencia`](mods/univo_aparencia) | Escolha da cor de cada parte do personagem e do equipamento |
| [`ferramentas`](ferramentas) | Leitura dos formatos do Infinity Engine, geração de conteúdo, auditoria e provas em jogo |
| [`provas`](provas) | Provas por família: resistências, contrafeitiços, talentos, estresse de interface, cores e animações |
| [`docs`](docs) | O que foi medido, as decisões e os motivos |
| [DIFERENCAS.md](DIFERENCAS.md) | Tudo o que difere do original: novidades, correções, gatilhos e o que voltou |
| [PEDIDOS.md](PEDIDOS.md) | Os 198 pedidos, com critério de aceite e estado |
| [COMPONENTES.md](COMPONENTES.md) | Os 80 componentes, um a um |

Em números: 320 programas em Python e 788 testes automáticos.

## Como o trabalho é conferido

1. **Critério antes do código.** Cada pedido diz, por escrito, como se vê que ficou pronto.
2. **Prova dentro do jogo.** Um programa abre a partida, executa as ações, grava e lê o resultado no save. Foto e leitura de arquivo complementam, não substituem.
3. **Controle em toda prova.** Ao lado do caso que tem de acontecer, há o caso que não pode acontecer.
4. **Regra do motor lida, não presumida.** Quando o texto do jogo e o comportamento divergem, a causa é procurada no executável e anotada.
5. **Exceção com motivo.** O que fica diferente do original aparece nos arquivos `docs/*-motivos.json`, com a explicação.

## O que não está aqui

- **Nenhum arquivo dos jogos.** É preciso ter as cópias originais. As ferramentas leem a sua instalação e geram dela o que for necessário.
- **A tradução dos textos oficiais e dos mods de outros autores**, que pertence aos respectivos donos.
- **Os mods de terceiros** usados na instalação. A lista, com as versões, está em [docs/MODS-VERSAO-FINAL.md](docs/MODS-VERSAO-FINAL.md); cada um se baixa na página do autor.

## Requisitos

- Baldur's Gate, Baldur's Gate II e Icewind Dale: Enhanced Edition, e Icewind Dale 2 para o conteúdo dele.
- Linux de 64 bits, Python 3.13 ou mais novo e WeiDU.
- Para as provas em jogo, o `gamescope`.

Os mods foram feitos para a combinação descrita em `docs/` e não foram testados fora dela. **Instalar mods reescreve a pasta do jogo: trabalhe sempre numa cópia.**

## Atualização

O repositório é gerado a partir do projeto de trabalho: cada mudança registrada lá passa por uma verificação de dados pessoais, chaves e arquivos de jogo e é publicada aqui automaticamente.

## Créditos e licença

O projeto depende do trabalho da comunidade do Infinity Engine, em especial os autores do EET, do WeiDU, do Near Infinity, do Sword Coast Stratagems e dos mods citados em `docs/`.

O código deste repositório está sob a [GPL-3.0](LICENSE). Baldur's Gate, Icewind Dale e Dungeons & Dragons são marcas de seus proprietários. Este é um projeto de fã, sem vínculo com a Beamdog, a Wizards of the Coast ou as demais detentoras.
