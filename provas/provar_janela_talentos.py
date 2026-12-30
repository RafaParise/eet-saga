#!/usr/bin/env python3
"""provar_janela_talentos.py - P89 e P90, numa COPIA com o componente 1360: a janela de talentos onde ela costuma quebrar (univo-core, 26/12/2026)

  escura   a mesma janela na interface de antes do Icewind Dale 2 (o ui.menu guardado pelo iwd2_ui, com o botao e a janela do talentos.tph). Marca Dureza na janela e le o save
  exporta  da Dureza e Diplomacia, exporta, comeca outro jogo com o personagem exportado e le o save novo
  tudo     TODOS os talentos e pericias num personagem so: antes de exportar, depois de importar e depois de carregar tem de haver os mesmos efeitos, poderes e variaveis, e a vida da Dureza uma vez so
  velho    quem exportou com a Dureza de antes do conserto (a escolha na ficha e a vida sem ela) recebe os pontos uma vez
  morre    equipe de seis: o 2o ganha Dureza, morre e volta por Ressuscitar; tres saves: com a vida, morto sem ela, vivo com ela outra vez
  ordem    equipe de seis (--seis SAVE): marca Dureza no 1o e troca o 1o com o 4o retrato ENQUANTO a escolha ainda esta na fila; no save so ele pode te-la, no lugar novo
  bg2, iwd1, iwd2   o heroi vai ao jogo, ganha XP, SOBE DE NIVEL pela tela do jogo, abre a ficha pelo botao, escolhe Dureza na janela e grava la; no save: a area, o nivel maior, a escolha e a vida
Uso: python3 provar_janela_talentos.py COPIA DESTINO [--casos escura,exporta,ordem] [--seis SAVE] [--so-comparar]    ~1,5 min por caso
Saida 0 = certo; 1 = errado; 2 = falta prova. As fotos ficam no DESTINO, para olhar.
"""
import argparse
import struct
import sys
from pathlib import Path

import guarda_data as md
import provar_talentos_dados as d

p, E, g = d.p, d.E, d.g
import foto_jogo as f  # noqa: E402
import gerar_pericias as gp  # noqa: E402
import iwd2_talentos as it  # noqa: E402
import provar_boo  # noqa: E402
import provar_classes as pc  # noqa: E402

SEIS = Path.home() / ".cache/eet-p89-seis/000000007-Seis"
CALA = "uvEntra = function() return '' end"  # de volta ao menu, o gancho apertaria Carregar sozinho
# na lista de importar ha dois Abdel, o pronto do jogo e o exportado: o exportado (o primeiro que o motor da: ABDEL.CHR vem antes dos BG*.CHR; visto em jogo) vai para o alto
ACHA = ("function ui2EquipePrimeiro() local n for i, c in ipairs(character_select) do local z = '' for k, x in pairs(c) do z = z .. ' ' .. tostring(k) .. '=' .. string.sub(tostring(x), 1, 24) end "
        "if string.sub(c.name, 1, 5) == 'Abdel' then n = n or i uvLog('heroi ' .. i .. z) end end if n then table.insert(character_select, 1, table.remove(character_select, n)) end end")
SALVA = [(3000, E("SaveGame(1)")), (1500, "uvLog('salvo.')"), (400, "uvLog('fim')")]
# marca Dureza pelo Lua da propria janela: o alvo da prova e a entrega; o clique ja esta provado na outra interface
MARCA = "for l, i in ipairs(uvTalVistos) do if uvTal[i].n == 69 then uvTalClica(l, 2) end end"
AREAS = {"bg2": "AR0700", "iwd1": "ID1000", "iwd2": "IW1000"}
XP = 6001  # nivel 3 em quase toda classe: o segundo ponto de talento


