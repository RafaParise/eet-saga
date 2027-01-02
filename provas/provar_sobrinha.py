#!/usr/bin/env python3
"""provar_sobrinha.py - P410, numa COPIA com o 2740: a cena do velho Luth com a Bodil, na sala dele (BG1001), depois da volta do Icewind Dale 1 (parise-linux, 01/01/2027)

Seis partidas com as fichas prontas, e em cada uma o protagonista fala DUAS vezes com o Luth: 'sexta' (ela e o Player6) e 'heroi' (ela e o Player1): a cena inteira e, na segunda vez, a
despedida de sempre; 'longe' (ela no outro canto da sala): igual; 'retomada' (jogo carregado
depois de ele olhar para ela, UVSOBR 1): ele fala com ela sem ninguem clicar; 'sem' (os cinco sem ela) e 'morta': a despedida nas duas. Cada caixa e cada resposta da tela e comparada com o tra/luth.tra, na ordem. Sem o Luth na copia, ele entra emprestado e sai no fim.
So nas fotos se ve (olhar cena.png e adeus.png das seis): o NOME de quem assina cada resposta, e se o Luth solta frase de preconceito depois da conversa.
Uso: ~/.cache/eet-vaga.sh python3 provar_sobrinha.py COPIA DESTINO [--so-comparar] [--so PARTIDA,...]      ~6 min
Saida 0 = todas certas; 1 = fala a mais, a menos ou fora de ordem; 2 = sem prova
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
TRA = {int(n): t for n, t in re.findall(r"@(\d+) = ~([^~]*)~", (AQUI / "univo_vidente/tra/luth.tra").read_text(encoding="utf-8"))}
CENA = [(385, None), (386, 387), (388, 389), (390, 391), (392, 393), (394, None), (395, 396), (397, None), (398, None)]  # (fala do Luth, resposta dela)
ADEUS = [(346, None)]
QUER = {"sexta": (CENA, ADEUS), "heroi": (CENA, ADEUS), "longe": (CENA, ADEUS), "retomada": (CENA[1:], ADEUS), "sem": (ADEUS, ADEUS), "morta": (ADEUS, ADEUS)}
LUGARES = (355, 438), (403, 465), (394, 514), (335, 554), (254, 588), (193, 545)
TELA = """
uvVez, uvTela = 0, ''
function uvCaixa()
  local t, n = Infinity_GetClockTicks(), #(worldPlayerDialogChoices or {})
  local x = string.gsub(tostring(worldNPCDialogText), '%s+', ' ')
  if x ~= uvTela then
    uvTela, uvVez, uvK = x, t, (uvK or 0) + 1
    uvLog('caixa ' .. uvK .. ' ' .. x .. ' => ' .. (n > 0 and string.gsub(tostring(worldPlayerDialogChoices[1].text), '%s+', ' ') or '-') .. (n > 1 and ' E MAIS ' .. (n - 1) or ''))
    uvLog('tela ' .. uvK .. '.')
  end
  if t - uvVez < 2500 then return '' end
  uvVez = t
  if n == 0 then worldScreen:StepDialog() else worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[1].marker) end
  return ''
