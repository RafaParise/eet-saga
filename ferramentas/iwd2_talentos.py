#!/usr/bin/env python3
"""A janela dos talentos do Icewind Dale 2 (P89). A mesma nas duas interfaces; a logica e o m_uvtale.lua do univo_eet, componente 1360.

  gravar    escreve em mods/univo_eet/lib os menus que o componente 1360 poe no ui.menu: talentos, talentosbotao e talentosrelogio (interface escura) ou talentospedra (a do Icewind Dale 2)
Na interface do Icewind Dale 2, o iwd2_menus.py chama talentos() para o menu UV_TALENTOS e BOTAO dentro da ficha.
"""
import sys
from pathlib import Path

from iwd2_menus import area, botao, item, lua, menu, rotulo

LIB = Path(__file__).resolve().parent.parent / "mods" / "univo_eet" / "lib"
NOME = "UV_TALENTOS"
ABRE = f"uvTalAbre()\nInfinity_PushMenu('{NOME}')"
PRONTO = f"uvTalPronto()\nInfinity_PopMenu('{NOME}')"
SAI = f"Infinity_PopMenu('{NOME}')"
CLICA = "uvTalClica(uvTalLinha, cellNumber)\ncellNumber = nil"
TAL, PER = 'enabled "not uvPerAba"', 'enabled "uvPerAba"'
# nas pericias, segurar o botao vai somando, como na criacao
SOMA = "uvPerClica(uvPerLinha, cellNumber)\ncellNumber = nil\nuvPerSegura = 0"
SEGURA = "uvPerSegura = (uvPerSegura or 0) + 1\nif uvPerSegura > 10 then uvPerClica(uvPerLinha, cellNumber) end"
OUTRA = "uvPerAba = not uvPerAba"
QUAL = "lua \"uvPerAba and 'Talentos (' .. uvTalRestam() .. ')' or 'Perícias (' .. uvPerRestam() .. ')'\""
FILTRO = 'lua "uvTalSoPode and \'Todos os talentos\' or \'Só os que pode escolher\'"'
TEXTO = "text style 'normal' text align left center"


def nome_na_linha(x, y, w, h, de="uvTal"):
    """dois rotulos: o apagado (cor E, a do botao morto) para o que falta requisito ou ponto"""
    return [f"\tlabel {{ area {x} {y} {w} {h} enabled \"{'' if morto else 'not '}{de}Apagado(rowNumber)\" text lua \"{de}Nome(rowNumber)\" {TEXTO}{chr(32) + 'text color ' + chr(39) + 'E' + chr(39) if morto else ''} }}"
            for morto in (False, True)]


def talentos():
    """a janela GUICG/55 do Icewind Dale 2: a linha com cinco bolinhas, + e -, e o texto a direita"""
    from iwd2_criacao import EM, explica, fecho, janela, mais_menos  # noqa: PLC0415
    s = janela("UI2CGLIS", "lua \"uvPerAba and 'Perícias' or 'Talentos'\"") + item("label", area(20, 50, 257, 39, *EM), "bam UI2CABEC")
    s += rotulo('lua "not uvTalCerto() and \'Lendo a equipe...\' or uvPerAba and \'Pontos de perícia\' or \'Talentos a escolher\'"', 27, 57, 205, 28, "text point 10", em=EM) + rotulo('lua "uvPerAba and uvPerRestam() or uvTalRestam()"', 243, 57, 30, 28, "text point 11", em=EM)
    s += item("list", "column { width 85", "\tlabel { area 0 0 274 46 bam UI2CGLIA }", *nome_na_linha(8, 2, 186, 42),
              *(f"\tlabel {{ area {196 + 15 * i} 16 14 14 enabled \"uvTalGrau(rowNumber) > {i}\" bam UI2PONTO frame 0 }}" for i in range(5)), "}",
              *mais_menos("uvTalPodeMais(rowNumber) and 0 or 3", "uvTalPodeMenos(rowNumber) and 0 or 3"),
              area(24, 91, 268, 338, *EM), TAL, "rowheight 46", "hidehighlight", 'table "uvTalVistos"', "var uvTalLinha", "scrollbar 'UI2ROLA'", "action", lua(CLICA))
    s += item("list", "column { width 85", "\tlabel { area 0 0 274 46 bam UI2CGLIN }", *nome_na_linha(8, 2, 206, 42, "uvPer"),
              "\tlabel { area 216 2 52 42 text lua \"uvPerValor(rowNumber)\" text style 'normal' text align center center }", "}",
              *mais_menos("uvPerPodeMais(rowNumber) and 0 or 3", "uvPerPodeMenos(rowNumber) and 0 or 3"),
              area(24, 91, 268, 338, *EM), PER, "rowheight 46", "hidehighlight", 'table "uvPer"', "var uvPerLinha", "scrollbar 'UI2ROLA'", "action", lua(SOMA), "actionUpdate", lua(SEGURA))
    s += botao(FILTRO, 22, 437, "uvTalSoPode = not uvTalSoPode\nuvTalFiltra()", TAL, em=EM, arte="UI2GRA")
    s += botao(QUAL, 362, 428, OUTRA, 'glow lua "uvPerAba and uvTalRestam() > 0 or not uvPerAba and uvPerRestam() > 0"', em=EM)
    s = s.replace('"LEVEL_UP_TITLE"', 'lua "characters[currentID].name"')
    s += explica('lua "uvPerAba and uvPerTexto() or uvTalTexto()"') + fecho(PRONTO, SAI, "", voltar='"CANCEL_BUTTON"')
    return menu(NOME, s, "align center center", "modal", "ignoreesc")


