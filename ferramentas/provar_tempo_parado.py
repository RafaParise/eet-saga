#!/usr/bin/env python3
"""Parar o Tempo acaba sempre? Partida de 3 contra 3, um caso por partida (P180, telemetria).

  python3 provar_tempo_parado.py ~/Jogos/_prova-X DESTINO [--casos so morre ...] [--so-comparar]

Na multidao de 90 (26/12), nas duas partes que tinham Parar o Tempo a equipe nao andou nem com a ordem repetida por 150 s, e recarregando andava.
Aqui se separa o que o jogador pode encontrar (o dono morre com o tempo parado; dois magos o lancam quase juntos; a equipe descansa com feitico no ar)
do que so a prova faz (o relogio salta 9000 s). Em todo caso alguem recebe um feitico que vence, para ver se ele sai da ficha.

Saida 0 = em todo caso a equipe voltou a agir e nada vencido ficou; 1 = algum caso prendeu; 2 = sem prova: a partida nao acabou, ou um dos
controles falhou (sem o feitico a equipe tem de agir logo; com ele, tem de ficar parada).
"""
import argparse
import random
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_feiticos as ef  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, GENTE, PARA = p.r.eval_, 3, "SPWI909"
LANCA = lambda q, s: f"uvA('ActionOverride(\"{q}\",ReallyForceSpellRES(\"{s}\",Myself))')"  # noqa: E731
PULA = (5000, E("AdvanceTime(9000)"))
DORME = (20000, E("ActionOverride(Player1,RestParty())"))
MORRE = [(1000, E('ActionOverride("UVB000",Kill(Myself))'))]
# caso: (o feitico e lancado?, o que acontece com o tempo parado)
CASOS = {
    "sem": (False, []),
    "so": (True, []),
    "morre": (True, MORRE),
    "dois": (True, [(1000, LANCA("UVB001", PARA))]),
    "um-salto": (False, [PULA]),
    "dois-saltos": (False, [PULA, PULA]),
    "dorme": (False, [DORME]),
    "dorme-duas": (False, [DORME, DORME]),
    "duas-5min": (False, [DORME, DORME]),    # sai sozinho com o jogo andando?
    "duas-alheio": (False, [DORME, DORME]),  # quem ficou com o efeito vencido ainda obedece?
    "uma-alheio": (False, [DORME]),          # o controle dele: com um descanso so, sem efeito vencido, essa pessoa obedece?
    "duas-sem": (False, [DORME, DORME]),     # o controle do duas-alheio: duas noites SEM feitico nenhum, essa pessoa obedece?
    "duas-pressa": (False, [DORME, DORME]),  # e da Mortalha de Fogo, que se relanca em quem esta perto, ou de todo feitico?
}
FEITICO = {"duas-pressa": "SPWI305"}  # os outros: SPWI524, a Mortalha de Fogo
ESPERA = {"duas-5min": 15}            # voltas de 20 s ate a ordem; os outros: 4
SEM_FEITICO = {"duas-sem"}
QUEM = {"duas-alheio": "UVA000", "duas-sem": "UVA000", "uma-alheio": "UVA000"}      # quem recebe a ordem do fim; os outros: UVT1, da equipe
# SetGlobal e ReallyForceSpell estao no INSTANT.IDS: valem ate com o tempo parado, e a 3a rodada (26/12, 13h) deu "agiu" com a tela cinza. ForceSpell nao esta: so se cumpre
# quando a pessoa age. Andar tambem serviria, mas depende do caminho livre (1a rodada).
ORDEM = "UVAGIU"
AGE = f"""uvA('ActionOverride("' .. uvQuem .. '",ClearActions(Myself))') uvA('ActionOverride("' .. uvQuem .. '",ForceSpellRES("{ORDEM}",Myself))')"""
LUA = f"""
uvVez, uvQuem = 0, 'UVT1'
function uvPoe(nome, x) uvA('SetGlobal("' .. nome .. '","GLOBAL",' .. x .. ')') end
function uvAge()  -- true = ainda nao cumpriu: a fase volta para a vez dela, por ate 150 s
  if uvLe('UVAGIU') > 0 then uvLog('agiu em ' .. uvVez) return false end
  if uvVez >= 50 then uvLog('nao agiu') return false end
  if uvVez % 8 == 0 then {AGE} end
  uvVez = uvVez + 1
  uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 3000
  return true
end
"""


