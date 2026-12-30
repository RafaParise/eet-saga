#!/usr/bin/env python3
"""provar_morte_luth.py - numa COPIA: Luth atacado pede, para quando param, e morto cobra o preco? (P287, P292, fatias 8 e 9 do univo_vidente; pc-linux, 27/12/2026)

Casos: presos (os quatro que atacam vao para o Labirinto dele: preso nao parou, entao nada de tregua; soltos e quietos, ela vem), para (atacam, param: ele se acalma, sem castigo), nunca (morto antes de qualquer viagem), uma (morto depois da primeira), moco (o de 1281, na taverna: a partida acaba),
xp (como uma, com a biblioteca dos convidados: tira tambem a experiencia ganha na viagem; UVABRIU_SO e --menu).
O golpe e de verdade (Attack); para a prova nao durar a luta inteira, depois das suplicas ele leva um Kill().
Uso: ~/.cache/eet-vaga.sh python3 provar_morte_luth.py COPIA DESTINO --caso presos|para|nunca|uma|moco [--so-comparar]      ~2 min e meio
Saida 0 = como o documento manda; 1 = nao; 2 = sem prova
"""
import argparse
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

import guarda_data as md
import provar_ida_ao_vale as t

sys.path.insert(0, str(Path(__file__).with_name("univo_vidente")))
from instalar import na_copia  # noqa: E402

E = t.r.eval_
CASOS = ("para", "presos", "nunca", "uma", "moco", "xp")
DO_VALE = "AURIL"  # so existe no Icewind Dale 1 (uvapaga.baf)
TODOS = range(2, 6)
VIDA = 400
GANHO = 30000  # por pessoa, no caso xp
FIM_DE_JOGO = "UVREF fim de jogo 1"
XP, CUSTO = 100000, 61000  # do 7o (64 mil) ao 8o nivel (125 mil) de guerreiro


