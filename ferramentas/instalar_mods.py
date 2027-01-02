#!/usr/bin/env python3
"""instalar_mods.py - instala no EET (~/Jogos/EET/eet) os mods da lista SIM de docs/MODS-DEPOIS-DO-EET.md, um por vez.

Por que existe (20/12/2026, Claude, 9a sessao): pedido do Rafael de 19/12 22h15 ("todos os mods do EE Setup, sem item, magia,
missao ou lugar novo"). A classificacao componente a componente esta no doc; aqui ficam so os SIM, na ordem do doc.
O Hermes travou nisso em 20/12 por pastas a mais no meio do mod (nao era defeito do WeiDU 251): aqui cada mod vem do zip
CONFERIDO por SHA-256 (preparar_eet.py), e a pasta do mod (a que tem o .tp2) vai direto para a raiz do jogo.

Cada passo do --aplicar (pula o que ja esta no WeiDU.log; registro em BASE/.instalar-mods.json):
  1. foto do eet/ por reflink em BASE/_fotos/eet-ANTES-<passo>-HORA (quase zero de espaco no btrfs);
  2. extrai o zip em BASE/_instaladores/<passo> (uma vez; CRLF->LF so no texto, lista em .normalizado.json) e copia a
     pasta do mod para eet/;
  3. weidu com --force-install N para cada componente, no idioma English do .tp2; com --idioma pt_BR, no portugues do
     mod (o oficial, ou o nosso, que o traduzir_mods.py acrescenta antes), e ingles so se o mod nao tiver;
  4. confere o WeiDU.log: componente que faltar PARA o script (fica no registro; rodar de novo segue para o proximo);
  5. testar_jogo.py (abre uma janela do jogo por ~25 s): saida diferente de 0 PARA o script (use --desfazer).
Com --idioma pt_BR, no fim do eet-end o traduzir_tlk.py poe em portugues o que o EET e os mods gravaram em ingles.
--desfazer: devolve o eet/ da foto do ULTIMO passo feito (o eet/ de agora vai para _fotos/eet-desfeito-<passo>-HORA).
  Com --passo P: volta para ANTES do passo P (desfaz P e os seguintes).

Uso:
  python3 ferramentas/instalar_mods.py                     simulacao: o que ja esta, o que falta (nada muda)
  python3 ferramentas/instalar_mods.py --aplicar [--ate P]  instala ate o passo P (padrao: todos)
  python3 ferramentas/instalar_mods.py --desfazer [--passo P]
  --base DIR (padrao ~/Jogos/EET)   --downloads DIR (padrao downloads/ do projeto)   --minimo-gb N (padrao 4)
Um instalador por vez em cada base (22/12/2026: quatro do Univo do PC gravaram juntos na mesma): --aplicar e --desfazer travam
BASE/.instalar-mods.lock; o segundo nao toca em nada. Saida 3 NAO e erro para tentar de novo: espere o primeiro acabar.
Saida 0 = ok; 2 = pre-requisito faltando ou passo parou (veja a mensagem); 3 = ja ha um instalador nesta base.
"""
import argparse
import contextlib
import fcntl
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refazer_eet import TEXTO, normalizar_texto  # noqa: E402
import consertar_shaders
import mapa
import musica_etiquetas
import musica_voltas
import traduzir_mods
from telemetria_weidu import TelemetriaWeidu

AQUI = Path(__file__).resolve().parent
DOWNLOADS = AQUI.parent / "downloads"
REGISTRO = ".instalar-mods.json"
TRAVA = ".instalar-mods.lock"
_trava = []  # descritor da trava, herdado por quem o rodar() abre
# Os zips publicados trazem o texto com CRLF (o git dos autores tem LF); no Linux isso quebrou o EET (9a sessao).
# Alem do TEXTO do refazer_eet.py: .ssl/.slb (linguagem de script do SCS), .tpc/.tpt/.patch (WeiDU).
# Binario (.bam, .wav, .pvrz, .exe...) nunca se toca: a conversao do Hermes corrompeu 307 deles no EET v1.
TEXTO_MODS = TEXTO | {".ssl", ".slb", ".tpc", ".tpt", ".patch"}

# 110, 171 e 190 (icones do Lava) sairam em 23/12/2026: o Rafael quer os classicos do BG1 (Nostalgia 50)
CDTWEAKS = [60, 70, 100, 130, 140, 160, 200,
            1100, 1270, 3190, 3191, 3197, 3292, 3300, 3310, 3354, 4140,
            2090, 2140, 2211, 2357, 2360, 2371, 2380, 2391, 2401, 2410, 2581, 2620, 3010, 3030,
            3121, 3125, 4000, 4020, 4031, 4041, 4050, 4061, 4071, 4170,
            # 22/12/2026, "a versao modificada e SEMPRE a base": os 7 que faltavam; 1075 (dispensados na estalagem) e 3123 (sem brigas)
            150, 1080, 2330, 3040, 3200, 3230, 4150, 1075, 3123]
SCS = [3015, 6100, 4000, 4020, 4115, 5080, 5900, 6000, 6010, 6030, 6040, 6200, 6300, 6310, 6320,
       7000, 7010, 7020, 7030, 7040, 7050, 7060, 7070, 7080, 7090, 7100, 7110, 7130, 7140, 7150,
       7200, 7210, 7220, 7230, 7250, 7900,
       # BG2, com o "sim" do Rafael (22/12/2026): IA de golens, demonios, genios, dragoes, observadores, devoradores, vampiros e da
       # vila final, e os encontros. Fora: 8180 (troca dialogos e a missao do Abazigal), 8090 (confisca os itens), 8130 (regra dos
       # trolls), 6800 a 6850 e 8085 (pedem arquivos
       # que so o Ascension traz: conferido no jogo)
       6500, 6510, 6520, 6540, 6550, 6560, 6570, 6580, 6590,
       8000, 8010, 8020, 8040, 8050, 8060, 8070, 8080, 8100, 8110, 8120, 8140, 8150, 8160, 8170, 8190]

