# Respostas gêmeas: o caminho da conversa que esquece a anotação (P82, 02/01/2027)

Programa: `python3 ferramentas/respostas_gemeas.py JOGO --lista --todas` (7 s, só lê). Nas 4.602 conversas da `_prova-zero` ele acusa 668 respostas; cada uma é candidata, e não defeito, até ser lida.
- Lida e certa: `docs/respostas-gemeas-motivos.json`. Lida e errada: uma linha em `mods/univo_eet/lib/anotacao_esquecida.tph` (componente 2960).
- Divisão da leitura: Icewind Dale 2 e Dragonspear (`--so 1,2,3,4,5,6,bd`, 340) com a telemetria, ramo `trab-tel-gemeas`; o resto (328) aqui.

## Consertados no 2960 (só acrescenta a ação que a resposta irmã já tem)
| Conversa | O que faltava | O que isso causava |
|---|---|---|
| TRHMER01 30 (Encontrocomercial) | `busyajob` = 1 | quem recusava os gênios e depois aceitava pela resposta direta ficava sem o trabalho marcado; a fala 33, que pergunta do resultado, exige a marca |
| DGASPAR 11, 12, 14, 16 | apagar 4 notas e fechar com a 274024 | o contrato entregue na segunda visita pagava, e a missão ficava aberta no diário |
| DJORIL 17 | `Know_Sacrifices` = 1 e nota 274135 | uma pergunta do DFROSTBI não aparecia |
| DSAABLIC 11, DCALLIAN 11 | `Saablic_Known`, `Know_Calliana` | perguntas posteriores tratavam o conhecido como estranho |
| DVALESTI 8, DKERISH 2 e 3, DBEORN 0, 13 e 15, DEMMRCH 8, DFENGLA 5, DNORL 3, DROALD 17, DSOTH 1, DVERA 1, DGARETH 1 | a nota do diário | a missão andava sem aparecer no diário |
| DNYM 6 e 23 | condição `Voice_Quest` = 0 | a resposta, refeita, devolvia a missão ao começo |

Conferido por leitura e por instalação do componente sobre cópias das conversas reais, fora do jogo (23 falas mexidas, nenhum aviso do WeiDU). **Não jogado.**

## Segunda parte do 2960 (02/01/2027): Icewind Dale 2, Dragonspear e seis conversas do Icewind Dale
- As linhas da tabela de `RESPOSTAS-GEMEAS-IWD2-SOD.md` entraram todas, mais o Davin 21 (a missão do Frostbite fecha no diário).
- **30GOBKRU 23 (Krunbar):** ele dizia receber as braçadeiras, mas elas ficavam com o grupo, e a experiência se repetia a cada conversa. Agora ele as toma, como na fala 22.
- **63NEWZAM 10 e 11 (Zaem):** a experiência por fazê-lo parar de roubar vale nos dois caminhos e uma vez só. Na 37, "farei isso" leva ao agradecimento (16), e não à resposta do insulto (18).
- **63ROGA 39:** com o sacerdote Eradru morto, a missão da Vylu fecha no diário com um texto novo nosso, que só conta o que a conversa já diz.
- **CDDAEN 9:** as espadas melhoradas vão ao personagem principal; antes iam a quem falou por último, que é o próprio Telanis.
- **DKUTOWNG 40 e DFLOZEM 2:** a condição que faltava (presente do clérigo uma vez só; perguntar do Marketh só quem ouviu falar dele). Fonte: IWD Fixpack v11.
- **10BROGAN 7:** Khalid, Keldorn e Shar-Teel repetem a resposta do dono com a perícia (UVP07) valendo também.
- **DPLANAR (seis respostas):** a besta de Bren Muller está com o grupo, e a conversa a transformava no espírito; agora o grupo a entrega e recebe a melhorada (rodada 49 do Duet, lida pelo núcleo).

Conferido com `provar_2960.py ~/Jogos/_prova-zero DESTINO`: 129 falas em 64 conversas, nada fora da lista, a segunda vez igual, 0 cópia velha. Fora do jogo. **Não jogado.**