# na ficha do Icewind Dale 2: no canto do painel de texto, sempre a vista; so existe com o componente 1360
TEM = 'enabled "uvTalBotao ~= nil and CurrentlyInGame()"'
BOTAO = botao('lua "uvTalBotao()"', 640, 332, ABRE, TEM, 'glow lua "uvTalAcende()"')


def escura():
    """a mesma janela no pergaminho da interface escura, com as artes do diario (como o guia)"""
    b = lambda x, w, t, acao, *extra: item("button", f"area {x} 606 {w} 44", "bam GUIOSTUM", f"text {t}", 'text style "button"', *extra, "action", lua(acao))  # noqa: E731
    s = item("label", "area 0 0 864 710", "mosaic GUIJRNL") + item("label", "area 82 12 700 40", "text lua \"uvPerAba and 'Perícias' or 'Talentos'\"", "text style title")
    s += item("label", "area 140 172 584 28", 'text lua "uvPerAba and uvPerRestam() .. \' pontos de perícia\' or uvTalTitulo()"', 'text style "parchment"', "text point 16", "text align center center")
    for de, conta, ha, extra in (("uvTal", "string.rep('+', uvTalGrau(rowNumber))", TAL, ()), ("uvPer", "uvPerValor(rowNumber)", PER, ("actionUpdate", lua(SEGURA)))):
        valor = "uvTalGrau" if de == "uvTal" else "uvPerValor"
        linha = f"{de}Nome(rowNumber) .. ({valor}(rowNumber) > 0 and ' ' .. {conta} or '')"
        s += item("list", "column { width 84",
                  f"\tlabel {{ area 0 0 214 30 enabled \"not {de}Apagado(rowNumber)\" text lua \"{linha}\" text style 'parchment' text align left center }}",
                  f"\tlabel {{ area 0 0 214 30 enabled \"{de}Apagado(rowNumber)\" text lua \"{linha}\" text style 'parchment' text align left center text color 'E' }}", "}",
                  *(f"column {{ width 8 label {{ area 0 0 22 30 enabled \"{de}Pode{q}(rowNumber)\" text lua \"'{x}'\" text style 'parchment' text point 16 text align center center }} }}" for q, x in (("Mais", "+"), ("Menos", "-"))),
                  "area 150 206 280 366", ha, "rowheight 30", f'table "{"uvTalVistos" if de == "uvTal" else "uvPer"}"', f"var {de}Linha", "scrollbar 'GUISBR'", "action", lua(CLICA if de == "uvTal" else SOMA), *extra)
    s += item("text", "area 450 206 280 366", 'text lua "uvPerAba and uvPerTexto() or uvTalTexto()"', 'text style "parchment"', "text align left top", "pad 4 4 16 4", "scrollbar 'GUISBR'")
    s += b(60, 220, FILTRO, "uvTalSoPode = not uvTalSoPode\nuvTalFiltra()", TAL) + b(290, 170, QUAL, OUTRA) + b(470, 160, '"CANCEL_BUTTON"', SAI, "on escape") + b(640, 160, '"DONE_BUTTON"', PRONTO)
    return "\n" + menu(NOME, s, "align center center", "modal")


# a interface do Icewind Dale 2 ja chama o relogio na barra da esquerda; a escura nao, e sem ele a janela fica em "Lendo a equipe" para sempre (26/12, visto em jogo)
RELOGIO = item("label", "area 0 0 1 1", 'text lua "uvAparTick and uvAparTick() or \'\'"', "text style 'normal'")
ARQUIVOS = {"talentosrelogio.menu": lambda: RELOGIO, "talentospedra.menu": lambda: "\n" + talentos(), "talentos.menu": escura, "talentosbotao.menu": lambda: item("button", "area 646 36 190 40", "bam GUIOSTUM", 'text lua "uvTalBotao()"', 'text style "button"', 'enabled "CurrentlyInGame()"', "action", lua(ABRE))}

if __name__ == "__main__":
    if sys.argv[1:] != ["gravar"]:
        sys.exit(__doc__)
    for n, f in ARQUIVOS.items():
        (LIB / n).write_text(f(), encoding="utf-8")
    print("gravados:", *ARQUIVOS)
