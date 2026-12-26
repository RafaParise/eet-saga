#!/usr/bin/env python3
"""provar_colchetes.py - P19, numa COPIA: a instrucao ao dublador entre colchetes no meio da fala ("[Slightly dismissive]", "[Frunce a testa.]") aparece na tela? (pc-linux, 25/12/2026)

Uma pessoa de prova diz as falas de VERDADE, uma por vez, na janela de conversa do jogo; depois a mesma fala sai em cima da cabeca e no diario de mensagens.
O programa le o texto que o motor entrega a janela (worldNPCDialogText), a resposta (worldPlayerDialogChoices) e a caixa de mensagens (combatLog); as fotos mostram a tela.
Controle: a fala 269211, da Beamdog, escreve \\[ onde quer o colchete VISIVEL.
Uso: python3 provar_colchetes.py COPIA DESTINO [--so-comparar]      1 partida, ~1 min. OLHAR AS FOTOS.
Saida 0 = nenhuma instrucao aparece; 1 = aparece; 2 = falta prova.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_talentos as t

p, v, mm, r, E = t.p, t.v, t.mm, t.r, t.E
FALAS = {278585: "Everard, Icewind Dale 1", 287868: "Oswald, Icewind Dale 2", 288018: "Oswald, longa", 269211: "controle: colchete visivel"}
RESPOSTA, CONTROLE = 287868, 269211
SINAL = re.compile(r"(?<!\\)\[[^\[\]]{2,}\]")  # \[ e de proposito
QUEM = "uvcolch"
VE = r"""
function uvVe(i)
  uvLog('FALA ' .. i .. ' |' .. (tostring(worldNPCDialogText):gsub('[\r\n]+', '; ')) .. '|')
  local o = worldPlayerDialogChoices and worldPlayerDialogChoices[1]
  uvLog('RESPOSTA ' .. i .. ' |' .. (tostring(o and o.text):gsub('[\r\n]+', '; ')) .. '|')
end
function uvSegue() local o = worldPlayerDialogChoices[1] if o then worldScreen:OnDialogReplyClick(o.marker) end end
function uvCaixa() for i, z in ipairs(combatLog) do uvLog('CAIXA |' .. (tostring(z):gsub('[\r\n]+', '; ')) .. '|') end end
"""


def conversa():
    """um .dlg com um estado por fala, em fila; a resposta de cada um tambem e uma fala com colchete"""
    n = len(FALAS)
    est, tra = 0x34, 0x34 + 16 * n
    gat = tra + 32 * n
    texto = b"True()"
    b = struct.pack("<8s11I", b"DLG V1.0", n, est, n, tra, gat, 1, gat + 8, 0, gat + 8, 0, 0)
    b += b"".join(struct.pack("<IIIi", f, i, 1, 0 if i == 0 else -1) for i, f in enumerate(FALAS))
    b += b"".join(struct.pack("<IiiII8sI", 1 | (8 if i == n - 1 else 0), RESPOSTA, -1, 0, 0, b"" if i == n - 1 else QUEM.upper().encode(), 0 if i == n - 1 else i + 1) for i in range(n))
    return b + struct.pack("<II", gat + 8, len(texto)) + texto


def gente(molde):
    b = bytearray(t.bicho(molde, QUEM, t.IMORTAL, {0x271: 1, 0x272: 1}))
    b[0x2CC:0x2D4] = QUEM.upper().encode().ljust(8, b"\0")
    return {QUEM + ".cre": bytes(b), QUEM + ".dlg": conversa()}


def fases():
    out = [(800, "uvLog('comeca')"), (300, E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{QUEM}",Myself,[40.30]))')), (2000, E(f'ActionOverride("{QUEM}",StartDialogueNoSet(Player1))')), (3500, "uvLog('abriu')")]
    for i, f in enumerate(FALAS):
        out += [(700, f"uvVe({f})"), (300, f"uvLog('tela{i}.')"), (2500, "uvSegue()")]
    return out + [(1500, E(f'ActionOverride("{QUEM}",DisplayStringHead(Myself,{next(iter(FALAS))}))')), (900, "uvLog('cabeca.')"), (2500, "uvCaixa()"), (500, "uvLog('fim')")]


def ler(log):
    """({fala: texto na janela}, {fala: texto da resposta}, [linhas da caixa de mensagens])"""
    um = lambda q: {int(i): z for i, z in re.findall(rf"UVREF {q} (\d+) \|(.*)\|", log)}  # noqa: E731
    return um("FALA"), um("RESPOSTA"), re.findall(r"UVREF CAIXA \|(.*)\|", log)


def limpo(z):
    return re.sub(r"\^0x\w{8}|\^-", "", z)


def julgar(lido, tlk):
    """[(certo? ou None, texto)]"""
    janela, resposta, caixa = lido
    out = []
    for f, quem in FALAS.items():
        miolo = max(re.split(r"\\?\[[^\]]*\]|[\r\n]+", tlk[f]), key=len).strip()[:40]  # um pedaco da fala fora do colchete: prova que a tela e a certa
        onde = {"janela": janela.get(f), "resposta": resposta.get(f), "mensagens": next((z for z in caixa if miolo in z), None)}
        for lugar, z in onde.items():
            pedaco = max(re.split(r"\[[^\]]*\]", tlk[RESPOSTA]), key=len).strip()[:30] if lugar == "resposta" else miolo
            if z is None or pedaco not in z:
                out.append((None, f"{quem} ({f}), {lugar}: a fala nao foi lida ({str(z)[:60]!r})"))
            elif f == CONTROLE and lugar != "resposta":
                out.append(("[" in z, f"{quem} ({f}), {lugar}: {limpo(z)[:70]!r}"))
            else:
                achou = SINAL.findall(z)
                out.append((not achou, f"{quem} ({f}), {lugar}: {'APARECE ' + ' '.join(achou) if achou else 'nao aparece'}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    x = mm.gm.Leitor(o.copia)
    if not o.so_comparar:
        arq = gente(mm.alvo(x, "a"))
        passos = "log:UVREF.abriu " + " ".join(f"log:UVREF.tela{i}[.] foto:fala{i}" for i in range(len(FALAS))) + " log:UVREF.cabeca[.] foto:cabeca log:UVREF.fim"
        try:
            for n, b in arq.items():
                (o.copia / "override" / n).write_bytes(b)
            for z in p.rodar(o.copia, o.destino, {"colchetes": fases()}, {"colchetes": passos}, juntos=1, extra=VE).values():
                print(*(y for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (o.copia / "override" / n).unlink(missing_ok=True)
    log = o.destino / "colchetes/jogo.log"
    js = julgar(ler(log.read_text(errors="replace") if log.exists() else ""), x.tlk)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
