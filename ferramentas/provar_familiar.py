#!/usr/bin/env python3
"""provar_familiar.py - P34, numa COPIA com o univo_eet 770: o protagonista e mais dois da equipe chamam cada um o SEU familiar, os tres ficam juntos em jogo,
mudam de area com a equipe; o familiar do 2o entra na mochila dele (pela conversa) e sai; o do 3o morre e so ele paga (1 de Constituicao e a vida extra). Salva e recarrega no meio.

Sem teclado: motor uvTick() do provar_reforma.py. A magia e lancada por acao (ReallyForceSpellRES), que passa pelo mesmo feitico SPWI123.
Uso: python3 ferramentas/provar_familiar.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~2 min)
Saida 0 = tudo isso conferido nos saves; 1 = algo diferente; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import comparar_personagem as c  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

DOIS = ("UVT0", "UVT1")
PV = 6  # no BG1, para estas tendencias
OLHA = "game:SelectAll() game:CenterOnGroupLeader() "  # a camera vai ao protagonista
PARADAS = ("antes", "tres", "longe", "mochila", "solto", "morreu")
# no mundo e sem pausa: pausado, roteiro nenhum anda
PRONTO = "if e:GetActiveEngine() ~= worldScreen then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end if worldScreen:CheckIfPaused() then worldScreen:TogglePauseGame(true) end "
# a conversa: a resposta que fala da mochila; sem ela, a ultima
FALA = """
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvD < 700 then return '' end
  uvD = t
  local n = #worldPlayerDialogChoices
  if n == 0 then worldScreen:StepDialog() return '' end
  for i = 1, n do
    if tostring(worldPlayerDialogChoices[i].text):find('mochila') then n = i end
  end
  uvLog('responde ' .. tostring(worldPlayerDialogChoices[n].text))
  worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker)
  return ''
