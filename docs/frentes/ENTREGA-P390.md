# ENTREGA: P390, pacotes de resistência, imunidade e traço (31/12/2026, revista às 17h12)

> **Se você copiou a versão das 17h02, troque.** Ela mandava juntar pacotes que NÃO são cópias, sem avisar: `uvrgob uvrhob uvrkob uvrorc uvse03a` (cada um grava uma raça: o orc viraria goblin), `ohhexam4` com `minhp1` (o amuleto da Hexxat também ressuscita), `ghost ghost2 idghost` com `bdnuber1 ghost3` (só os três primeiros deixam lento) e `bazpatrg` com `fsspir` (só o primeiro leva o efeito 109, paralisia). Um quinto grupo, `spin678` com `uvn516`, já ficava por outro motivo. Causa: a comparação jogava fora o que não era traço. Mudaram `pacotes_de_resistencia.py`, o teste e o documento; o `conferir_pacotes.py` é novo.

## O que foi feito
- `ferramentas/pacotes_de_resistencia.py` (só lê o jogo) e `ferramentas/test_pacotes_de_resistencia.py` (8 testes).
- `ferramentas/conferir_pacotes.py`: segunda leitura dos grupos, direto nos bytes, sem usar a comparação do primeiro.
- `docs/PACOTES-DE-RESISTENCIA.md` (850 KB, gerado), `docs/pacotes-motivos.json` (as decisões) e `docs/pacotes-origem.json` (qual mod criou ou mudou cada um).
- Lido de `~/Jogos/_prova-final`, que não mudou durante o trabalho. No PC eu só li, por ssh: a origem dos arquivos na `_prova-congelada` (mesmo `WeiDU.log`) e as fichas dos jogos comprados. Nada foi escrito lá.

| Item da tarefa | Resultado |
|---|---|
| 2. Tabela de 100% | 2.414 pacotes: 2.135 feitiços, 237 itens de criatura, 42 efeitos soltos. Todos com nome proposto, tipo, valor, duração, quem usa e mod. O mesmo efeito tem sempre o mesmo nome, e dois efeitos diferentes nunca dividem um |
| 3. Repetidos | 465 grupos; **366 a juntar**, 713 arquivos sairiam. 318 deles são um caso só (abaixo); os outros são 48 |
| 3. Misturados | 284; 57 com proposta de separar, traço a traço, dizendo qual pacote já existe; 227 ficam juntos, com motivo |
| 4. Texto contra número | 1: `ringitf` (O Passaporte de Batalista) diz +40% de fogo e dá 100 |
| 5. Eletricidade 128 | respondido, e apareceram outras 9 fichas com o mesmo defeito |

## Como conferir (de dentro da pasta)
| Comando | Saída de hoje |
|---|---|
| `python3 ferramentas/pacotes_de_resistencia.py ~/Jogos/_prova-final` | **saída 1**, esperada: "grupos repetidos sem motivo: 366"; as outras quatro faltas em 0. Cerca de 15 s; a primeira vez leva 1 min e meio, porque mede quem usa cada feitiço e guarda 2 MB em `~/.cache/eet-pacotes` |
| `python3 ferramentas/conferir_pacotes.py ~/Jogos/_prova-final` | saída 0: "465 grupos, 0 com diferença que muda o efeito", uns 16 s. Na versão das 17h02 ele acusa os 5 grupos acima |
| `cd ferramentas && python3 -m pytest -q test_pacotes_de_resistencia.py` | 8 passed |

Cruzamento: os 101 grupos de pacotes que o `feiticos_repetidos.py` dá como iguais na regra caem todos juntos também aqui. O contrário agora foi conferido nos 465, pelo `conferir_pacotes.py`. Ele deixa passar, por não mudar o efeito: desenho e som, tirar a cópia velha (321) ou o menu (172), marca de roteiro (233, 282, 328), permanente em tempo 1 ou 9, e alvo 1 ou 2.