# (passo, zip em downloads/ ou None se ja esta no eet/ ou vem de PASTAS, pasta do mod, .tp2 relativo ao jogo, componentes)
# Ordem: docs/PONTAS-SOLTAS.md (conteudo, graficos, itens, tweaks, IA; o EET_end por ultimo, readme do EET). O univo_eet entra
# antes do EET_end, onde foi provado; so o 620 vem depois, porque as falas da tabela dele so tem esses numeros ali.
# O 200 do univo_eet (machado de duas maos) fica fora: o IWDification 60, da versao base, ja traz os do comum ao +5.
PASSOS = [
    ("classic-movies", "bgee-classic-movies-v2.4.1.zip", "BGEEClassicMovies", "BGEEClassicMovies/BGEEClassicMovies.tp2",
     [0, 3, 6]),
    ("endless", "endless-bg1-mod-20.2.zip", "c#endlessbg1", "c#endlessbg1/c#endlessbg1.tp2",
     [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16]),
    ("ub", "UnfinishedBusiness-v29-1aa5a83.zip", "ub", "ub/setup-ub.tp2",
     [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 17, 18, 20, 21, 24, 25]),
    ("almateria", "arestorationp-v10.1.zip", "arestorationp", "arestorationp/arestorationp.tp2",
     [0, 1, 2, 3, 4, 5, 6, 7, 8, 11, 13]),
    ("lanthorn", "lin-dw_lanthorn-Beta_4.zip", "dw_lanthorn", "dw_lanthorn/dw_lanthorn.tp2", [10]),
    ("bggo", "baldurs-gate-graphical-overhaul-v3.6.zip", "bggo", "bggo/bggo.tp2", [0]),
    # Icewind Dale 1 e 2 (pedido do Rafael, 23/12/2026): depois do conteudo do BG e antes dos ajustes e da IA, que assim os alcancam.
    # O iwd2 exige o iwd1. Fora: iwd1 #0 (so troca <GABBER> por <CHARNAME>) e #2/#3 (vozes russas).
    ("iwd1", "IWD1_EET-58d69b2.zip", "iwd1_eet", "iwd1_eet/iwd1_eet.tp2", [1]),
    ("iwd2", "IWD2_EET-e3edc8b.zip", "iwd2_eet", "iwd2_eet/iwd2_eet.tp2", [0]),
    # interface do primeiro BG:EE (23/12/2026). Troca o ui.menu inteiro: antes de iwdification, subrace, scs e hgo, que o emendam.
    # Fora: #1 e #2, que poem icones de magia e letra do BG2.
    ("leui", "lefreuts-enhanced-ui-bg1ee-skin-4.9.1.zip", "LeUI-BG1EE", "LeUI-BG1EE/LeUI-BG1EE.tp2", [0]),
    # as 30 vozes de jogador do IWD1 (vozes_jogador.py --aplicar monta); depois da LeUI, que pode trocar o bgee.lua
    ("vozes-iwd", None, "vozes_iwd", "vozes_iwd/vozes_iwd.tp2", [0]),
    ("rupert", None, "rupert", "rupert/rupert.tp2", [0]),
    ("msfm", None, "msfm", "msfm/msfm.tp2", [10, 12, 13, 16]),
    ("hammers", None, "hammers", "hammers/setup-hammers.tp2", [0, 25, 35, 50]),
    ("iwdification", "lin-iwdification-v11.zip", "iwdification", "iwdification/setup-iwdification.tp2",
     # sem 160 e 170: o CDTweaks 2391 e 2401 (progressao de magia da versao do Rafael) recusa entrar com eles (22/12/2026)
     [30, 40, 50, 60, 70, 90, 100, 110, 120, 130, 150]),
    ("ppe", "PPE-1.01-54c94e7.zip", "PPE", "PPE/setup-PPE.tp2", [0, 10, 100]),
    # P84, passo B (01/01/2027): as nossas sub-racas no lugar do mod Subrace. Ja trazem o que o 740 e o 750 consertavam nele: os dois ficam fora da lista la embaixo.
    ("univo-subracas", None, "univo_subracas", "univo_subracas/univo_subracas.tp2", [0]),
    ("cdtweaks", "lin-cdtweaks-v18.zip", "cdtweaks", "cdtweaks/setup-cdtweaks.tp2", CDTWEAKS),
    ("scs", "lin-stratagems-35.21.zip", "stratagems", "stratagems/setup-stratagems.tp2", SCS),
    ("hgo", "lin-A7-HiddenGameplayOptions-v5.3.zip", "HiddenGameplayOptions",
     "HiddenGameplayOptions/HiddenGameplayOptions.tp2", [0, 103]),
    ("lighting", "lin-LightingPack-v3.2.zip", "LightingPack", "LightingPack/LightingPack.tp2", [2, 102]),
    ("iwd-fim", "IWD_EET_End-ae5728f.zip", "iwd_eet_end", "iwd_eet_end/setup-iwd_eet_end.tp2", [0]),
    # 110 a 135 mudam XP e criaturas para quem joga o IWD sozinho; o Rafael leva a mesma equipe pela saga
    ("iwd-menu", "IWD_EET_Integration-a024b02.zip", "IWD_EET_integration", "IWD_EET_integration/IWD_EET_integration.tp2", [100]),
    # icones e visual do BG1 classico ("os classicos mesmo", 23/12/2026)
    ("nostalgia", "AC-Nostalgia-Pack-1.1.zip", "NostalgiaPack", "NostalgiaPack/nostalgiapack.tp2", [30, 40, 50, 60, 70, 80]),
    ("univo-eet", None, "univo_eet", "univo_eet/univo_eet.tp2", [100, 300, 400, 500, 600, 610]),
    ("eet-end", None, "EET_end", "EET_end/EET_end.tp2", [0]),
    ("univo-espera", None, "univo_eet", "univo_eet/univo_eet.tp2", [620]),
    # 23/12/2026: entraram na lista com a EET-iwd ja no SCS; so acrescentam a arquivos prontos, por isso podem vir depois do EET_end.
    # itens-iwd: o que a conversao do IWD1 perdeu (itens_iwd.py --aplicar monta). continuidade: mochila, ouro e recrutaveis entre os jogos (P50, P51, P56 e P57)
    ("itens-iwd", None, "itens_iwd", "itens_iwd/itens_iwd.tp2", [0]),
    ("continuidade", None, "univo_continuidade", "univo_continuidade/univo_continuidade.tp2", [0, 1, 2, 3, 4]),
    # P58 a P60 (gerar_fichas.py): so toca em ficha que ainda esta como na medicao, por isso depois de todo mod de criatura
    ("univo-fichas", None, "univo_eet", "univo_eet/univo_eet.tp2", [650, 660, 690, 830, 850, 910]),  # a ordem daqui ate o 970 e a da leva 20 (01/01/2027; receita_contra_leva)
    # P67: muda o ui.menu e o script de mundo de cada campanha, por isso depois de toda interface e do iwd-menu
    ("univo-pericias", None, "univo_eet", "univo_eet/univo_eet.tp2", [630]),
    # P70 (680): toda raca em toda classe, depois de todo mod que traz kit
    # P66: escreve nas tabelas de habilidade e nas descricoes, que a tela da classe dupla (640) le depois
    ("univo-classes", None, "univo_eet", "univo_eet/univo_eet.tp2", [670, 680]),
    # P68 e P69: le as tabelas, os itens e as magias de 1o nivel ja prontos, por isso e o ultimo
    ("univo-classe-dupla", None, "univo_eet", "univo_eet/univo_eet.tp2", [640]),
    ("continuidade-5", None, "univo_continuidade", "univo_continuidade/univo_continuidade.tp2", [5]),
    ("univo-dupla-2", None, "univo_eet", "univo_eet/univo_eet.tp2", [700, 710, 720, 730]),
    # P8: o mapa grande entra pelo mapa.py, que devolve os nomes, o Bosque e as ligacoes que o mod derruba. Faltava aqui ate 01/01/2027
    ("mapa", None, "bp-bgt-worldmap", "bp-bgt-worldmap/setup-bp-bgt-worldmap.tp2", [0]),
    ("univo-dupla-3", None, "univo_eet", "univo_eet/univo_eet.tp2", [760, 770, 780, 790, 800, 810, 820, 840, 860, 870, 880, 890, 900]),
    # P11: falas dos companheiros. So acrescentam a conversas prontas (CHAIN e INTERJECT), por isso entram depois do EET_end
    ("party-banter", "iwd_eet-party-banter-53532c2-nosso.zip", "iwd_eet-party-banter", "iwd_eet-party-banter/Setup-iwd_eet-party-banter.tp2", [0]),
    ("banterpack", "Banter_Pack-v18-be29a62-minusculas.zip", "banterpack", "banterpack/Setup-banterpack.tp2", [0, 2]),
    ("a7-banter", "A7-BanterAccelerator-v1.6-8d36f41.zip", "A7-BanterAccelerator", "A7-BanterAccelerator/A7-BanterAccelerator.tp2", [21]),
    ("univo-920", None, "univo_eet", "univo_eet/univo_eet.tp2", [920, 930, 940]),
    # P10: 12 vozes de jogador do IWD2 e as falas a mais das 30 do IWD1 (vozes_iwd2.py --aplicar monta); exige o vozes-iwd
    ("vozes-iwd2", None, "vozes_iwd2", "vozes_iwd2/vozes_iwd2.tp2", [0]),
    # P426: os seis protagonistas do Desperados (vozes_desperados.py --aplicar monta)
    ("vozes-desperados", None, "vozes_desperados", "vozes_desperados/vozes_desperados.tp2", [0]),
    # fim da BASE: o montar_do_zero.sh para aqui; do 975 em diante quem manda e o ORDEM do instalar_na_prova.sh
    ("univo-950", None, "univo_eet", "univo_eet/univo_eet.tp2", [950, 960, 970]),
    # P96: magias de dominio dos clerigos do IWD2. Sempre o ultimo: poe a protecao da copia em tudo o que protege da original
    ("univo-magias-iwd2", None, "univo_eet", "univo_eet/univo_eet.tp2", [975]),
    ("univo-ocultos", None, "univo_eet", "univo_eet/univo_eet.tp2", [977]),
    ("univo-dominios", None, "univo_eet", "univo_eet/univo_eet.tp2", [980]),
    # P154: textos contra efeitos. Depois de tudo que mexe em feitico
    ("univo-textos", None, "univo_eet", "univo_eet/univo_eet.tp2", [985]),
    # P96: paladinos do IWD2 na tabela de alto nivel do paladino; Lobo da Neve e Besouro Broca sem a Aceleracao que o original nao da
    ("univo-alto-nivel", None, "univo_eet", "univo_eet/univo_eet.tp2", [990]),
    # P118: o terceiro golpe de cada arma de mao. Depois de tudo que cria ou muda arma
    ("univo-golpes", None, "univo_eet", "univo_eet/univo_eet.tp2", [995]),
    ("univo-estalagem", None, "univo_eet", "univo_eet/univo_eet.tp2", [1000, 1010, 1020, 1030, 1040, 1050, 1060, 1070, 1080, 1090, 1100]),  # P94 (1100), P138 (1090, Aihonen), P126 (1080), P105 (1070), P118 (1060), P126 (1050), P94 (1040), P127 (1030), P138 (1020), P151 (1010) e P25: Kivan, Coran, Faldorn e Eldoth
    # P121 (1110), P106 (1120) e P129 (1130): passo proprio porque o 1130 le os bonecos que o 1050 e o 1060 ja mudaram
    ("univo-figuras", None, "univo_eet", "univo_eet/univo_eet.tp2", [1110, 1120, 1130, 1140, 1150, 1170, 1175, 1180, 1190, 1210, 1230, 1240, 1260, 1270, 1280, 1370, 1290, 1300, 1350]),  # P146 (1140), P93 (1170), P163 (1175), P109 (1180, 1190)
    # P181: escreve feiticos, itens e fichas inteiros, lidos do jogo ja com todos os de cima: por isso e um passo so dele
    ("univo-dificuldade", None, "univo_eet", "univo_eet/univo_eet.tp2", [1250]),
    # P122: o desenho sai dos bonecos que o 1130 deixou
    ("univo-gigantes", None, "univo_eet", "univo_eet/univo_eet.tp2", [1200]),
    # P127: a cor de partida sai do icone e das tintas que o 1110 deixou. Sempre o ultimo
    ("univo-tintas", None, "univo_eet", "univo_eet/univo_eet.tp2", [1160]),
    # P169 (1310, 1330) P223 (1320) e P224 (1340): so roteiro e magia de historia; nada acima os le
    ("univo-saga", None, "univo_eet", "univo_eet/univo_eet.tp2", [1310, 1320, 1330, 1340]),
]
# Mods que nao vem de zip: a pasta que CONTEM a pasta do mod. Os tres primeiros sao os da versao modificada do Rafael.
NOSSOS = AQUI.parent / "mods"
_DELE = Path.home() / "Jogos/EET/_instaladores"
PASTAS = {"rupert": _DELE / "rupert", "msfm": _DELE / "msfm", "hammers": _DELE / "hammers",
          "vozes-iwd": _DELE / "vozes-iwd", "vozes-iwd2": _DELE / "vozes-iwd2", "vozes-desperados": _DELE / "vozes-desperados",
          "itens-iwd": _DELE / "itens-iwd", "continuidade": NOSSOS, "continuidade-5": NOSSOS,
          "univo-dupla-2": NOSSOS, "univo-dupla-3": NOSSOS, "univo-920": NOSSOS, "univo-950": NOSSOS,
          "univo-subracas": Path.home() / "Projetos/univo-core/entregas-eet",
          "univo-eet": NOSSOS, "univo-espera": NOSSOS,
          "univo-fichas": NOSSOS,
          "univo-pericias": NOSSOS, "univo-classes": NOSSOS,
          "univo-classe-dupla": NOSSOS, "univo-magias-iwd2": NOSSOS, "univo-ocultos": NOSSOS, "univo-dominios": NOSSOS, "univo-textos": NOSSOS, "univo-alto-nivel": NOSSOS, "univo-golpes": NOSSOS, "univo-estalagem": NOSSOS, "univo-figuras": NOSSOS, "univo-dificuldade": NOSSOS, "univo-gigantes": NOSSOS, "univo-tintas": NOSSOS, "univo-saga": NOSSOS}