def sobe(area):
    return [(1000, "if not uvC then uvC = C or CLUAConsole:new() end uvLog('comeca')"), (9000, f"uvC:MoveToArea('{area}')"), (1500, f"Infinity_UpdateLuaStats() {E(f'AddXPObject(Player1,{XP})')}"),
            (1000, "uvVai(0)"), (500, "uvLog('antes: nivel ' .. uvTalClasses(characters[currentID])[1].nivel .. ', talentos merecidos ' .. uvTalDevidos(characters[currentID]))"), (1000, "characterScreen:OnLevelUpButtonClick()"), (1000, "uvVai(0)"),
            (500, "uvLog('depois: nivel ' .. uvTalClasses(characters[currentID])[1].nivel .. ', talentos merecidos ' .. uvTalDevidos(characters[currentID]))"), (1500, "e:SelectEngine(worldScreen)"),
            (400, "local a = uvTalAbre function uvTalAbre() a() uvLog('restam ' .. uvTalRestam()) " + MARCA + " uvLog('aberta, restam ' .. uvTalRestam()) end"), (12000, "uvLog('armado')"), *SALVA]


TODOS = [g.nome(n, k) for n in g.TALENTOS for k in ((1, 2) if n == 69 else (1,))] + [gp.nome(n, k) for n in gp.PERICIAS for k in ((1, 2, 3, 4) if n == 1 else (4,))]
DA_TUDO = [(400, " ".join(E(f'ActionOverride(Player1,ApplySpellRES("{m}",Myself))') for m in TODOS[i:i + 8])) for i in range(0, len(TODOS), 8)]
CARREGA = [(9000, "uvLog('esperou')"), *SALVA]
FASES = {
    "tudo": [*DA_TUDO, (9000, "uvLog('dados')"), (3000, E("SaveGame(1)")), (1500, "uvLog('salvo.')"), (300, CALA + " " + ACHA)],
    "volta": CARREGA,
    # a Dureza de antes: so a variavel, sem vida nem estado, como chegava num jogo novo
    "velho": [(1500, E('ActionOverride(Player1,SetGlobal("UVQ69","LOCALS",1))')), *CARREGA],
    "escura": [(9000, "uvLog('pronto')"), (400, "local a = uvTalAbre function uvTalAbre() a() " + MARCA + " uvLog('aberta') end"), (9000, "uvLog('armado')"), *SALVA],
    "exporta": [(1500, E(f'ActionOverride(Player1,ApplySpellRES("{g.nome(69, 1)}",Myself))')), (1500, E(f'ActionOverride(Player1,ApplySpellRES("{gp.nome(4, 4)}",Myself))')), (3000, "uvLog('postos')"), (300, CALA + " " + ACHA)],
    "morre": [(1500, E(f'ActionOverride(PartySlot2,ApplySpellRES("{g.nome(69, 1)}",Myself))')), (9000, "uvLog('dados')"), (3000, E("SaveGame(1)")), (1500, "uvLog('salvo1.')"), (4000, "uvLog('copia1')"),
              (4000, E("Kill(PartySlot2)")), (3000, E("SaveGame(1)")), (1500, "uvLog('salvo2.')"), (4000, "uvLog('copia2')"),
              (12000, E('ActionOverride(PartySlot1,ReallyForceSpellRES("SPPR712",PartySlot2))')), (3000, E("SaveGame(1)")), (1500, "uvLog('salvo3.')"), (400, "uvLog('fim')")],
    "ordem": [(9000, "uvLog('lidos')"),
              # a troca acontece no instante em que a escolha entra na fila, antes de qualquer entrega
              (400, "local a = uvAparEntrega function uvAparEntrega(...) a(...) uvLog('naFila ' .. #uvFila) worldScreen:SwapPortraits(3, 0) uvLog('trocou') end"),
              (400, "Infinity_UpdateLuaStats() currentID = nil for id_, c in pairs(characters) do if type(c) == 'table' and c.name == 'Abdel' then currentID = id_ end end uvLog('quem ' .. tostring(currentID)) uvTalAbre() " + MARCA + " uvTalPronto()"),
              (12000, "uvLog('entregue')"), *SALVA],
    **{caso: sobe(area) for caso, area in AREAS.items()},
}


