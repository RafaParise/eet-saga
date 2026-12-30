#!/usr/bin/env python3
"""provar_conversas_iwd.py - P174, numa COPIA: as conversas do consertos_iwd_conversas.d na tela, com a conversa velha e com a consertada (univo-core, 26/12/2026)

Um vizinho de prova recebe a conversa DE VERDADE (DEDION, DVEXING...), as variaveis do momento da historia sao postas a mao e o jogo abre a conversa. O programa escolhe as respostas do caminho e anota
o que a tela oferece no fim. Caso bom = a velha NAO tem o que falta e a consertada tem. Nao prova que a historia leva a esse momento: isso so jogando.
Uso: python3 provar_conversas_iwd.py COPIA DESTINO --novos PASTA_COM_OS_DLG [--casos edion,denaini] [--so-comparar]      1 partida por caso e por conversa, ate 1 min cada.
Saida 0 = todos os casos bons; 1 = algum diferente; 2 = falta prova.
"""
import argparse
import re
import sys
from pathlib import Path

import ler_conversa
import provar_talentos as t

p, v, mm, r, E = t.p, t.v, t.mm, t.r, t.E
QUEM = "uvfala"
FALOU = "NumTimesTalkedTo(0)"
# {caso: (conversa, ja falou?, {variavel: valor}, estado de entrada, estado em que se olha, o que se olha)}
#   ("oferece", estado, saida)  a resposta tem de estar na tela;  ("novo", n) a resposta de numero n+1 que so a consertada tem;  ("vai", estado, saida, destino) escolher e cair na fala;  ("marca", estado, saida, variavel)
CASOS = {
    "edion": ("DEDION", 0, {"Hjollder_Quest": 4}, "0", ("oferece", "0", 0)),
    "vexing": ("DVEXING", 1, {"Vexed_Quest": 1, "Kill_Innocent": 1}, "9", ("oferece", "9", 2)),
    "planar": ("DPLANAR", 0, {"Hjollder_Quest": 4}, "69", ("oferece", "69", 2)),
    "baldemar": ("DBALDEMR", 0, {"ID9200_revealed": 1}, "0", ("oferece", "1", 2)),
    "tarnelm": ("DTARNELM", 0, {}, "0", ("novo", "4", 3)),
    "denaini": ("DDENAINI", 0, {"SPRITE_IS_DEADSH_Cleric_Dead": 25}, "0", ("vai", "12", 2, "19")),
    "valesti": ("DVALESTI", 1, {"ArboretumStoryRead": 1}, "8", ("marca", "8", 1, "ArborQuestGiveN")),
}
LUA = r"""
function uvLimpo(z) return (tostring(z):gsub('[\r\n]+', '; ')) end
function uvTela(q)
  uvLog('FALA ' .. q .. ' |' .. uvLimpo(worldNPCDialogText) .. '|')
  local n = worldPlayerDialogChoices and #worldPlayerDialogChoices or 0
  for i = 1, n do uvLog('OPCAO ' .. q .. ' |' .. uvLimpo(worldPlayerDialogChoices[i].text) .. '|') end
  if n == 0 then uvLog('OPCAO ' .. q .. ' ||') end
end
function uvDiz(z)
  for i, c in ipairs(worldPlayerDialogChoices or {}) do if string.find(uvLimpo(c.text), z, 1, true) then uvLog('disse |' .. z .. '|') worldScreen:OnDialogReplyClick(c.marker) return end end
  uvLog('SEM RESPOSTA |' .. z .. '|')
end
"""


def miolo(z):
    """um pedaco da fala sem o que o jogo troca (<GABBER>) nem quebra de linha"""
    return max(re.split(r"<[^>]*>|[\r\n]+|\[[^\]]*\]", z), key=len).strip()[:60]


def caminho(d, de, ate):
    """[(estado, saida)] so por respostas sem condicao ou com variavel ainda em 0, o mais curto"""
    fila, visto = [(de, [])], {de}
    while fila:
        e, c = fila.pop(0)
        if e == ate:
            return c
        for i, (cond, fala, _, vai) in enumerate(d[e]):
            z = vai.removeprefix("GOTO ")
            if all(re.fullmatch(r'Global\("\w+","GLOBAL",0\)', y) for y in cond.split()) and fala is not None and vai.startswith("GOTO") and z not in visto:
                visto.add(z)
                fila.append((z, [*c, (e, i)]))
    raise ValueError(f"sem caminho de {de} a {ate}")


