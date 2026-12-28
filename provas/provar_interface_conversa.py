#!/usr/bin/env python3
"""provar_interface_conversa.py - o que deixa o jogo num estado em que a próxima CONVERSA leva a interface embora? numa CÓPIA, sem viajar (P82; pc-linux, 26/12/2026)

Na volta do Vale 1, a primeira conversa some com a interface: 4 de 4, logo depois ou 40 s depois, com ou sem o volta_do_vale.tph. Sem viagem, 0 de 2. Aqui cada ingrediente da viagem é aplicado
sozinho no herói, desfeito como a volta desfaz, e o Kivan sai da equipe e volta pela conversa. O primeiro ingrediente depois do qual a interface some é o culpado.
Uso: ~/.cache/eet-vaga.sh python3 provar_interface_conversa.py COPIA DESTINO --casos nada,leve,... [--so-comparar]     ~1 min + 35 s por caso
Saída 0 = nenhum caso leva a interface; 1 = um leva (diz qual); 2 = sem prova
"""
import argparse
import re
import sys
from pathlib import Path

import provar_ida_ao_vale as t

A = lambda *x: " ".join(t.r.eval_(f"ActionOverride(Player1,{a})") for a in x)  # noqa: E731
DESFAZ = ("SetCutSceneLite(FALSE)", "EndCutSceneMode()", "UnhideGUI()")  # o que o UVVOLTOU1 faz
INGREDIENTES = {
    "nada": (),
    "esconde-fala": (),  # a chegada ao Vale 1 (ID1006 e EHHROTHC): esconde, conversa com ela escondida, e só depois devolve
    "pausa": (),  # pausar e despausar, sem nada antes
    "esconde-pausa": (),  # como o esconde-fala, mas em vez da 2ª conversa só pausa e despausa: previsão do univo-core, lida no motor (dívida em CScreenWorld+0xb08)
    "desfaz": DESFAZ,  # só o desfazer, sem nada antes
    "leve": ("SetCutSceneLite(TRUE)", "Wait(2)", *DESFAZ),
    "esconde": ("HideGUI()", "Wait(2)", *DESFAZ),
    "esconde2": ("HideGUI()", "HideGUI()", "Wait(2)", *DESFAZ),
    "cena": ("StartCutSceneMode()", "Wait(2)", *DESFAZ),
    "cena-leve": ("StartCutSceneMode()", "SetCutSceneLite(TRUE)", "Wait(2)", *DESFAZ),
    "fim-e-leve": ("StartCutSceneMode()", "Wait(1)", "EndCutSceneMode()", "SetCutSceneLite(TRUE)", "Wait(2)", *DESFAZ),  # a ordem do IDTOEET
    "so-mostra": ("HideGUI()", "Wait(2)", "UnhideGUI()"),
}
SAI, CHAMA = t.RECRUTA[0], t.RECRUTA[2]
E = t.r.eval_
PAUSA = [(3000, "uvLog('pausa') worldScreen:TogglePauseGame(true)"), (6000, "uvLog('despausa') worldScreen:TogglePauseGame(true)"), (3000, "uvLog('pausou e ficou')")]
# a despedida do Kivan acontece com a interface escondida; quem devolve é outro da equipe, porque a conversa limpa a fila do herói
ESCONDE_FALA = " ".join(E(x) for x in ("ActionOverride(Player1,HideGUI())", 'ActionOverride("KIVAN",Wait(2))', 'ActionOverride("KIVAN",LeaveParty())', 'ActionOverride("UVT0",Wait(12))', 'ActionOverride("UVT0",UnhideGUI())'))


def fases(casos):
    base = [x for x in t.vi.fases(t.vi.ROTAS[False]) if x[1]]
    cap = t.r.eval_('SetGlobal("Chapter","GLOBAL",7)')  # sem o capítulo da rota o mago não aparece
    out = [(base[0][0], base[0][1].replace(cap, "")), base[1]]
    for c in casos:
        if c in ("esconde-fala", "esconde-pausa"):
            out += [(20000, f"uvLog('caso {c}.') " + ESCONDE_FALA), (8000, "uvLog('devolvida')")] + (PAUSA if c == "esconde-pausa" else []) + [CHAMA]
            continue
        if c == "pausa":
            out += [(3000, f"uvLog('caso {c}.')"), *PAUSA]
            continue
        out += [(6000, f"uvLog('caso {c}.') " + A(*INGREDIENTES[c])), SAI, (CHAMA[0], CHAMA[1])]
    return out + [(3000, "uvLog('fim')")]


def lua(casos):
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases(casos)) + "}\n"


def passos(casos):
    return (t.v.ABRE + " ".join(f"log:UVREF.caso.{c}[.] log:UVREF.caso.{c}[.] espera:14 foto:{c}" for c in casos) + " log:UVREF.fim log:UVREF.fim").split()


def culpado(log, casos):
    """(caso em que a interface parou de ser vista, ou None; casos jogados até o fim)"""
    feitos = re.findall(r"UVREF caso ([\w-]+)\.", log)
    if re.search(r"UVREF fim\b", log):
        return None, feitos
    return (feitos[-1] if feitos else None), feitos[:-1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(INGREDIENTES))
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    casos = a.casos.split(",")
    if not a.so_comparar:
        t.p.jogar(a, lua(casos), passos(casos), 4)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    c, feitos = culpado(log, casos)
    print("passaram:", ", ".join(feitos) or "nenhum", "| a interface sumiu em:", c or "nenhum")
    return 2 if not feitos and not c else int(bool(c))


if __name__ == "__main__":
    sys.exit(main())
