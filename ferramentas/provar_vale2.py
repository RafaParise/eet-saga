#!/usr/bin/env python3
"""provar_vale2.py - P19, numa COPIA: tres conversas do Icewind Dale 2 abertas no jogo, com a fala e as respostas em portugues.

Leva o grupo a tres casas de Targos, poe ao lado do heroi quem mora la (com nome de roteiro, que os do IWD2 nao tem) para puxar conversa e anota do proprio motor o texto da fala e das respostas; as fotos mostram a tela.
Uso: python3 ferramentas/provar_vale2.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1,5 min)
Saida 0 = tres conversas em portugues; 1 = faltou conversa ou veio ingles; 2 = a partida nao acabou.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from traduzir_local import ingles  # noqa: E402

CASAS = {"IW1101": "11ulbrec", "IW1102": "11deird", "IW1107": "11koluhm"}  # o senhor de Targos, a loja da Deirdre, o coveiro
# o gancho do menu chama uvFala a cada quadro da conversa: anota o texto, espera a foto na primeira tela com respostas e escolhe a ultima resposta
FALA = """
uvCasa, uvFoto = '', ''
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvD < (uvFoto == uvCasa and 1200 or 200) then return '' end
  uvD = t
  local n = #worldPlayerDialogChoices
  local s = tostring(worldNPCDialogText)
  for i = 1, n do s = s .. ' ## ' .. tostring(worldPlayerDialogChoices[i].text) end
  s = s:gsub('%s+', ' ')
  uvLog('fala ' .. s .. ' .')
  if n > 0 and uvFoto ~= uvCasa then uvFoto = uvCasa uvD = t + 5000 uvLog('foto ' .. uvCasa .. '.') return '' end
  if n == 0 then worldScreen:StepDialog() else worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker) end
  return ''
end
"""


def lua():
    fases = [(2000, "")]
    for k, c in enumerate(CASAS):
        fases += [(5000, f"uvLog('casa {c}') uvCasa = '{c}' uvA('') uvC:MoveToArea('{c}')"),
                  (9000, f"C:CreateCreature('uvv{k}') " + r.eval_(f'ActionOverride("uvv{k}",StartDialogNoSet(Player1))'))]
    fases.append((1000, "uvLog('fim')"))
    return r.MOTOR + FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases) + "}\n"


def conversas(log):
    """{casa: [textos]}"""
    out, casa = {}, None
    for tipo, t in re.findall(r"UVREF (casa|fala) (.*)", log):
        if tipo == "casa":
            casa = t.strip()
            out[casa] = []
        elif casa:
            out[casa] += [x for x in (y.strip() for y in t.rsplit(" .", 1)[0].split(" ## ")) if x and x != "nil"]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        l, extras = Leitor(a.copia), []
        try:
            for k, cre in enumerate(CASAS.values()):
                b = bytearray(l.ler(cre, "cre"))
                b[0x280:0x2a0] = f"uvv{k}".encode().ljust(32, b"\0")
                extras.append(a.copia / "override" / f"uvv{k}.cre")
                extras[-1].write_bytes(b)
            p.jogar(a, lua(), (v.ABRE + "".join(f"log:UVREF.foto.{x}[.] foto:{x} " for x in CASAS) + "log:UVREF.fim").split(), 0)
        finally:
            for x in extras:
                x.unlink(missing_ok=True)
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    if "UVREF fim" not in log:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    c, ruim = conversas(log), []
    for casa in CASAS:
        t = list(dict.fromkeys(c.get(casa, [])))
        print(casa, len(t), "textos:", (t or ["nada"])[0][:120])
        if len(t) < 2:
            ruim.append(f"{casa}: ninguem conversou")
        ruim += [f"{casa}: em ingles: {x[:90]}" for x in t if ingles(x)]
    print(*ruim or ["as tres conversas em portugues"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