# "Voce nao pode gravar neste momento": no notebook a abertura ainda corria (29/12, 01h46). Tenta 5 vezes; o jogo so grava quando pode
GRAVA = " ".join(["clique:1198,554 espera:5"] * 5)
IMPORTA = (f"{f.FICHA} clique:CHARACTER/EXPORT_BUTTON espera:2 foto:exportar clique:CHARACTER_EXPORT/DONE_BUTTON espera:2 tecla:Escape espera:1.5 "
           f"{f.OPCOES} espera:2 clique:ESC_MENU/QUIT_GAME_BUTTON espera:2 clique:642,393 espera:5 {f.campanha('bg1')} {f.CRIAR} foto:lista clique:640,156 espera:0.8 foto:escolhido clique:CHARACTER_SELECT/IMPORT_BUTTON "
           f"{f.APARENCIA} {f.JOGAR} espera:20 {f.FICHA} foto:ficha tecla:Escape espera:3 {GRAVA} foto:gravou saves:s1,1")


def passos():
    return {
        "tudo": f"log:UVREF.dados log:UVREF.salvo[.] saves:s0,1 {IMPORTA}",
        "volta": "log:UVREF.salvo[.] saves:s0,1 log:UVREF.fim",
        "velho": "log:UVREF.salvo[.] saves:s0,1 log:UVREF.fim",
        "escura": f"log:UVREF.armado {f.FICHA} foto:ficha clique:CHARACTER/uvTalBotao espera:1.5 foto:janela clique:UV_TALENTOS/DONE_BUTTON espera:1 tecla:Escape espera:1 log:UVREF.salvo[.] saves:s0,0 {f.FICHA} foto:depois",
        # na tela de subir de nivel o relogio das fases para: quem poe o ponto na Espada Longa e aperta PRONTO e o clique
        **{caso: f"log:UVREF.fase.6[.] espera:2 foto:nivel clique:761,246 espera:1 foto:ponto clique:803,674 espera:2 foto:subiu log:UVREF.armado {f.FICHA} foto:ficha clique:CHARACTER/uvTalBotao espera:1.5 foto:janela clique:UV_TALENTOS/DONE_BUTTON espera:1 tecla:Escape espera:1 log:UVREF.salvo[.] saves:s0,0 {f.FICHA} foto:depois" for caso in AREAS},
        "exporta": f"log:UVREF.postos espera:3 {f.FICHA} clique:CHARACTER/EXPORT_BUTTON espera:2 foto:exportar clique:CHARACTER_EXPORT/DONE_BUTTON espera:2 foto:exportou tecla:Escape espera:1.5 "
                   f"{f.OPCOES} espera:2 clique:ESC_MENU/QUIT_GAME_BUTTON espera:2 clique:642,393 espera:5 {f.campanha('bg1')} {f.CRIAR} foto:lista clique:640,156 espera:0.8 foto:escolhido clique:CHARACTER_SELECT/IMPORT_BUTTON {f.APARENCIA} {f.JOGAR} espera:14 {f.FICHA} foto:ficha "
                   f"tecla:Escape espera:3 {GRAVA} foto:gravou saves:s1,1",
        "morre": "log:UVREF.salvo1[.] saves:s1,1 log:UVREF.salvo2[.] espera:2 saves:s2,1 log:UVREF.salvo3[.] espera:2 saves:s3,1 log:UVREF.fim foto:fim",
        "ordem": "log:UVREF.lidos log:UVREF.salvo[.] saves:s0,0 tecla:r espera:2 foto:primeiro clique:969,551 espera:1 foto:quarto",
    }


def menu_escuro(copia):
    """o ui.menu de antes do iwd2_ui, com o que o talentos.tph poe"""
    s = (copia / "iwd2_ui/backup/0/ui.menu").read_text(encoding="utf-8", errors="surrogateescape")
    i = s.index("name 'CHARACTER'")
    i = s.index("\n\tbutton", i) + 1
    s = s[:i] + it.ARQUIVOS["talentosbotao.menu"]() + s[i:] + it.escura()
    if "uvAparTick" in s:
        return s
    i = s.index("\n\tbutton", s.index("name 'LEFT_SIDEBAR'")) + 1
    return s[:i] + it.RELOGIO + s[i:]


