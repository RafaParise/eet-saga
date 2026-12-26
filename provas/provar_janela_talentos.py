#!/usr/bin/env python3
"""provar_janela_talentos.py - P89 e P90, numa COPIA com o componente 1360: a janela de talentos onde ela costuma quebrar (univo-core, 26/12/2026)

  escura   a mesma janela na interface de antes do Icewind Dale 2 (o ui.menu guardado pelo iwd2_ui, com o botao e a janela do talentos.tph). Marca Dureza na janela e le o save
  exporta  da Dureza e Diplomacia, exporta, comeca outro jogo com o personagem exportado e le o save novo
  ordem    equipe de seis (--seis SAVE): marca Dureza no 1o e troca o 1o com o 4o retrato ENQUANTO a escolha ainda esta na fila; no save so ele pode te-la, no lugar novo
Uso: python3 provar_janela_talentos.py COPIA DESTINO [--casos escura,exporta,ordem] [--seis SAVE] [--so-comparar]    ~1,5 min por caso
Saida 0 = certo; 1 = errado; 2 = falta prova. As fotos ficam no DESTINO, para olhar.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_talentos_dados as d

p, E, g = d.p, d.E, d.g
import foto_jogo as f  # noqa: E402
import gerar_pericias as gp  # noqa: E402
import iwd2_talentos as it  # noqa: E402

SEIS = Path.home() / ".cache/eet-p89-seis/000000007-Seis"
CALA = "uvEntra = function() return '' end"  # de volta ao menu, o gancho apertaria Carregar sozinho
# na lista de importar ha dois Abdel, o pronto do jogo e o exportado: o exportado (o primeiro que o motor da: ABDEL.CHR vem antes dos BG*.CHR; visto em jogo) vai para o alto
ACHA = ("function ui2EquipePrimeiro() local n for i, c in ipairs(character_select) do local z = '' for k, x in pairs(c) do z = z .. ' ' .. tostring(k) .. '=' .. string.sub(tostring(x), 1, 24) end "
        "if string.sub(c.name, 1, 5) == 'Abdel' then n = n or i uvLog('heroi ' .. i .. z) end end if n then table.insert(character_select, 1, table.remove(character_select, n)) end end")
SALVA = [(3000, E("SaveGame(1)")), (1500, "uvLog('salvo.')"), (400, "uvLog('fim')")]
# marca Dureza pelo Lua da propria janela: o alvo da prova e a entrega; o clique ja esta provado na outra interface
MARCA = "for l, i in ipairs(uvTalVistos) do if uvTal[i].n == 69 then uvTalClica(l, 2) end end"
FASES = {
    "escura": [(9000, "uvLog('pronto')"), (400, "local a = uvTalAbre function uvTalAbre() a() " + MARCA + " uvLog('aberta') end"), (9000, "uvLog('armado')"), *SALVA],
    "exporta": [(1500, E(f'ActionOverride(Player1,ApplySpellRES("{g.nome(69, 1)}",Myself))')), (1500, E(f'ActionOverride(Player1,ApplySpellRES("{gp.nome(4, 4)}",Myself))')), (3000, "uvLog('postos')"), (300, CALA + " " + ACHA)],
    "ordem": [(9000, "uvLog('lidos')"),
              # a troca acontece no instante em que a escolha entra na fila, antes de qualquer entrega
              (400, "local a = uvAparEntrega function uvAparEntrega(...) a(...) uvLog('naFila ' .. #uvFila) worldScreen:SwapPortraits(3, 0) uvLog('trocou') end"),
              (400, "Infinity_UpdateLuaStats() currentID = nil for id_, c in pairs(characters) do if type(c) == 'table' and c.name == 'Abdel' then currentID = id_ end end uvLog('quem ' .. tostring(currentID)) uvTalAbre() " + MARCA + " uvTalPronto()"),
              (12000, "uvLog('entregue')"), *SALVA],
}


def passos():
    return {
        "escura": f"log:UVREF.armado {f.FICHA} foto:ficha clique:CHARACTER/uvTalBotao espera:1.5 foto:janela clique:UV_TALENTOS/DONE_BUTTON espera:1 tecla:Escape espera:1 log:UVREF.salvo[.] saves:s0,0 {f.FICHA} foto:depois",
        "exporta": f"log:UVREF.postos espera:3 {f.FICHA} clique:CHARACTER/EXPORT_BUTTON espera:2 foto:exportar clique:CHARACTER_EXPORT/DONE_BUTTON espera:2 foto:exportou tecla:Escape espera:1.5 "
                   f"{f.OPCOES} espera:2 clique:ESC_MENU/QUIT_GAME_BUTTON espera:2 clique:642,393 espera:5 {f.campanha('bg1')} {f.CRIAR} foto:lista clique:640,156 espera:0.8 foto:escolhido clique:CHARACTER_SELECT/IMPORT_BUTTON {f.APARENCIA} {f.JOGAR} espera:14 {f.FICHA} foto:ficha "
                   "tecla:Escape espera:3 clique:1198,554 espera:5 foto:gravou saves:s1,1",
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


def saves(pasta):
    return [x for x in Path(pasta).glob("0*") if (x / "BALDUR.gam").is_file()]


def novo(pasta):
    xs = [x for x in saves(pasta) if x.name.startswith("000000001")]
    return equipe((xs[0] / "BALDUR.gam").read_bytes()) if xs else None


def julgar(destino, casos):
    for caso in casos:
        eq = novo(destino / caso / ("s1" if caso == "exporta" else "s0"))
        if not eq:
            yield None, f"{caso}: sem save novo"
            continue
        if caso == "escura":
            yield eq[0][1] == {"UVQ69": 1}, f"escura: {eq[0]}, esperado Dureza 1"
        elif caso == "exporta":
            yield eq[0][1] == {"UVQ69": 1, "UVP04": 4}, f"exporta: no jogo novo {eq[0]}, esperado Dureza 1 e Diplomacia 4"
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
        original, ps = menu.read_bytes(), passos()
        for caso in casos:
            try:
                if caso == "escura":
                    menu.write_text(menu_escuro(copia), encoding="utf-8", errors="surrogateescape")
                for y in p.rodar(copia, destino, {caso: FASES[caso]}, {caso: ps[caso]}, base=a.seis if caso == "ordem" else p.BASE, juntos=1)[caso]:
                    print(f"  {caso}: {y}", flush=True)
            finally:
                menu.write_bytes(original)
    js = list(julgar(destino, casos))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRADO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
