#!/usr/bin/env python3
"""opcoes_motor.py - P157, P158 e P159: TODA opcao que o motor le, tirada do proprio executavel, contra a tela de Opcoes.

O BaldursGateII do Linux vem com os nomes das funcoes: da para listar cada opcao lida (secao, nome, valor de fabrica do motor) e quem usa o valor depois.
Uso: python3 ferramentas/opcoes_motor.py JOGO              lista (nome, fabrica, onde aparece ou motivo de nao aparecer)
     python3 ferramentas/opcoes_motor.py JOGO --conferir   saida 0 so se nenhuma opcao estiver oculta sem motivo escrito (e os textos estiverem completos)
A tela (iwd2_menus.py, pagina OPTIONS_UVTODAS) nasce da tabela TELA daqui: opcao nova entra num lugar so. Nada do jogo e alterado.
"""
import collections
import re
import subprocess
import sys
from pathlib import Path

P, G, V = "Program Options", "Game Options", "Graphics"
# (secao, nome, rotulo, explicacao, valor de fabrica da NOSSA versao); quem fica desligada diz o motivo na propria explicacao
TELA = [
    (P, "Debug Mode", "Modo de Depuração e Console", "Liga as teclas de trapaça e o console. Na partida, Ctrl+Espaço abre o console, onde se escreve um comando, como C:AddGold(1000).", 1),
    (G, "Cheats", "Console Sem o Modo de Depuração", "Libera o console com Ctrl+Espaço mesmo com o Modo de Depuração desligado.", 1),
    (P, "Developer Mode", "Modo de Desenvolvedor", "Nas conversas, manda às ferramentas de teste a tabela de respostas do diálogo. Sem uma ferramenta dessas, nada muda na tela.", 1),
    (P, "UI Edit Mode", "Editar a Interface (F11)", "Com ela ligada, F11 deixa arrastar os botões e painéis pela tela.\n\nVem desligada: um F11 sem querer tira os botões do lugar.", 0),
    (P, "Strref On", "Números dos Textos", "Põe o número de cada texto na frente dele, para achar uma fala nos arquivos.\n\nVem desligada: aparece em toda frase do jogo.", 0),
    (G, "Render Actions", "Escrever a Ação de Cada Criatura", "Escreve, em cima de cada criatura, o que ela está fazendo.\n\nVem desligada: cobre a cena.", 0),
    (G, "Render Path", "Desenhar o Caminho", "Desenha no chão o caminho que cada personagem vai fazer.\n\nVem desligada: risca o mapa o tempo todo.", 0),
    (G, "Render Travel Regions", "Desenhar as Saídas da Área", "Desenha o contorno das regiões que levam a outra área.\n\nVem desligada: risca o mapa o tempo todo.", 0),
    (G, "Render Search Map", "Desenhar o Mapa de Passagem", "Com Shift apertado, pinta por onde se pode andar na área.\n\nVem desligada: Shift também serve para dar ordens em fila.", 0),
    (G, "Render Dynamic Search Map", "Desenhar os Obstáculos do Momento", "Com Ctrl apertado, pinta portas fechadas e o espaço ocupado por cada criatura.\n\nVem desligada: Ctrl também serve às teclas de atalho.", 0),
    (G, "Show AOE", "Área das Magias ao Mirar", "Mostra no chão o tamanho da área que a magia vai atingir, antes de lançar.", 1),
    (G, "Extra Combat Info", "Contas do Combate", "Escreve na caixa de mensagens todos os fatores de cada ataque e de cada dano.", 1),
    (G, "HP Over Head", "Vida em Cima da Cabeça", "Mostra a vida em cima de quem acabou de ser ferido ou curado.", 1),
    (G, "Extra Feedback", "Mais Avisos nas Ações", "Mostra avisos a mais quando uma ordem não pode ser cumprida.", 1),
    (G, "Critical Hit Screen Shake", "Tremor no Golpe Crítico", "A tela treme quando alguém da equipe acerta um golpe crítico.", 1),
    (G, "Show Triggers On Tab", "Marcar Passagens com Tab", "Com Tab apertado, marca também as regiões de interação, além de portas e baús.", 1),
    (G, "Hotkeys On Tooltips", "Atalhos nas Dicas", "A dica que aparece sobre um botão mostra também a tecla dele.", 1),
    (G, "Show Learnable Spells", "Marcar Pergaminhos Novos", "Pinta de verde o pergaminho que o mago ainda pode escrever no grimório.", 1),
    (G, "Show Date On Pause", "Data e Hora na Pausa", "Ao pausar, escreve a data e a hora do jogo.", 1),
    (G, "Pausing Map", "Pausar no Mapa da Área", "O jogo para enquanto o mapa da área está aberto.", 1),
    (G, "Enhanced Path Search", "Caminho Recalculado", "Os personagens refazem o caminho enquanto andam, em vez de insistir no primeiro.", 1),
    (G, "Enable Fog", "Neblina", "Mostra a neblina nas áreas que têm neblina.", 1),
    (G, "Duplicate Floating Text", "Repetir Falas na Caixa", "O que aparece escrito em cima de um personagem aparece também na caixa de mensagens.", 1),
    (G, "Quick Item Mapping", "Itens Rápidos no Lugar Certo", "Cada botão de item rápido fica preso ao espaço dele no inventário.", 1),
    (G, "Tutorial State", "Dicas do Tutorial", "Mostra as dicas do tutorial.", 1),
    (G, "Expire Trap Highlights", "Apagar o Contorno das Armadilhas", "O contorno de armadilhas e portas secretas achadas some depois de um tempo.\n\nVem desligada: tira uma informação da tela.", 0),
    (G, "Force Dialog Pause", "Pausar em Toda Conversa", "O jogo para durante todas as conversas, inclusive as que não param sozinhas.\n\nVem desligada: há cenas que andam enquanto se conversa.", 0),
    (G, "Confirm Dialog", "Confirmar as Respostas", "Nas conversas, o número escolhe a resposta e só depois a confirmação a envia.\n\nVem desligada: pede um passo a mais em cada fala.", 0),
    (G, "All Learn Spell Info", "Botão de Aprender Sempre Aceso", "Na descrição de um pergaminho, o botão de escrever a magia fica aceso sem a conferência de costume.\n\nVem desligada: o botão acende até quando a magia não pode ser aprendida.", 0),
    (P, "Reverse Mouse Wheel Zoom", "Inverter a Roda do Mouse", "Troca o sentido da roda do mouse na aproximação da câmera.\n\nVem desligada: é questão de costume.", 0),
    (G, "Cleric Ranger Spells", "Limitar Clérigo e Patrulheiro", "O clérigo que também é patrulheiro recebe magias de druida só até o 3º nível, o máximo do patrulheiro. Desligada, recebe todas.", 1),
    (G, "3E Thief Sneak Attack", "Ataque Furtivo da 3ª Edição", "Troca a punhalada pelas costas pelo ataque furtivo da 3ª edição.\n\nVem desligada: as regras daqui são as da 2ª edição.", 0),
    (G, "Nightmare Bonus XP", "Experiência Extra no Legado de Bhaal", "Dá a experiência a mais no modo Legado de Bhaal.", 1),
    (G, "Nightmare Bonus Gold", "Ouro Extra no Legado de Bhaal", "Dá o ouro a mais no modo Legado de Bhaal.\n\nVem desligada: deixa o modo mais fácil.", 0),
    ("Script", "IntervalSaveEnabled", "Salvar de Tempos em Tempos", "Grava a partida sozinha a intervalos regulares.", 1),
    ("Script", "IntervalSaveCombat", "Salvar Também em Combate", "A gravação automática acontece mesmo no meio de uma luta.\n\nVem desligada: pode gravar uma luta já perdida.", 0),
    (G, "Terrain Hugging", "Caminho Rente às Paredes", "Muda o custo do caminho perto de paredes e obstáculos.\n\nVem desligada: altera como todos andam.", 0),
    (P, "Disable Movies", "Não Tocar os Vídeos", "Pula todos os vídeos.\n\nVem desligada: tira os vídeos do jogo.", 0),
    (P, "Never Show Nuisance SOD", "Sem Propaganda de Dragonspear", "O menu inicial não mostra mais o convite para comprar o Cerco de Dragonspear.", 1),
    (G, "Disable Casting Glows", "Sem Brilho ao Lançar Magia", "Tira o brilho das mãos de quem lança magia.\n\nVem desligada: serve só a computador lento.", 0),
    (G, "Disable VEFVidCells", "Sem Efeitos Visuais Compostos", "Tira os efeitos visuais feitos de várias partes.\n\nVem desligada: serve só a computador lento.", 0),
    (G, "Disable VVC Sounds", "Sem Som nos Efeitos Visuais", "Tira o som dos efeitos visuais.\n\nVem desligada: serve só a computador lento.", 0),
    (G, "Faster Blur", "Borrão Mais Leve", "Desenha de um jeito mais simples o borrão de quem está acelerado ou turvo.\n\nVem desligada: serve só a computador lento.", 0),
    (G, "Low End Machine 2", "Menos Animações no Cenário", "Reduz as animações do cenário.\n\nVem desligada: serve só a computador lento.", 0),
    (G, "Low Mem Sounds 1", "Menos Sons (1)", "Carrega menos sons do ambiente.\n\nVem desligada: serve só a computador com pouca memória.", 0),
    (G, "Low Mem Sounds 2", "Menos Sons (2)", "Carrega menos sons ainda.\n\nVem desligada: serve só a computador com pouca memória.", 0),
    (G, "Disable Display Text", "Sem Texto na Caixa de Mensagens", "A caixa de mensagens da partida fica vazia.\n\nVem desligada: esconde o que acontece no jogo.", 0),
    (P, "BMP Screensaves", "Fotos da Tela em BMP", "A tecla de fotografar a tela grava em BMP, sem perda, em vez do formato menor.\n\nVem desligada: cada foto ocupa vários megas.", 0),
    (P, "Disable Sound", "Jogo Mudo", "Tira todo o som do jogo.\n\nVem desligada: tira o som do jogo. Pede fechar e abrir o jogo.", 0),
    (V, "Log Frame Times", "Anotar o Tempo de Cada Quadro", "Grava num arquivo quanto cada quadro demorou, para medir lentidão.\n\nVem desligada: só serve para medir.", 0),
    (G, "Automated Speed Adjustment", "Aliviar Quando Ficar Lento", "Quando o jogo perde velocidade, corta sozinho passos, brilhos e sons até voltar ao normal.\n\nVem desligada: tira efeitos sem avisar.", 0),
    (G, "Disable Statics During Combat", "No Alívio: Parar o Cenário", "Junto do alívio automático, para as animações do cenário durante a luta.\n\nVem desligada: tira efeitos sem avisar.", 0),
    (G, "Disable Foot Steps During Combat", "No Alívio: Calar os Passos", "Junto do alívio automático, cala os passos durante a luta.\n\nVem desligada: tira sons sem avisar.", 0),
    (G, "Disable Placed Sounds During Combat", "No Alívio: Calar o Ambiente", "Junto do alívio automático, cala os sons do lugar durante a luta.\n\nVem desligada: tira sons sem avisar.", 0),
]
DESENVOLVEDOR = [t[:2] for t in TELA[:12]]  # as do comeco da tabela: console, modos, desenhos do motor e contas do combate (P159)
# numeros (nao ligam nem desligam) e o que nao cabe a um jogador; o motivo fica escrito aqui
NUMERO = "é um número, não liga nem desliga; o valor de fábrica já é o normal do jogo"
SEM_USO = "o motor lê e não usa em lugar nenhum: ligar não mudaria nada"
REDE = "só vale na partida em rede"
SISTEMA = "ajuste interno do programa (janela, fonte, instalação); mudar pode impedir o jogo de abrir"
FORA = {
    **dict.fromkeys(("Tiles Precache Percent", "Area Effects Density", "Smart Radius", "Bored Timeout", "Path Search Nodes", "Audible Range", "Visual Range", "Memory Level", "Memory Access",
                     "SR Curve Radius", "String Buffer", "Message Box Top", "Double Click Width", "Double Click Height", "Repeat Delay", "Repeat Rate", "Super Atomic Speed Fighting Action",
                     "Sprite Blur Amount", "Brightness Correction", "Maximum Frame Rate",
                     *(f"Automated {n}" for n in ("Translucent Shadows", "Very Low Performance", "Low Performance", "Disable Brightest", "Limit Transparency", "Diable Casting Glows",
                                                  "Disable VEFVidCells", "Mid Level Brighten", "High Level Brighten", "Foot Steps", "Attack Sounds", "3D Animations", "Disable VVC Sounds",
                                                  "Faster Blur"))), NUMERO),
    **dict.fromkeys(("Disable Banters", "Client Timeout", "Default Permissions", "Pausing Dialog", "Import Character", "Port", "Enabled", "Location", "Last Protocol Used", "Player Name",
                     "Session Name", "AsyncEnumeration", "Force Local IP"), REDE),
    **dict.fromkeys(("Font Name", "First Run", "Install Type", "BGRA", "Drop Capitals", "Screen Position X", "Screen Position Y", "Use Mirror FX", "New Gui", "Logging On", "Zoom", "Text",
                     "SIMSUN", "Shaders", "Postprocessing", "Width", "Height", "Redraw Entire Screen", "Fake Touch UI", "Cucumber", "Sprite Mirror", "First Frame Outline",
                     "Alternate SR Curve", "Left", "Top", "HeightDefault", "HeightSmall", "HeightMedium", "HeightDeath", "HeightPickSingle", "HeightPickMulti", "HeightPickContainer",
                     "install:/workshop/*.mod", "Backend", "3D Acceleration", "Translucent Shadows", "ja_JP", "ko_KR", "ru_RU", "uk_UA", "zh_CN",
                     "F NORMAL", "F REALMS", "F STONEBIG", "F STONESML", "F TOOLFONT", "F FLOATTXT", "Maximized", "x", "y", "w", "h"), SISTEMA),
    **dict.fromkeys(("Active Campaign", "One Time Popup", "Show Message Box Hint", "Last Save", "Last Save TBP", "Last Save HOW", "Last Save IWD", "Last Save SOA", "Last Save TOB"),
                    "o próprio jogo anota aqui onde parou (campanha, último save, avisos já vistos)"),
    "Area Effects Refresh Probability": SEM_USO,
    "Enhanced Path Finding": "é outro nome da mesma opção Caminho Recalculado",
    "Filter Games": "a tela Carregar já separa os saves por campanha; desligar misturaria todos",
    "Environmental Audio": "eco de placas de som antigas (EAX); vem ligado e o Linux não tem",
    "WILD SURGE KEYS": "tecla de teste que escolhe o surto da magia desvairada; estraga a partida se apertada sem querer",
    "Short Pregen Description": "a tela de personagens prontos é a nossa e não usa esse texto",
}
# ja na tela por numero (Infinity_GetOption) ou por barra: nome no motor -> texto que tem de estar no ui.menu
NATIVAS = {
    "Difficulty Level": "difficultySLDR", "Story Mode": "'DIFFICULTY_LABEL_STORYMODE_MIXED'", "Hearth of Fury": "Infinity_GetOption(59, 8)", "Cloud Saves Enabled": "ENABLE_CLOUD_LABEL",
    "Render Explored Map": "WORLDMAP_HIGHLIGHT_LABEL", "Enable Chat Menu": "MP_CHAT_LABEL", "Weather": "WEATHER_LABEL", "Infravision": "GROUP_INFRA_LABEL",
    "Heal Party on Rest": "HEAL_ON_REST_LABEL", "Maximum HP": "MAX_HP_ON_LEVEL_LABEL", "Suppress Extra Difficulty Damage": "NO_DAMAGE_INCREASE_LABEL",
    "No Difficulty Based XP Bonus": None, "Ranged Weapon Switching": "AUTO_USE_MAGIC_AMMO_LABEL", "Color Circles": "COLORED_MARKERS_LABEL",
    "Classic Selection Circles": "CLASSIC_MARKERS_LABEL", "Over Confirm Everything": "ENABLE_CONFIRMATION_LABEL", "Disable Cosmetic Attacks": "DISABLE_COSMETIC_ATTACKS_LABEL",
    "Journal Popups": "JOURNAL_POPUPS_LABEL", "Equipment Comparison": "EQUIPMENT_COMPARISON_LABEL", "Hardware Mouse Cursor": "HARDWARE_CURSOR_LABEL", "Scale UI": "SCALE_UI_LABEL",
    "Zoom Lock": "ZOOM_LOCK_LABEL", "Use Sprite Outlines": "SPRITE_OUTLINE_LABEL", "Greyscale On Pause": "GREYSCALE_ON_PAUSE_LABEL",
    "Use Character Highlights": "HIGHLIGHT_SPRITE_LABEL", "Always Dither": "DITHER_ALWAYS_LABEL", "Show Character HP": "SHOW_HP_LABEL", "Combat UI": "SHOW_HEALTHBAR_LABEL",
    "Show Black Space": "SHOW_BLACK_SPACE_LABEL", "Use Nearest Neighbour Scaling": "NEAREST_NEIGHBOUR_LABEL", "Area Map Zoom": "AREA_MAP_ZOOM_TRANSITION_LABEL",
    "Mouse Scroll Speed": "mouseSLDR", "Keyboard Scroll Speed": "keyboardSLDR", "Subtitles": "CHARACTER_SUBTITLES_LABEL", "Display Subtitles": "showsubtitles", "Full Screen": "FULL_SCREEN_LABEL", "Footsteps": "MOVEMENT_SOUNDS_LABEL", "Attack Sounds": "BATTLE_CRIES_LABEL",
    "Command Sounds Frequency": "COMMAND_SOUNDS_BUTTON", "Selection Sounds Frequency": "SELECTION_BUTTON", "Effect Text Level": "messagesToggles",
    "GUI Feedback Level": "markerFeedSLDR", "Locator Feedback Level": "locatorFeedSLDR", "Tooltips": "ttDelaySLDR", "Auto Pause State": "autoPauseToggles",
    "Auto Pause Center": "autoPauseToggles", "Volume Music": "musicSLDR", "Volume SFX": "sfxSLDR", "Volume Voices": "voiceSLDR", "Volume Ambients": "ambientSLDR", "Volume Movie": "movieSLDR",
}
GUARDA = re.compile(r"(CInfGame|CBaldurChitin)::(Load|Save)Options|CGameOptions::|CInfGame::CInfGame|MultiPlayerPermissions")


