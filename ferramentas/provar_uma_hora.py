#!/usr/bin/env python3
"""provar_uma_hora.py - P23, numa COPIA: uma hora de jogo SEM queda na pior dificuldade, com luta, viagem e gravacao em todos os jogos da saga.

Volta de ~50 s: vai a uma area (BG1, Dragonspear, IWD1, IWD2, BG2, em rodizio), aparecem 3 inimigos fracos ao lado, a equipe do Rafael ataca, cura-se, descansa a cada 4 voltas e
salva a cada 6. A dificuldade vem do Baldur.lua DELE (o foto_jogo.py copia): esta prova recusa rodar se ela nao for a pior (5, com o dano extra ligado).
Uso: python3 ferramentas/provar_uma_hora.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--minutos 60] [--desenvolvedor] [--so-comparar]
  --desenvolvedor = P159: a mesma partida com TODAS as opcoes de desenvolvedor da tela ligadas (opcoes_motor.DESENVOLVEDOR), e confere no perfil que elas ficaram ligadas ate o fim
Saida 0 = aguentou o tempo todo, lutou e matou; 1 = caiu ou travou; 2 = nao houve prova (sem luta, dificuldade errada).
"""
import argparse
import re
import shutil
import signal
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import foto_jogo as f  # noqa: E402
import opcoes_motor as om  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

AREAS = "BG2700 ID1000 AR0700 BD1000 BG2800 IW1000 AR2000 BG3200 ID2000 BD2000 AR1100 BG3300 IW2000 AR2600 BG4800 ID3000".split()
INIMIGOS = ("GIBBER", "KOBOLD", "GIBBER")
ENTRA, LUTA = 12000, 38000


def pior(lua):
    """o Baldur.lua esta na pior dificuldade, com o dano extra?"""
    valor = dict(re.findall(r"'Game Options','([^']+)','([^']*)'", lua))
    return valor.get("Difficulty Level") == "5" and valor.get("Suppress Extra Difficulty Damage", "0") == "0"


def voltas(minutos):
    return max(1, round(minutos * 60000 / (ENTRA + LUTA)))


def fases(minutos):
    ev = r.eval_
    out = [(5000, ev("SaveGame(1)"))]
    cura = " ".join(ev(f'ApplySpellRES("bdrejuve",Player{p})') for p in range(1, 7))  # a cura do proprio Dragonspear entre as lutas
    for i in range(voltas(minutos)):
        luta = " ".join(f"uvC:CreateCreature('{x}')" for x in INIMIGOS) + " " + " ".join(ev(f"ActionOverride(Player{p},AttackReevaluate(NearestEnemyOf(Myself),30))") for p in range(1, 7))
        depois = (ev("ActionOverride(Player1,RestParty())") + " ") * (i % 4 == 3) + ev("SaveGame(1)") * (i % 6 == 5)
        out += [(ENTRA, f"uvSolta() {cura} uvC:MoveToArea('{AREAS[i % len(AREAS)]}')"), (LUTA, f"uvSolta() {luta} uvLog('luta {i}')")]
        if depois:
            out.append((6000, f"uvSolta() {depois}"))
    ligadas = " ".join(f"uvLog('opcao {n}=' .. tostring(Infinity_GetINIValue('{s}','{n}',-1)))" for s, n in om.DESENVOLVEDOR)
    return out + [(7000, ev("SaveGame(1)")), (1000, ligadas + " uvLog('fim')")]


def lua(minutos):
    solta = "function uvSolta() if e:GetActiveEngine() ~= worldScreen then e:SelectEngine(worldScreen) end if worldScreen:CheckIfPaused() then worldScreen:TogglePauseGame(true) end end\n"
    return r.MOTOR + solta + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases(minutos)) + "}\n"


def passos(minutos):
    fs = fases(minutos)
    t = v.ABRE + "log:UVREF.fase.1[.] saves:antes,1 "
    for i, (_, x) in enumerate(fs[1:], 2):
        t += f"log:UVREF.fase.{i}[.] " * 5
        m = re.search(r"luta (\d+)'", x)
        if m and int(m.group(1)) % 8 == 0:
            t += f"espera:4 foto:luta{m.group(1)} "
    return (t + "saves:depois,2 foto:fim").split()


def veterano(gam, vida=250):
    """o protagonista do save de base tem 12 de vida: morreria na 1a volta, e a morte dele acaba o jogo"""
    g = bytearray(gam)
    o, n = struct.unpack_from("<II", g, 0x20)
    for i in range(n):
        if struct.unpack_from("<H", g, o + 352 * i + 2)[0] == 0:
            struct.pack_into("<HH", g, struct.unpack_from("<I", g, o + 352 * i + 4)[0] + 0x24, vida, vida)
    return bytes(g)


def estado(save):
    """(relogio do jogo em segundos, inimigos mortos pela equipe no jogo todo)"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    return struct.unpack_from("<I", g, 8)[0], sum(struct.unpack_from("<I", g, o + 352 * i + 0xE4 + 32)[0] for i in range(n))


def desligadas(log):
    """as opcoes de desenvolvedor que o proprio jogo, no fim da partida, NAO le como ligadas"""
    tem = dict(re.findall(r"UVREF opcao ([^=]+)=(\S+)", log))
    return [n for _, n in om.DESENVOLVEDOR if tem.get(n) != "1"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--minutos", type=float, default=60)
    ap.add_argument("--desenvolvedor", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not pior((Path.home() / f.PERFIL / "Baldur.lua").read_text(encoding="utf-8", errors="replace")):
        print("SEM PROVA: o Baldur.lua dele nao esta na pior dificuldade")
        return 2
    marca = a.destino / "minutos"
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(a.base, base)
        gam = v.gam_de(base)
        gam.write_bytes(veterano(v.montar(gam.read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes()))))
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        t0 = time.time()
        try:
            alvo.write_text(lua(a.minutos), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
            # "Univo Opcoes" = a marca de que a pagina ja pos o valor de fabrica: sem ela, perfil novo perde o que se ligou aqui (25/12)
            v.partida(a.copia, a.destino / "partida", base, "uvN=1", passos(a.minutos), [f"--ini={x}/{n}=1" for s, n in om.DESENVOLVEDOR for x in (s, "Univo Opcoes")] if a.desenvolvedor else ["--sem-depuracao"])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
        marca.write_text(f"{(time.time() - t0) / 60:.1f}")
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    lutas = len(set(re.findall(r"UVREF luta (\d+)", log)))
    antes, depois = (v.ultimo(a.destino / "partida" / x) for x in ("antes", "depois"))
    if "UVREF fim" not in log or not antes or not depois:
        print(f"CAIU OU TRAVOU depois de {lutas} lutas; veja {a.destino}/partida/jogo.log")
        return 1
    (r0, m0), (r1, m1) = estado(antes), estado(depois)
    print(f"{marca.read_text()} min de partida, {lutas} lutas, {m1 - m0} inimigos mortos, {(r1 - r0) / 60:.0f} min no relogio do jogo, sem queda")
    if a.desenvolvedor:
        fora = desligadas(log)
        print(f"opcoes de desenvolvedor: {len(om.DESENVOLVEDOR) - len(fora)} de {len(om.DESENVOLVEDOR)} ligadas no fim" + (f"; DESLIGADAS {fora}" if fora else ""))
        if fora:
            return 1
    return 0 if m1 > m0 and float(marca.read_text()) >= a.minutos * 0.95 else 2


if __name__ == "__main__":
    sys.exit(main())
