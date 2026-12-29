#!/usr/bin/env python3
"""provar_ilmater.py - P335 (EET) e P101: o sacerdote de Ilmater do componente 2190, numa COPIA _prova-*. (univo-core, 29/12/2026)

  veste  o heroi e clerigo 9 e o MOUSE tenta por, no inventario, placas, escudo e elmo que estao na mochila; depois o botao de expulsar e apertado.
         controle (sem kit): os tres entram e expulsar liga. ilmater (o jogo da o kit, AddKit): so o elmo entra, e expulsar nao liga.
         vestido (o kit chega a quem ja esta de placas e escudo): DIZ o que acontece; e, tirados os dois, eles nao podem voltar.
  voto   nove clerigos, um por degrau do voto, recebem o kit pelo jogo: a Classe de Armadura FINAL que o motor calcula e a da regra, e so um degrau do voto na ficha.
  raio   Raio de Dor nos niveis 9, 20 e 30, quatro saves em mais de 18 s. Cada salvaguarda que falha tira 1 de vida por nivel e segura; a primeira que passa tira 1d4+1 e encerra.
         Quem falha NUNCA leva junto o 1d4+1 (logo depois do raio a perda e uma coisa ou outra). Morto-vivo, golem e quem tem 100% de resistencia a magia: nada.
As contas sao a regra da ficha, escrita aqui, e nao os bytes do feitico.
Uso: EET_FERRAMENTAS=gerador do mesmo hash python3 provar_ilmater.py COPIA DESTINO [veste|voto|raio] [--so-comparar]      Saida 0 = certo; 1 = diferenca; 2 = falta prova
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

import provar_poderes_lancados as t
from provar_chamados import fases as cena_de, forca

KIT = "OHILMATER"
CLERIGO, BASTAO, PLACAS, ESCUDO, ELMO = 3, "BLUN04", "PLAT01", "SHLD01", "HELM01"
NO_ELMO, NO_CORPO, NO_BRACO, NA_MAO, MOCHILA = 0, 1, 2, 9, 21
TELA = {NO_ELMO: "INVENTORY/helmet", NO_CORPO: "INVENTORY/armor", NO_BRACO: "INVENTORY/shield", **{MOCHILA + i: f"INVENTORY/group{i}" for i in range(16)}}
LUGAR = {PLACAS: NO_CORPO, ESCUDO: NO_BRACO, ELMO: NO_ELMO}
VESTE = {"controle": (False, False), "ilmater": (True, False), "vestido": (True, True)}  # (recebe o kit, ja esta de placas e escudo)
EXPULSAR, MODO_EXPULSAR = 3, 4  # botao da barra do clerigo; numero do modo no registro da equipe (MODAL.IDS)
VOTO = {1: 6, 3: 5, 6: 3, 8: 2, 9: 1, 12: -1, 15: -2, 16: -3, 18: -5}  # nivel: CA com Destreza 10 (Book of Exalted Deeds, deflexao e armadura natural somadas)
# (quem, salvaguarda contra feitico, ficha a mais)
VITIMAS = {"falha": (20, {}), "meio": (10, {}), "passa": (0, {}), "morto-vivo": (20, {0x271: 4}), "golem": (20, {0x272: 144}), "resiste": (20, {0x5D: 100})}
RAIO = [(9, x) for x in ("falha", "falha", "meio", "meio", "meio", "passa", "passa", "morto-vivo", "golem", "resiste")] + [(n, x) for n in (20, 30) for x in ("falha", "meio", "meio", "passa", "morto-vivo")]
SEGURA, PASSOU = 45, {176, 189, 278}


def raiz(poderes, codigo, nome):
    """a raiz do nome do feitico: o gerador numera os poderes de cada kit pela ordem"""
    conta = collections.Counter()
    for p in poderes:
        conta[p.kit] += 1
        if (p.kit, p.nome) == (KIT, nome):
            return f"uv{codigo[KIT].lower()}{conta[KIT]:02d}".upper()
    return None


# ---- veste
def itens_de(vestido):
    return {NO_CORPO: PLACAS, NO_BRACO: ESCUDO, NA_MAO: BASTAO, MOCHILA: ELMO} if vestido else {NA_MAO: BASTAO, MOCHILA: PLACAS, MOCHILA + 1: ESCUDO, MOCHILA + 2: ELMO}


def leva(de, para):
    """pega e larga; se o jogo recusar, o clique seguinte devolve ao lugar de origem"""
    return f"clique:{TELA[de]} espera:0.7 clique:{TELA[para]} espera:0.9 "


def cliques(vestido):
    if not vestido:
        return "".join(leva(MOCHILA + i, LUGAR[x]) + f"foto:{x.lower()} clique:{TELA[MOCHILA + i]} espera:0.7 " * (x != ELMO) for i, x in enumerate((PLACAS, ESCUDO, ELMO)))
    tira = leva(NO_CORPO, MOCHILA + 4) + leva(NO_BRACO, MOCHILA + 5) + "foto:tirou "
    return tira + leva(MOCHILA + 4, NO_CORPO) + f"clique:{TELA[MOCHILA + 4]} espera:0.7 " + leva(MOCHILA + 5, NO_BRACO) + f"clique:{TELA[MOCHILA + 5]} espera:0.7 " + leva(MOCHILA, NO_ELMO) + "foto:elmo "


def fases_veste(E, com_kit, vestido=False):
    salva = lambda k: [(1200, E("SaveGame(1)")), (900, f"uvLog('salvo{k}.')"), (1500, f"uvLog('copia{k}')")]  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)'))]
    out += [(2500, E(f"ActionOverride(Player1,AddKit({KIT}))"))] if com_kit else []
    out += [(1500, "game:SelectAll() game:CenterOnGroupLeader()")] + salva(1)
    out += [(500, "uvLog('abre.')"), (30000 if vestido else 20000, "uvLog('fechou')")] + salva(2)  # a tecla abre e fecha o inventario; os cliques levam 12 s (22 s no vestido)
    return out + [(800, "game:SelectAll()"), (900, "uvLog('barra.')"), (900, f"buttonArray:OnLButtonPressed({EXPULSAR})"), (900, "uvLog('apertou.')")] + salva(3) + [(600, "uvLog('fim')")]


def passos_veste(vestido):
    return f"log:UVREF.salvo1[.] saves:s1,0 log:UVREF.abre[.] tecla:i espera:2 foto:antes {cliques(vestido)}foto:depois tecla:i log:UVREF.salvo2[.] saves:s2,0 log:UVREF.barra[.] foto:barra log:UVREF.apertou[.] foto:apertou log:UVREF.salvo3[.] saves:s3,0 log:UVREF.fim"


def julgar_veste(qual, itens, modo):
    """([erros], [sem prova], o que se viu). itens = [{lugar: item}] nos tres saves; modo = o da equipe depois do botao"""
    com_kit, vestido = VESTE[qual]
    _, fim = itens[0], itens[-1]
    veste = {x: fim.get(LUGAR[x]) == x for x in LUGAR}
    erros, falta = [], []
    todos = sorted([BASTAO, PLACAS, ESCUDO, ELMO])
    if sorted(x for x in fim.values() if x in todos) != todos:  # o jogo da o diario por conta propria
        erros.append(f"itens no fim: {sorted(fim.values())}")
    if not veste[ELMO]:
        falta.append("o elmo nao entrou: o mouse nao funcionou, e a recusa dos outros nao prova nada")
    for x, nome in ((PLACAS, "as placas"), (ESCUDO, "o escudo")):
        if com_kit and veste[x]:
            erros.append(f"{nome} {'voltaram' if vestido else 'entraram'}: o voto deixa vestir")
        elif not com_kit and not veste[x]:
            falta.append(f"no controle {nome} nao entraram: a recusa no kit nao prova nada")
    if com_kit and modo == MODO_EXPULSAR:
        erros.append("expulsar ligou")
    elif not com_kit and modo != MODO_EXPULSAR:
        falta.append(f"no controle expulsar nao ligou (modo {modo}): o botao apertado nao e esse")
    viu = f"no fim veste {sorted(x for x, y in veste.items() if y)}, modo {modo}"
    if vestido:
        viu += f"; logo depois de ganhar o kit seguia de {sorted(x for x in (PLACAS, ESCUDO) if itens[0].get(LUGAR[x]) == x) or 'nada'}"
    return erros, falta, viu


# ---- voto
def roteiro_ca():
    return "".join(f"""IF
  !Global("UVICAXX","GLOBAL",{x + 50})
  CheckStat(Myself,{x},ARMORCLASS)