NOMES = [p[0] for p in PASSOS]
# onde o texto dos mods vai para o portugues: o 970 procura em portugues descricoes que o EET_end deixa em ingles
TRADUZ = {"univo-espera", "a7-banter", "univo-950", NOMES[-1]}


def hora():
    return time.strftime("%Y%m%d-%H%M%S")


def ler_log(eet):
    f = eet / "WeiDU.log"
    return f.read_text(errors="replace").upper() if f.is_file() else ""


def instalados(eet, tp2):
    """Numeros de componente do tp2 que o WeiDU.log do jogo registra.

    Usa streaming para evitar carregar o log inteiro em memória (problema OOM quando o log cresce).
    """
    nome = tp2.upper()  # sem re.escape: startswith compara literal, não regex
    f = eet / "WeiDU.log"
    if not f.is_file():
        return set()
    encontrados = set()
    with open(f, "r", errors="replace") as fh:
        for line in fh:
            # Busca mais robusta: ~TP2~ em qualquer lugar da linha inicial
            if f"~{nome}~".upper() in line.upper():
                # Formato: ~TP2~ #linguagem #componente // comentario
                # Pegar todos os #N da linha (linguagem, componentes) antes do //
                ms = re.findall(r"#(\d+)", line)
                if ms:
                    # o ultimo #N antes de // eh o componente instalado
                    encontrados.add(int(ms[-1]))
    return encontrados


