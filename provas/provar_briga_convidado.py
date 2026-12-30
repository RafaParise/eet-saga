#!/usr/bin/env python3
"""provar_briga_convidado.py - numa COPIA com o 1650 e 6 na equipe: a briga entre companheiros quando um deles, ou os dois, e CONVIDADO (telemetria, 28/12/2026).

Item 2 do DUET-RECRUTAMENTO-SEM-PROVA. As brigas de convivencia nao existem nesta montagem (cdtweaks 3123, "NPCs Don't Fight"); sobram as de missao, e aqui estao duas,
com as acoes DE VERDADE lidas do dialogo da copia (so a porta de entrada e nossa, para nao jogar a missao inteira):
  boo      EDWINJ 221: o Edwin, na vaga, provoca o Minsc, CONVIDADO: ele sai, vira inimigo e ataca o protagonista
  drow     VALYGARJ 69: o Valygar e a Viconia, OS DOIS convidados, saem e se atacam
Cobra: quem briga sai da lista de convidados e nao fica aliado de familiar (seria inimigo e da equipe ao mesmo tempo); quem nao tem nada com isso continua; os seis continuam os mesmos;
e a tela "quem sai?" abre e fecha depois das brigas.
Uso: ~/.cache/eet-vaga.sh python3 provar_briga_convidado.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~3 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = falta prova. OLHAR AS FOTOS (boo, drow, tela).
"""
import argparse
import os
import re
import sys
from pathlib import Path

import provar_risco  # noqa: F401  poe a pasta de ferramentas da EET no caminho

import convidados  # noqa: E402
import provar_saida_convidado as sc  # noqa: E402
import provar_saidas as sd  # noqa: E402

p, r, v = sc.p, sc.r, sc.v
QUEM = {"EDWIN": "edwin", "MINSC": sc.d.DOIS["MINSC"], "VICONIA": "viconi8", "VALYGAR": "valyg8"}
BRIGAS = {"boo": ("EDWIN", "edwinj", 221), "drow": ("VALYGAR", "valygarj", 69)}
LISTAS = (("dois", "MINSC VICONIA"), ("boo", "VICONIA"), ("tres", "VALYGAR VICONIA"), ("drow", ""))
PARADAS = ("antes", "boo", "fim")
FAMILIAR, INIMIGO = 3, 255


def fases():
    """[(nome, ms de folga DEPOIS, so no mundo?, Lua)]"""
    ev = r.eval_

    def em(q, *acoes):
        return " ".join(ev(f'ActionOverride("{q}",{a})') for a in acoes)

    def cria(q, i):
        # cada um nasce CALADO e so na vez dele: o Valygar, criado com os outros, puxou conversa, tomou a vaga do Edwin e a tela "quem sai?" parou tudo (28/12)
        return (f"cria-{q}", 2500, True, f"C:CreateCreature('{QUEM[q]}') " + em(q, "ClearActions(Myself)", "SetNumTimesTalkedTo(1)", 'ChangeAIScript("",DEFAULT)', f"JumpToPoint([{1000 + 60 * i}.740])"))

    def entra(q):
        return (f"entra-{q}", 4000, True, em(q, "ClearActions(Myself)", "SetNumTimesTalkedTo(1)", "JoinParty()"))
    leva, salva = (3000, False, "uvConvConvida()"), p.OLHA + ev("SaveGame(1)")

    def briga(nome):
        return [(f"fala-{nome}", 3500, True, "uvFalou = false " + em(BRIGAS[nome][0], f'StartDialogOverride("UVBRG{list(BRIGAS).index(nome)}",Player1)')),
                (f"responde-{nome}", 6000, False, "uvLog(uvFalou and 'disse " + nome + "' or 'ERRO sem fala " + nome + "')"),
                (f"lista-{nome}", 1000, True, f"uvQuem('{nome}')")]
    # o protagonista da partida-base tem 12 de vida: o Minsc o matou, e a tela de fim de jogo parou a prova (28/12)
    # Player1 vai SEM aspas: entre aspas e nome de roteiro, ninguem se chama assim, e o item nao chegou
    protege = [("da", 1500, True, ev('ActionOverride(Player1,GiveItemCreate("MINHP1",Myself,1,0,0))')), ("veste", 1500, True, ev('ActionOverride(Player1,XEquipItem("MINHP1",Myself,SLOT_RING_LEFT,EQUIP))'))]
    return [*protege, ("vaga", 9000, True, ev('ActionOverride("UVT0",LeaveParty())')), cria("EDWIN", 0), entra("EDWIN"),
            cria("MINSC", 1), entra("MINSC"), ("leva-1", *leva), cria("VICONIA", 2), entra("VICONIA"), ("leva-2", *leva), ("dois", 500, True, "uvQuem('dois')"), ("antes", 5000, True, salva),
            *briga("boo"), ("boo-salva", 5000, True, salva), ("fim-do-minsc", 4000, True, ev('Kill("MINSC")')),
            cria("VALYGAR", 3), entra("VALYGAR"), ("leva-3", *leva), ("tres", 500, True, "uvQuem('tres')"), *briga("drow"),
            ("fim-salva", 5000, True, salva), ("abre", 2500, True, "e:SelectEngine(characterScreen)"), ("tela", 4000, False, "characterScreen:OnReformPartyButtonClick()"),
            ("fecha", 5000, False, "worldScreen:OnPickPartyDoneButtonClick()"), ("mundo", 2000, True, "uvLog('voltou ao mundo')"), ("fim", 1000, False, "uvLog('fim')")]


