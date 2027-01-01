#!/usr/bin/env python3
"""provar_oswald.py - vencido o Icewind Dale 2, o Oswald fala, leva a equipe aos três lugares e ainda vende? Numa CÓPIA com o 2910 (P411; univo-core, 01/01/2027)

Base: o save da provar_cais.py depois da vitória de verdade (navio), com os seis, dois convidados e três familiares. Quatro partidas, cada uma carregando a gravação feita logo depois do pouso da anterior:
  acamp    Targos: a primeira fala; voa ao acampamento; lá ele acorda, "ficamos aqui" leva à conversa das encomendas
  kuldahar carrega no acampamento, voa a Kuldahar
  targos   carrega em Kuldahar, "ficamos aqui" abre a loja pela conversa antiga; voa a Targos; lá, a fala das outras vezes e a conversa antiga
  volta    carrega em Targos e volta ao acampamento, já sem a cena da queda: ninguém inconsciente
Não é de verdade: a robô pulou a campanha, então as variáveis da história (HISTORIA) são postas à mão, e quem ataca some na chegada.
Uso: ~/.cache/eet-vaga.sh python3 provar_oswald.py COPIA DESTINO [--base SAVE] [--so-comparar]      ~9 min
Saída 0 = tudo certo; 1 = defeito; 2 = sem prova
"""
import argparse
import re
import struct
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import provar_cais as c

t, E, v = c.t, c.E, c.t.v
BASE = Path.home() / ".cache/nucleo-final/_prova-luth8/cais/partida/ficou"
HISTORIA = {"40OswaldAwake": 2, "60Talked_to_Oswald": 1, "53Talked_to_Oswald": 1, "Crossroads_Quest": 2, "Know_Oswald": 1, "40BeetleAttackOver": 1, "Know_Oswald_Store": 1, "Kuldahar_Undead_Cleared": 1, "Kuldahar_6000_UndeadKilled": 1}
DIA = 24 * 300  # o relógio do save: 300 por hora
VOO = {"acamp": ("IW1100", "IW4001", 4), "kuldahar": ("IW4001", "IW6000", 3), "targos": ("IW6000", "IW1100", 4), "volta": ("IW1100", "IW4001", 4)}
QUEDA = "acamp"  # a base nunca foi ao acampamento: la corre a cena da queda (40INVIS1.bcs): filme, todos inconscientes por 60 s, sem descanso, besouros. So na primeira visita; por isso a "volta" mede o pouso de verdade
FALA = """
uvAcha, uvJa = {}, ''
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvD < 900 then return '' end
  uvD = t
  local x = tostring(worldNPCDialogText):gsub('[\\r\\n]', ' ')
  local n = #worldPlayerDialogChoices
  if x ~= uvJa then
    uvJa = x uvLog('OUVIU ' .. x)
    for i = 1, n do uvLog('OPCAO ' .. tostring(worldPlayerDialogChoices[i].text)) end
  end
  if n == 0 then worldScreen:StepDialog() return '' end
  local k = n
  for i = n, 1, -1 do for _, a in ipairs(uvAcha) do if tostring(worldPlayerDialogChoices[i].text):find(a, 1, true) then k = i end end end
  uvLog('RESPONDE ' .. tostring(worldPlayerDialogChoices[k].text))
  worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[k].marker)
  return ''
end
"""
LIMPA = c.LIMPA


