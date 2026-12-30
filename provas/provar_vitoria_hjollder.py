#!/usr/bin/env python3
"""provar_vitoria_hjollder.py - numa COPIA: com o vitoria_no_hjollder.tph, a vitoria do Icewind Dale 1 leva a equipe a casa do Hjollder, e a conversa original dele leva ao norte? (P284; pc-linux, 27/12/2026)

A equipe (heroi e quatro), Dynaheir, Minsc e tres familiares chegam ao lugar da vitoria (ID1105) com as variaveis do fim. Quatro situacoes:
  novo       nunca falou com ele; Everard vivo                       fala com ele e parte para ID9100
  conhecido  ja aceitou a missao (Hjollder_Quest 2); Everard MORTO   fala com ele e parte para ID9100
  meio       parou no meio do Heart of Winter (Exp_Pause 1)          fala com ele e volta para ID9300
  fim        as duas partes vencidas; Everard MORTO                  ele continua na casa; ninguem viaja
Com --mod (univo_vidente instalado na copia): em vez do norte, a resposta nova pede a taverna de Luth, e a equipe tem de chegar a ID1006 pela conversa (fatia 4).
La, ele espera: "Ainda nao" deixa a equipe onde esta, Luth faz a narracao 13 (com a frase a mais so para quem nao venceu o Heart of Winter; responde-se "ainda nao"), e "De volta a Kuldahar" leva a casa.
No fim de cada uma a equipe vai a taverna (ID1006): a cidade nao pode estar hostil. Com --sem-conserto e o controle: o jogo como esta hoje.
Caso ida-e-volta (P294; sexta rodada, 28/12/2026; so com --mod): vencer, adiar, aceitar a ida a Lonelywood, voltar a casa do Hjollder pela conversa dele, andar por uma area de
Kuldahar, pedir a taverna e so ali falar com o Luth ("ainda nao"). Sete gravacoes, e o que se le em cada uma (ler(), julgar_ida_e_volta()):
  casa      ID2109; Hjollder na casa; ninguem para tras; UVLUTHV 0
  norte     ID9100 (Lonelywood); ninguem para tras; UVLUTHV 0. Hjollder_Quest e Exp_Pause so se mostram
  ilha      ID9300, a ilha dos tumulos, com Hjollder_Quest 8: a prova pula o conselho e a tumba (so a variavel), porque o jogo so oferece a volta dali em diante
  volta     ID2109 de novo, pela resposta "gostariamos de voltar a Kuldahar" e a cena BItoKU, do proprio jogo; Exp_Pause 1 ou 2; Hjollder na casa; ninguem para tras; UVLUTHV 0
  kuldahar  ID2100; ninguem para tras; UVLUTHV 0
  taverna   ID1006, pela resposta nova do Hjollder; MURDER_ALARM 0; UVHJOLT diferente de 0 (ele espera la); UVLUTHV 0 (ainda nao falou com o Luth)
  luth      ID1006; UVLUTHV 1 (falou so agora); UVLUTHF 0 ("ainda nao" nao pediu a volta); no registro, a narracao 13 com a frase de quem nao venceu o Heart of Winter
Nomes e de onde sairam: ID9100 = Lonelywood (o destino de CASOS["novo"]; P294); ID2100 = Kuldahar (VOLTA-PELO-LUTH.md:21; provas/provar_easthaven_pelo_mapa.py:23); UVHJOLT
(univo_vidente/lib/hjollder.tph:13), UVLUTHV e UVLUTHF (univo_vidente/dlg/uvluth1.d:2).
Lido na conversa DHJOLLDE em 28/12: a volta a Kuldahar (estado 60) so sai dos estados 49, 53, 58, 75, 79 e 81, isto e, depois do amuleto da tumba (Hjollder_Quest 7 ou mais). Antes disso ele
recusa (estado 43) e ID9100 so liga a ID9200 e ID9500 no mapa: quem aceita o norte nao volta de Lonelywood, no original tambem. A 1a versao voltava por MoveToArea, e ele repetia a chegada a Lonelywood.
Uso: ~/.cache/eet-vaga.sh python3 provar_vitoria_hjollder.py COPIA DESTINO --caso novo [--sem-conserto | --mod] [--so-comparar]      ~3 min por caso (ida-e-volta: so com --mod, ~6 min)
Saida 0 = como descrito; 1 = diferente; 2 = sem prova
"""
import argparse
import re
import struct
import sys
import tempfile
import zlib
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