def lua():
    # quem responde e o uvFala do MOTOR, chamado pela tela da conversa, antes de qualquer fase nossa: aqui so se anota que ela abriu
    anota = "local uvAntes = uvFala\nfunction uvFala() uvFalou = true return uvAntes() end\n"
    return r.MOTOR + anota + sc.TIRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for _n, ms, mundo, x in fases()) + "}\n"


def passos():
    n = {nome: i for i, (nome, *_) in enumerate(fases(), 1)}

    def fase(nome):
        return f"log:UVREF.fase.{n[nome]}[.] "
    return (v.ABRE + fase("vaga") + fase("entra-VICONIA") + fase("antes") + "espera:3 saves:antes,1 " + fase("responde-boo") + "espera:2 foto:boo " + fase("boo-salva") + "espera:3 saves:boo,2 "
            + fase("tres") + fase("responde-drow") + "espera:2 foto:drow " + fase("fim-salva") + "espera:3 saves:fim,3 " + fase("tela") + "espera:2 foto:tela " + fase("fim")).split()


def comparar(s, log):
    """s = {parada: {'equipe': nomes, 'daqui': {nome: {'ea'}}}}; devolve o que esta errado"""
    ruim = []
    for rotulo, deve in LISTAS:
        m = re.search(rf"UVREF estado {rotulo} (.*)", log)  # pelo NOME: o retrato de quem e do BG2 comeca com N (NVICONM)
        achado = sorted(x.upper() for x in re.findall(r" nome ([^\]]+)\]", m[1])) if m else None
        if achado != sorted(deve.split()):
            ruim.append(f"convidados em '{rotulo}': deviam ser {deve or 'ninguem'}, sao {achado}")
    for x in PARADAS[1:]:
        if set(s[x]["equipe"]) != set(s["antes"]["equipe"]):
            ruim.append(f"{x}: a equipe mudou de {sorted(s['antes']['equipe'])} para {sorted(s[x]['equipe'])}")
    ea = lambda x, q: s[x]["daqui"].get(q, {}).get("ea")  # noqa: E731
    if ea("boo", "MINSC") != INIMIGO:
        ruim.append(f"o Minsc devia estar inimigo depois da briga: {ea('boo', 'MINSC')}")
    if ea("boo", "VICONIA") != FAMILIAR:
        ruim.append(f"a Viconia nao tinha nada com a briga do Boo e deixou de ser convidada: {ea('boo', 'VICONIA')}")
    ruim += [f"{q} brigou e continua com alianca de convidado" for q in ("VALYGAR", "VICONIA") if ea("fim", q) == FAMILIAR]
    if "voltou ao mundo" not in log:
        ruim.append("a tela 'quem sai?' nao fechou depois das brigas")
    return ruim + re.findall(r"UVREF ERRO (.*)", log)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.copia.resolve().name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not a.so_comparar:
        from lojas_itens import Leitor
        l = Leitor(a.copia)
        if faltam := [f for f in QUEM.values() if not l.ler(f.lower(), "cre")]:
            sys.exit(f"ficha que nao existe: {faltam}")
        if not convidados.serve(a.copia):
            sys.exit("a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        falas = {a.copia / "override" / f"uvbrg{i}.dlg": sd.conversa(*sd.saida_de(l, dlg, n)) for i, (_q, dlg, n) in enumerate(BRIGAS.values())}
        try:
            for f, b in falas.items():
                f.write_bytes(b)
            p.jogar(a, lua(), passos(), 5)
        finally:
            for f in falas:
                f.unlink(missing_ok=True)
    registro, lidas = a.destino / "partida" / "jogo.log", {}
    if not registro.is_file():
        print("SEM PROVA: nao ha jogo.log")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:dois|boo|tres|drow|disse|estado|voltou|ERRO)|UVCONV).*", log), sep="\n")
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = p.ler(s)
        lidas[nome].update(daqui=sc.daqui(s, lidas[nome]))
    if "disse boo" not in log or "disse drow" not in log:
        print("SEM PROVA: uma das falas nao abriu")
        return 2
    ruim = comparar(lidas, log)
    print(*ruim or ["as duas brigas tiram os convidados da lista, e a equipe continua inteira"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