def lua(qual):
    def fala(*acha):
        return "uvAcha = {" + ", ".join(f"'{a}'" for a in acha) + "} " + E('ActionOverride(Player1,PlayerDialogue("Oswald"))')
    salva = lambda n: [(6000, E("SaveGame(1)")), (1000, f"uvLog('{n}.')")]  # noqa: E731
    f = [(3000, " ".join(E(f'SetGlobal("{k}","GLOBAL",{x})') for k, x in HISTORIA.items()))]
    pousa = [*LIMPA, (2000, "uvLog('pousou.')")]
    if qual == "acamp":
        f += [(9000, "game:SelectAll() uvC:MoveToArea('IW1100')"), (4000, E("ActionOverride(Player1,JumpToPoint([2010.690]))")), *salva("antes"),
              (25000, fala("Para o acampamento")), (4000, "uvAcha = {'Por enquanto, ficamos'}"), *pousa, *salva("depois"), (9000, fala("Por enquanto, ficamos"))]
    elif qual == "kuldahar":
        f += [*salva("antes"), *[(11000, x) for _, x in LIMPA] * 4, (25000, fala("Para Kuldahar")), *pousa, *salva("depois")]
    elif qual == "volta":
        f += [*salva("antes"), (25000, fala("Para o acampamento")), *pousa, *salva("depois"), (9000, fala("Por enquanto, ficamos"))]
    else:
        f += [*salva("antes"), (9000, fala("Por enquanto, ficamos", "Gostaríamos de analisar suas poções")), (3000, "uvLog('loja ' .. tostring(e:GetActiveEngine() == storeScreen)) uvLog('abriu.')"),
              (25000, fala("Para Targos")), *pousa, *salva("depois"), (12000, fala("Por enquanto, ficamos"))]
    f += [(1000, "uvLog('fim')")]
    return t.p.r.MOTOR + FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {'' if 'storeScreen' in x else t.p.PRONTO}{x} end}},\n" for ms, x in f) + "}\n"


def passos(qual):
    loja = f"log:UVREF.abriu[.] espera:1 foto:loja clique:{c.b.co.PRONTO} " if qual == "targos" else ""
    filme = "pula:" if qual == QUEDA else "log:UVREF.pousou[.] " * 3 + "log:"  # a base nunca foi ao acampamento: o IW4001 passa o filme do desastre e um texto na primeira visita (4001Visited = 0). Numa campanha de verdade ja passou
    return (v.ABRE + f"log:UVREF.antes[.] espera:3 saves:antes,0 {loja}{"log:UVREF.OUVIU " * 4}espera:0 foto:fala {filme}UVREF.pousou[.] foto:pouso log:UVREF.depois[.] espera:3 saves:depois,0 log:UVREF.fim espera:1 foto:fim").split()


def caido(cre):
    """morto, ou com um efeito de inconsciência (39): o estado gravado na ficha fica 0 com todos desmaiados (01/01/2027)"""
    o, n = struct.unpack_from("<II", cre, 0x2C4)
    return bool(struct.unpack_from("<I", cre, 0x20)[0] & 0x800) or any(struct.unpack_from("<I", cre, o + 264 * k + 8)[0] == 39 for k in range(n))


def ler(save):
    x = c.ler(save)
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    x["seis"] = {t.c.txt(g[q + 0x18:q + 0x20]).upper() for q in range(o, o + 352 * n, 352)}
    x["caidos"] = sorted(t.c.txt(g[q + 0xC0:q + 0xE0]) or "sem nome" for q in range(o, o + 352 * n, 352) if caido(g[(y := struct.unpack_from("<II", g, q + 4))[0]:sum(y)]))
    x["hora"], = struct.unpack_from("<I", g, 8)
    return x


