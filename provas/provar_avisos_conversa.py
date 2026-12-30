#!/usr/bin/env python3
"""provar_avisos_conversa.py - P285, numa COPIA com avisos_passagens.tph: as duas notas que saem dentro de conversa, com a conversa feita pela tela.

Melissan (sarmel01): Gromnir morto no enredo, as respostas ate a fala 54. Oswald (11oswald): o proprio, na IW5303, com a cena de chegada marcada como ja
vista (na cena o relogio da prova para) e sem as harpias, que matam o protagonista do save-base antes da conversa (27/12); a equipe responde que quer um momento e fala com ele de novo: quem fica, ficou. A nota se le no diario do save.
Uso: python3 provar_avisos_conversa.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~3 min)
Saida 0 = certo; 1 = nota ausente, adiantada, ou o Oswald partiu; 2 = a partida nao acabou.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))
import diario_saga as d  # noqa: E402
import provar_convite as conv  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_gatilhos_area as ga  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

FICA = "momento para nos recuperarmos"
QUEM = {"melissan": "sarmel01", "oswald": "11oswald"}
SAVES = ("antes", "melissan", "oswald")


def fases():
    """[(ms de folga DEPOIS, Lua)]"""
    ev = r.eval_
    salva = ev("SaveGame(1)")
    poe = " ".join(ev(x) for x in ('SetGlobal("TalkedSarMel01","GLOBAL",1)', 'SetGlobal("MelissanJob","GLOBAL",1)', 'SetGlobal("SPRITE_IS_DEADgromnir","GLOBAL",1)',
                                   'SetGlobal("Mel01GromnirDeath","GLOBAL",0)', 'SetGlobal("53Talked_to_Oswald","GLOBAL",0)'))
    # o Oswald se esconde ao nascer e so aparece com todos os inimigos da area mortos (53uhom.bcs)
    mortos = " ".join(ev(f'SetGlobal("SPRITE_IS_DEAD{q}","GLOBAL",{n})') for q, n in (("Majrash", 1), ("Mirabel", 1), ("5303Harpy", 11), ("5303Earth_Elmntl", 5)))
    oswald = "uvLog('chama o Oswald') " + ev('ActionOverride(Player1,PlayerDialogue("Oswald"))')
    return [(6000, poe + " " + salva), (2500, "uvUltima = true uvAcha = {} uvC:CreateCreature('mel01')"),
            (12000, ev('ActionOverride("mel01",StartDialogNoSet(Player1))')), (6000, salva),
            (9000, mortos + " game:SelectAll() uvC:MoveToArea('IW5303')"), (3000, ev("ActionOverride(Player1,JumpToPoint([960.690]))") + " " + ev("MoveViewObject(Player1,INSTANT)")),
            (12000, f"uvAcha = {{'{FICA}'}} " + oswald), (6000, salva), (12000, oswald), (1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + conv.FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    f = "log:UVREF.fase.{}[.] ".format
    return (v.ABRE + f(1) + "saves:antes,1 " + f(3) + "log:responde espera:2 foto:conversa-melissan " + f(4) + "saves:melissan,2 foto:depois-melissan "
            + f(5) + "espera:6 foto:chegou " + f(7) + "espera:3 foto:conversa-oswald " + f(8) + "saves:oswald,3 foto:depois-oswald " + f(9) + "log:UVREF.fim").split()


def notas(copia):
    """{quem: numero da nota no dialog.tlk}, lido da propria conversa: a copia manda, nao um numero escrito aqui"""
    out = {}
    for quem, dlg in QUEM.items():
        arq = next((x for x in (copia / "override").iterdir() if x.name.lower() == f"{dlg}.dlg"), None)
        x = re.search(rb"DisplayStringHead\(Player1,\d+\)\s*AddJournalEntry\((\d+),INFO\)", arq.read_bytes()) if arq else None
        out[quem] = int(x[1]) if x else None
    return out


def comparar(log, diarios, ref):
    """diarios = {save: refs do diario}"""
    ruim = [f"{q}: a conversa nao tem a nota" for q, n in ref.items() if n is None]
    if ruim:
        return ruim
    ruim = [f"{q}: a nota ja estava no diario antes da conversa" for q, n in ref.items() if n in diarios["antes"]]
    if ref["oswald"] in diarios["melissan"]:
        ruim.append("oswald: a nota veio antes de falar com ele")
    ruim += [f"{q}: sem nota no diario depois da conversa" for q, n in ref.items() if n not in diarios[q]]
    if len(re.findall(f"UVREF responde .*{FICA}", log)) != 2:
        ruim.append("oswald: pedir um momento nao deixou a equipe falar com ele de novo")
    return ruim


def so_com(are, fichas):
    """a area so com os atores destas fichas (.cre)"""
    (o,), (n,) = struct.unpack_from("<I", are, 0x54), struct.unpack_from("<H", are, 0x58)
    todos = [are[o + 0x110 * i:o + 0x110 * (i + 1)] for i in range(n)]
    fica = [x for x in todos if x[0x80:0x88].split(b"\0")[0].decode("latin-1").upper() in fichas]
    out = bytearray(are)
    out[o:o + 0x110 * len(fica)] = b"".join(fica)
    struct.pack_into("<H", out, 0x58, len(fica))
    return bytes(out)


def jogar(a):
    """a IW5303 da copia fica com a cena vista e sem inimigos so enquanto a partida roda"""
    are = next(x for x in (a.copia / "override").iterdir() if x.name.lower() == "iw5303.are")
    era = are.read_bytes()
    try:
        are.write_bytes(ga.com_variaveis(so_com(era, {"53OSWALD", "53MARALI"}), {"Played_Cutscene": 1}))
        p.jogar(a, lua(), passos(), 5)
    finally:
        are.write_bytes(era)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        jogar(a)
    pasta = a.destino / "partida"
    arq = pasta / "jogo.log"
    log = arq.read_text(encoding="utf-8", errors="replace") if arq.exists() else ""
    if "UVREF fim" not in log or not all((pasta / s).is_dir() for s in SAVES):
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    diarios, antes = {}, None
    for s in SAVES:
        novo = pe.novo_em(pasta / s, antes)
        if not novo:
            print(f"SEM PROVA: nenhum save novo em {s}")
            return 2
        diarios[s], antes = set(d.ler(novo)["diario"]), pasta / s
    ruim = comparar(log, diarios, notas(a.copia))
    print(*ruim or ["as duas notas entraram no diario na conversa, e pedir um momento ao Oswald deixou ficar"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
