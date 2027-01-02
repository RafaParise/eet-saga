#!/usr/bin/env python3
"""provar_espada_myrloch.py - P82, em partida, numa COPIA: quem recebe a Espada de Myrloch melhorada, o grupo ou o Telanis? (Icewind Dale 1, Mao Decepada, ID5004)

Um bardo entra no grupo com a espada (myrloch) e a balada (cddaen). O Telanis fala duas vezes com o Player1: a 1a o apresenta, na 2a aparece o pedido de tocar a balada.
Ele toca (CDDaen vai a 6), o espectro nasce, conversa com ele, toma as duas do grupo e da cdmyr e cddaen2. O certo e as duas com o Player1, uma de cada, e nenhuma das antigas em lugar nenhum.
Defeito de fabrica: o espectro da a LastTalkedToBy, que ali e o Telanis. Por isso, numa copia SEM o conserto esta prova tem de sair 1 e dizer que ficaram com ele; e o controle dela.
Controle jogado em 02/01/2027 na _prova-leva21, sem o 2960: saida 1, as duas no Telanis.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_espada_myrloch.py COPIA DESTINO [--base SAVE] [--so-comparar]     (~2 min)
Saida 0 = as duas com o Player1; 1 = a conversa acabou e nao estao; 2 = sem prova (o bardo nao entrou, faltou item na entrada, a conversa nao comecou ou nao acabou).
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_devolvidos as dev  # noqa: E402
import provar_guerra as gue  # noqa: E402
import provar_uso_na_volta as uv  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, AREA, BARDO = p.r.eval_, "ID5004", "UVBARDO"
ANTIGAS, NOVAS = ("myrloch", "cddaen"), ("cdmyr", "cddaen2")
PEDIDO = 283820  # a resposta que pede ao Telanis que toque a balada; a 1a conversa nao a tem, e sai pela ultima
AO_LADO = ("[376.1542]", "[424.1530]")  # chao livre a 50 passos dele
ESPERA = 20  # leituras de CDDaen, uma a cada 2 s; o relogio das fases para enquanto a conversa anda
FALA = """
uvFalas = 0
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvDito < 700 then return '' end
  uvDito, uvFalas = t, uvFalas + 1
  local n = #worldPlayerDialogChoices
  if n == 0 then worldScreen:StepDialog() return '' end
  for i = 1, n do
    if string.find(tostring(worldPlayerDialogChoices[i].text), uvPede, 1, true) then n = i uvLog('pediu a balada') end
  end
  worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker)
  return ''