def julgar(qual, antes, depois, log):
    de, para, dias = VOO[qual]
    if antes["area"] != de:
        return [f"SEM PROVA: {qual}: a partida começou em {antes['area']}, esperava {de}"]
    ruim = [f"{qual}: o Lua errou: {z}" for z in re.findall(r"UVREF ERRO (.*)", log)[:2]]
    if depois["seis"] != {para}:
        ruim.append(f"{qual}: a equipe está em {sorted(depois['seis'])}, esperava {para}")
    if depois["caidos"] and qual != QUEDA:
        ruim.append(f"{qual}: pousaram inconscientes ou mortos {depois['caidos']}")
    if fora := {k: a for k, a in depois["cinco"].items() if a != para}:
        ruim.append(f"{qual}: ficaram para trás {fora}")
    if depois["equipe"] != antes["equipe"] or set(depois["cinco"]) != set(antes["cinco"]):
        ruim.append(f"{qual}: {antes['equipe']} e {sorted(antes['cinco'])} viraram {depois['equipe']} e {sorted(depois['cinco'])}")
    passou = (depois["hora"] - antes["hora"]) / DIA
    if not dias <= passou < dias + 1:
        ruim.append(f"{qual}: passaram {passou:.1f} dias, esperava {dias}")
    log = re.sub(r"\^0x[0-9a-fA-F]{8}|\^-", "", log)  # a cor de cada fala; com ela o texto nunca era igual ao esperado
    ouviu = " ".join(re.findall(r"UVREF OUVIU (.*)", log))
    opcoes = re.findall(r"UVREF OPCAO (.*)", log)
    quer = {"acamp": ("Soube dos gêmeos", "A nave está pronta", "São quatro dias", "Claro, claro", "Posso ajudá-lo em algo mais"),
            "kuldahar": ("Prontos para subir", "Três dias"),
            "targos": ("Claro, claro", "Você salvou Kuldahar", "Prontos para subir", "De volta ao cais", "bem-vindo de volta"),
            "volta": ("Prontos para subir", "São quatro dias", "Claro, claro", "Posso ajudá-lo em algo mais")}[qual]
    ruim += [f"{qual}: não ouvi: {q}" for q in quer if q not in ouviu]
    if not any("ficamos aqui" in x for x in opcoes):
        ruim.append(f"{qual}: as escolhas do voo não apareceram")
    primeira = next((i for i, x in enumerate(opcoes) if "Por enquanto, ficamos aqui" in x), None)
    if primeira is not None:
        aqui = {"IW1100": "Para Targos", "IW4001": "Para o acampamento", "IW6000": "Para Kuldahar"}[de]
        if any(aqui in x for x in opcoes[max(0, primeira - 2):primeira + 1]):
            ruim.append(f"{qual}: oferece o lugar onde a equipe já está")
    if qual == "targos" and "UVREF loja true" not in log:
        ruim.append("targos: a loja não abriu")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, help="save de depois da vitória, no navio (IW1000)")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not any(p.name.lower() == "uvoswt1.bcs" for p in (a.copia / "override").iterdir()):
        print("SEM PROVA: o 2910 não está nesta cópia")
        return 2
    casa = tempfile.TemporaryDirectory()  # some no fim do programa
    base = a.base or c.b.ultimo(BASE)
    save, ruim = base if a.so_comparar else c.forte(base, Path(casa.name) / base.name, todos=True), []  # com 20 de vida o sexto morria para os besouros do acampamento antes de a nave subir (01/01/2027)
    v.montar = lambda b, _criados: b  # a base já tem os seis: nada de trocar a equipe
    for qual in VOO:
        d = a.destino / qual
        if not a.so_comparar:
            t.p.jogar(SimpleNamespace(copia=a.copia, destino=d, base=save, equipe=save), lua(qual), passos(qual), 0)
        s = [c.b.ultimo(d / "partida" / n) for n in ("antes", "depois")]
        if not all(s):
            ruim.append(f"SEM PROVA: {qual}: falta a gravação de {'antes' if not s[0] else 'depois'}")
            break
        x = list(map(ler, s))
        log = (d / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")
        print(f"{qual}: {x[0]['area']} -> {sorted(x[1]['seis'])}, {x[1]['equipe']} na equipe, {x[1]['cinco']}, {(x[1]['hora'] - x[0]['hora']) / DIA:.1f} dias")
        ruim += (r := julgar(qual, *x, log))
        if any(z.startswith("SEM PROVA") for z in r):
            break
        save = s[1]
    print(*ruim or ["falou, levou aos três lugares com todos, o tempo passou, a gravação do pouso abre, e a loja e a conversa antiga continuam"], sep="\n")
    return 2 if any(z.startswith("SEM PROVA") for z in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