def equipe(gam):
    """[(nome, {variavel: valor}, vida maxima)] na ordem dos retratos"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = []
    for z in range(o, o + 0x160 * n, 0x160):
        c, t = struct.unpack_from("<II", gam, z + 4)
        cre = gam[c:c + t]
        out.append((struct.unpack_from("<H", gam, z + 2)[0], gam[z + 0xC0:z + 0xE0].split(b"\0")[0].decode("utf-8", "replace"), {k: v for k, v in d.escolhas(cre).items() if k.startswith(("UVQ", "UVP")) and v}, struct.unpack_from("<H", cre, 0x26)[0]))
    return [x[1:] for x in sorted(out)]


def retrato(pasta, qual=0):
    """o que os talentos deixaram no 1o da equipe: efeitos {(operacao, valor, tipo, magia)}, poderes {magia: usos}, variaveis e a vida maxima de base"""
    x = ultima(pasta)
    if not x:
        return None
    gam = (x / "BALDUR.gam").read_bytes()
    o, = struct.unpack_from("<I", gam, 0x20)
    n, = struct.unpack_from("<I", gam, 0x24)
    o = next(o + 0x160 * i for i in range(n) if struct.unpack_from("<H", gam, o + 0x160 * i + 2)[0] == qual)
    c, t = struct.unpack_from("<II", gam, o + 4)
    cre = gam[c:c + t]
    eo, en = struct.unpack_from("<II", cre, 0x2C4)
    efs = sorted((struct.unpack_from("<I", cre, z + 8)[0], *struct.unpack_from("<ii", cre, z + 0x14), m) for z in range(eo, eo + 264 * en, 264)
                 for m in [cre[z + 0x8C:z + 0x94].split(b"\0")[0].decode("latin1").upper()] if m.startswith(("UVQ", "UVP")))
    return {"efeitos": efs, "poderes": d.poderes_de(cre), "variaveis": equipe(gam)[qual][1], "morto": bool(struct.unpack_from("<I", cre, 0x20)[0] & 0xFC0), "vida de base": struct.unpack_from("<H", cre, 0x26)[0]}


def onde_e_nivel(pasta):
    """(area do 1o da equipe, o maior nivel da ficha dele)"""
    gam = (ultima(pasta) / "BALDUR.gam").read_bytes()
    o, n = struct.unpack_from("<II", gam, 0x20)
    o = next(o + 0x160 * i for i in range(n) if struct.unpack_from("<H", gam, o + 0x160 * i + 2)[0] == 0)
    c, = struct.unpack_from("<I", gam, o + 4)
    return gam[o + 0x18:o + 0x20].split(b"\0")[0].decode("latin1").upper(), max(gam[c + 0x234:c + 0x237])


def vida_posta(r):
    return [(v, m) for op, v, _, m in r["efeitos"] if op == 18]


def julgar_tudo(destino):
    antes, depois, volta = (retrato(destino / x) for x in ("tudo/s0", "tudo/s1", "volta/s0"))
    if not antes or not depois:
        yield None, f"tudo: faltou save (antes {bool(antes)}, importado {bool(depois)})"
        return
    yield len(antes["variaveis"]) >= len(g.TALENTOS) + len(gp.PERICIAS), f"tudo: {len(antes['variaveis'])} escolhas na ficha antes de exportar"
    yield vida_posta(antes) == [(6, "UVQ69V2")], f"tudo: vida da Dureza 2 antes de exportar: {vida_posta(antes)}"
    for rotulo, outro in (("importar", depois), ("gravar e carregar", volta)):
        if outro is None:
            yield None, f"tudo: sem o save de {rotulo}"
            continue
        for k in ("efeitos", "poderes", "variaveis"):
            a, b = antes[k], outro[k]
            falta = [x for x in a if x not in b] if k == "efeitos" else {x: (n, b.get(x)) for x, n in a.items() if b.get(x) != n}
            sobra = [x for x in b if x not in a] if k == "efeitos" else {x: n for x, n in b.items() if x not in a}
            yield not falta and not sobra and len(a) == len(b), f"tudo, {rotulo}: {k} {len(a)} e {len(b)}" + (f"; faltou {str(falta)[:300]}; a mais {str(sobra)[:300]}" if falta or sobra else "")


def saves(pasta):
    return [x for x in Path(pasta).glob("0*") if (x / "BALDUR.gam").is_file()]


def ultima(pasta):
    """a gravacao mais nova da prova: a 2a rapida ganha "-2" no nome, e a pasta guarda todas"""
    return max((x for x in saves(pasta) if x.name.startswith("000000001")), key=lambda x: (len(x.name), x.name), default=None)


def novo(pasta):
    x = ultima(pasta)
    return equipe((x / "BALDUR.gam").read_bytes()) if x else None


def so_escolhas(variaveis):
    """sem a UVQ69V, que nao e escolha: e a marca de que o roteiro ja pos a vida da Dureza"""
    return {k: v for k, v in variaveis.items() if k != "UVQ69V"}


def julgar(destino, casos):
    for caso in casos:
        if caso == "tudo":
            yield from julgar_tudo(destino)
            continue
        if caso == "morre":
            rs = [retrato(destino / f"morre/s{i}", 1) for i in (1, 2, 3)]
            v = [r and (r["morto"], vida_posta(r)) for r in rs]
            yield (None if None in v else v[0] == v[2] == (False, [(3, "UVQ69V1")]) and v[1][0]), f"morre: (morto?, vida da Dureza) antes, morto e de volta: {v}"
            continue
        if caso == "velho":
            r = retrato(destino / "velho/s0")
            yield (None if r is None else vida_posta(r) == [(3, "UVQ69V1")]), f"velho: {r and vida_posta(r)}, esperado 3 pontos uma vez"
            continue
        eq = novo(destino / caso / ("s1" if caso == "exporta" else "s0"))
        if not eq:
            yield None, f"{caso}: sem save novo"
            continue
        if caso in AREAS:
            (area, nivel), vida = onde_e_nivel(destino / caso / "s0"), vida_posta(retrato(destino / caso / "s0"))
            yield area == AREAS[caso] and nivel > 1 and so_escolhas(eq[0][1]) == {"UVQ69": 1} and vida == [(3, "UVQ69V1")], f"{caso}: {area}, nivel {nivel}, {eq[0]}, vida da Dureza {vida}"
        elif caso == "escura":
            yield so_escolhas(eq[0][1]) == {"UVQ69": 1}, f"escura: {eq[0]}, esperado Dureza 1"
        elif caso == "exporta":
            vida = vida_posta(retrato(destino / "exporta/s1"))
            yield so_escolhas(eq[0][1]) == {"UVQ69": 1, "UVP04": 4} and vida == [(3, "UVQ69V1")], f"exporta: no jogo novo {eq[0]}, vida da Dureza {vida}, esperado Dureza 1, Diplomacia 4 e 3 pontos uma vez"
        else:
            yield [bool(x[1]) for x in eq] == [False, False, False, True, False, False] and eq[3][0] == "Abdel", f"ordem: {[x[:2] for x in eq]}, esperado so o Abdel, no 4o lugar"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--casos", default="escura,exporta,ordem")
    a.add_argument("--seis", type=Path, default=SEIS)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    copia, destino, casos = a.copia.resolve(), a.destino.resolve(), a.casos.split(",")
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.so_comparar:
        menu = next(x for x in (copia / "override").iterdir() if x.name.lower() == "ui.menu")
        original, ps = md.le(menu), passos()
        for caso in [y for x in casos for y in ((x, "volta") if x == "tudo" else (x,))]:
            base = a.seis if caso in ("ordem", "morre") else ultima(destino / "tudo/s1") if caso == "volta" else provar_boo.base_bg2(destino / "_base-bg2/000000007-Prova") if caso == "bg2" else p.BASE
            if base is None:
                print("  volta: nao ha o save do importado", flush=True)
                continue
            try:
                if caso == "escura":
                    menu.write_text(menu_escuro(copia), encoding="utf-8", errors="surrogateescape")
                for y in p.rodar(copia, destino, {caso: FASES[caso]}, {caso: ps[caso]}, base=base, juntos=1, extra=pc.AJUDA if caso in AREAS else "")[caso]:
                    print(f"  {caso}: {y}", flush=True)
            finally:
                md.devolve(menu, original)
    js = list(julgar(destino, casos))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