def faltam(eet, passo):
    _, _, _, tp2, comps = passo
    tem = instalados(eet, tp2)
    return [c for c in comps if c not in tem]


def idiomas(tp2):
    """Nomes dos LANGUAGE do .tp2 na ordem do WeiDU, sem os comentados (o SCS tem o coreano dentro de /* */)."""
    texto = re.sub(r"/\*.*?\*/", "", tp2.read_text(errors="replace"), flags=re.S)
    texto = re.sub(r"^\s*//.*$", "", texto, flags=re.M)
    return re.findall(r"^\s*LANGUAGE\s+[~\"]([^~\"]+)[~\"]", texto, re.M)


def idioma_ingles(tp2):
    """Indice do LANGUAGE ingles no .tp2 (o Subrace tem o russo em 0)."""
    for i, nome in enumerate(idiomas(tp2)):
        if "english" in nome.lower():
            return i
    raise SystemExit(f"{tp2}: sem LANGUAGE English")


def idioma_do_mod(tp2, idioma):
    """Em pt_BR, o portugues do mod (dele ou o nosso, do traduzir_mods.py); sem ele, o ingles. None = mod sem LANGUAGE (bggo)."""
    nomes = idiomas(tp2)
    if not nomes:
        return None
    if idioma == "pt_BR":
        for i, nome in enumerate(nomes):
            if re.search(r"portugu|brazil", nome, re.I):
                return i
    if len(nomes) == 1:
        return 0  # o nosso univo_eet so existe em portugues
    return idioma_ingles(tp2)


def idioma_recusado(base, downloads, passo, idioma):
    """Le o .tp2 de onde o passo vai tirar (jogo, pasta, extraido ou zip) e devolve o erro de idioma, ou None."""
    nome, zipname, pasta, tp2, _ = passo
    alvo = Path(tp2).name.lower()
    for d in (base / "eet" / pasta, PASTAS.get(nome, base / "_instaladores" / nome) / pasta):
        f = next((x for x in d.iterdir() if x.name.lower() == alvo), None) if d.is_dir() else None
        if f:
            break
    else:
        if nome in PASTAS or not zipname or not (downloads / zipname).is_file():
            return None  # o que falta ja e acusado no conferir()
        with zipfile.ZipFile(downloads / zipname) as z:
            membro = next((n for n in z.namelist() if n.lower().endswith(f"{pasta}/{alvo}".lower())), None)
            if membro is None:
                return f"{nome}: o zip nao tem {pasta}/{Path(tp2).name}"
            with tempfile.TemporaryDirectory() as tmp:
                f = Path(tmp) / Path(tp2).name
                f.write_bytes(z.read(membro))
                return _erro_de_idioma(f, idioma, nome)
    return _erro_de_idioma(f, idioma, nome)


def _erro_de_idioma(tp2, idioma, nome):
    try:
        idioma_do_mod(tp2, idioma)
    except SystemExit as e:
        return f"{nome}: {e}"
    return None


def acrescentar_pt(mod, eet):
    traduzir_mods.acrescentar(mod, eet, True)


def ler_registro(base):
    f = base / REGISTRO
    return json.loads(f.read_text()) if f.is_file() else {"feitos": {}}


def gravar_registro(base, reg):
    (base / REGISTRO).write_text(json.dumps(reg, indent=2, ensure_ascii=False))


def achar_pasta_mod(raiz, pasta, tp2):
    """A pasta do mod dentro do zip extraido: a que se chama `pasta` e contem o .tp2 (zip de tag tem uma pasta a mais)."""
    nome_tp2 = Path(tp2).name.lower()
    for d in sorted(raiz.rglob("*"), key=lambda p: len(p.parts)):
        if d.is_dir() and d.name.lower() == pasta.lower() and any(f.name.lower() == nome_tp2 for f in d.iterdir()):
            return d
    return None


def extrair_lf(inst, zipfile, nome):
    """Extrai o zip em inst/nome (via .tmp) com CRLF->LF so no texto; registro em .normalizado.json.
    Extracao antiga sem esse registro (feita antes da normalizacao) e refeita."""
    destino, tmp = inst / nome, inst / f"{nome}.tmp"
    if (destino / ".normalizado.json").is_file():
        return destino
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    subprocess.run(["unzip", "-q", str(zipfile), "-d", str(tmp)], check=True)
    mudados = normalizar_texto(tmp, TEXTO_MODS)
    (tmp / ".normalizado.json").write_text(json.dumps({"zip": zipfile.name, "crlf_para_lf": mudados}, indent=1))
    if destino.exists():
        shutil.rmtree(destino)
    tmp.rename(destino)
    print(f"   {zipfile.name} extraido em {destino}; {len(mudados)} arquivo(s) de texto CRLF->LF", flush=True)
    return destino