end
"""


def fases():
    """[(ms de folga DEPOIS, Lua)]"""
    ev, salva = r.eval_, r.eval_("SaveGame(1)")
    chama = [(5000, ev(f'ActionOverride({q},ReallyForceSpellRES("SPWI123",{q}))')) for q in ("Player1", '"UVT0"', '"UVT1"')]
    # TUTFAM01 = 1 vem do efeito de conjuracao do SPWI123, que lancar por acao pula (0 = "nao pode no tutorial")
    return [(6000, salva + " " + ev('SetGlobal("TUTFAM01","GLOBAL",1)')), *chama, (6000, OLHA + salva), (12000, "game:SelectAll() uvC:MoveToArea('BG2300')"), (6000, OLHA + salva), (12000, "loadScreen:LoadGame(uvNovo())"),
            (9000, ev('ActionOverride("uvfam1",Dialogue("UVT0"))')), (6000, salva), (6000, ev('SetGlobal("uvfam1","GLOBAL",1)')), (6000, salva),
            (6000, ev('Kill("uvfam2")')), (6000, salva), (1000, "uvLog('fim')")]


def lua():
    return (r.MOTOR + FALA + "function uvNovo() return '000000001-(Abdel)-Gravação-Rápida-3' end\nuvP = {\n"
            + "".join(f"  {{{ms}, function() {PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n")


def passos():
    # o jogo guarda no maximo 4 saves rapidos: esperar o 5o nao termina, entao os ultimos esperam por tempo
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    return (v.ABRE + fase(1) + "saves:antes,1 " + fase(5) + "espera:2 foto:tres saves:tres,2 " + fase(6) + "espera:3 " + fase(7).replace("log:", "pula:") + "espera:2 foto:longe saves:longe,3 "
            + fase(8) + "espera:9 foto:recarregou " + fase(9) + "espera:3 foto:conversa " + fase(10) + "espera:3 saves:mochila,0 " + fase(11) + "espera:3 foto:solto "
            + fase(12) + "espera:3 saves:solto,0 " + fase(13) + "espera:3 foto:morreu " + fase(14) + "espera:3 saves:morreu,0").split()


def variaveis(g):
    """{nome em minusculas: valor} das globais do save"""
    o, n = struct.unpack_from("<II", g, 0x38)
    return {c.txt(g[o + 84 * i:o + 84 * i + 32]).lower(): struct.unpack_from("<i", g, o + 84 * i + 40)[0] for i in range(n)}


def ler(save):
    g = v.gam_de(save).read_bytes()
    dentro, fora = {}, {}
    for onde, desloc in ((dentro, 0x20), (fora, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for p in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, p + 4)
            b = g[co:co + ct]
            nome = "Player1" if onde is dentro and struct.unpack_from("<H", g, p + 2)[0] == 0 else c.txt(b[0x280:0x2A0])
            io, n_i = struct.unpack_from("<II", b, 0x2BC)
            onde[nome] = {"area": c.txt(g[p + 0x18:p + 0x20]).upper(), "vida": struct.unpack_from("<H", b, 0x26)[0], "con": b[0x23D], "ea": b[0x270],
                          "fala": c.txt(b[0x2CC:0x2D4]).upper(), "roteiros": [c.txt(b[k:k + 8]).upper() for k in range(0x248, 0x270, 8)],
                          "itens": [c.txt(b[io + 20 * k:io + 20 * k + 8]).upper() for k in range(n_i)]}
    return {"equipe": dentro, "fora": fora, "globais": variaveis(g)}


def comparar(s):
    """[defeitos] das seis paradas"""
    ruim, a = [], s["antes"]["equipe"]

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    for i, q in enumerate(DOIS, 1):
        cobra(s["tres"]["equipe"][q]["vida"] == a[q]["vida"] + PV, f"tres: {q} devia ganhar {PV} de vida: {a[q]['vida']} -> {s['tres']['equipe'][q]['vida']}")
        cobra(s["tres"]["globais"].get(f"uvfoc{i}") == 1, f"tres: vaga {i} nao ocupada")
    cobra(s["tres"]["globais"].get("k#famsum") == 1, "tres: o protagonista ficou sem o familiar dele")
    for quando in ("tres", "longe"):
        area = s[quando]["equipe"]["Player1"]["area"]
        dele = [n for n in s[quando]["fora"] if n.lower().startswith("fam") and s[quando]["fora"][n]["ea"] == 3]
        cobra(dele, f"{quando}: falta o familiar do protagonista")
        for n in dele + ["uvfam1", "uvfam2"]:
            x = s[quando]["fora"].get(n)
            cobra(x and x["ea"] == 3 and x["area"] == area, f"{quando}: {n} devia estar em {area} como familiar: {x and (x['area'], x['ea'])}")
    cobra(s["longe"]["equipe"]["Player1"]["area"] == "BG2300", "longe: a equipe nao viajou")
    area = s["mochila"]["equipe"]["Player1"]["area"]
    cobra(any(t.startswith("UVF") and t.endswith("1") for t in s["mochila"]["equipe"]["UVT0"]["itens"]), "mochila: UVT0 nao recebeu o familiar")
    cobra((s["mochila"]["fora"].get("uvfam1") or {}).get("area") != area, "mochila: o familiar continua no chao")
    x = s["solto"]["fora"].get("uvfam1")
    cobra(x and x["area"] == area, f"solto: uvfam1 nao voltou para {area}: {x}")
    d, m = s["solto"]["equipe"], s["morreu"]["equipe"]
    cobra((m["UVT1"]["con"], m["UVT1"]["vida"]) == (d["UVT1"]["con"] - 1, d["UVT1"]["vida"] - PV), f"morreu: UVT1 devia perder 1 de Constituicao e {PV} de vida: {d['UVT1']} -> {m['UVT1']}")
    for q in ("Player1", "UVT0"):
        cobra((m[q]["con"], m[q]["vida"]) == (d[q]["con"], d[q]["vida"]), f"morreu: {q} pagou pela morte do familiar alheio")
    cobra(s["morreu"]["globais"].get("uvfoc2") == 0 and s["morreu"]["globais"].get("uvfoc1") == 1, "morreu: as vagas ficaram erradas")
    return ruim


def jogar(a, texto, roteiro, quantos):
    """uma partida na copia: o save-base com `quantos` criados da equipe e o Lua `texto`; o ui.menu volta ao fim"""
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
    if alvo.exists():
        sys.exit("outra prova esta usando esta copia")
    shutil.rmtree(a.destino, ignore_errors=True)
    shutil.copytree(a.base, a.destino / "base")
    gam = v.gam_de(a.destino / "base")
    gam.write_bytes(v.montar(gam.read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes())[:quantos]))
    original = lembra(menu)
    from uma_saida import uma_saida
    signal.signal(signal.SIGTERM, uma_saida)
    try:
        alvo.write_text(texto, encoding="utf-8")
        menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
        v.partida(a.copia, a.destino / "partida", a.destino / "base", "uvN=1", roteiro, ["--sem-depuracao"])
    finally:
        devolve(menu, original)
        alvo.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        jogar(a, lua(), passos(), 2)
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        x = lidas[nome] = ler(s)
        print(nome, {q: (d["vida"], d["con"]) for q, d in x["equipe"].items()}, {n: (d["area"], d["ea"]) for n, d in x["fora"].items() if "fam" in n.lower()},
              {k: n for k, n in x["globais"].items() if "uvf" in k or k == "k#famsum"})
    ruim = comparar(lidas)
    print(*ruim or ["cada um com o seu familiar: juntos, na viagem, na mochila e na morte"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
