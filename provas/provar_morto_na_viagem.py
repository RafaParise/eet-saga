#!/usr/bin/env python3
"""provar_morto_na_viagem.py - o convidado que morre antes da viagem ao Icewind Dale vai e volta com a equipe? numa CÓPIA com o 1650 (P283; univo-core, 26/12/2026)

É a provar_ida_ao_vale.py do pc-linux (dois convidados, sem familiares) com a Dynaheir, 8ª da equipe, morta antes da conversa com o mago; o UVT3, um dos seis, morre junto, como controle (a cena da ida o ressuscita).
Decisão do Rafael (26/12): o convidado NÃO ressuscita na ida; o corpo segue com a equipe e tem de dar para ressuscitar.
Uso: python3 provar_morto_na_viagem.py COPIA DESTINO [--segunda] [--ressuscita | --pergaminho | --tudo] [--so-comparar]     ~4 min
     --ressuscita: outra partida, ~2 min: carrega o save da CHEGADA que já está em DESTINO e lança Ressurreição nela, lá no Vale; grava, carrega e confere a convidada e a ficha dela
     --pergaminho: outra partida, ~2 min, do mesmo save: a UVT2 (sacerdote) lê o Pergaminho de Ressurreição (scrl63) pelo caminho do jogador: retrato, botão do item rápido e clique no retrato da convidada morta; depois, à parte, o clique no corpo (só informa). Confere também que o pergaminho foi gasto
     --tudo: a viagem e, se ela der 0, as duas ressurreições (é assim que a bateria da versão final chama)
Saída 0 = na chegada e na volta ela está com a equipe, convidada e morta, uma vez só no save; 1 = não; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

import provar_ida_ao_vale as ida

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import convidados  # noqa: E402

MORTA, CONTROLE, VIVO = "DYNAHEIR", "UVT3", "MINSC"  # a equipe da prova tem quatro criados, UVT0 a UVT3
LEITOR, PERGAMINHO = "UVT2", "SCRL63"  # o sacerdote da equipe, quarto retrato; guerreiro, mago, ladrão e bardo não usam este pergaminho
RETRATO = "clique:968,553"  # o quarto retrato, na tela de 1280 x 720
CONVIDADA = "clique:1173,484"  # o retrato dela no menu UV_CONVIDADOS, o mesmo lugar de provar_convidado_luta.py
CORPO = "clique:638,360"  # o pé da criatura com a câmera nela (CENTRO da provar_poderes_dados.py)
ITEM_RAPIDO = 8  # a posição do primeiro item rápido na barra de um personagem só (foto de 01/01/2027). O tipo não serve para achá-lo: arma e item respondem -1, cheios ou vazios; lugar vazio vem apagado
extras_dele = ida.extras


def extras(*a, **k):
    fs = extras_dele(*a, **k)
    return [*fs[:-1], (7000, " ".join(ida.r.eval_(f'Kill("{q}")') for q in (MORTA, CONTROLE)) + " " + fs[-1][1])]


def ler(save):
    """{nome: [(dentro da equipe?, área, aliança, morto?, itens)]}"""
    g = ida.v.gam_de(save).read_bytes()
    r = {}
    for dentro, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, q + 4)
            b = g[co:co + ct]
            nome = ida.c.txt(b[0x280:0x2A0]).upper()
            if nome in (MORTA, CONTROLE, VIVO):
                r.setdefault(nome, []).append((dentro, ida.c.txt(g[q + 0x18:q + 0x20]).upper(), b[0x270], bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800), struct.unpack_from("<I", b, 0x2C0)[0]))
    return r


def ficha(save):
    """o que a morte não pode mudar na convidada: experiência, vida máxima, raça, classe, níveis e atributos (P276: ressuscitar não tira Constituição)"""
    g = ida.v.gam_de(save).read_bytes()
    for desloc in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, q + 4)
            b = g[co:co + ct]
            if ida.c.txt(b[0x280:0x2A0]).upper() == MORTA and b[0x270] == ida.FAMILIAR:
                return {"experiência": struct.unpack_from("<I", b, 0x18)[0], "vida máxima": struct.unpack_from("<H", b, 0x26)[0], "raça e classe": tuple(b[0x272:0x274]), "níveis": tuple(b[0x234:0x237]), "atributos": tuple(b[0x238:0x23F])}
    return {}


def comparar_ficha(antes, depois):
    if not antes or not depois:
        return ["SEM PROVA: a ficha da convidada não está nos dois saves"]
    return [f"a ressurreição mudou {k}: {v} > {depois[k]}" for k, v in antes.items() if depois[k] != v]


def lua_viva():
    ev = ida.r.eval_
    fs = [(4000, ev("SaveGame(1)")), (12000, ev(f'ActionOverride(Player1,ReallyForceSpellDeadRES("SPPR712","{MORTA}"))')), (5000, "game:SelectAll() game:CenterOnGroupLeader() " + ev("SaveGame(1)")), (1000, "uvLog('fim')")]
    return ida.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {ida.p.PRONTO}{x} end}},\n" for ms, x in fs) + "}\n"


def passos_viva():
    return (ida.v.ABRE + "log:UVREF.fase.1[.] saves:morta,1 log:UVREF.fase.3[.] foto:viva saves:viva,2").split()


def lugar(save):
    """(x, y) do corpo da convidada morta, ou None"""
    g = ida.v.gam_de(save).read_bytes()
    for desloc in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, = struct.unpack_from("<I", g, q + 4)
            if ida.c.txt(g[co + 0x280:co + 0x2A0]).upper() == MORTA and g[co + 0x270] == ida.FAMILIAR:
                return struct.unpack_from("<HH", g, q + 0x20)
    return None


def pergaminhos(save):
    """quantos pergaminhos de ressurreição o leitor tem na mochila"""
    g = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, q + 4)
        b = g[co:co + ct]
        if ida.c.txt(b[0x280:0x2A0]).upper() == LEITOR:
            io, k = struct.unpack_from("<II", b, 0x2BC)
            return sum(ida.c.txt(b[z:z + 8]).upper() == PERGAMINHO for z in range(io, io + 20 * k, 20))
    return 0


def lua_pergaminho(onde):
    """cada par = (quanto esperar DEPOIS, o que fazer)"""
    ev, (x, y) = ida.r.eval_, onde
    ve = ev(f"MoveViewPoint([{x}.{y}],INSTANT)")
    aperta = ("uvT = {} for i = 0, 11 do uvT[#uvT + 1] = i .. '=' .. tostring(buttonArray:GetButtonSequence(i)) .. (buttonArray:GetButtonEnabled(i) and '' or '(apagado)') end uvLog('barra ' .. table.concat(uvT, ' ')) "
              f"if buttonArray:GetButtonEnabled({ITEM_RAPIDO}) then buttonArray:OnLButtonPressed({ITEM_RAPIDO}) else uvLog('ERRO a barra não tem o item rápido') end")
    fs = [(1500, ev(f'ActionOverride("{LEITOR}",GiveItemCreate("{PERGAMINHO}",Myself,1,0,0))')), (1500, ev(f'ActionOverride("{LEITOR}",XEquipItem("{PERGAMINHO}",Myself,SLOT_MISC0,EQUIP))')),
          # quem está a menos de dois passos do corpo sai da frente do clique
          (2000, ev(f'ActionOverride("{LEITOR}",JumpToPoint([{x + 100}.{y + 90}]))') + " " + " ".join(ev(f'ActionOverride({q},JumpToPoint([{x - 110}.{y + 20}]))') for q in ("Player1", '"UVT0"', '"UVT1"', '"UVT3"'))),
          (4000, ev("SaveGame(1)")), (4000, ve + " uvLog('retrato.')"), (900, ve + " " + aperta), (14000, "uvLog('mira.')"),
          (5000, ev("SaveGame(1)")), (14000, ve + " uvLog('corpo.')"), (5000, ev("SaveGame(1)")), (1000, "uvLog('fim')")]
    return ida.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {ida.p.PRONTO}{z} end}},\n" for ms, z in fs) + "}\n"


def passos_pergaminho():
    return (ida.v.ABRE + f"log:UVREF.retrato[.] {RETRATO} saves:morta,1 log:UVREF.mira[.] foto:mira {CONVIDADA} espera:1 foto:clicou saves:viva,2 foto:viva log:UVREF.corpo[.] {CORPO} espera:1 foto:corpo log:UVREF.fim saves:corpo,3 foto:fim").split()


def comparar_pergaminho(antes, depois):
    """quantos o leitor tinha e com quantos ficou"""
    if antes != 1:
        return [f"SEM PROVA: o leitor começa com {antes} pergaminho(s), devia ser 1"]
    return [f"SEM PROVA: o pergaminho não foi gasto ({depois}): o clique no retrato dela não valeu como alvo, ou o jogo recusou; olhar mira.png e clicou.png"] if depois else []


def comparar_viva(antes, depois, area):
    """antes e depois = ler() dos dois saves"""
    a, d = ([x for x in s.get(MORTA, []) if x[2] == ida.FAMILIAR] for s in (antes, depois))
    if len(a) != 1 or not a[0][3]:
        return [f"SEM PROVA: ela não começa como convidada morta: {antes.get(MORTA)}"]
    if len(d) != 1 or d[0][3] or d[0][1] != area:
        return [f"depois da Ressurreição devia estar viva, convidada e em {area}: {depois.get(MORTA)}"]
    return []


def comparar(lidas, areas):
    """areas = {parada: área em que a equipe está}"""
    def dela(parada):
        return [x for x in lidas[parada].get(MORTA, []) if x[2] == ida.FAMILIAR]
    if not any(x[3] and x[1] == areas["antes"] for x in dela("antes")):
        return [f"SEM PROVA: antes da viagem a {MORTA} não era uma convidada morta: {lidas['antes'].get(MORTA)}"]
    ruim = []
    for parada in ("chegada", "volta"):
        x = dela(parada)
        if len(x) != 1:
            ruim.append(f"{parada}: a {MORTA} convidada aparece {len(x)} vezes no save: {lidas[parada].get(MORTA)}")
        elif x[0][1] != areas[parada]:
            ruim.append(f"{parada}: a {MORTA} ficou em {x[0][1] or 'lugar nenhum'}, a equipe está em {areas[parada]}")
        elif not x[0][3]:
            ruim.append(f"{parada}: a {MORTA} ressuscitou sozinha")
    return ruim


def ressuscita(a, area, pergaminho=False):
    pasta = a.destino.with_name(a.destino.name + ("-pergaminho" if pergaminho else "-viva"))
    if not a.so_comparar:
        chegada = ida.v.ultimo(a.destino / "partida" / "chegada")
        onde = chegada and lugar(chegada)
        if not onde or not convidados.serve(a.copia):
            print("SEM PROVA: falta em DESTINO o save da chegada com a convidada, ou a cópia não serve")
            return 2
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        b = argparse.Namespace(copia=a.copia, destino=pasta, base=chegada, equipe=a.equipe)
        ida.p.jogar(b, *((lua_pergaminho(onde), passos_pergaminho()) if pergaminho else (lua_viva(), passos_viva())), 4)
    s = [ida.v.ultimo(pasta / "partida" / n) for n in ("morta", "viva")]
    if not all(s):
        print("SEM PROVA: a partida não gravou os dois saves")
        return 2
    lidas = [ler(x) for x in s]
    print("morta", lidas[0].get(MORTA), "\nviva", lidas[1].get(MORTA))
    log = (pasta / "partida/jogo.log").read_text(encoding="utf-8", errors="replace") if (pasta / "partida/jogo.log").is_file() else ""
    print(*re.findall(r"UVREF (barra .*)", log), sep="\n")
    if pergaminho and (c := ida.v.ultimo(pasta / "partida/corpo")):
        print(f"depois do clique no corpo: {pergaminhos(c)} pergaminho(s), {ler(c).get(MORTA)}")
    ruim = ["SEM PROVA: Lua: " + x for x in re.findall(r"UVREF ERRO (.*)", log)]  # primeiro a causa, depois o efeito (01/01/2027: dizia "o clique não pegou" com o erro do botão no registro)
    ruim = ruim or (comparar_pergaminho(*map(pergaminhos, s)) if pergaminho else []) or comparar_viva(*lidas, area) or comparar_ficha(*(ficha(x) for x in s))
    print(*ruim or [f"a convidada morta ressuscita em {area} {'pelo pergaminho, com o clique no retrato dela,' if pergaminho else 'pela magia'} e continua convidada, com a mesma ficha"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--segunda", action="store_true")
    ap.add_argument("--ressuscita", action="store_true")
    ap.add_argument("--pergaminho", action="store_true")
    ap.add_argument("--tudo", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.base, a.equipe = ida.BASE, ida.equipe()
    rota = ida.vi.ROTAS[a.segunda]
    if a.ressuscita or a.pergaminho:
        return ressuscita(a, rota["chega"], a.pergaminho)
    if not a.so_comparar:
        if not convidados.serve(a.copia):
            print("SEM PROVA: a biblioteca dos convidados não conhece o executável da cópia")
            return 2
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        ida.extras = extras
        ida.p.jogar(a, ida.lua(rota, convidados=True, familiares=False), ida.passos(rota), 4)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    lidas = {}
    for nome in ida.vi.PARADAS:
        s = ida.v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        lidas[nome] = ler(s)
        print(nome, "(na equipe?, área, aliança, morto?, itens)", lidas[nome])
    ruim = comparar(lidas, dict(zip(ida.vi.PARADAS, (rota["de"], rota["chega"], rota["de"])))) + ["Lua: " + x for x in re.findall(r"UVREF ERRO (.*)", log)]
    print(*ruim or ["a convidada morta foi e voltou com a equipe, morta e uma vez só"], sep="\n")
    saida = 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))
    for perg in (False, True) if a.tudo else ():
        saida = saida or ressuscita(a, rota["chega"], perg)
    return saida


if __name__ == "__main__":
    sys.exit(main())
