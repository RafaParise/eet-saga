# Pedido 5 do Rafael (20/12/2026): o que cada parte pede, o mod que atende e a situação

Base: pedido de 20/12 ~11h30 (resumo no `memoria/ESTADO.md`). Decisão dele: RECOMEÇAR no EET (saves antigos não abrem no EET,
`readme-EET.html`: "Save games from original BG:EE, SoD and BG2:EE are not directly supported") [Certo].
Regra que vale para tudo: NÃO mudar classes nem a evolução delas (kits, progressão de magia, habilidades de classe).

| Parte do pedido | Mod / componente | Situação |
|---|---|---|
| Cores e gráficos ao lançar feitiço (IWD) | CDTweaks #70 "Icewind Dale Casting Graphics" | JÁ INSTALADO (20/12) |
| Níveis "ilimitados" | CDTweaks #2090 "Remove experience cap" (até o nível 50, teto do motor) [Certo: readme do CDTweaks v18] | JÁ INSTALADO |
| HLA na saga toda | no EET as tabelas do BG2 valem do BG1 ao ToB; HLA chega quando o XP passa do limite [Provável]; EET_Tweaks tem tetos de XP por parte (BG1/SoD/SoA), não instalar se ele quer sem teto | conferir no jogo |
| Magias do IWD | IWDification #30 (arcanas) e #40 (divinas), 70+ magias | A INSTALAR |
| Machados de duas mãos | IWDification #60 "Two-Handed Axe Item Pack" (itens novos espalhados) | A INSTALAR |
| Gráficos e modelos do IWD | IWDification #130 (animações de dano, JÁ), #20 (plebeus com cores sóbrias, cosmético), #80 (ícones de retrato) | #20 e #80 a instalar |
| NÃO (muda classe) | IWDification #50 #70 #71 #100 #110 #111 #120 #121 #150 #160 #170 #180 | fora |
| Vozes completas BG1, BG2, IWD2 | Graion's Soundsets (EE 2.6+): IWD2 Voice Pack 1.1.0 (12 conjuntos novos do IWD2), IWD Voice Pack (30 conjuntos, 40 falas), BG Voice Pack (18), BG2 Voice Pack (9), BG NPC Voice Pack 0.3.0 (30 NPCs com falas extras); GitHub GraionDilach (repositórios ARQUIVADOS, última versão 2024-12-20) | pesquisar compatibilidade com EET v15 e 2.7.3 |
| Mais interjeições | iwd_eet-party-banter (~2.000 falas dos NPCs no IWD dentro do EET; só com IWD1_EET/IWD2_EET); BG1 NPC Project (antes do EET, no BG:EE) | depende da etapa IWD (Plano da saga) |
| Vozes de feitiço do BG modificado dele | os 105 sons de `memoria/VOZES-FEITICO-2004.sha256` | por último (já planejado) |
| Guia de missões (feito e a fazer) | SadoEE "quest chronicle" exige EEex = SÓ WINDOWS hoje [Provável: fórum Beamdog, out/2026; o IEX para Linux está em desenvolvimento]. No Linux: UI com diário organizado (Lefreut's enhanced UI v3.9.1+, ou ui_ex; ambos EET, depois do EET_end) | sem "guia no mapa" no Linux; diário melhor = possível |
| Bugs e pontas soltas | EE Fixpack (JÁ), BG1UB (JÁ), Unfinished Business do BG2 (conteúdo cortado do original) | pesquisar o do BG2 (lista de compatibilidade do EET) |
| Itens sem uso | [Palpite] Item Upgrade / Item Revisions (este muda itens originais: dúvida para o Rafael) | pesquisar |
| Tudo em pt-BR | BG:EE e BG2:EE têm `lang/pt_BR` oficial [Certo: pastas no disco]. EET v15 sem pt-BR oficial; tradução da comunidade (DarthNihilus530, fórum G3 "Translating EET", 14/12/2025, Google Drive) [Certo: o post]. Bug conhecido de idioma misto (EET issue #133). Mods sem pt-BR (CDTweaks, SCS, IWDification...): traduzir os `.tra` (texto público dos mods, pode ir à IA) | REFAZER o EET em pt-BR (decisão já dada pelo pedido) |

## Ordem proposta (cada passo com foto e `testar-jogo`, como sempre)
1. FEITO 20/12: a tradução da comunidade saiu do ar (Drive 401/404); feita a nossa: `ferramentas/eet_ptbr.py` + `traducao/` (299 entradas, conferidas pelo WeiDU).
1b. Traduzir ANTES os mods do BG:EE sem pt-BR (BG1UB), depois os do BG2/EET.
2. `refazer_eet.py` com idioma pt_BR (acrescentar a língua ao EET por um patch NOSSO, documentado e com teste, sem editar o zip).
3. `instalar_mods.py` com: idioma pt-BR quando o mod tiver, IWDification #20 #30 #40 #60 #80, vozes do Graion.
4. Traduzir os `.tra` dos mods que não têm pt-BR (IA, revisão por amostra).
5. EET_end, UI (Lefreut) depois.