end
"""


def limpa(x):
    """so as letras e a pontuacao: a tela acrescenta cor e numera a resposta"""
    return " ".join(re.sub(r"\^0x[0-9a-fA-F]{8}|\^-", "", x).split())


def bate(linha, par):
    """a caixa da tela e esta fala do Luth com esta resposta? <CHARNAME> vale qualquer nome"""
    fala, _, resposta = limpa(linha).partition(" => ")
    molde = lambda n: ".{1,40}".join(re.escape(z) for z in TRA[n].split("<CHARNAME>"))  # noqa: E731
    return bool(re.fullmatch(r"Luth Hornraven ?:? ?" + molde(par[0]), fala)) and (resposta == "-" if par[1] is None else bool(re.fullmatch(r"(?:\d+ ?[.:)] ?)?" + molde(par[1]), resposta)))


def julgar(linhas, partidas=tuple(QUER)):
    """{partida: linhas UVREF} -> ([texto], saida)"""
    out, saidas = [], []
    for p in partidas:
        x, vezes = linhas.get(p, []), ([], [])
        if "fim" not in x or not {"clique 1", "clique 2"} <= set(x):
            out.append(f"SEM PROVA {p}: a partida nao chegou ao fim")
            saidas.append(2)
            continue
        meio = x.index("clique 2")
        for i, z in enumerate(x):
            if (c := re.fullmatch(r"caixa \d+ (.*)", z)) and limpa(c[1]) != "=> -":  # o numero: o arreio tira linha repetida; a vazia e a tela entre duas conversas
                vezes[i > meio].append(c[1])
        erros = []
        for n, (tem, quer) in enumerate(zip(vezes, QUER[p]), 1):
            if len(tem) != len(quer):
                erros.append(f"na {n}a conversa vieram {len(tem)} caixas, e sao {len(quer)}")
            erros += [f"{n}a conversa, caixa {i}: {t[:110]!r} nao e a fala {q[0]}" for i, (t, q) in enumerate(zip(tem, quer), 1) if not bate(t, q)]
        vale = [z for z in x if z.startswith("UVSOBR ")]
        if vale != [f"UVSOBR {2 if len(QUER[p][0]) > 1 else 0}"]:
            erros.append(f"a marca da cena ficou {vale}")
        out += [f"ERRADA {p}: {e}" for e in erros] or [f"CERTA  {p}: {len(vezes[0])} caixa(s) na primeira conversa, {len(vezes[1])} na segunda"]
        saidas.append(int(bool(erros)))
    return out, max(saidas, default=2)


def fases(E, partida):
    """a ordem das coisas; quem volta do Vale ja tem estas marcas. A cena leva 9 caixas de uns 3 s, mais o Luth ir ate ela"""
    marcas = {"FC_GLOBAL_IWD_VARIABLE": 6, "UVTEMPO": 1, "UVVOLTOU1": 1, "UVVOLTOU2": 1, **({"UVSOBR": 1} if partida == "retomada" else {})}
    clique = lambda n, ms: (ms, f"uvLog('clique {n}') " + ("" if partida == "retomada" and n == 1 else "uvTela = '' " + E('ActionOverride(Player1,PlayerDialogue("fciwdelm"))')))  # noqa: E731
    # quem volta do Vale ja conversou com ele; recem-criado, ele puxa conversa com quem estiver a 10 passos. Por isso nasce no canto vazio e so depois, ja com a
    # conta de conversas, vai para o fogo: na mesma fase da criacao a ordem se perde, ele ainda nao existe (r2 e r4, 01/01/2027). Set_SavedLoc 0: o posto dele passa a ser ali.
    # O uvprec e o de quem nasceu antes do conserto da ficha; num save ele ja vem com o Luth, ANTES da limpeza do sobrinha.baf: por isso a marca dela volta a 0
    # (na r5 ele entrou depois, e a frase de preconceito apareceu nas fotos com o texto das caixas todo certo)
    velho = " ".join(E(f'ActionOverride("fciwdelm",{a})') for a in ("SetNumTimesTalkedTo(3)", 'ChangeAIScript("uvprec",GENERAL)', 'SetGlobal("UVSEMPREC","LOCALS",0)', "JumpToPoint([332.466])", 'SetGlobal("Set_SavedLoc","LOCALS",0)'))
    longa = 12000 if len(QUER[partida][0]) == 1 else 34000 if partida == "retomada" else 42000  # a retomada comeca antes do clique; na r6 o Hurgan chegou antes da despedida: por isso ele sai da sala logo na chegada
    return [(2500, E("EndCutSceneMode()") + " " + " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in marcas.items())), (4000, "uvLog('comeca')"),
            # chega como na volta do Vale (idtoeet1.bcs), junto ao fogo: pela porta, o Hurgan puxa conversa antes (r1, 01/01/2027)
            (9000, " ".join(E(f'ActionOverride(Player{i},LeaveAreaLUA("BG1001","",[{x}.{y}],0))') for i, (x, y) in enumerate(LUGARES, 1))),
            (3000, E('ActionOverride("fciwdelm",DestroySelf())') + " " + E('ActionOverride("hurgan",DestroySelf())') + " " + E('SetGlobal("FCIWDELM_SPAWN","BG1001",1)')),
            (3000, E('ActionOverride(Player1,CreateCreature("FCIWDELM",[720.300],0))')), (2500, velho),
            *([(1500, E("ActionOverride(Player6,JumpToPoint([720.300]))"))] if partida == "longe" else []),
            *([(4000, E("ActionOverride(Player6,Kill(Myself))"))] if partida == "morta" else []),
            clique(1, longa), (500, "uvLog('foto cena.')"), (2500, "uvLog('UVSOBR ' .. uvLe('UVSOBR'))"), clique(2, 12000), (1500, "uvLog('foto adeus.')"), (400, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--so", type=lambda x: tuple(x.split(",")), default=tuple(QUER))
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if set(o.so) - set(QUER):
        ap.error(f"partida desconhecida: {', '.join(set(o.so) - set(QUER))}")
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    sys.path[:0] = [str(AQUI), str(AQUI / "univo_vidente"), str(EET)]
    import instalar as m
    import prova_rapida as p
    import provar_monte_da_equipe as pe
    import provar_poderes_dos_seis as s
    if o.so_comparar:
        r = {c: re.findall(r"UVREF (.*)", f.read_text(errors="replace")) if (f := o.destino / c / "jogo.log").is_file() else [] for c in o.so}
    else:
        o.destino.mkdir(parents=True, exist_ok=True)
        seis = [pe.ficha(o.copia, n) for n in s.g.NUM]
        gente = {"sexta": seis, "heroi": [seis[5], *seis[:5]], "sem": seis[:5]}
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, m.na_copia(o.copia, Path(tmp) / "jogo"):
            bases = {}
            for c in o.so:
                bases[c] = Path(tmp) / c / "000000007-Prova"
                bases[c].mkdir(parents=True)
                for f in p.BASE.iterdir():
                    (bases[c] / f.name).write_bytes(s.mm.forte(pe.com_equipe(f.read_bytes(), gente.get(c, seis))) if f.name.lower() == "baldur.gam" else f.read_bytes())
            espera = lambda n: f"log:UVREF.{n}[.] " * 3  # cada uma vale 40 s e repetida soma  # noqa: E731
            passos = {c: (f"{espera('tela.3')}espera:1 foto:meio " if len(QUER[c][0]) > 1 else "") + f"{espera('foto.cena')}foto:cena {espera('foto.adeus')}foto:adeus {p.FIM}" for c in o.so}
            # protagonista mulher le o dialogf.tlk; o emprestimo so troca o dialog.tlk
            f = o.copia / "lang/pt_BR/dialogf.tlk"
            postos = {} if m.ja_tem(o.copia) or not f.exists() else {f: (o.copia / "lang/pt_BR/dialog.tlk").read_bytes()}
            r = p.rodar(o.copia, o.destino, {c: fases(s.E, c) for c in o.so}, passos, base=bases, juntos=1, extra=TELA, prazo=300, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvCaixa()"}, postos=postos)
        print(*(f"{c}: {z}" for c, x in r.items() for z in x if z.startswith(("ERRO", "nao veio"))), sep="\n")
    textos, saida = julgar(r, o.so)
    print(*textos, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
