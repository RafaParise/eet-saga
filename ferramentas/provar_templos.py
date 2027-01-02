#!/usr/bin/env python3
"""provar_templos.py - P174, numa COPIA com o 1600: abre de verdade templos do Icewind Dale 1 e 2 e le, na tela da cura, o nome, o preco e o texto de cada servico; compra um.

Certo = os servicos na tela sao os do jogo comprado (templos_iwd.py diz a troca de numeros), nenhum texto e fala solta, e o ouro baixa na compra.
Uso: python3 ferramentas/provar_templos.py COPIA DESTINO [--base SAVE] [--so-comparar]   (~2 min). Saida 0 = certo; 1 = defeito; 2 = sem prova
"""
import argparse
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
import templos_iwd as t  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

LOJAS = {"edtemple": 1, "ldd_beor": 1, "rikasha": 1, "20emma": 2, "00bashs1": 2, "41zack2": 2, "60nathan": 2}
GANCHOS = {**r.GANCHOS, "name 'STORE_BUYSELL'": "uvTick()", "name 'STORE_HEALING'": "uvTick()"}
LUA = r"""
function uvCura()  -- a aba da cura: a primeira que o jogo liga e que abre a tela dela
  for i = 0, 3 do
    if Infinity_IsMenuOnStack('STORE_HEALING') then return end
    if storeScreen:GetPanelButtonEnabled(i) then setStoreMainPanel(i) end
  end
end
function uvLista(loja)
  if not store or not store.healingSpells then uvLog('LOJA NAO ABRIU ' .. loja) return end
  for i, x in ipairs(store.healingSpells) do
    local d = string.gsub(tostring(Infinity_FetchString(x.description)), '%s+', ' ')
    uvLog('servico|' .. loja .. '|' .. tostring(Infinity_FetchString(x.name)) .. '|' .. tostring(x.value) .. '|' .. string.sub(d, 1, 120) .. '|')
  end
end
function uvCompra(nome)
  local antes = game:GetPartyGold()
  for i, x in ipairs(store.healingSpells or {}) do
    if Infinity_FetchString(x.name) == nome then
      storeScreen:SelectSpellItem(i - 1, true)
      storeScreen:OnBuySpellButtonClick()
      uvLog('compra|' .. nome .. '|' .. antes .. '|' .. game:GetPartyGold() .. '|')
      return
    end
  end
  uvLog('compra|' .. nome .. '|' .. antes .. '|nao achou|')
end
"""


def esperado(copia):
    """{loja: {nomes dos servicos do jogo comprado, na lingua da saga}}"""
    li = Leitor(copia)
    um, dois = t.Jogo(t.PROJETO / "Icewind Dale Enhanced Edition"), t.JogoIwd2(t.PROJETO / "Icewind Dale 2")
    out = {}
    for n, q in LOJAS.items():
        o = um.conteudo(n, t.TIPOS["sto"]) if q == 1 else next((p.read_bytes() for p in (t.PROJETO / "Icewind Dale 2/Override").iterdir() if p.name.lower() == n + ".sto"), None) or dois.conteudo(n, t.TIPOS["sto"])
        troca = t.TROCA1 if q == 1 else t.TROCA2
        out[n] = {li.txt(struct.unpack_from("<i", li.ler(troca.get(m, m), "spl"), 8)[0]) for m in t.curas(o)}
    return out


def julgar(log, quer, a_mais=("Curar Ferimentos Moderados", "Curar Ferimentos Médios")):
    """(linhas de defeito, linhas de falta de prova)"""
    li = [x.split("|") for x in log.splitlines() if "servico|" in x]
    ruim, falta = [], []
    for loja, nomes in quer.items():
        meus = {x[2]: x for x in li if x[1] == loja}
        if not meus:
            falta.append(f"{loja}: a tela da cura nao abriu")
            continue
        ruim += [f"{loja}: falta {n}" for n in sorted(nomes - meus.keys())] + [f"{loja}: vende {n}, que o jogo comprado nao vendia" for n in sorted(meus.keys() - nomes - set(a_mais))]
        ruim += [f"{loja}: texto de {n}: {x[4][:70]!r}" for n, x in meus.items() if not t.TEXTO.search(x[4])]
    compra = [x.split("|") for x in log.splitlines() if "compra|" in x]
    if not compra or not compra[-1][3].isdigit():
        falta.append("a compra nao rodou")
    elif int(compra[-1][3]) >= int(compra[-1][2]):
        ruim.append(f"comprou {compra[-1][1]} e o ouro nao baixou ({compra[-1][2]} > {compra[-1][3]})")
    return ruim, falta


def fases():
    out = [(1500, "C:CreateCreature('ribald') " + r.eval_("GiveGoldForce(400000)"))]
    for i, loja in enumerate(LOJAS):
        out += [(4000, r.eval_(f'ActionOverride("ribald",StartStore("{loja}",Player1))')), (3500, "uvCura()"), (1500, f"uvLista('{loja}')")]
        out += [(1500, "uvCompra('Curar Ferimentos Moderados')" if i == 0 else "uvLog('sem compra')"), (9000, "uvLog('pronto')")]
    return out + [(1000, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        original, fs = lembra(menu), fases()
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        roteiro = v.ABRE
        for k, loja in enumerate(LOJAS):
            roteiro += f"log:UVREF.fase.{4 + 5 * k}[.] log:UVREF.fase.{5 + 5 * k}[.] foto:{loja} log:UVREF.fase.{6 + 5 * k}[.] clique:STORE_CHOOSER/DONE_BUTTON "
        roteiro += f"log:UVREF.fase.{len(fs)}[.] espera:1 foto:fim"
        try:
            alvo.write_text(r.MOTOR + LUA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fs) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro.split())
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    log = a.destino / "partida/jogo.log"
    ruim, falta = julgar(log.read_text(errors="replace") if log.exists() else "", esperado(a.copia))
    print(*ruim, *(f"SEM PROVA: {x}" for x in falta), sep="\n")
    print(f"{len(LOJAS)} templos: {len(ruim)} defeito(s), {len(falta)} sem prova")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