RE_BARRA_FINAL = re.compile(rb"(BASH_FOR\s+~[^~\r\n]*[^~/\r\n])/+~")


def tirar_barra_final(pasta):
    """ACTION_BASH_FOR ~mod/bams/~ vira mod/bams//arquivo, e o WeiDU no Linux nao acha o nome em maiusculas com a barra dupla
    (Rupert, 22/12/2026). Tira a barra so na copia que esta no jogo; devolve os arquivos mudados."""
    mudados = []
    for f in sorted(pasta.rglob("*")):
        if f.suffix.lower() in (".tp2", ".tpa", ".tph", ".tpp") and f.is_file():
            antes = f.read_bytes()
            if (depois := RE_BARRA_FINAL.sub(rb"\1~", antes)) != antes:
                f.write_bytes(depois)
                mudados.append(f.name)
    return mudados


def limpar_conversao(pasta):
    """Apaga da copia que esta no jogo os fl#utf8* que o HANDLE_CHARSETS deixou numa instalacao antiga (rupert e hammers vieram da
    versao do Windows). O fl#utf8.mrk diz "ja convertido": o WeiDU usava o texto velho, em cp1252 ou em ingles (22/12/2026)."""
    velhos = [f for f in sorted(pasta.rglob("*")) if f.is_file() and f.name.lower().startswith("fl#utf8")]
    for f in velhos:
        f.unlink()
    return len(velhos)


def copiar_lf(inst, origem, pasta, nome):
    """Como o extrair_lf, para mod que esta em pasta. Sempre refaz: o nosso mod muda entre uma base e outra."""
    destino = inst / nome
    shutil.rmtree(destino, ignore_errors=True)
    destino.mkdir(parents=True)
    shutil.copytree(origem / pasta, destino / pasta, ignore=shutil.ignore_patterns("backup", "*.antes-*"))
    mudados = normalizar_texto(destino, TEXTO_MODS)
    (destino / ".normalizado.json").write_text(json.dumps({"pasta": str(origem), "crlf_para_lf": mudados}, indent=1))
    print(f"   {origem / pasta} copiado para {destino}; {len(mudados)} arquivo(s) de texto CRLF->LF", flush=True)
    return destino


def conferir(base, downloads, minimo_gb, ate, idioma="en_US"):
    erros = []
    eet = base / "eet"
    if "EET/EET.TP2~ #0 #0" not in ler_log(eet):
        erros.append(f"{eet}/WeiDU.log sem o EET core: termine o refazer_eet.py antes")
    if not (eet / "weidu").is_file():
        erros.append(f"falta {eet}/weidu")
    fim, reg = NOMES.index("eet-end"), ler_registro(base)["feitos"]
    if not faltam(eet, PASSOS[fim]):
        tarde = [p[0] for p in PASSOS[:fim] if faltam(eet, p) and not ja_tentado(eet, p, reg.get(p[0], {}))]
        if tarde:
            erros.append(f"{', '.join(tarde)}: esta base ja tem o EET_end, e eles entram ANTES dele; use uma copia da foto anterior")
    for passo in PASSOS[:NOMES.index(ate) + 1]:
        nome, zipname, pasta, _, _ = passo
        if not faltam(eet, passo):
            continue
        if erro := idioma_recusado(base, downloads, passo, idioma):
            erros.append(erro)
        if idioma == "pt_BR" and nome in traduzir_mods.MODS:
            montada = base / "_instaladores" / "mods-pt_BR" / nome / traduzir_mods.MODS[nome]["idioma"]
            if not montada.is_dir():
                erros.append(f"{nome}: falta {montada} (rode traduzir_mods.py montar {nome} --aplicar)")
        if nome in PASTAS:
            if not (PASTAS[nome] / pasta).is_dir():
                erros.append(f"{nome}: falta {PASTAS[nome] / pasta}")
        elif nome == "mapa":
            if not mapa.ZIP.is_file():
                erros.append(f"mapa: falta {mapa.ZIP}")
        elif zipname is None:
            if not (eet / pasta).is_dir():
                erros.append(f"{nome}: falta {eet / pasta}")
        elif not (downloads / zipname).is_file() and not (base / "_instaladores" / nome).is_dir():
            erros.append(f"{nome}: falta {downloads / zipname} (rode preparar_eet.py --aplicar)")
    livre = shutil.disk_usage(base).free / 1e9 if base.exists() else 0
    if livre < minimo_gb:
        erros.append(f"so {livre:.1f} GB livres em {base} (minimo {minimo_gb} GB)")
    return erros


class Ocupada(Exception):
    """outro instalador esta usando a base"""


def weidu_na_base(base, proc=Path("/proc")):
    """PIDs de WeiDU com a pasta atual dentro da base: o que foi aberto direto no terminal nao passa pela trava (22/12/2026)."""
    base, achados = Path(base).resolve(), []
    for p in proc.glob("[0-9]*"):
        try:
            nome = (p / "cmdline").read_bytes().split(b"\0")[0].decode(errors="replace")
            pasta = (p / "cwd").resolve(strict=True)
        except OSError:
            continue  # acabou no meio da leitura, ou e de outro usuario
        if Path(nome).name.lower().startswith(("weidu", "setup-")) and pasta.is_relative_to(base):
            achados.append(int(p.name))
    return sorted(achados)


@contextlib.contextmanager
def um_por_vez(base):
    """Trava a base. O WeiDU filho herda a trava: se este script morrer no meio, ela so abre quando o WeiDU orfao acabar."""
    f = open(base / TRAVA, "a+")
    try:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            f.seek(0)
            raise Ocupada(f.read().strip() or "sem identificacao") from None
        if soltos := weidu_na_base(base):
            raise Ocupada(f"WeiDU aberto por fora deste script, pid {', '.join(map(str, soltos))}")
        f.truncate(0)
        f.write(f"pid {os.getpid()}, desde {hora()}\n")
        f.flush()
        _trava.append(f.fileno())
        try:
            yield
        finally:
            _trava.remove(f.fileno())
    finally:
        f.close()


PERFIL = Path.home() / ".local/share/Baldur's Gate - Enhanced Edition Trilogy/Baldur.lua"
OPCAO = re.compile(rb"^(SetPrivateProfileString\('[^']*','[^']*',)'([^']*)'\)", re.M)