end
"""


def fases(pedido):
    no_bardo = lambda acao: E(f'ActionOverride("{BARDO}",{acao})')  # noqa: E731
    # Player1,Dialogue("telanis") pelo console nao abre nada, mesmo ao lado dele (02/01/2027); quem abre e ele, com o dialogo que ja tem
    fala = (9000, E('ActionOverride("telanis",StartDialogNoSet(Player1))'))
    diz = (500, "uvLog('falas ' .. uvFalas)")
    out = [(1000, f"uvPede = [[{pedido}]] uvLog('comeca')"),
           (2500, f"C:CreateCreature('{BARDO}') " + no_bardo("SetNumTimesTalkedTo(1)") + " " + no_bardo("JoinParty()"))]
    out += [(700, no_bardo(f'GiveItemCreate("{i}",Myself,{1000 if i == "cddaen" else 0},0,0)')) for i in ANTIGAS]
    out += [(12000, f"game:SelectAll() uvC:MoveToArea('{AREA}')"),
            (3000, E(f"ActionOverride(Player1,JumpToPoint({AO_LADO[0]}))") + " " + no_bardo(f"JumpToPoint({AO_LADO[1]})")),
            (6000, E("SaveGame(1)")), (500, "uvLog('gravou 1.')"), fala, diz, (700, E('ActionOverride("telanis",SetNumTimesTalkedTo(1))')), fala, diz]
    out += [(2000, "uvLog('CDDaen ' .. uvLe('CDDaen'))")] * ESPERA
    return out + [diz, (6000, E("SaveGame(1)")), (500, "uvLog('gravou 2.')"), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.gravou.1[.] " * 2 + "saves:p1,1 " + "log:UVREF.gravou.2[.] " * 4 + "saves:p2,2 log:UVREF.fim foto:fim"  # cada log espera 40 s


def na_area(are):
    """{nome do ator: itens} de quem esta na area do save, com a ficha guardada nela"""
    o, = struct.unpack_from("<I", are, 0x54)
    out = {}
    for i in range(struct.unpack_from("<H", are, 0x58)[0]):
        a = are[o + 0x110 * i:o + 0x110 * (i + 1)]
        de, tam = struct.unpack_from("<II", a, 0x88)
        if tam and are[de:de + 4] == b"CRE ":
            out.setdefault(a[:32].split(b"\0")[0].decode("latin1"), []).extend(gue.mochila(are[de:de + tam]))
    return out


def equipe(save):
    """{"Player1" ou o nome interno: itens}"""
    todos, chefe = can.equipe(save)
    return {"Player1" if f == chefe else n: gue.mochila(f) for n, f in todos.items()}


def do_disco(save):
    return next(f for f in save.iterdir() if f.name.lower() == "baldur.sav").read_bytes()


def onde(item, gente):
    return [q for q, tem in gente.items() for i in tem if i == item]


def julgar(linhas, antes, depois, area):
    """(saida, [texto]). antes, depois = {quem da equipe: itens}, None sem save; area = {ator: itens} no save do fim"""
    if "fim" not in linhas or antes is None or depois is None:
        return 2, ["SEM PROVA: a partida nao chegou ao fim, ou faltou um save"]
    if BARDO not in antes or BARDO not in depois:
        return 2, ["SEM PROVA: o bardo nao esta na equipe"]
    if ruim := [i for i in ANTIGAS if onde(i, antes) != [BARDO]] + [i for i in NOVAS if onde(i, antes)]:
        return 2, [f"SEM PROVA: na entrada, {i} com {onde(i, antes) or 'ninguem'}" for i in ruim]
    if "pediu a balada" not in linhas:
        return 2, ["SEM PROVA: a resposta que pede a balada nao apareceu"]
    valores = [int(x.split()[1]) for x in linhas if x.startswith("CDDaen ")]
    # o espectro poe 99 no fim da conversa; o roteiro dele zera e o desfaz logo depois
    if valores[-1:] not in ([0], [99]) or any(onde(i, depois) for i in ANTIGAS):
        return 2, [f"SEM PROVA: a conversa do espectro nao acabou, CDDaen = {valores}, com a equipe ainda {[i for i in ANTIGAS if onde(i, depois)]}"]
    ruim = []
    for i in NOVAS:
        dele, fora = onde(i, depois), onde(i, area)
        if dele != ["Player1"] or fora:
            ruim.append(f"{i}: na equipe com {', '.join(dele) or 'ninguem'}; fora dela com {', '.join(fora) or 'ninguem'}; o certo e uma so, com o Player1")
    ruim += [f"{i}: a antiga ficou com {', '.join(onde(i, area))}" for i in ANTIGAS if onde(i, area)]
    return (1, ruim) if ruim else (0, [f"{' e '.join(NOVAS)} com o Player1, uma de cada, e as antigas sairam"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        copia = o.copia.resolve()
        l = Leitor(copia)
        g = l.ler("garric", "cre")
        bardo = uv.molde(g, BARDO, g[0x234], struct.unpack_from("<I", g, 0x18)[0])
        p.rodar(copia, o.destino, {"espada": fases(l.txt(PEDIDO))}, {"espada": PASSOS}, base=o.base, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra=FALA,
                postos={copia / "override" / f"{BARDO.lower()}.cre": bardo}, prazo=420)
    log = o.destino / "espada/jogo.log"
    linhas = [z.split("UVREF ", 1)[1].strip() for z in log.read_text(errors="replace").splitlines() if "UVREF " in z] if log.is_file() else []
    saves = [v.ultimo(o.destino / "espada" / x) for x in ("p1", "p2")]
    antes, depois = (equipe(s) if s else None for s in saves)
    are = dev.do_sav(do_disco(saves[1]), f"{AREA}.ARE") if saves[1] else None
    if saves[1] and not are:
        print(f"SEM PROVA: o save do fim nao traz a {AREA}")
        return 2
    saida, texto = julgar(linhas, antes, depois, na_area(are) if are else {})
    print(*texto, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