THEN
  RESPONSE #100
    SetGlobal("UVICAXX","GLOBAL",{x + 50})
    Continue()
END
""" for x in range(-20, 21))


def julgar_voto(nivel, ca, ficha, voto):
    """[erros]: ca = a final, lida pelo jogo; ficha = a do save; voto = raiz do feitico"""
    meus = {e[5] for e in t.efeitos(ficha) if e[5].startswith(voto)}
    erros = [] if ca == VOTO[nivel] else [f"Classe de Armadura {ca}, esperava {VOTO[nivel]}"]
    if len(meus) != 1:
        erros.append(f"degraus do voto na ficha: {sorted(meus) or 'nenhum'}")
    tem = {(e[0], e[1] if e[0] == 181 else e[2]) for e in t.efeitos(ficha) if e[5] in meus}
    return erros + [f"falta {n}" for x, n in (((181, 2), "a trava de armadura"), ((181, 12), "a trava de escudo"), ((144, 6), "a de expulsar")) if x not in tem]


# ---- raio
def julgar_raio(nivel, quem, cheia, saves, raio):
    """([erros], [sem prova], o que se viu): saves = [ficha ou None], o primeiro logo depois do raio e o ultimo depois da terceira salvaguarda"""
    if len(saves) < 2 or None in saves:
        return [], ["faltam saves ou a vitima sumiu"], ""
    perdas = [cheia - t.vida(f) for f in saves]
    meus = [{e[0] for e in t.efeitos(f) if e[5].startswith(raio) and e[0] != 324} for f in saves]  # 324 = a imunidade que poupa morto-vivo e golem
    viu = f"perdeu {perdas}"
    if quem in ("morto-vivo", "golem", "resiste"):
        return ([f"{quem} nao devia sentir nada: {viu}, efeitos {sorted(set().union(*meus))}"] if any(perdas) or any(meus) else []), [], viu
    dado = set(range(2, 6))
    pode = {nivel: {nivel}} | {d: {d} for d in dado}  # o que se ve logo depois do raio
    finais = {3 * nivel} | {k * nivel + d for k in (0, 1, 2) for d in dado}
    erros = []
    if perdas[0] not in pode:
        erros.append(f"logo depois do raio perdeu {perdas[0]}: ou {nivel} (falhou), ou de 2 a 5 (passou), nunca os dois")
    if perdas[-1] not in finais:
        erros.append(f"no fim perdeu {perdas[-1]}, fora das contas possiveis")
    if perdas[0] in dado and perdas[-1] != perdas[0]:
        erros.append(f"passou na primeira e continuou sofrendo: {viu}")
    if perdas[0] == nivel:
        if SEGURA not in meus[0]:
            erros.append("falhou e nao ficou preso")
        if meus[0] & PASSOU:
            erros.append(f"falhou e levou tambem o de quem passa: {sorted(meus[0] & PASSOU)}")
    elif perdas[0] in dado:
        if SEGURA in meus[0]:
            erros.append("passou e ficou preso")
        if PASSOU - meus[0]:
            erros.append(f"passou, mas falta {sorted(PASSOU - meus[0])}")
    if meus[-1]:
        erros.append(f"o raio ainda esta na ficha no fim: {sorted(meus[-1])}")
    if quem == "falha" and perdas[-1] != 3 * nivel:
        erros.append(f"quem nunca passa devia perder {3 * nivel}, perdeu {perdas[-1]}")
    return erros, [], viu


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=("veste", "voto", "raio"))
    ap.add_argument("--so", choices=tuple(VESTE), help="uma so das cenas de vestir")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import classes_do_livro as cl
    import poderes_do_livro as pl
    import provar_arma_proibida as ap_
    from lojas_itens import Leitor
    from provar_chamados import criaturas
    from provar_menu_duplo import heroi
    l, pior, over = Leitor(a.copia), 0, a.copia / "override"
    voto, raio = (raiz(pl.PODERES, cl.CODIGO, x) for x in ("Voto de pobreza", "Raio de Dor"))
    a.destino.mkdir(parents=True, exist_ok=True)
    horas = lambda nome: [s for _, s in sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in (a.destino / nome).glob("s*/000000001-*")}.items())]  # noqa: E731

    def diz(titulo, erros, falta, viu=""):
        nonlocal pior
        print("ERRO     " if erros else "SEM PROVA" if falta else "ok       ", titulo + (f": {viu}" if viu else ""), *(f"\n            {x}" for x in [*erros, *falta][:12]))
        pior = max(pior, 2 if erros else 1 if falta else 0)

    def joga(nome, fases, passos, arq=None, base=None):
        d.r.shutil.rmtree(a.destino / nome, ignore_errors=True)
        try:
            for n, b in (arq or {}).items():
                (over / n).write_bytes(b)
            linhas = d.p.rodar(a.copia, a.destino, {nome: fases}, {nome: passos}, base=base, juntos=1)[nome]
        finally:
            for n in arq or {}:
                (over / n).unlink(missing_ok=True)
        print(*(f"   {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        (a.destino / nome / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")

    def base_nova(nome):
        t.por_base(d, a.destino / f"base-{nome}")
        return a.destino / f"base-{nome}"

    if a.qual in (None, "veste"):
        tem = bool(voto and l.ler(voto.lower() + "a", "spl"))
        quais = [q for q in VESTE if a.so in (None, q) and (tem or not VESTE[q][0])]
        for q in VESTE:
            if a.so in (None, q) and q not in quais:
                diz(f"veste, {q}", [], ["a copia nao tem o voto de pobreza"])
        if quais and not a.so_comparar:
            bases, roteiros, passos = {}, {}, {}
            for q in quais:
                com_kit, vestido = VESTE[q]
                nome = f"veste-{q}"
                bases[nome], roteiros[nome], passos[nome] = base_nova(nome), fases_veste(d.E, com_kit, vestido), passos_veste(vestido)
                gam = d.v.gam_de(bases[nome])
                g = bytearray(gam.read_bytes())
                p, = struct.unpack_from("<I", g, 0x20)
                f = bytearray(heroi(bytes(g)))
                f[0x273], f[0x234:0x237] = CLERIGO, bytes((9, 0, 0))
                f[0x238] = 18  # Forca de sobra para as placas
                struct.pack_into("<I", f, 0x244, 0)
                f = ap_.com_itens(bytes(f), itens_de(vestido))
                struct.pack_into("<II", g, p + 4, len(g), len(f))
                gam.write_bytes(bytes(g) + f)
                d.r.shutil.rmtree(a.destino / nome, ignore_errors=True)
            for nome, linhas in d.p.rodar(a.copia, a.destino, roteiros, passos, base=bases, juntos=2).items():
                print(*(f"   {nome}: {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        for q in quais:
            saves = [d.v.gam_de(s).read_bytes() for s in horas(f"veste-{q}")]
            if len(saves) != 3:
                diz(f"veste, {q}", [], [f"{len(saves)} saves de 3"])
                continue
            p, = struct.unpack_from("<I", saves[-1], 0x20)
            diz(f"veste, {q}", *julgar_veste(q, [ap_.ler_itens(heroi(s)) for s in saves], struct.unpack_from("<H", saves[-1], p + 0x28)[0]))

    simples = lambda n: {"nivel": n, "morto": False, "costas": False, "longe": False, "vida": dict.fromkeys("abc", t.VIDA)}  # noqa: E731
    if a.qual in (None, "voto"):
        if not a.so_comparar:
            molde, arq, cria = d.mm.alvo(d.mm.gm.Leitor(a.copia), "a"), {}, []
            bcs = d.compilar(a.copia, roteiro_ca)
            for i, n in enumerate(VOTO):
                nome = f"uvza{i:02}"
                f = bytearray(t.ficha(d.pt, molde, nome, "a", simples(n)))
                f[0x273], f[0x248:0x250] = CLERIGO, f"UVICA{i:02}".encode().ljust(8, b"\0")
                arq[f"{nome}.cre"], arq[f"uvica{i:02}.bcs"] = bytes(f), bcs.replace(b"UVICAXX", f"UVICA{i:02}".encode())
                cria.append((nome, t.vaga(i)))
            passos = [(4000, [f'ActionOverride("{n}",AddKit({KIT}))' for n, _ in cria]), (0, "S1")]
            fs = cena_de(d.E, cria, passos)
            le = "uvLog('ca '" + "".join(f"..Infinity_GetScriptVarInt('UVICA{i:02}')..' '" for i in range(len(VOTO))) + ")"
            joga("voto", [*fs[:-1], (100, le), fs[-1]], "log:UVREF.salvo1[.] saves:s1,0 log:UVREF.fim", arq, base_nova("voto"))
        saves = horas("voto")
        linhas = (a.destino / "voto/linhas.txt").read_text(encoding="utf-8").splitlines() if (a.destino / "voto/linhas.txt").is_file() else []
        lido = next((x.split()[1:] for x in linhas if x.startswith("ca ")), [])
        fichas = {n: f for _, n, _, _, f in criaturas(d, saves[-1])} if saves else {}
        for i, n in enumerate(VOTO):
            ca, f = int(float(lido[i])) if len(lido) == len(VOTO) else 0, fichas.get(f"uvza{i:02}")
            if not ca or f is None or not voto:
                diz(f"voto, nivel {n}", [], ["sem leitura" if not ca else "sem a ficha no save"])
            else:
                diz(f"voto, nivel {n}", julgar_voto(n, ca - 50, f, voto), [], f"Classe de Armadura {ca - 50}")

    if a.qual in (None, "raio"):
        if not raio or not l.ler(raio.lower(), "spl"):
            diz("raio", [], ["a copia nao tem o Raio de Dor"])
            return (0, 2, 1)[pior]
        if not a.so_comparar:
            molde, arq, cria, lanca = d.mm.alvo(d.mm.gm.Leitor(a.copia), "a"), {}, [], []
            for i, (n, quem) in enumerate(RAIO):
                x, y = t.vaga(i)
                for q, dy in (("a", 0), ("c", 45)):
                    nome = f"uvz{q}{i:02}"
                    f = bytearray(t.ficha(d.pt, molde, nome, q, simples(n)))
                    f[0x270] = 128  # neutros: ninguem bate em ninguem, e a vida que falta e do raio
                    if q == "c":
                        salva, mais = VITIMAS[quem]
                        f[0x58] = salva
                        for onde, z in mais.items():
                            f[onde] = z
                    else:
                        f[0x273] = CLERIGO
                    arq[f"{nome}.cre"] = bytes(f)
                    cria.append((nome, (x, y + dy)))
                lanca.append(forca(f"uvza{i:02}", raio, f"uvzc{i:02}"))
            passos = [(1500, lanca), (0, "S1"), (11000, []), (0, "S2"), (3500, []), (0, "S3"), (8000, []), (0, "S4")]
            joga("raio", cena_de(d.E, cria, passos), t.PASSOS, arq, base_nova("raio"))
        cenas = [{n: f for _, n, _, _, f in criaturas(d, s)} for s in horas("raio")]
        if len(cenas) != 4:
            diz("raio", [], [f"{len(cenas)} saves de 4"])
        else:
            for i, (n, quem) in enumerate(RAIO):
                diz(f"raio, nivel {n}, {quem}", *julgar_raio(n, quem, t.VIDA, [c.get(f"uvzc{i:02}") for c in cenas], raio))
    return (0, 2, 1)[pior]


if __name__ == "__main__":
    sys.exit(main())