@contextlib.contextmanager
def perfil_intacto(perfil=None):
    """O SCS e outros mods regravam opcoes no perfil REAL do jogador ao instalar (%USER_DIRECTORY%; em 01/01/2027 o SCS desligou o dano extra da dificuldade do Rafael, e 28 lutas de prova foram perdidas).
    Toda opcao que ja existia volta ao valor de antes; opcao nova do mod fica."""
    perfil = Path(perfil or PERFIL)
    antes = perfil.read_bytes() if perfil.is_file() else None
    try:
        yield
    finally:
        if antes is not None and perfil.is_file() and (agora := perfil.read_bytes()) != antes:
            era = dict(OPCAO.findall(antes))
            volta = OPCAO.sub(lambda m: m[1] + b"'" + era.get(m[1], m[2]) + b"')", agora)
            if volta != agora:
                mudou = [m[1].decode("utf-8", "replace")[24:-1] for m in OPCAO.finditer(agora) if era.get(m[1], m[2]) != m[2]]
                perfil.write_bytes(volta)
                print(f"   o mod mexeu no perfil do jogador; devolvido: {', '.join(mudou)}", flush=True)


def rodar(cmd, cwd, log):
    """Roda e grava a saida em log; stdin fechado: pergunta inesperada do instalador falha em vez de travar.
    Telemetria: registra inicio/fim e pico de memoria do processo."""
    import os as _os
    print(f"  $ {' '.join(map(str, cmd))}   (saida em {log})", flush=True)
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, pass_fds=tuple(_trava),
                              env={**_os.environ, "PATH": f"{AQUI / 'bin-weidu'}:{_os.environ.get('PATH', '/usr/bin')}", "MEMORY_LOG": str(Path(log).parent / "telemetria-weidu.jsonl")}).returncode


def consertar_leui(pasta):
    """A LeUI 4.9.1 e do motor 2.6: o 2.7 trocou a funcao t() por getUiString(). So na copia do jogo. Devolve quantas trocou."""
    f = pasta / "copy/UI.menu"
    novo, n = re.subn(r"(?<![\w.:])t\(", "getUiString(", f.read_text(encoding="utf-8"))
    if n:
        f.write_text(novo, encoding="utf-8")
    return n


def musica_minuscula(eet):
    """O motor de Linux pede music/id1000.mus; os mods do IWD gravam ID1000.mus (57 musicas mudas, 23/12/2026). Poe em minuscula o que
    ha em music/, de dentro para fora; se o nome em minuscula ja existe, nao toca. Devolve quantos mudou."""
    raiz, n = eet / "music", 0
    if not raiz.is_dir():
        return 0
    for p in sorted(raiz.rglob("*"), key=lambda x: -len(x.parts)):
        novo = p.with_name(p.name.lower())
        if novo.name != p.name and not novo.exists():
            p.rename(novo)
            n += 1
    return n


def testar(eet, log):
    return rodar([sys.executable, str(AQUI / "testar_jogo.py"), str(eet), "--log", str(log) + ".jogo"], AQUI, log)


def acentos_quebrados(eet):
    """Quantas falas dos .tlk em pt_BR nao sao UTF-8 valido (mod em cp1252 que o iconv nao converteu; 22/12/2026: 1.739)."""
    ruins = 0
    for f in sorted((eet / "lang/pt_BR").glob("dialog*.tlk")):
        d = f.read_bytes()
        n, base = struct.unpack_from("<II", d, 10)
        for i in range(n):
            o, q = struct.unpack_from("<II", d, 18 + 26 * i + 18)
            try:
                ruins += "\ufffd" in d[base + o:base + o + q].decode("utf-8")
            except UnicodeDecodeError:
                ruins += 1
    return ruins


def ja_tentado(eet, passo, anterior):
    """O passo chegou ao weidu e o que falta hoje ja faltava depois daquele weidu (componente que o mod recusou).
    Faltando MAIS do que o registro diz (o eet/ foi refeito, ex.: pt_BR em 20/12 22h), o registro e velho: refaz."""
    return "weidu" in anterior and set(faltam(eet, passo)) <= set(anterior.get("faltaram", []))


def gerar_dominios(eet, pasta):
    """Os pares das magias de dominio valem so para a instalacao lida: geram-se com tudo o mais ja posto."""
    import kits_iwd2  # aqui dentro: so este passo precisa do IWD2 aberto
    if kits_iwd2.main([str(eet), "--dominios", str(eet / pasta / "lib/dominios_dados.tpa")]):
        raise SystemExit("univo-dominios: nao gerou os pares das magias de dominio")


def gerar_magias(eet):
    """As 48 magias do IWD2 (P93): numeros livres de magia, projetil e estado so valem para a instalacao lida."""
    import gerar_magias_iwd2
    if gerar_magias_iwd2.main([str(eet)]):
        raise SystemExit("univo-magias-iwd2: nao gerou as magias")


def gerar_feiticos_ocultos(eet):
    """Os feiticos que ninguem alcancava (P155): numero livre, com as magias do 975 ja postas."""
    import gerar_ocultos
    if gerar_ocultos.main([str(eet)]):
        raise SystemExit("univo-ocultos: nao gerou os feiticos")


def gerar_estocada(eet):
    """Os desenhos da estocada nos corpos antigos (P118, 1060) e da flecha na corda (P105, 1070), a partir dos BAM desta instalacao."""
    import estocada_antiga
    if estocada_antiga.main([str(eet), str(eet / "univo_eet/estocada")]):
        raise SystemExit("univo-estalagem: nao gerou os desenhos da estocada")
    import gerar_flecha
    if gerar_flecha.main([str(eet), str(eet / "univo_eet/flecha")]):
        raise SystemExit("univo-estalagem: nao gerou os arcos com a flecha")
    import chapeu_antigo
    if chapeu_antigo.main([str(eet), str(eet / "univo_eet/chapeu")]):
        raise SystemExit("univo-estalagem: nao gerou os chapeus")


def gerar_figuras(eet):
    """Icones (P121, 1110), cursores (P106, 1120), elmos e bordao (P129, 1130), a partir desta instalacao e dos jogos comprados."""
    import cursor_iwd2
    import elmos_iguais
    import icones_certos
    m = eet / "univo_eet"
    if icones_certos.main([str(eet), str(m / "icones"), "--originais", *(str(cursor_iwd2.EET / f"{n} Enhanced Edition") for n in ("Baldur's Gate", "Baldur's Gate II", "Icewind Dale"))]):
        raise SystemExit("univo-figuras: nao gerou os icones")
    if cursor_iwd2.main([str(m / "cursor")]):
        raise SystemExit("univo-figuras: nao gerou os cursores")
    if elmos_iguais.main([str(eet), str(m / "elmos")]):
        raise SystemExit("univo-figuras: nao gerou os elmos")