def fases(caso, d, fala, tlk):
    """d = a conversa lida; fala(estado) = numero da fala do estado"""
    _, ja, poe, entra, (que, onde, saida, *_) = CASOS[caso]
    diz = lambda e, i: (2500, "uvDiz([==[" + miolo(tlk[d[e][i][1]]) + "]==])")  # noqa: E731
    out = [(800, "uvLog('comeca')"), (500, " ".join(E(f'SetGlobal("{k}","GLOBAL",{n})') for k, n in poe.items()) or "uvLog('nada')"),
           (2000, E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{QUEM}",Myself,[40.30]))')), (600, E(f'ActionOverride("{QUEM}",SetNumTimesTalkedTo({ja}))')),
           (3500, E(f'ActionOverride("{QUEM}",StartDialogueNoSet(Player1))'))]
    out += [diz(e, i) for e, i in caminho(d, entra, onde)] + [(300, "uvTela('fim')"), (600, "uvLog('tela.')")]
    if que in ("vai", "marca"):
        out += [diz(onde, saida), (300, "uvTela('depois')")]
    if que == "marca":
        out += [(300, f"uvLog('marca ' .. uvLe('{CASOS[caso][4][3]}'))")]
    return out + [(900, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(caso, linhas, d, falas, tlk):
    """(tem? ou None, texto)"""
    que, onde, saida, *mais = CASOS[caso][4]
    log = "\n".join(linhas)
    tela = {q: miolo_ for q, miolo_ in re.findall(r"FALA (\w+) \|(.*)\|", log)}
    ops = re.findall(r"OPCAO fim \|(.*)\|", log)
    if "SEM RESPOSTA" in log and que in ("oferece", "novo") or "fim" not in tela or miolo(tlk[falas[onde]]) not in tela["fim"]:
        return None, f"a conversa nao chegou ao estado {onde}: {tela} {re.findall('SEM RESPOSTA.*', log)}"
    if que == "oferece":
        z = miolo(tlk[d[onde][saida][1]])
        return any(z in o for o in ops), f"'{z}' entre {len(ops)} respostas"
    if que == "novo":
        return len(ops) > saida, f"{len(ops)} respostas: {[o[:45] for o in ops]}"
    if que == "vai":
        z = miolo(tlk[falas[mais[0]]])
        return z in tela.get("depois", ""), f"depois de responder, a tela diz '{tela.get('depois', '')[:60]}'"
    n = re.search(r"marca (\d+)", log)
    return (None, "a variavel nao foi lida") if not n else (int(n[1]) == 1, f"{mais[0]} = {n[1]}")


def falas_de(texto):
    texto = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
    return {e: int(n) for e, n in re.findall(r"THEN BEGIN (\S+)[^\n]*\n\s*SAY #(\d+)", texto)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--novos", type=Path, required=True)
    ap.add_argument("--desmontados", type=Path, default=Path.home() / ".cache/dlg-iwd", help="os .d da conversa velha")
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    x, quais = mm.gm.Leitor(o.copia), o.casos.split(",")
    lidas = {c: (o.desmontados / f"{CASOS[c][0]}.d").read_text(encoding="utf-8", errors="replace") for c in quais}
    ds, fs = {c: ler_conversa.ler(z) for c, z in lidas.items()}, {c: falas_de(z) for c, z in lidas.items()}
    if not o.so_comparar:
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        over = {z.name.lower(): z for z in (o.copia / "override").iterdir()}
        for c in quais:
            for qual in ("velha", "nova"):
                alvo = over[CASOS[c][0].lower() + ".dlg"]  # no proprio nome: o "va para" de uma conversa cita o arquivo dela
                velho = alvo.read_bytes()
                dlg = velho if qual == "velha" else next(z for z in o.novos.iterdir() if z.name.lower() == alvo.name.lower()).read_bytes()
                b = bytearray(t.bicho(mm.alvo(x, "a"), QUEM, t.IMORTAL, {0x271: 1, 0x272: 1}))
                b[0x2CC:0x2D4] = CASOS[c][0].encode().ljust(8, b"\0")
                criatura, nome = o.copia / "override" / (QUEM + ".cre"), f"{c}-{qual}"
                try:
                    criatura.write_bytes(bytes(b))
                    alvo.write_bytes(dlg)
                    z = p.rodar(o.copia, o.destino, {nome: fases(c, ds[c], None, x.tlk)}, {nome: "log:UVREF.tela[.] foto:tela log:UVREF.salvo[.] foto:fim log:UVREF.fim"}, base=base, juntos=1, extra=LUA)[nome]
                    (o.destino / f"{nome}.txt").write_text("\n".join(z))
                finally:
                    alvo.write_bytes(velho)
                    criatura.unlink(missing_ok=True)
    pior = 0
    for c in quais:
        js = [julgar(c, (o.destino / f"{c}-{q}.txt").read_text().splitlines(), ds[c], fs[c], x.tlk) for q in ("velha", "nova")]
        ok = None if any(j[0] is None for j in js) else [j[0] for j in js] == [False, True]
        print(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {c}\n    velha: {js[0][1]}\n    nova:  {js[1][1]}", flush=True)
        pior = 2 if ok is None else max(pior, int(not ok))
    return pior


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
