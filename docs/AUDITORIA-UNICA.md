# Auditoria única do EET (P148 do EET; feita pela telemetria em 24/12/2026)

`python3 auditoria_unica.py [--jogo JOGO] [--md ARQUIVO] [--so NOME,NOME]`: ~26 s, só lê. Sai 0 só quando tudo passou e nenhum pedido ficou com parte sem teste.

- **Conferências (72):** 19 leituras de antes (lidas do `provar_final.sh`, sem lista repetida), 8 novas (P111, P138 a P147), 3 comparações e 42 provas em jogo (36 de antes e 6 novas).
- **Estados:** passou; FALHOU (o script reprovou o jogo); NÃO RODOU (script quebrado, ausente ou lento: não é defeito do jogo, mas também não passa); FALTA PROVAR (nenhuma prova numa cópia idêntica).
- **Por pedido:** diz o que falta e o que ainda não tem programa. Tabela em `PEDIDOS`, no começo do script: programa novo entra ali, e a linha "sem teste" sai.
- **Não escreve** no jogo, em `docs/` nem no placar `~/.cache/eet-final`. A saída de cada conferência e o `RELATORIO.md` ficam em `~/.cache/uvtel-eet/auditoria/NOME-DA-PASTA/`.

## Levar ao EET
1. `git apply provar_final.patch`: põe surtos, formas, progressao, duplas, corpos e racas-jogo no `provar_final.sh`, com impressão digital, espera de folga e repetição, como as outras.
   O `auditar_tudo.py` e o `testar_tudo.sh` passam a cobrá-las sozinhos.
2. Copiar `auditoria_unica.py` e `test_auditoria_unica.py` para `ferramentas/`. O último teste do remendo lê o `provar_final.patch` ao lado: depois de aplicado, tirar esse teste.

## O que ela NÃO vê
- `corpos-armas` cobra um boneco por ícone (P120): enquanto o P130 não acabar, falha de propósito.
- As provas novas só leem saves e fotos: erro de Lua durante elas aparece em `scripts/jogo.py comparar PROVA`.
- Suspeitas que pedem olho (`conferir_numeros_textos.py`, que sempre sai 0) e o que só o Rafael julga (ouvir vozes, achar bonito) ficam fora.