## O que decidir
1. **Os 318 grupos `uvpm*`** (poder "Imune a três feitiços"). Cada feitiço tem três arquivos, um por vaga da escolha (04, 05 e 06), com a mesma imunidade; a diferença é que cada um tira o menu da sua vaga. Proposta: a vaga chama uma porta, que tira o menu e aplica um pacote único. Em 10 desses grupos entra ainda um `uviv05*`, igual.
2. **Os outros 48 grupos**: a coluna *Fica* é proposta. A coluna *Cuidado* avisa quando os arquivos diferem numa marca que roteiros leem, quando outro arquivo tira um deles pelo nome, quando só alguns também curam na hora, ou quando o permanente é gravado de dois jeitos (`spin591` com `bdstaf02`; `spin590` e `spin760` com `spdd04`). A tabela de todos os pacotes diz agora *além do traço* em 22 linhas. 11 dos 366 têm pelo menos dois arquivos já na lista de juntar do P389.
3. **As sub-raças** (`sr_*`, `uvs_*`) e as raças novas (`uvr*`): a proposta é separar, e o roteiro passa a aplicar um pacote por traço. O +50% de resistência à magia do drow é o exemplo dele. Os pacotes de talento, de classe que já se barram e de espécie de criatura ficam, com o motivo escrito.
4. **65 pares de itens de criatura quase iguais** (4 em 5 efeitos iguais ou mais) estão listados à parte: juntar mudaria a criatura.

## As fichas com número que não cabe (item 5)
- **As 10 da eletricidade** são os Demônios das Sombras: `hgwra02 hgwra03 ohhshfi1 ohhshfi2 sdshadfi sewsha01 sewsha02 shadfi01 shadfi02 uvy035`. O 128 **já vem do BG2 comprado** (a `shadfi02` também no BG1); a `uvy035` é cópia do componente 2570. Valor certo: **100**. O *Monstrous Manual* diz que ele é imune a fogo, frio e eletricidade (endereço no documento).
- **Outras 9 fichas**: `00sshm 41sshm 41remhzq 41doomgd 60jaiger 60kairn 41sfir16 41spozm2 41spozmb`. Em seis, o mod iwd2_eet multiplica por 5 o número do Icewind Dale 2: 30 vira 150 e, no byte, -106. Nas outras três o próprio Icewind Dale 2 já traz 128. A tabela diz campo, original e valor certo.
- **Efeito no nosso 2390**: na `60kairn` ele baixou o projétil de 0 para -106, porque copiou a perfuração estourada. Corrigir as fichas ANTES do 2390 resolve.

## FALTA FONTE e limites
- Como o motor lê o byte acima de 127. A referência só dá a faixa de 0 a 100; com 100 a dúvida acaba.
- A conversão da resistência à magia do Icewind Dale 2 para % (`41doomgd`, `60jaiger`): o 100 é a conta do mod com teto, não número de livro.
- Nenhum valor de raça foi julgado contra `FONTES-RESISTENCIAS-E-TRACOS.md`: aqui se vê estrutura, não equilíbrio. À parte, o `racas_tracos.py` acusa hoje 16 diferenças nesta cópia, que não tratei.
- O texto contra número só confere pacote que tem descrição própria e o texto das 21 sub-raças, em resistência, salvaguarda, atributo, perícia de ladrão, experiência e reputação. O texto das classes fica com o `passivas_tabela.py`, que hoje dá 0.
- Ficaram fora, contados no documento: magia que acaba, o que só entrega um poder, equipamento que se larga (P394), arma natural e o que ninguém usa.
- `--origem-de` não foi rodado inteiro onde interessa: nesta cópia ele roda e devolve 0 pacotes (só 4 componentes ainda têm cópia do WeiDU, e nenhum criou pacote), e no PC eu não quis escrever. A mesma expressão, rodada no PC para 81 nomes, deu 81 iguais ao `pacotes-origem.json` entregue. Numa instalação sem as cópias a opção se recusa a gravar e sai com 1.
- Nada foi aplicado nem visto em partida.
