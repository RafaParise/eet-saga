#!/usr/bin/env python3
"""provar_subraca.py - P36, numa COPIA com o componente 740 do univo_eet: a sub-raca escolhida na CRIACAO chega ao jogo com os poderes dela?

Para cada caso: cria o personagem pela tela (motor do provar_racas.py), escolhendo a sub-raca pelas funcoes dos botoes do 740, comeca o BG1 e le a ficha num save
feito depois da entrega: variavel SUBRACE, efeitos e poderes do pacote da sub-raca.
Uso: python3 ferramentas/provar_subraca.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~1,5 min)
Saida 0 = todos certos; 1 = algum sem sub-raca ou sem poder; 2 = algum sem save.
"""
import argparse
import concurrent.futures
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import comparar_personagem as c  # noqa: E402
import foto_jogo as f  # noqa: E402
import prova_rapida as rapida  # noqa: E402
import provar_equipe as q  # noqa: E402
import provar_racas as p  # noqa: E402
import provar_reforma as r  # noqa: E402

LADRAO = 4
# (nome, raca, classe, numero da sub-raca, pacote dela, poderes que tem de entrar)
CASOS = (("drow", p.ELFO, p.BARDO, 3, "SR_DROW", {"SRFFIRE", "UVDLUZ", "UVDESC"}), ("svirfneblin", p.GNOMO, LADRAO, 9, "SR_SVIRF", {"SRSVMIM", "SRSVINV", "SRSVBLR"}))
RACA = "createCharScreen:OnRaceSelectButtonClick(raca) uvFecha() return"
COM_SUB = """createCharScreen:OnRaceSelectButtonClick(raca)
    createSubraceTable(raca) getSubrace = 1
    for i, x in ipairs(sbSubraceData) do if x[3] == uvSub then currChargenSubrace = i uvLog('SUBRACA ' .. Infinity_FetchString(x[1])) end end
    uvSubPronto() uvLog('botao ' .. uvSubNome()) uvSubPronto() return"""


def lua():
    assert RACA in p.AJUDA
    base = p.lua()
    base = base[:base.index("uvP = {")].replace(RACA, COM_SUB)
    listas = "".join(f"if n == {i} then uvSub = {sub} uvP = {{ {{500, function() uvCria({i}, {raca}, {classe}, 0) end}}, {{800, function() uvLog('fim') end}}, {{9000, uvMundo}}, {{1000, uvSalva}} }} end\n"
                     for i, (_, raca, classe, sub, _, _) in enumerate(CASOS))
    base += """function uvMundo() if e:GetActiveEngine() ~= worldScreen then uvN = uvN - 1 end end
function uvSalva() """ + r.eval_("SaveGame(1)") + """ end
"""
    return base + "local n = Infinity_GetINIValue('Program Options', 'UVPARTE', 0)\n" + listas


def passos():
    return (f"{f.MENU} clique:390,315 espera:2 clique:390,315 espera:2.5 log:UVREF.(fim|PRESO) log:UVREF.(fim|PRESO) foto:criado clique:CHARGEN/APPEARANCE_BUTTON espera:2 clique:CHARACTER_PORTRAIT/DONE_BUTTON espera:2 clique:CHARACTER_COLOR/DONE_BUTTON espera:2 "
            f"clique:CHARGEN/NAME_BUTTON espera:2 texto:Prova espera:1 {f.JOGAR} "
            "tecla:Escape espera:12 saves:save,1 " + f"{f.FICHA} foto:ficha").split()


def julgar(cre, sub, pacote, poderes):
    """[o que falta] na ficha do save"""
    x = c.ler_cre(cre)
    var = 0
    eo, en = struct.unpack_from("<II", cre, 0x2C4)
    for i in range(en if cre[0x33] else 0):
        e = cre[eo + 264 * i:eo + 264 * (i + 1)]
        if struct.unpack_from("<I", e, 8)[0] == 187 and b"SUBRACE" in e.upper():
            var = struct.unpack_from("<i", e, 0x14)[0]
    falta = [] if var == sub else [f"variavel SUBRACE {var}, esperava {sub}"]
    if not any(rec == pacote for _, _, rec in x["efeitos"]):
        falta.append(f"nenhum efeito de {pacote}")
    ops = [op for op, _, _ in x["efeitos"]]
    if 177 in ops or (pacote == "SR_SVIRF" and 178 not in ops):
        falta.append("sem o bonus de acerto contra o tipo de criatura (componente 750)")
    return falta + [f"sem o poder {n}" for n in sorted(poderes) if n not in x["sabe"]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)

        def joga(i):
            rapida.jogar([sys.executable, str(Path(f.__file__)), str(a.copia), str(a.destino / CASOS[i][0]), "--sem-depuracao", f"--ini=UVPARTE={i}", *passos()], 280)
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {"name 'CHARGEN'": "uvTick()", "name 'LEFT_SIDEBAR'": "uvTick()"}).encode("utf-8"))
            with concurrent.futures.ThreadPoolExecutor(2) as fila:
                list(fila.map(joga, range(len(CASOS))))
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    from enxuga import trocados
    troca = trocados(a.copia)  # na zero a Invisibilidade do svirfneblin e a OHBWI212: o 2750 juntou a copia (01/01/2027)
    ruim = 0
    for nome, _, _, sub, pacote, poderes in CASOS:
        gams = q.lidos(a.destino / nome)
        if not gams:
            print(f"{nome}: SEM SAVE")
            ruim = 2
            continue
        falta = julgar(q.protagonista(gams[-1]), sub, pacote, {troca.get(n.lower(), n).upper() for n in poderes})
        ruim = ruim or int(bool(falta))
        print(f"{nome}: " + ("; ".join(falta) or "sub-raca e poderes no jogo"))
    return ruim


if __name__ == "__main__":
    sys.exit(main())