def fases(caso):
    x = [f for f in t.extras(False, False) if f[1]]
    salva = lambda n: (4000, f"uvLog('{n}.') " + E("SaveGame(1)"))  # noqa: E731
    quem, area = ("uvluth1", "ID1006") if caso == "moco" else ("FCIWDELM", "BG1001")
    bate = " ".join(E(f'ActionOverride(Player{i},Attack("{quem}"))') for i in TODOS)
    para = " ".join(E(f"ActionOverride(Player{i},ClearActions(Player{i}))") for i in TODOS)
    vai = [(12000, f"game:SelectAll() uvC:MoveToArea('{area}')")]
    if caso == "moco":
        chega = [(2000, " ".join(E(f'SetGlobal("{n}","GLOBAL",{v})') for n, v in {"UVTEMPO": 1, "PARTY_IN_ICEWIND_DALE": 1, "FC_GLOBAL_IWD_VARIABLE": 4, "CHAPTER_BREAK_0": 1, "IWD_CHAPTER": 6, "Know_Hrothgar": 1, "UVCHEGA1": 4, "UVCHEGOU1": 1}.items()) + " " + E('SetGlobal("CDOpeningCut","ID1006",1)')), *vai]
    else:  # com o capitulo 7 ele aparece; ja falado, nao puxa conversa
        # o jogo pode engolir comando dado logo depois de uma conversa (30/12: 3 de 4): a cena se repete, um comando que faltou por vez, ate ele confirmar
        cena = {"Chapter": 7} | ({"IWDEET_IWD1_COMPLETE": 1, "FC_GLOBAL_IWD_VARIABLE": 6, "UVVOLTOU1": 1} if caso in ("uma", "xp") else {})
        falta = " or ".join(f"Infinity_GetScriptVarInt('{n}') ~= {v}" for n, v in cena.items())
        poe = " ".join(f"if Infinity_GetScriptVarInt('{n}') ~= {v} then " + E(f'SetGlobal("{n}","GLOBAL",{v})') + " end" for n, v in cena.items())
        monta = f"if ({falta}) and (uvCena or 0) < 10 then uvCena = (uvCena or 0) + 1 {poe} uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1500 return end uvLog('cena ' .. (uvCena or 0))"
        item = [(1500, E(f'GiveItemCreate("{DO_VALE}",Player2,1,0,0)'))] if caso in ("uma", "xp") else []  # depois da cena, e uma vez so
        chega = [*vai, (3000, monta), *item, (1500, E('ActionOverride("FCIWDELM",SetNumTimesTalkedTo(1))')), (3000, " ".join(E(f"ActionOverride(Player{i},JumpToPoint([{345 + 12 * i}.{490 + 10 * i}]))") for i in range(1, 6)))]
    if caso == "xp":  # o que a equipe ganhou na viagem: a biblioteca anota antes e depois (pedidos 1 e 2), e a morte dele (pedido 3) tira so isso
        ganha = " ".join(E(f"ActionOverride(Player{i},AddXPObject(Player{i},{GANHO}))") for i in range(1, 6))
        chega += [(1500, E('SetGlobal("UVXPPEDE","GLOBAL",1)')), (3000, "uvLog('ida.')"), (1500, ganha), (1500, E('SetGlobal("UVXPPEDE","GLOBAL",2)')), (3000, "uvLog('volta.')")]
    luta = [salva("antes"), (3000, "game:CenterOnGroupLeader() uvLog('bate.') " + bate)]
    # as seis suplicas vem de 6 em 6 s; o golpe se renova porque imagem de espelho e labirinto o interrompem
    if caso == "para":
        luta += [(9000, "uvLog('parou.') " + para), (26000, "uvLog('sossegou.')"), salva("depois")]
    elif caso == "presos":  # o prazo do Labirinto quem marca e o roteiro dele ao lancar; aqui a magia vem da prova, entao o prazo tambem
        prende = E('SetGlobalTimer("UVLUTHZ","GLOBAL",130)') + " " + " ".join(E(f'ActionOverride("{quem}",ReallyForceSpellRES("spwi813",Player{i}))') for i in TODOS)
        diz = "uvLog('PRAZO ' .. Infinity_GetScriptVarInt('UVLUTHX') .. ' ' .. Infinity_GetScriptVarInt('UVLUTHJ'))"
        luta += [(7000, "uvLog('prende.') " + prende), *[(5000, diz) for _ in range(4)], (1000, "uvLog('presos.') " + para),
                 (5000, f"{diz} {para} uvZ = (uvZ or 0) + 1 if Infinity_GetScriptVarInt('UVLUTHJ') ~= 2 and uvZ < 58 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 5000 return end uvLog('sossegou.')"), salva("depois")]
    else:
        luta += [(8000, bate) for _ in range(5)] + [(6000, "uvLog('mata.') " + E(f'ActionOverride("{quem}",Kill(Myself))')), *([(5000, "uvLog('fim de jogo ' .. (worldDeathStr and 1 or 0))") for _ in range(6)] if caso == "moco" else [(22000, "uvLog('castigo.')"), salva("depois")])]
    return [*x, *chega, *luta, (6000, "uvLog('fim')")]


def heroi_de_nivel(base, onde):
    """copia do save-base com o protagonista guerreiro de 7o nivel e 100 mil de experiencia: no 1o nivel o castigo do nivel em dobro nao se aplica (mortel/nunca, 27/12)"""
    shutil.copytree(base, onde)
    f = t.v.gam_de(onde)
    g = bytearray(f.read_bytes())
    o, = struct.unpack_from("<I", g, 0x20)
    c, = struct.unpack_from("<I", g, o + 4)
    struct.pack_into("<I", g, c + 0x18, XP)
    g[c + 0x234:c + 0x237] = bytes((7, 0, 0))
    struct.pack_into("<HH", g, c + 0x24, VIDA, VIDA)  # com 24 o velho o matava no meio da luta e o jogo acabava (29/12, 02:20)
    g[c + 0x273] = 2
    f.write_bytes(g)
    return onde