def ler(exe):
    """{nome: {secao, fabrica, campo, usa}} de tudo o que o executavel le do Baldur.lua."""
    dados = Path(exe).read_bytes()
    sec = subprocess.run(["readelf", "-SW", str(exe)], capture_output=True, text=True, check=True).stdout
    m = re.search(r" \.rodata\s+PROGBITS\s+([0-9a-f]+) [0-9a-f]+ ([0-9a-f]+)", sec)
    ini, fim = int(m[1], 16), int(m[1], 16) + int(m[2], 16)  # na .rodata deste executavel o endereco e o mesmo do arquivo

    def texto(a):
        return dados[a:dados.index(b"\0", a)].decode("latin1") if a and ini <= a < fim else None
    achadas, usos, reg, funcao, ultima = {}, collections.defaultdict(set), {}, "", None
    p = subprocess.Popen(["objdump", "-dC", "--no-show-raw-insn", "-M", "intel", "-j", ".text", str(exe)], stdout=subprocess.PIPE, text=True)
    for linha in p.stdout:
        if "\t" not in linha:
            m = re.match(r"[0-9a-f]+ <(.+)>:$", linha)
            if m:
                funcao, reg, ultima = m[1], {}, None
            continue
        i = linha.split("\t", 1)[1].rstrip()
        if m := re.match(r"lea\s+(\w+),\[rip\+0x[0-9a-f]+\]\s+# ([0-9a-f]+)", i):
            reg[m[1]] = int(m[2], 16)
        elif m := re.match(r"mov\s+(\w+),(\w+)$", i):
            reg[m[1]] = int(m[2], 16) if m[2].startswith("0x") else reg.get(m[2])
        elif m := re.match(r"xor\s+(\w+),\1$", i):
            reg[m[1]] = 0
        elif m := re.search(r"call.*<BGGetPrivateProfile(Int|String)\(", i):
            nome = texto(reg.get("rsi"))
            ultima = None
            if nome:
                ultima = achadas.setdefault(nome, dict(secao=texto(reg.get("rdi")), fabrica=reg.get("edx") if m[1] == "Int" else None, campo=None, usa=set()))
        elif ultima is not None and ultima["campo"] is None and (m := re.match(r"mov\s+DWORD PTR \[r\w+\+0x(7[c-f][0-9a-f]{2})\],e?\w+$", i)):
            ultima["campo"], ultima = int(m[1], 16), None
        if not GUARDA.search(funcao):
            for x in re.findall(r"\[r\w+\+0x(7[c-f][0-9a-f]{2})\]", i):
                usos[int(x, 16)].add(funcao.split("(")[0])
    if p.wait():
        raise RuntimeError("objdump falhou")
    for o in achadas.values():
        o["usa"] = usos.get(o["campo"], set())
    return achadas