def gerar_feiticos_dificuldade(eet):
    """Os feiticos com teto que valem tambem em Legado de Bhaal (P181, 1250), desta instalacao ja com os itens e as fichas prontos."""
    import gerar_dificuldade
    if gerar_dificuldade.montar(eet):
        raise SystemExit("univo-dificuldade: nao gerou os feiticos")


def gerar_gigantes(eet):
    """O boneco maior dos itens gigantes (P122, 1200), do boneco comum desta instalacao."""
    import bonecos_gigantes
    m = eet / "univo_eet"
    if bonecos_gigantes.main(["montar", str(eet), str(m / "gigantes"), "--tph", str(m / "lib/gigantes.tph")]):
        raise SystemExit("univo-gigantes: nao gerou os desenhos")


def gerar_tinta_inicial(eet):
    """A cor de partida das partes sem cor propria (P127, 1160), lida desta instalacao ja com o 1110."""
    import aceita_tinta
    import tinta_inicial
    fichas = eet / "univo_eet/aceita-tinta.json"
    if aceita_tinta.main([str(eet), "--itens", str(fichas)]) == 2:  # 1 = ha parte sem cor, que e o que se vai consertar; 2 = nao leu o jogo
        raise SystemExit("univo-tintas: nao leu os itens")
    if tinta_inicial.main([str(eet), "--fichas", str(fichas), "--saida", str(eet / "univo_eet/lib/tinta_inicial.tph")]):
        raise SystemExit("univo-tintas: nao gerou a cor de partida")


def aplicar(base, downloads, reg, ate, executar=rodar, teste=testar, idioma="en_US", acrescentar=acrescentar_pt,
            minimo_gb=0):
    eet, fotos, inst = base / "eet", base / "_fotos", base / "_instaladores"
    fotos.mkdir(exist_ok=True)
    if ruim := next((n for n in NOMES if reg["feitos"].get(n, {}).get("acentos")), None):
        raise SystemExit(f"{ruim} entrou com acento quebrado: antes, --desfazer --passo {ruim}")
    for passo in PASSOS[:NOMES.index(ate) + 1]:
        nome, zipname, pasta, tp2, comps = passo
        # pula so passo que chegou ao weidu (o "rodar de novo segue para o proximo"); passo que caiu antes (extracao, copia)
        # ainda nao mudou o eet/ desde a foto: refaz com a MESMA foto
        anterior = reg["feitos"].get(nome, {})
        if not faltam(eet, passo) or ja_tentado(eet, passo, anterior):
            continue
        livre = shutil.disk_usage(base).free / 1e9
        if livre < minimo_gb:
            raise SystemExit(f"antes de {nome}: so {livre:.1f} GB livres (minimo {minimo_gb} GB); nada deste passo foi feito")
        h = hora()
        print(f"== {h} {livre:.1f} GB livres. {nome}: componentes {comps}")
        # so com o passo inteiro por fazer: com componente ja instalado a foto velha apagaria os outros no --desfazer (24/12/2026)
        if anterior.get("foto") and len(faltam(eet, passo)) == len(comps) and Path(anterior["foto"]).is_dir():
            foto = Path(anterior["foto"])
            print(f"   o passo caiu antes do weidu: reaproveito a foto {foto}")
        else:
            foto = fotos / f"eet-ANTES-{nome}-{h}"
            subprocess.run(["cp", "-a", "--reflink=always", str(eet), str(foto)], check=True)
        reg["feitos"][nome] = {"foto": str(foto), "hora": h}
        gravar_registro(base, reg)
        if nome == "mapa":
            cod = executar([sys.executable, str(AQUI / "mapa.py"), str(eet), "--aplicar"], eet, base / f"weidu-mods-{nome}-{h}.log")
            sobrou = faltam(eet, passo)
            reg["feitos"][nome].update({"weidu": cod, "faltaram": sobrou})
            gravar_registro(base, reg)
            if cod != 0 or sobrou:
                raise SystemExit(f"mapa: mapa.py saiu {cod}, faltaram {sobrou}; veja {base}/weidu-mods-{nome}-{h}.log. --desfazer volta a foto.")
            print("   ok: mapa instalado e conferido")
            continue
        if not (eet / pasta).is_dir():
            destino = (copiar_lf(inst, PASTAS[nome], pasta, nome) if nome in PASTAS
                       else extrair_lf(inst, downloads / zipname, nome))
            origem = achar_pasta_mod(destino, pasta, tp2)
            if origem is None:
                raise SystemExit(f"{nome}: nao achei a pasta {pasta} com {Path(tp2).name} em {destino}")
            subprocess.run(["cp", "-a", str(origem), str(eet / pasta)], check=True)
        elif PASTAS.get(nome) == NOSSOS:  # o nosso mod entra em varios passos e muda no caminho: a copia velha nao tinha o 650 (23/12/2026)
            subprocess.run(["cp", "-a", f"{copiar_lf(inst, NOSSOS, pasta, nome) / pasta}/.", str(eet / pasta)], check=True)  # por cima: o backup/ do WeiDU fica
        tp2_real = next((f for f in (eet / pasta).iterdir() if f.name.lower() == Path(tp2).name.lower()), None)
        if tp2_real is None:
            raise SystemExit(f"{nome}: falta {Path(tp2).name} em {eet / pasta}")
        if barra := tirar_barra_final(eet / pasta):
            print(f"   barra final do BASH_FOR tirada em {barra}")
        if nome == "leui" and (eet / pasta / "copy/UI.menu").is_file():
            print(f"   {consertar_leui(eet / pasta)} chamada(s) t() viraram getUiString()")
        if idioma == "pt_BR" and nome in traduzir_mods.MODS:
            acrescentar(nome, eet)
        if velhos := limpar_conversao(eet / pasta):
            print(f"   {velhos} sobra(s) de conversao antiga (fl#utf8*) apagada(s) de {eet / pasta}")
        if nome == "univo-magias-iwd2":
            gerar_magias(eet)
        if nome == "univo-ocultos":
            gerar_feiticos_ocultos(eet)
        if nome == "univo-dominios":
            gerar_dominios(eet, pasta)
        if nome == "univo-estalagem":
            gerar_estocada(eet)
        if nome == "univo-figuras":
            gerar_figuras(eet)
        if nome == "univo-dificuldade":
            gerar_feiticos_dificuldade(eet)
        if nome == "univo-gigantes":
            gerar_gigantes(eet)
        if nome == "univo-tintas":
            gerar_tinta_inicial(eet)
        numero = idioma_do_mod(tp2_real, idioma)
        print(f"   idioma do mod: {numero} ({'mod sem LANGUAGE' if numero is None else idiomas(tp2_real)[numero]})", flush=True)
        cmd = ["./weidu", "--noautoupdate", "--no-exit-pause", "--skip-at-view"]
        if numero is not None:
            cmd += ["--language", str(numero)]
        for c in faltam(eet, passo):
            cmd += ["--force-install", str(c)]
        cmd.append(f"{pasta}/{tp2_real.name}")
        with perfil_intacto():
            cod = executar(cmd, eet, base / f"weidu-mods-{nome}-{h}.log")
        sobrou = faltam(eet, passo)
        reg["feitos"][nome].update({"weidu": cod, "faltaram": sobrou})
        gravar_registro(base, reg)
        if cod == 3 and not sobrou:  # WeiDU: tudo instalado, algum componente com aviso; conferir_saga.py lista os avisos
            print(f"   AVISO: {nome} instalado com aviso do WeiDU; ler em {base}/weidu-mods-{nome}-{h}.log", flush=True)
        elif cod != 0 or sobrou:
            raise SystemExit(f"{nome}: weidu saiu {cod}, faltaram {sobrou}; veja {base}/weidu-mods-{nome}-{h}.log. "
                             "Rodar de novo segue para o proximo passo; --desfazer volta a foto.")
        if idioma == "pt_BR" and (ruins := acentos_quebrados(eet)):
            reg["feitos"][nome]["acentos"] = ruins
            gravar_registro(base, reg)
            raise SystemExit(f"{nome}: {ruins} falas com acento quebrado no dialog.tlk (o iconv falhou?); --desfazer --passo {nome}")
        if mudou := musica_minuscula(eet):
            print(f"   {mudou} nome(s) em music/ postos em minuscula")
        if voltas := musica_voltas.musica_voltas(eet):  # antes das etiquetas: a d4 so acha os finais com o cabecalho certo
            print(f"   {len(voltas)} musica(s) de batalha voltam a repetir")
        if mudou := musica_etiquetas.musica_etiquetas(eet)[0]:
            print(f"   {mudou} final(is) de musica voltam a abrir")
        if (eet / "override").is_dir():
            consertar_shaders.main([str(eet), "--aplicar"])  # LightingPack: sem isto o jogo abre todo preto no Mesa
        if teste is None:
            print(f"   ok: {nome} instalado (sem abrir o jogo)", flush=True)
            continue
        tcod = teste(eet, base / f"teste-mods-{nome}-{h}.log")
        reg["feitos"][nome]["teste"] = tcod
        gravar_registro(base, reg)
        if tcod != 0:
            raise SystemExit(f"{nome}: o teste do jogo saiu {tcod} (0 = abriu sem falta nova); veja "
                             f"{base}/teste-mods-{nome}-{h}.log. --desfazer volta a foto.")
        print(f"   ok: {nome} instalado e o jogo abriu")
    print(f"Pronto ate '{ate}'. Registro em {base / REGISTRO}")
    return 0