import provar_ida_ao_vale as t
import roteiro_consertado as rc

sys.path.insert(0, str(Path(__file__).with_name("univo_vidente")))
from instalar import na_copia  # noqa: E402

E = t.r.eval_
TPH = Path(__file__).with_name("vitoria_no_hjollder.tph")
CIDADE = [f"id10{n:02d}" for n in range(17)] + ["id1100"]
COMUM = {"PARTY_IN_ICEWIND_DALE": 1, "BELHIFET_DEAD": 1, "END_PORTAL": 1, "IWDEET_IWD1_COMPLETE": 1, "Join_Posse": 1, "IWD_CHAPTER": 6, "CHAPTER_BREAK_0": 1}  # os dois ultimos: quem venceu ja passou pelo prologo, e sem ele a taverna abre a tela do Prologo
CASOS = {"novo": ({}, "ID9100"),
         "conhecido": ({"Hjollder_Quest": 2, "Hjollder_Delay": 1, "Know_Hjollder": 1, "SPRITE_IS_DEADEVERARD": 1}, "ID9100"),
         "meio": ({"Hjollder_Quest": 5, "Exp_Pause": 1, "Know_Hjollder": 1}, "ID9300"),
         "fim": ({"Hjollder_Quest": 13, "Know_Hjollder": 1, "IWDEET_HOW_COMPLETE": 1, "SPRITE_IS_DEADEVERARD": 1}, None)}
PARADAS = ("casa", "norte", "taverna")
# ele puxa a conversa assim que a equipe chega (visto em 27/12): a prova primeiro adia, salva na casa, e so entao parte
AINDA_NAO = "'Ainda não', 'Para lugar nenhum', 'ainda não estamos prontos', 'Não estamos prontos', 'quando estivermos prontos'"
FALTA = "O povo de Hjollder ainda espera por ajuda"
COM_LUTH = "'Para casa', 'Longe', 'Não temos nada', 'Ainda não. Há o que fazer'"
OUVE = """
uvFalaSemOuvir = uvFala
function uvFala()
  local x = tostring(worldNPCDialogText):gsub('[\\r\\n]', ' ')
  if x ~= uvOuviu then uvOuviu = x uvLog('OUVIU ' .. x) end
  return uvFalaSemOuvir()
end
"""
ADIA = AINDA_NAO + ", 'Talvez alguma outra hora'"  # a recusa de quem ainda nao o conhece (estado 7)
NA_ILHA = "'já fizemos o bastante'"  # se ele puxar a conversa antes da gravacao: despede-se
DE_VOLTA = AINDA_NAO + ", 'Fale de novo sobre', 'gostaríamos de voltar a Kuldahar', 'Obrigado'"  # estados 63, 53 e 60; o adiamento e para o 61, na casa
TAVERNA = "'taverna de Luth'"  # as respostas @262 e @265 do univo_vidente
VAMOS = "'Vamos partir', 'voltar para o norte', 'Vamos voltar ao norte'"
# P294: o caso ida-e-volta. Lonelywood = ID9100 (o destino de CASOS["novo"]); Kuldahar = ID2100 (VOLTA-PELO-LUTH.md:21; provas/provar_easthaven_pelo_mapa.py:23)
IDA_E_VOLTA = "ida-e-volta"
NA_TUMBA = {"Know_Hjollder": 1, "Hjollder_Quest": 8}  # o conselho e a tumba ja feitos: dai em diante ele aceita voltar
PARADAS_IV = (("casa", "ID2109"), ("norte", "ID9100"), ("ilha", "ID9300"), ("volta", "ID2109"), ("kuldahar", "ID2100"), ("taverna", "ID1006"), ("luth", "ID1006"))


