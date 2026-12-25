#!/usr/bin/env python3
"""Gera mods/univo_eet/lib/espera.d (componente 620: quem se despede para sempre passa a esperar na estalagem).

So troca a acao EscapeArea() das falas da tabela; nenhum texto muda. Triagem: docs/NINGUEM-VAI-EMBORA.md.
Uso: gerar_espera.py [--aplicar]            escreve o .d (sem --aplicar, so mostra)
     gerar_espera.py --inicial [--aplicar]     o mesmo para a conversa INICIAL (P151, componente 1010: espera_inicial.d); o veredito e do univo-core
                         (entregas-eet/MISSAO-NO-LUGAR.md): quem tem missao no lugar fica ate ela acabar e, recusado, vai para a estalagem em vez de sumir
     gerar_espera.py --conferir PASTA_COM_D [--depois]   confere a tabela nos .d decompilados do jogo (antes ou depois de instalar)
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import saidas_da_equipe as s

SAIDA = Path(__file__).parent.parent / "mods/univo_eet/lib/espera.d"
# pessoa: (area, x, y, {dialogo: falas}). BG1 = Estalagem do Braco Amigo, terreo; BG2 = Coroa de Cobre (posicoes_livres.py).
TABELA = {
    "Ajantis": ("BG2301", 0, 0, {"AJANTJ": [7]}),
    "Coran": ("BG2301", 0, 0, {"CORANJ": [5], "CORANZ": [0]}),
    "Edwin (BG1)": ("BG2301", 0, 0, {"EDWINJ": [231, 235], "EDWINZ": [0]}),
    "Eldoth": ("BG2301", 0, 0, {"ELDOTJ": [1, 6, 9], "ELDOTZ": [0]}),
    "Kagain": ("BG2301", 0, 0, {"KAGAIJ": [5], "KAGAIZ": [0]}),
    "Kivan": ("BG2301", 0, 0, {"KIVANJ": [5], "KIVANZ": [0]}),
    "Safana": ("BG2301", 0, 0, {"SAFANJ": [3, 5], "SAFANZ": [0]}),
    "Yeslick": ("BG2301", 0, 0, {"YESLIJ": [3]}),
    "Alora": ("BG2301", 0, 0, {"ALORAZ": [0]}),
    "Branwen": ("BG2301", 0, 0, {"BRANWZ": [0]}),
    "Dynaheir": ("BG2301", 0, 0, {"DYNAHE": [28], "DYNAHZ": [0]}),
    "Faldorn": ("BG2301", 0, 0, {"FALDOZ": [0]}),
    "Garrick": ("BG2301", 0, 0, {"GARRIZ": [0]}),
    "Imoen (BG1)": ("BG2301", 0, 0, {"IMOENZ": [0]}),
    "Jaheira (BG1)": ("BG2301", 0, 0, {"JAHEIZ": [0]}),
    "Khalid": ("BG2301", 0, 0, {"KHALIZ": [0]}),
    "Minsc (BG1)": ("BG2301", 0, 0, {"MINSCJ": [287], "MINSCZ": [0]}),
    "Montaron": ("BG2301", 0, 0, {"MONTAJ": [4, 6], "MONTAZ": [0]}),
    "Neera (BG1)": ("BG2301", 0, 0, {"NEERAZ": [0]}),
    "Quayle": ("BG2301", 0, 0, {"QUAYLZ": [0]}),
    "Rasaad (BG1)": ("BG2301", 0, 0, {"RASAADZ": [0]}),
    "Shar-Teel": ("BG2301", 0, 0, {"SHARTZ": [0]}),
    "Skie": ("BG2301", 0, 0, {"SKIEZ": [0]}),
    "Tiax": ("BG2301", 0, 0, {"TIAXZ": [0, 1]}),
    "Viconia (BG1)": ("BG2301", 0, 0, {"VICONZ": [0]}),
    "Xan": ("BG2301", 0, 0, {"XANZ": [0]}),
    "Xzar": ("BG2301", 0, 0, {"XZARZ": [0]}),
    "Aerie": ("AR0406", 1480, 1914, {"AERIEJ": [271], "BAERIE": [235, 291, 382]}),
    "Anomen": ("AR0406", 1416, 1914, {"ANOMENJ": [27, 31, 33, 34, 256, 325, 329, 335, 392], "BANOMEN": [399, 471, 602, 603]}),
    "Haer'Dalis": ("AR0406", 1480, 1866, {"BHAERDA": [120]}),
    "Viconia": ("AR0406", 1480, 1962, {"VICONIJ": [329, 468, 473, 475, 495], "BVICONI": [369, 476, 500, 501, 506, 516]}),
    "Cernd": ("AR0406", 1544, 1914, {"CERNDJ": [111]}),
    "Dorn": ("AR0406", 1416, 1866, {"DORNJ": [98, 339, 344]}),
    "Edwin (BG2)": ("AR0406", 1416, 1962, {"EDWINJ": [43]}),
    "Jaheira": ("AR0406", 1544, 1866, {"JAHEIRAJ": [592, 598]}),
    "Keldorn": ("AR0406", 1464, 2010, {"KELDORJ": [108, 155, 308]}),
    "Korgan": ("AR0406", 1608, 1902, {"KORGANJ": [5, 192, 194, 196, 206]}),
    "Mazzy": ("AR0406", 1352, 1938, {"MAZZYJ": [150, 223]}),
    "Nalia": ("AR0406", 1528, 1818, {"NALIAJ": [192, 193, 197, 280]}),
    "Neera": ("AR0406", 1400, 2010, {"NEERAJ": [324, 344]}),
    "Rasaad": ("AR0406", 1608, 1854, {"RASAADJ": [26, 231, 232, 234, 530, 737, 739, 752, 781, 782, 783, 784, 796, 893]}),
    "Valygar": ("AR0406", 1336, 1986, {"VALYGARJ": [62, 116]}),
}
# posicoes do terreo do Braco Amigo, na ordem da tabela (posicoes_livres.py bg2301=8)
BRACO = [(1224, 630), (1272, 666), (1288, 618), (1176, 594), (1240, 582), (1144, 690), (1336, 654), (1192, 726), (1320, 702),
         (1192, 546), (1080, 642), (1128, 558), (1128, 738), (1384, 714), (1144, 510), (1064, 738), (1080, 522), (1288, 798),
         (1000, 582), (1000, 714), (1032, 486), (952, 546), (920, 642), (952, 750), (984, 438), (856, 618), (888, 762)]
# quem sai junto com quem fala: cada um vai para o proprio lugar
PAR = {"MONTAJ": "Xzar", "MONTAZ": "Xzar", "XZARZ": "Montaron", "DYNAHE": "Minsc (BG1)", "DYNAHZ": "Minsc (BG1)", "MINSCJ:287": "Dynaheir",
       "MINSCZ": "Dynaheir", "JAHEIZ": "Khalid", "KHALIZ": "Jaheira (BG1)", "ELDOTJ:9": "Skie", "ELDOTZ": "Skie", "SKIEZ": "Eldoth",
       "BAERIE:291": "Haer'Dalis", "BANOMEN:603": "Anomen"}
# fecha o LACO (lacos_da_espera.py): sem isto, a conversa de despedida abre de novo assim que a pessoa volta.
# Prazo vencido: mil dias, porque um prazo curto venceria enquanto ela espera. Conversa de romance: conta mais uma, como o jogo faz.
CONTA = 'IncrementGlobal("LoveTalk","LOCALS",1)'
FECHA = {**{f"BAERIE:{e}": CONTA for e in (235, 382)}, **{f"BANOMEN:{e}": CONTA for e in (399, 471)}, "BHAERDA:120": CONTA,
         **{f"BVICONI:{e}": CONTA for e in (369, 476, 500, 501, 506, 516)},
         "BAERIE:291": f'ActionOverride("HaerDalis",{CONTA})',
         "ANOMENJ:325": 'SetGlobal("OHD_sexreactions","GLOBAL",2)',
         **{k: f'SetGlobalTimer("{v}","GLOBAL",7200000)' for k, v in {
             "KIVANJ:5": "Kivan", "ELDOTJ:6": "RescueSkie", "SAFANJ:3": "SafanaBook", "MONTAJ:6": "Montaron",
             "KORGANJ:192": "KorganBook", "KORGANJ:194": "KorganBook", "KORGANJ:196": "KorganBook"}.items()}}
# lacos aceitos: a Nalia so diz isso na sala do trono da fortaleza (AR1304, nalia.bcs); fora de la ela fica;
# o Minsc sai na primeira conversa da Dynaheir, que nao se repete: na estalagem ela ja usa o dialogo de volta
LACO_ACEITO = {"NALIAJ:192", "MINSCJ:287"}


# ---- P151: a conversa inicial. Estados em que a pessoa, com a missao acabada e recusada, sumia do jogo
INICIAL = {"DYNAHE": ("Dynaheir", [4, 23]), "XAN": ("Xan", [3, 4, 6]), "YESLIC": ("Yeslick", [2]), "VICONI_": ("Viconia (BG1)", [2, 7, 8]), "SHARTE": ("Shar-Teel", [6, 7]),
           "GARRIC": ("Garrick", [3, 6, 7, 12]), "ALORA": ("Alora", [2, 5, 8]), "NEERA_": ("Neera (BG1)", [15]), "HAERDA": ("Haer'Dalis", [222]), "EDWIN": ("Edwin (BG2)", [73]),
           "JAHEIRA": ("Jaheira", [28, 29, 31, 37]), "JAN": ("Jan", [20]), "MAZZY": ("Mazzy", [52]), "WILSON": ("Wilson", [16])}
# ja mora na estalagem (componentes 400 e 1000): recusado, fica onde esta, com a conversa de quem espera
RESIDENTES = {"AJANTI": [3, 8], "MINSC": [9], "EDWIN_": [5, 6, 7, 12, 23, 29, 30], "CORAN": [17], "ELDOTH": [9]}
SO_INICIAL = {"Jan": ("AR0406", 1336, 1830), "Wilson": ("AR0406", 1592, 1806)}  # posicoes_livres.py, longe das da TABELA


def lugares():
    livres = iter(BRACO)
    for quem, (area, x, y, falas) in TABELA.items():
        if area == "BG2301":
            x, y = next(livres)
        yield quem, area, x, y, falas


def acao(area, x, y):
    return (f'SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) '
            f'EscapeAreaMove("{area}",{x},{y},S)')


def acao_par(nome, area, x, y):
    """a mesma acao, mandada a outra pessoa: um ActionOverride por acao"""
    return " ".join(f"ActionOverride({nome},{a})" for a in acao(area, x, y).split(" "))


def par(dlg, e):
    return PAR.get(f"{dlg}:{e}") or PAR.get(dlg)


def espera_aqui():
    return acao("", 0, 0).split(" EscapeAreaMove")[0]


def gerar_inicial():
    onde = {**{q: (a, x, y) for q, a, x, y, _ in lugares()}, **SO_INICIAL}
    l = ["// GERADO por ferramentas/gerar_espera.py --inicial: nao editar. Nenhuma fala muda."]
    sai = lambda d, es: f"REPLACE_TRANS_ACTION ~{d}~ BEGIN {' '.join(map(str, es))} END BEGIN END"  # noqa: E731
    for d, (quem, es) in INICIAL.items():
        l += [f"\n// {quem}", f"{sai(d, es)} ~\\([^,]\\)EscapeArea()~ ~\\1{acao(*onde[quem])}~", f"{sai(d, es)} ~^EscapeArea()~ ~{acao(*onde[quem])}~"]
        if d == "DYNAHE":
            l.append(f'{sai(d, es)} ~ActionOverride(\\("Minsc"\\),EscapeArea())~ ~{acao_par(chr(92) + "1", *onde["Minsc (BG1)"])}~')
    l.append("\n// moram na estalagem: ficam")
    for d, es in RESIDENTES.items():
        l += [f"{sai(d, es)} ~\\([^,]\\)EscapeArea()~ ~\\1{espera_aqui()}~", f"{sai(d, es)} ~^EscapeArea()~ ~{espera_aqui()}~"]
    # a Branwen nao some: ficava sozinha na feira para sempre. Livre da pedra e recusada, vai
    l.append(f'\n// Branwen\nREPLACE_TRANS_ACTION ~BRANWE~ BEGIN 1 END BEGIN END ~AddJournalEntry(226889,INFO)~ ~AddJournalEntry(226889,INFO) {acao(*onde["Branwen"])}~')
    return "\n".join(l) + "\n"


def gerar_roteiro():
    """BG2700 (a estrada): passado o capitulo 2 o jogo APAGAVA Xzar e Montaron de quem nunca os levou"""
    onde = {q: (a, x, y) for q, a, x, y, _ in lugares()}
    l = ["// GERADO por ferramentas/gerar_espera.py --inicial: nao editar.", "COPY_EXISTING ~bg2700.bcs~ ~override~", "  DECOMPILE_AND_PATCH BEGIN"]
    for q in ("Montaron", "Xzar"):
        a, x, y = onde[q]
        nova = " ".join(f'ActionOverride("{q}",{z})' for z in (*espera_aqui().split(" "), f'MoveBetweenAreas("{a}",[{x}.{y}],S)'))
        l += [f'    REPLACE_TEXTUALLY ~ActionOverride("{q}",DestroySelf())~ ~{nova}~']
    return "\n".join([*l, "  END", "BUT_ONLY"]) + "\n"


def conferir_inicial(pasta):
    """depois de instalar: nenhum dos estados perde a pessoa, e cada um vai para o seu lugar"""
    onde, erros = {**{q: (a, x, y) for q, a, x, y, _ in lugares()}, **SO_INICIAL}, []
    arq = {p.name.upper(): p.read_text(encoding="utf-8", errors="replace") for p in Path(pasta).iterdir()}
    junta = lambda t: re.sub(r"\s*\n\s*", " ", t)  # noqa: E731
    for d, es, quer in [(d, es, acao(*onde[q])) for d, (q, es) in INICIAL.items()] + [(d, es, espera_aqui()) for d, es in RESIDENTES.items()] + [("BRANWE", [1], acao(*onde["Branwen"]))]:
        for e in es:
            m = re.search(rf"THEN BEGIN {e}\b.*?\nEND\n", arq.get(f"{d}.D", ""), re.S)
            t = junta(m[0]) if m else ""
            if quer not in t or "EscapeArea()" in t:
                erros.append(f"{d}:{e} " + ("ainda some" if "EscapeArea()" in t else "sem a espera"))
    t = junta(arq.get("BG2700.BAF", ""))
    erros += [f"BG2700 ainda apaga {q}" for q in ("Xzar", "Montaron") if f'"{q}",DestroySelf()' in t or f'"{q}",MoveBetweenAreas("BG2301"' not in t]
    return erros


def gerar():
    # [^,] poupa o ActionOverride("Terl",EscapeArea()): so muda a saida de quem fala
    l = ["// GERADO por ferramentas/gerar_espera.py: nao editar. A fala nao muda; quem se despedia para sempre espera na estalagem."]
    onde = {q: (a, x, y) for q, a, x, y, _ in lugares()}
    for quem, area, x, y, falas in lugares():
        l.append(f"\n// {quem}")
        for dlg, est in falas.items():
            grupos = {}
            for e in est:
                grupos.setdefault((FECHA.get(f"{dlg}:{e}", ""), par(dlg, e)), []).append(str(e))
            for (fecha, p), es in grupos.items():
                troca = f"REPLACE_TRANS_ACTION ~{dlg}~ BEGIN {' '.join(es)} END BEGIN END"
                l.append(f"{troca} ~\\([^,]\\)EscapeArea()~ ~\\1{(fecha + ' ').lstrip()}{acao(area, x, y)}~")
                if p:
                    l.append(f'{troca} ~ActionOverride(\\("[^"]+"\\),EscapeArea())~ ~{acao_par(chr(92) + "1", *onde[p])}~')
    return "\n".join(l) + "\n"


def conferir(pasta, depois=False):
    """Toda fala da tabela tem saida; antes: EscapeArea(); depois: nenhuma, e cada um (e o par) no lugar certo, sem laco."""
    erros, lidos = [], {}
    onde = {q: (a, x, y) for q, a, x, y, _ in lugares()}
    for quem, area, x, y, falas in lugares():
        for dlg, est in falas.items():
            if dlg not in lidos:
                f = next((p for p in Path(pasta).iterdir() if p.name.upper() == dlg + ".D"), None)
                lidos[dlg] = list(s.ler(f.read_text(encoding="utf-8", errors="replace"), dlg)) if f else []
            for e in est:
                r = [t for t in lidos[dlg] if t["estado"] == str(e)]
                sai = [t for t in r if t["classe"] == ("volta" if depois else "vai-embora")]
                p = par(dlg, e)
                if not sai:
                    erros.append(f"{quem} {dlg}:{e} sem a saida esperada")
                for t in sai:
                    ac = t["acoes"]
                    # sem par na tabela, so preocupa quem SAI da equipe junto (o Terl, na cena do Anomen, e de fora)
                    outro = re.search(r'ActionOverride\(("[^"]+"),\s*(?:LeaveParty' + ("|EscapeArea" if p else "") + ")", ac, re.I)
                    if bool(outro) != bool(p):
                        erros.append(f"{quem} {dlg}:{e} " + ("leva outra pessoa junto" if outro else f"nao leva {p}"))
                    if not depois:
                        continue
                    if re.search(r"EscapeArea\(\)" if p else r"(?<!,)EscapeArea\(\)", ac) or (acao(area, x, y) not in ac and p != quem):
                        erros.append(f"{quem} {dlg}:{e} nao foi para {area}")
                    if p and outro and acao_par(outro[1], *onde[p]) not in ac:
                        erros.append(f"{quem} {dlg}:{e}: {p} nao foi para o lugar")
                    if FECHA.get(f"{dlg}:{e}", "") not in ac:
                        erros.append(f"{quem} {dlg}:{e} sem a acao que fecha o laco")
    if depois:
        import lacos_da_espera as laco
        todas = [(d, str(e)) for *_, f in TABELA.values() for d, v in f.items() for e in v if d in lidos and lidos[d]]
        erros += [f"laco em {k}" for k in laco.conferir(laco.Dialogos(pasta), todas)[0] if k not in LACO_ACEITO]
    return erros


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--aplicar", action="store_true"); a.add_argument("--conferir"); a.add_argument("--depois", action="store_true")
    a.add_argument("--inicial", action="store_true")
    a = a.parse_args(argv)
    if a.inicial and a.conferir:
        e = conferir_inicial(a.conferir)
        print("\n".join(e) or f"PASS: {sum(len(x[1]) for x in INICIAL.values()) + sum(map(len, RESIDENTES.values())) + 1} recusas de {len(INICIAL) + len(RESIDENTES) + 1} pessoas, e o roteiro da estrada")
        return int(bool(e))
    if a.inicial:
        for n, t in (("espera_inicial.d", gerar_inicial()), ("espera_inicial.tpa", gerar_roteiro())):
            (SAIDA.with_name(n).write_text(t, encoding="ascii"), print("escrito", n)) if a.aplicar else print(t)
        return 0
    if a.conferir:
        e = conferir(a.conferir, a.depois)
        n = sum(len(v) for *_, f in TABELA.values() for v in f.values())
        print("\n".join(e) or f"PASS: {n} falas de {len(TABELA)} pessoas conferidas"); return 1 if e else 0
    if a.aplicar:
        SAIDA.write_text(gerar(), encoding="ascii"); print("escrito", SAIDA)
    else:
        print(gerar())
    return 0


if __name__ == "__main__":
    sys.exit(main())