def com_menu(tela, novo):
    """troca, na tela do jogo, o trecho dos convidados (fica no fim do arquivo) pelo novo"""
    i = tela.index("-- P228: retratos")
    return tela[:tela.rindex("`", 0, i)] + novo.strip() + "\n"


def lua(caso):
    return t.r.MOTOR + t.vi.conv.FALA + t.MENUS + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases(caso)) + "}\n"


def passos(caso):
    ini = "log:UVREF.antes[.] espera:4 saves:antes,0 log:UVREF.bate[.] espera:3 foto:bate "
    if caso == "para":
        return (t.v.ABRE + ini + "log:UVREF.parou[.] espera:20 foto:parou " + "log:UVREF.sossegou[.] log:UVREF.depois[.] espera:4 saves:depois,0").split()
    if caso == "presos":  # Imobilizar Monstro dura ate 2 min, e so depois contam os 15 s: com 2 min a prova desistia antes (29/12, 03:25)
        return (t.v.ABRE + ini + "log:UVREF.prende[.] espera:12 foto:presos log:UVREF.presos[.] " + "log:UVREF.sossegou[.] " * 8 + "foto:sossegou log:UVREF.depois[.] espera:4 saves:depois,0").split()
    # antes da tela de fim passa o filme da mao que vira po (28/12: a prova acabava com ele no ar e dizia que a partida continuou)
    fim = "espera:6 foto:filme pula:UVREF.fim.de.jogo.1 espera:2 foto:acabou" if caso == "moco" else "espera:3 foto:morto espera:4 foto:narra log:UVREF.castigo[.] log:UVREF.depois[.] espera:4 foto:depois saves:depois,0"
    return (t.v.ABRE + ini + "espera:14 foto:pede espera:14 foto:luta log:UVREF.mata[.] " + fim).split()


def ler(save):
    g = t.v.gam_de(save).read_bytes()
    o, = struct.unpack_from("<I", g, 0x20)
    co, = struct.unpack_from("<I", g, o + 4)
    b = g[co:]
    x = t.vi.pas.ler(save)
    n, = struct.unpack_from("<I", g, 0x24)
    todos = [struct.unpack_from("<I", g, struct.unpack_from("<I", g, o + 352 * i + 4)[0] + 0x18)[0] for i in range(n)]
    return {"todos": todos, "xp": struct.unpack_from("<I", b, 0x18)[0], "lado": b[0x27B], "nivel": b[0x234], "reputacao": struct.unpack_from("<I", g, 0x54)[0] // 10, "paginas": struct.unpack_from("<I", g, 0x4C)[0],
            "itens": {i.upper() for i in x["itens"]}, "globais": {k.lower(): v for k, v in t.p.ler(save)["globais"].items()}}


