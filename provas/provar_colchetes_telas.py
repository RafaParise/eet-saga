#!/usr/bin/env python3
"""provar_colchetes_telas.py - P19, numa COPIA: o texto entre colchetes aparece FORA da conversa (carta, livro, diario, nome de filme)? (pc-linux, 25/12/2026)

Quem diz quais textos existem e o colchetes_fora_da_fala.py (so le). Aqui um exemplar de cada tipo e aberto em jogo e o programa le o que o motor entrega a janela.
Uso: python3 provar_colchetes_telas.py COPIA DESTINO [--so-comparar]      1 partida, ~1 min. OLHAR AS FOTOS.
Saida 0 = nenhum colchete aparece; 1 = aparece; 2 = falta prova.
"""
import argparse
import re
import sys
from pathlib import Path

import provar_talentos as t

p, mm, E = t.p, t.mm, t.E
SINAL = re.compile(r"(?<!\\)\[[^\[\]]{1,}\]")
ITENS = {"scrl2j": (206484, "carta de Gorion"), "scrl3f": (208918, "diario de Sarevok"), "tale1": (274946, "pagina de Sir Geddian"), "misc3a8": (39437, "Livro de Feiticos Infinitos"), "book34": (13161, "livro das Escolhidas de Mystra")}
DIARIO = 16671  # a unica entrada de diario do jogo com colchete: "meu[minha]"
BUSCA = {219659: "nome de filme", 269211: "controle: colchete visivel de proposito"}
CONTROLE = 269211
VE = r"""
function uvPlano(z) return (tostring(z):gsub('[\r\n]+', '; ')) end
function uvItem(res)
  local n = 0
  for _, c in pairs(characters) do
    for slot, i in pairs(c.equipment or {}) do
      local o = type(i) == 'table' and (i.item or i)
      if o and o.res then n = n + 1 end
      if o and o.res and string.lower(o.res) == res then
        showItemDescription(i, 0)
        local z = uvPlano(itemDesc.item.description)
        for k = 1, #z, 300 do uvLog('ITEM ' .. res .. ' |' .. string.sub(z, k, k + 299) .. '|') end  -- o registro do motor corta linha comprida (os dois livros, 25/12)
        return
      end
    end
  end
  uvLog('SEMITEM ' .. res .. ' entre ' .. n .. ' itens da equipe')
end
function uvDiario()
  Infinity_PushMenu('JOURNAL', 0, 0) journalMode = 2
  for i, x in ipairs(journalDisplay) do uvLog('DIARIO ' .. i .. ' |' .. uvPlano(getJournalText(journalDisplay, i)) .. '|') end
end
"""


def fases():
    out = [(800, "uvLog('comeca')")]
    out += [(500, E(f'ActionOverride(Player1,GiveItemCreate("{n.upper()}",Myself,1,0,0))')) for n in ITENS]
    out += [(500, E(f"AddJournalEntry({DIARIO},INFO)"))]
    out += [(400, f"uvLog('BUSCA {s} |' .. uvPlano(Infinity_FetchString({s})) .. '|')") for s in BUSCA]
    out += [(2500, "e:SelectEngine(inventoryScreen)")]
    for n in ITENS:
        out += [(2500, f"uvItem('{n}')"), (900, f"uvLog('tela {n}.')"), (3500, "Infinity_PopMenu('ITEM_DESCRIPTION')")]
    return out + [(1500, "e:SelectEngine(worldScreen)"), (2500, "uvDiario()"), (900, "uvLog('tela diario.')"), (3500, "uvLog('fim')")]


def ler(log):
    """{chave: texto lido}; o diario junta as entradas"""
    out = {}
    for n, z in re.findall(r"UVREF ITEM (\S+) \|(.*)\|", log):  # em pedacos de 300 letras, na ordem
        out[n] = out.get(n, "") + z
    out |= {int(n): z for n, z in re.findall(r"UVREF BUSCA (\d+) \|(.*)\|", log)}
    if d := re.findall(r"UVREF DIARIO \d+ \|(.*)\|", log):
        out["diario"] = " ".join(d)
    return out


def julgar(lido, tlk):
    """[(certo? ou None, texto)]"""
    out = []
    for k, s, quem in [(n, s, q) for n, (s, q) in ITENS.items()] + [("diario", DIARIO, "diario")] + [(s, s, q) for s, q in BUSCA.items()]:
        z = lido.get(k)
        # o maior pedaco da fala sem colchete, quebra nem marca: prova que o texto lido e o certo
        miolo = max(re.split(r"\\?\[[^\]]*\]|[\r\n]+|<\w+>", tlk[s]), key=len).strip()[:40]
        if z is None or miolo not in z:
            out.append((None, f"{quem} ({s}): o texto nao foi lido ({str(z)[:60]!r})"))
        elif s == CONTROLE:
            out.append(("[" in z, f"{quem} ({s}): {z[:60]!r}"))
        else:
            tem = set(SINAL.findall(tlk[s])) & set(SINAL.findall(z))
            out.append((not tem, f"{quem} ({s}): {'APARECE ' + ' '.join(sorted(tem)) if tem else 'nao aparece'}"))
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
    if not o.so_comparar:
        passos = " ".join(f"log:UVREF.tela.{n}[.] foto:{n}" for n in [*ITENS, "diario"]) + " log:UVREF.fim"
        for z in p.rodar(o.copia, o.destino, {"telas": fases()}, {"telas": passos}, juntos=1, extra=VE).values():
            print(*(y for y in z if y.startswith(("ERRO", "SEMITEM", "nao"))), sep="\n", end="")
    log = o.destino / "telas/jogo.log"
    js = julgar(ler(log.read_text(errors="replace") if log.exists() else ""), mm.gm.Leitor(o.copia).tlk)
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'APARECE':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