def feitico_da_ordem(modelo):
    """o SPWI102 (em si mesmo) sem demora e com um efeito so: a variavel UVAGIU vira 1 quando ele sai"""
    oh, _, oe = struct.unpack_from("<IHI", modelo, 0x64)
    b = bytearray(modelo[:oh + 40])
    struct.pack_into("<HH", b, 0x6E, 0, 0)
    struct.pack_into("<H", b, 0x68, 1)
    struct.pack_into("<I", b, 0x6A, oh + 40)
    b[oh + 0xC] = 5
    struct.pack_into("<H", b, oh + 0x12, 0)
    struct.pack_into("<HH", b, oh + 0x1E, 1, 0)
    struct.pack_into("<H", b, oh + 0x26, 1)
    return bytes(b) + struct.pack("<HBBiIBBIBB8sIIiII", 265, 1, 0, 1, 0, 1, 0, 0, 100, 0, ORDEM.encode(), 0, 0, 0, 0, 0)


def fases(caso):
    lanca, meio = CASOS[caso]
    feitico = FEITICO.get(caso, "SPWI524")
    salva = E("SaveGame(1)")
    fs = [(3000, "uvA('ClearActions(Player1)')"), (4000, "" if caso in SEM_FEITICO else LANCA("UVA001", feitico) + " " + LANCA("UVT2", feitico)), (1500, "" if caso in SEM_FEITICO else LANCA("UVA002", "SPPR950"))]
    fs += [(4000, LANCA("UVB000", PARA) if lanca else "")]
    fs += [(12000, AGE), (500, "uvLog('cedo ' .. uvLe('UVAGIU'))"), *meio]
    # 80 s: dois Parar o Tempo de 36 s, um depois do outro, ja teriam acabado; ai a ordem nova, e a uvAge insiste por 150 s
    fs += [(20000, "")] * ESPERA.get(caso, 4) + [(500, f"uvPoe('UVAGIU', 0) uvQuem = '{QUEM.get(caso, 'UVT1')}'"), (3000, "if uvAge() then return end"), (5000, salva), (500, "uvLog('fim')")]
    return [(ms, pe.SOLTA + x) for ms, x in fs]


def julgar(caso, log, vencidos):
    """(sem prova?, [problema]) de uma partida"""
    cedo = re.search(r"UVREF cedo (\d+)", log)
    if not cedo or "UVREF fim" not in log or vencidos is None:
        return True, ["a partida nao chegou ao fim"]
    lancou, agiu_cedo = CASOS[caso][0], cedo[1] != "0"
    if lancou and agiu_cedo:
        return True, ["o tempo nao parou: a equipe agiu com o feitico no ar"]
    if not lancou and not agiu_cedo:
        return True, ["a equipe nao agiu nem sem o feitico"]
    ruim = [] if "UVREF agiu em" in log else [f"{QUEM.get(caso, 'UVT1, da equipe,')} nao cumpriu mais ordem nenhuma, repetida por 150 s"]
    return False, ruim + [f"{r or '(sem nome)'} efeito {op} vencido na ficha de {n}" for (r, op), n in sorted(vencidos.items())]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--casos", nargs="+", choices=CASOS, default=list(CASOS))
    a.add_argument("--so-comparar", action="store_true")
    o = a.parse_args(argv)
    if not o.so_comparar:
        arquivos, partida = ef.montar(o.base, Leitor(o.copia), GENTE, random.Random(909)), o.destino / "partida"
        partida.mkdir(parents=True, exist_ok=True)
        for x in o.base.iterdir():
            (partida / x.name).write_bytes(arquivos.get(x.name) or x.read_bytes())
        casos = {c: fases(c) for c in o.casos}
        passos = {c: "log:UVREF.cedo foto:parado " + "log:UVREF.fim " * (4 + ESPERA.get(c, 4)) + "saves:fim,1 foto:fim" for c in o.casos}
        spl = o.copia / "override" / f"{ORDEM.lower()}.spl"
        spl.write_bytes(feitico_da_ordem(Leitor(o.copia).ler("SPWI102", "spl")))
        try:
            p.rodar(o.copia, o.destino, casos, passos, base=partida, extra=LUA, juntos=1, prazo=1000)
        finally:
            spl.unlink()
    saida = 0
    for c in o.casos:
        arq, d = o.destino / c / "jogo.log", o.destino / c / "fim"
        s = pe.novo_em(d, None) if d.is_dir() else None
        sem, ruim = julgar(c, arq.read_text(errors="replace") if arq.is_file() else "", ef.presos(ef.ler(s)) if s else None)
        print(f"{c:12}", "SEM PROVA:" if sem else "PRESO:" if ruim else "ok", "; ".join(ruim))
        saida = 2 if sem or saida == 2 else 1 if ruim or saida else 0
    return saida


if __name__ == "__main__":
    sys.exit(main())