def onde(nome, dados, menu):
    """('tela' | 'nativa' | 'fora' | 'OCULTA', detalhe)"""
    if any(nome == t[1] for t in TELA):
        return ("tela", "Todas as Opções") if f"'{nome}'" in menu and "'OPTIONS_UVTODAS'" in menu else ("OCULTA", "está na tabela, mas não no ui.menu do jogo")
    if nome in NATIVAS:
        marca = NATIVAS[nome]
        if marca is None:
            return "fora", "vai junto de 'Suprimir o dano extra' e da dificuldade"
        return ("nativa", marca) if marca.strip("'") in menu else ("OCULTA", f"{marca} sumiu do ui.menu")
    if nome in FORA:
        return "fora", FORA[nome]
    if dados["campo"] and not dados["usa"]:
        return "fora", SEM_USO
    return "OCULTA", f"secao {dados['secao']}, usada por {', '.join(sorted(dados['usa']))[:120] or '?'}"


def faltas_dos_textos():
    r = [f"{n}: sem texto" for _, n, rot, exp, _ in TELA if not rot or not exp]
    r += [f"{n}: vem desligada sem dizer por quê" for _, n, _, exp, v in TELA if not v and "Vem desligada:" not in exp]
    nomes = [t[1] for t in TELA]
    return r + [f"{n}: repetida" for n in set(nomes) if nomes.count(n) > 1]