def julgar(caso, x, log):
    if "UVREF bate." not in log:
        return ["SEM PROVA: a luta nao comecou"]
    if caso == "moco":
        return [] if FIM_DE_JOGO in log else ["a partida continuou depois da morte do Luth de 1281"]
    if falta := [n for n in ("antes", "depois") if n not in x]:
        return [f"SEM PROVA: falta o save {falta}"]
    a, d = x["antes"], x["depois"]
    if a["globais"].get("chapter") != 7 or caso in ("uma", "xp") and (a["globais"].get("uvvoltou1") != 1 or DO_VALE not in a["itens"]):
        return ["SEM PROVA: a cena nao se montou (capitulo 7, viagem feita e o item do Vale), entao o velho pode nem ter aparecido"]
    g, ruim = d["globais"], []
    if caso == "presos":
        prazo = [tuple(map(int, p)) for p in re.findall(r"UVREF PRAZO (-?\d+) (-?\d+)", log.split("UVREF presos.")[0])]
        if len(prazo) < 4:
            return ["SEM PROVA: a prova nao olhou o prazo com a equipe presa"]
        if any(x == 0 or j == 2 for x, j in prazo):
            ruim.append(f"tregua com a equipe no Labirinto: {prazo}")
    if caso in ("para", "presos"):
        if (g.get("uvluthx", 0), g.get("uvluthj", 0), g.get("uvluthm", 0)) != (0, 2, 0):
            ruim.append(f"parou, e ele nao se acalmou: suplica {g.get('uvluthx')}, pagina {g.get('uvluthj')}, morte {g.get('uvluthm')}")
        if (a["lado"], a["reputacao"], a["xp"]) != (d["lado"], d["reputacao"], d["xp"]):
            ruim.append("parou e foi castigado")
        return ruim
    if g.get("uvluthj") == 2:
        ruim.append("a pagina 'Baixei a arma' entrou, e ninguem parou")
    if g.get("uvluthm") != 9:
        ruim.append(f"o castigo nao chegou ao fim: UVLUTHM {g.get('uvluthm')}")
    if a["lado"] & 15 != 3 and d["lado"] != (a["lado"] & 0xF0 | 3):
        ruim.append(f"alinhamento {a['lado']:#x} virou {d['lado']:#x}")
    if caso == "xp":
        a = a | {"xp": a["xp"] - GANHO}
        sobra = [(p, q) for p, q in zip(x["antes"]["todos"][1:], d["todos"][1:]) if not p - GANHO <= q <= p - GANHO + 20000]
        if sobra:
            ruim.append(f"a experiencia da viagem ficou com alguem: {sobra}")
    if a["lado"] & 15 != 3 and a["nivel"] == 7 and not a["xp"] - CUSTO <= d["xp"] <= a["xp"] - CUSTO + 20000:  # a luta tambem da experiencia
        ruim.append(f"o proximo nivel nao ficou mais caro: {a['xp']} e {d['xp']}")
    if d["reputacao"] != 1:
        ruim.append(f"reputacao {d['reputacao']}")
    if f"UVCARTA{2 if caso in ('uma', 'xp') else 1}" not in d["itens"]:
        ruim.append("sem a carta")
    if caso in ("uma", "xp") and DO_VALE in d["itens"]:
        ruim.append(f"{DO_VALE} ficou com a equipe")
    if d["nivel"] != a["nivel"]:
        ruim.append("o nivel mudou")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", choices=CASOS, required=True)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--menu", type=Path, help="convidados.menu a por no lugar do que esta na copia (univo-core, convidados_experiencia.patch)")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, na_copia(a.copia, Path(tmp) / "jogo"):
            a.base = heroi_de_nivel(a.base, Path(tmp) / "base")
            tela = next(z for z in (a.copia / "override").iterdir() if z.name.lower() == "ui.menu")
            velho = md.le(tela)
            try:
                if a.menu:
                    tela.write_bytes(com_menu(velho.decode("utf-8"), a.menu.read_text(encoding="utf-8")).encode("utf-8"))
                t.p.jogar(a, lua(a.caso), passos(a.caso), 4)
            finally:
                md.devolve(tela, velho)
    log = (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")
    x = {n: ler(s) for n in ("antes", "depois") if (s := t.v.ultimo(a.destino / "partida" / n))}
    for n, z in x.items():
        print(f"{n}: experiencia {z['xp']}, nivel {z['nivel']}, alinhamento {z['lado']:#x}, reputacao {z['reputacao']}, {z['paginas']} paginas, UVLUTHX {z['globais'].get('uvluthx')} UVLUTHM {z['globais'].get('uvluthm')}")
    ruim = julgar(a.caso, x, log)
    print(*ruim or [f"{a.caso}: como o documento manda"], sep="\n")
    return 2 if any(z.startswith("SEM PROVA") for z in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