def fases(caso, mod=False):
    # UVTEMPO 1 = veio pelo vento de Luth: e so para essa equipe que ele esta na taverna (lib/luth1281.tph)
    poe, _ = CASOS[caso]
    salva = lambda n: [(1000, f"game:SelectAll() game:CenterOnGroupLeader() uvLog('{n}.') " + E("SaveGame(1)")), (5000, f"uvLog('{n} salva.')")]  # noqa: E731
    vai = lambda a: f"game:SelectAll() uvC:MoveToArea('{a}')"  # noqa: E731
    fala = E('ActionOverride("HJOLLDER",StartDialogNoSet(Player1))') if caso != "fim" or mod else ""
    conversa = lambda q: E(f'ActionOverride("{q}",StartDialogNoSet(Player1))')  # noqa: E731
    fim = [(2000, E('SetGlobal("CDOpeningCut","ID1006",1)') + " " + vai("ID1006")), (14000, "uvLog('esperou a taverna')")]
    if mod:
        fim = [(2000, "uvAcha = {'Ainda não'} uvLog('ele espera') " + conversa("uvhjoll")), (9000, "uvLog('disse ainda nao ' .. tostring(Infinity_GetScriptVarInt('UVHJOLT')))"),
               (2000, f"uvAcha = {{{COM_LUTH}}} uvLog('luth') " + conversa("uvluth1")), (20000, "uvLog('ainda aqui')"), (2000, "uvAcha = {'De volta a Kuldahar'} " + conversa("uvhjoll")), (20000, "uvLog('voltou a casa')")]
    return [*t.extras(), (3000, E("ActionOverride(Player1,AddXPObject(Player1,60000))") + " " + " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in {**COMUM, **poe, **({"UVTEMPO": 1} if mod else {})}.items())),
            (4000, f"uvAcha = {{{AINDA_NAO}}} uvLog('parte') " + vai("ID1105")), (30000, "uvLog('esperou a casa')"), *salva("casa"),
            (2000, f"uvAcha = {{{TAVERNA if mod else VAMOS}}} uvLog('chama') " + fala), (45000 if fala else 2000, "uvLog('esperou o norte')"), *salva("norte"),
            *fim, *salva("taverna"), (1000, "uvLog('fim')")]


def fases_ida_e_volta():
    """vence como no caso novo (com o mod), adia, aceita o norte com a conversa original, volta a casa por ele, anda por Kuldahar, volta, pede a taverna e so entao fala com o Luth"""
    salva = lambda n: [(1000, f"game:SelectAll() game:CenterOnGroupLeader() uvLog('{n}.') " + E("SaveGame(1)")), (5000, f"uvLog('{n} salva.')")]  # noqa: E731
    vai = lambda a: f"game:SelectAll() uvC:MoveToArea('{a}')"  # noqa: E731
    conversa = lambda q: E(f'ActionOverride("{q}",StartDialogNoSet(Player1))')  # noqa: E731
    poe = {**COMUM, **CASOS["novo"][0], "UVTEMPO": 1}
    return [*t.extras(), (3000, E("ActionOverride(Player1,AddXPObject(Player1,60000))") + " " + " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in poe.items())),
            (4000, f"uvAcha = {{{ADIA}}} uvLog('parte') " + vai("ID1105")), (60000, "uvLog('esperou a casa')"), *salva("casa"),
            (2000, f"uvAcha = {{{VAMOS}}} uvLog('chama') " + conversa("HJOLLDER")), (45000, "uvLog('esperou o norte')"), *salva("norte"),
            (2000, f"uvAcha = {{{NA_ILHA}}} uvLog('avanca') " + " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in NA_TUMBA.items()) + " " + vai("ID9300")), (15000, "uvLog('esperou a ilha')"), *salva("ilha"),
            (2000, f"uvAcha = {{{DE_VOLTA}}} uvLog('pede a volta') " + conversa("HJOLLDER")), (45000, "uvLog('esperou a casa de novo')"), *salva("volta"),
            (2000, vai("ID2100")), (12000, "uvLog('em kuldahar')"), *salva("kuldahar"),
            (2000, f"uvAcha = {{{AINDA_NAO}}} " + vai("ID2109")), (20000, "uvLog('casa outra vez')"),
            (2000, f"uvAcha = {{{TAVERNA}}} uvLog('pede a taverna') " + conversa("HJOLLDER")), (25000, "uvLog('esperou a taverna')"), *salva("taverna"),
            (2000, f"uvAcha = {{{COM_LUTH}}} uvLog('luth') " + conversa("uvluth1")), (20000, "uvLog('ainda aqui')"), *salva("luth"), (1000, "uvLog('fim')")]


def lua(caso, mod=False):
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    f = fases_ida_e_volta() if caso == IDA_E_VOLTA else fases(caso, mod)
    return t.r.MOTOR + t.vi.conv.FALA + (OUVE if mod else "") + vivo + t.MENUS + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in f) + "}\n"


def passos(mod=False):
    log = lambda n, x="log": f"{x}:UVREF.{n}.salva[.] "  # noqa: E731
    # pula: Escape ate a linha aparecer, por causa do video de abertura do Heart of Winter
    return (t.v.ABRE + log("casa") * 3 + "foto:casa saves:casa,0 " + "log:UVREF.chama espera:8 " + log("norte", "pula") + "foto:norte saves:norte,0 " + ("log:UVREF.ele.espera espera:3 foto:espera log:UVREF.luth espera:7 foto:narra log:UVREF.ainda.aqui " if mod else "") + log("taverna") * 3 + "foto:taverna saves:taverna,0 log:UVREF.fim").split()


def passos_ida_e_volta():
    log = lambda n, x="log": f"{x}:UVREF.{n}.salva[.] "  # noqa: E731
    para = lambda n: log(n) * 3 + f"foto:{n} saves:{n},0 "  # noqa: E731
    return (t.v.ABRE + log("casa") + para("casa") + "log:UVREF.chama espera:8 " + log("norte", "pula") + "foto:norte saves:norte,0 " + para("ilha") + "log:UVREF.pede.a.volta espera:6 foto:pedido " + para("volta") + para("kuldahar")
            + "log:UVREF.pede.a.taverna espera:8 " + para("taverna") + "log:UVREF.luth espera:7 foto:narra log:UVREF.ainda.aqui " + para("luth") + "log:UVREF.fim").split()


def julgar_ida_e_volta(lido, log="", sem=()):
    """lido = {parada: {"area", "equipe", "cinco", "globais", "hjollder"}} das sete gravacoes de PARADAS_IV"""
    if falta := [n for n, _a in PARADAS_IV if n not in lido]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    ruim = [f"o Lua errou: {x}" for x in re.findall(r"UVREF ERRO (.*)", log)[:2]]
    for n, area in PARADAS_IV:
        x = lido[n]
        if x["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x['area']}, esperava {area}")
        elif fora := {k: a for k, a in x["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x["equipe"] != lido["casa"]["equipe"] or len(x["cinco"]) != 5:
            ruim.append(f"{n}: {x['equipe']} na equipe e {len(x['cinco'])} convidados e familiares, esperava {lido['casa']['equipe']} e 5")
        if n != "luth" and x["globais"].get("uvluthv", 0):
            ruim.append(f"{n}: a equipe ja tinha falado com o Luth depois da vitoria (UVLUTHV {x['globais']['uvluthv']})")
    for n in ("casa", "volta"):
        if lido[n]["hjollder"] != "ID2109":
            ruim.append(f"{n}: o Hjollder nao esta na casa: {lido[n]['hjollder']}")
    if lido["volta"]["globais"].get("exp_pause", 0) not in (1, 2):
        ruim.append(f"volta: a equipe nao voltou pela conversa do Hjollder (Exp_Pause {lido['volta']['globais'].get('exp_pause', 0)})")
    g = lido["taverna"]["globais"]
    if g.get("murder_alarm"):
        ruim.append("a cidade esta hostil: MURDER_ALARM ligado")
    if not g.get("uvhjolt", 0):
        ruim.append("na taverna, o Hjollder nao esta esperando (UVHJOLT 0)")
    g = lido["luth"]["globais"]
    if g.get("uvluthv", 0) != 1:
        ruim.append(f"luth: a conversa com o Luth nao aconteceu (UVLUTHV {g.get('uvluthv', 0)})")
    if g.get("uvluthf", 0):
        ruim.append('luth: "ainda nao" pediu a volta')
    ruim += [diz for x, diz in (("taverna de Luth", "a resposta nova nao apareceu na conversa do Hjollder"), ("A este ano não se volta", "Luth nao fez a narracao 13"),
                                (FALTA, "a frase do Heart of Winter nao apareceu")) if x not in log]
    if sem:
        ruim.append(f"sem a barra de baixo em: {', '.join(sem)} (a equipe esta presa)")
    if not re.search(r"UVREF fim\b", log):
        ruim.append("a interface nao ficou a vista ate o fim")
    return ruim


def julgar(caso, lido, log="", sem=(), mod=False):
    """lido = {parada: {"area", "equipe", "cinco": {nome: area}, "globais", "hjollder": area ou None}}"""
    if falta := [n for n in PARADAS if n not in lido]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    destino = "ID1006" if mod else CASOS[caso][1]
    ruim = [f"o Lua errou: {x}" for x in re.findall(r"UVREF ERRO (.*)", log)[:2]]
    for n, area in zip(PARADAS, ("ID2109", destino or "ID2109", "ID2109" if mod else "ID1006")):
        x = lido[n]
        if x["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x['area']}, esperava {area}")
        elif fora := {k: a for k, a in x["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x["equipe"] != lido["casa"]["equipe"] or len(x["cinco"]) != 5:
            ruim.append(f"{n}: {x['equipe']} na equipe e {len(x['cinco'])} convidados e familiares, esperava 5 e 5")
    if lido["casa"]["hjollder"] != "ID2109":
        ruim.append(f"o Hjollder nao esta na casa: {lido['casa']['hjollder']}")
    if lido["taverna"]["globais"].get("murder_alarm"):
        ruim.append("a cidade esta hostil: MURDER_ALARM ligado")
    if mod:
        ruim += [diz for x, diz in (("taverna de Luth", "a resposta nova nao apareceu na conversa do Hjollder"), ("Eu espero aqui", "ele nao esperava na taverna"), ("disse ainda nao 2", '"Ainda nao" mudou a espera dele'),
                                    ("A este ano não se volta", "Luth nao fez a narracao 13"), ("De volta a Kuldahar", "faltou a resposta da volta")) if x not in log]
        if (FALTA in log) != (caso != "fim"):
            ruim.append("a frase do Heart of Winter " + ("apareceu para quem o venceu" if caso == "fim" else "nao apareceu"))
    if sem:
        ruim.append(f"sem a barra de baixo em: {', '.join(sem)} (a equipe esta presa)")
    if not re.search(r"UVREF fim\b", log):
        ruim.append("a interface nao ficou a vista ate o fim")
    return ruim


def sem_barra(partida, paradas=PARADAS):
    """paradas cuja foto nao tem a barra de baixo. O modo de cena a esconde sem passar por Infinity_PopMenu, e o log nao acusa (caso fim, 27/12, 01h00). O canto esquerdo e igual ao da primeira foto quando ela esta la"""
    canto = lambda n: Image.open(partida / f"{n}.png").convert("L").crop((0, 525, 155, 590))  # noqa: E731
    return [n for n in paradas if (partida / f"{n}.png").exists() and ImageStat.Stat(ImageChops.difference(canto("carregou"), canto(n))).mean[0] > 15]


def na_casa(save):
    """o Hjollder esta entre os atores da id2109 guardada no save?"""
    b = next(x for x in Path(save).iterdir() if x.suffix.lower() == ".sav").read_bytes()
    o = 8
    while o < len(b):
        n, = struct.unpack_from("<I", b, o)
        tam, = struct.unpack_from("<I", b, o + 8 + n)
        if b[o + 4:o + 4 + n].split(b"\0")[0].lower() == b"id2109.are":
            d = zlib.decompress(b[o + 12 + n:o + 12 + n + tam])
            at, = struct.unpack_from("<I", d, 0x54)
            return any(d[at + 272 * i:at + 272 * i + 32].split(b"\0")[0].lower() == b"hjollder" for i in range(struct.unpack_from("<H", d, 0x58)[0]))
        o += 12 + n + tam
    return False


def ler(destino, paradas=PARADAS):
    out = {}
    for n in paradas:
        if s := t.v.ultimo(destino / "partida" / n):
            g = t.p.ler(s)
            x = t.vi.pas.ler(s)
            out[n] = {"area": x["area"].upper(), "equipe": len(x["fichas"]), "cinco": {k: y["area"].upper() for k, y in t.os_cinco(g).items()}, "globais": {k.lower(): z for k, z in g["globais"].items()},
                      "hjollder": "ID2109" if na_casa(s) else None}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", choices=[*CASOS, IDA_E_VOLTA], required=True)
    ap.add_argument("--sem-conserto", action="store_true")
    ap.add_argument("--mod", action="store_true", help="com o univo_vidente inteiro instalado na copia")
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if a.caso == IDA_E_VOLTA:
        return ida_e_volta(a)
    if a.mod and not a.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, na_copia(a.copia, Path(tmp) / "jogo"):
            t.p.jogar(a, lua(a.caso, True), passos(True), 4)
    elif not a.so_comparar:
        novos = {} if a.sem_conserto else {f"{n}.bcs": b for n, (b, _t) in rc.consertar(a.copia, TPH, ["id1105", "id9603", "id2109", *CIDADE], juntos=("idlu2109.bcs",)).items()}
        ov = a.copia / "override"
        ha = {x.name.lower(): x for x in ov.iterdir()}
        antes = {n: ha[n].read_bytes() if n in ha else None for n in novos}
        try:
            for n, b in novos.items():
                if b:
                    ha.get(n, ov / n).write_bytes(b)
            t.p.jogar(a, lua(a.caso), passos(), 4)
        finally:
            for n, b in antes.items():
                if b is not None:
                    ha[n].write_bytes(b)
                else:
                    (ov / n).unlink(missing_ok=True)
    lido = ler(a.destino)
    for n, x in lido.items():
        print(f"{n}: {x['area']}, {x['equipe']} na equipe, {x['cinco']}, Hjollder em {x['hjollder']}, missao {x['globais'].get('hjollder_quest', 0)}, alarme {x['globais'].get('murder_alarm', 0)}")
    ruim = julgar(a.caso, lido, (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"), sem_barra(a.destino / "partida"), a.mod)
    print(*ruim or [f"{a.caso}: como descrito"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


def ida_e_volta(a):
    """o caso P294, so com o univo_vidente inteiro na copia"""
    if not a.mod or a.sem_conserto:
        print("SEM PROVA: o caso ida-e-volta so existe com --mod (a resposta da taverna e a do univo_vidente)")
        return 2
    if not a.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, na_copia(a.copia, Path(tmp) / "jogo"):
            t.p.jogar(a, lua(IDA_E_VOLTA, True), passos_ida_e_volta(), 4)
    registro = a.destino / "partida/jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: nao ha registro da partida em {registro}")
        return 2
    nomes = [n for n, _a in PARADAS_IV]
    lido = ler(a.destino, nomes)
    for n, x in lido.items():
        g = x["globais"]
        print(f"{n}: {x['area']}, {x['equipe']} na equipe, {x['cinco']}, Hjollder em {x['hjollder']}, missao {g.get('hjollder_quest', 0)}, pausa {g.get('exp_pause', 0)}, "
              f"UVLUTHV {g.get('uvluthv', 0)}, UVLUTHF {g.get('uvluthf', 0)}, UVHJOLT {g.get('uvhjolt', 0)}, alarme {g.get('murder_alarm', 0)}")
    ruim = julgar_ida_e_volta(lido, registro.read_text(encoding="utf-8", errors="replace"), sem_barra(a.destino / "partida", nomes))
    print(*ruim or ["ida-e-volta: venceu, foi ao norte, voltou a casa pela conversa do Hjollder, andou por Kuldahar, pediu a taverna e so la falou com o Luth"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