def lua():
    """A tabela em Lua, para a pagina de opcoes: {rotulo, explicacao, numero, quadro, valor, mudada, secao, nome, fabrica}."""
    def q(t):
        return "'" + t.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n") + "'"
    return "ui2Todas = {\n" + "".join(f"\t{{{q(r)}, {q(e)}, {-500 - i}, 0, 0, 0, {q(s)}, {q(n)}, {v}}},\n" for i, (s, n, r, e, v) in enumerate(TELA)) + "}\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[1:] not in ([], ["--conferir"]):
        print(__doc__)
        return 2
    jogo = Path(argv[0])
    menu = (jogo / "override/ui.menu").read_text(encoding="utf-8", errors="replace")
    achadas = ler(jogo / "BaldursGateII")
    conta, ocultas = collections.Counter(), []
    for nome, d in sorted(achadas.items()):
        if not nome:
            continue
        o, det = onde(nome, d, menu)
        conta[o] += 1
        if o == "OCULTA":
            ocultas.append(f"{nome}: {det}")
        if len(argv) == 1:
            print(f"{o:7} {nome} [{d['secao']}, motor {d['fabrica']}]: {det}")
    nao_lidas = [t[1] for t in TELA if t[1] not in achadas and t[0] != "Script"]
    textos = faltas_dos_textos() + [f"{n}: o motor nao le" for n in nao_lidas]
    print(f"{sum(conta.values())} opcoes no motor: {conta['tela']} em Todas as Opcoes, {conta['nativa']} nas telas de sempre, {conta['fora']} fora com motivo; ocultas: {len(ocultas)}; textos com falta: {len(textos)}")
    print(*("  " + x for x in ocultas + textos), sep="\n", end="\n" if ocultas + textos else "")
    return 1 if ocultas or textos else 0


if __name__ == "__main__":
    sys.exit(main())