def desfazer(base, reg, passo=None):
    eet, fotos = base / "eet", base / "_fotos"
    feitos = [n for n in NOMES if n in reg["feitos"]]
    if not feitos:
        print("nada a desfazer (registro vazio)")
        return 0
    alvo = passo or feitos[-1]
    if alvo not in reg["feitos"]:
        print(f"o passo {alvo} nao esta no registro; feitos: {feitos}")
        return 2
    foto = Path(reg["feitos"][alvo]["foto"])
    if not foto.is_dir():
        print(f"a foto {foto} sumiu: nao da para desfazer")
        return 2
    guardado = fotos / f"eet-desfeito-{alvo}-{hora()}"
    eet.rename(guardado)
    subprocess.run(["cp", "-a", "--reflink=always", str(foto), str(eet)], check=True)
    for n in feitos[feitos.index(alvo):]:
        reg["feitos"].pop(n)
    gravar_registro(base, reg)
    print(f"eet/ voltou para ANTES de '{alvo}'; o de agora ficou em {guardado}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=Path.home() / "Jogos/EET")
    ap.add_argument("--downloads", type=Path, default=DOWNLOADS)
    ap.add_argument("--minimo-gb", type=float, default=4.0)
    ap.add_argument("--ate", choices=NOMES, default=NOMES[-1])
    ap.add_argument("--passo", choices=NOMES)
    ap.add_argument("--idioma", choices=["en_US", "pt_BR"], default="en_US")
    ap.add_argument("--sem-teste", action="store_true", help="nao abre o jogo a cada passo (a ordem ja provada; quem chama abre no fim, pela vaga)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true")
    g.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    if not (a.aplicar or a.desfazer) or not a.base.is_dir():
        return executar_pedido(a)
    try:
        with um_por_vez(a.base):
            return executar_pedido(a)
    except Ocupada as e:
        print(f"JA HA um instalador nesta base ({a.base}): {e}. Nada foi feito; espere ele acabar, nao abra outro.")
        return 3


def executar_pedido(a):
    reg = ler_registro(a.base)
    if a.desfazer:
        return desfazer(a.base, reg, a.passo)
    erros = conferir(a.base, a.downloads, a.minimo_gb, a.ate, a.idioma)
    if erros:
        print("NAO da para instalar:\n  - " + "\n  - ".join(erros))
        return 2
    if not a.aplicar:
        print("SIMULACAO (nada muda).")
        for passo in PASSOS:
            f = faltam(a.base / "eet", passo)
            anterior = reg["feitos"].get(passo[0], {})
            situacao = "ok" if not f else (f"PAROU {anterior}" if ja_tentado(a.base / "eet", passo, anterior)
                                            else f"falta {len(f)} de {len(passo[4])}")
            print(f"  {passo[0]:<15} {situacao}")
        print(f"  livre: {shutil.disk_usage(a.base).free / 1e9:.1f} GB. Para fazer: --aplicar [--ate PASSO]")
        return 0
    try:
        saida = aplicar(a.base, a.downloads, reg, a.ate, idioma=a.idioma, minimo_gb=a.minimo_gb, **({"teste": None} if a.sem_teste else {}))
        if saida == 0 and a.idioma == "pt_BR" and a.ate in TRADUZ:
            import traduzir_tlk  # aqui dentro: ele tambem importa este arquivo
            import corrigir_textos
            import traduzir_local
            saida = traduzir_tlk.main([str(a.base / "eet"), "--aplicar"]) or \
                traduzir_local.main([str(a.base / "eet"), "aplicar"]) or \
                corrigir_textos.main([str(a.base / "eet"), "--aplicar"])  # por ultimo: ele troca nomes dentro do texto ainda em ingles, e ai o traduzir_local nao acha mais a chave ("Viuva Chorosa Key", 66 textos na _prova-zero, 01/01/2027)
        return saida
    except SystemExit as e:
        print(f"PAROU: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
