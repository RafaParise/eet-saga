#!/usr/bin/env python3
"""provar_pericias.py - P67, numa COPIA com o componente 630 do univo_eet: na classe dupla nenhuma estrela da classe antiga se perde.

Dois guerreiros 8 / magos 5 humanos com pericias adormecidas: UVT0 sobe a mago 6 (segue adormecido e ganha um ponto) e UVT1 a mago 9 (passa a antiga).
Confere no save: logo no comeco as estrelas antigas ja valem; depois de subir continuam todas; o ponto novo nao passa do limite do mago (1); 65 s depois nada acumulou.
Uso: python3 ferramentas/provar_pericias.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar] [--sem-depuracao]   (~2,5 min, 65 s sao a espera)
Saida 0 = nada se perdeu; 1 = perdeu, passou do limite ou acumulou; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import classe_dupla as k  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

BASTARDA, ADAGA, CAJADO, DUAS_MAOS = 89, 96, 102, 111
# (atual, antiga) de cada pericia no comeco
PERICIAS = {BASTARDA: (0, 4), ADAGA: (0, 5), CAJADO: (1, 2), DUAS_MAOS: (0, 1)}
LIMITE_MAGO = 1
XPS = ((20001, 20000), (20001, 116000))  # (XP, XP ganho): mago 5 -> 6 (40000) e mago 5 -> 9 (135000)


def com_pericias(c, tabela):
    """troca os efeitos de pericia da ficha pelos da tabela, no mesmo numero de vagas (a fonte precisa ter ao menos um)"""
    c = bytearray(c)
    eo, en = struct.unpack_from("<II", c, 0x2C4)
    efs = [bytes(c[eo + 264 * i:eo + 264 * (i + 1)]) for i in range(en)]
    molde = next(e for e in efs if struct.unpack_from("<I", e, 8)[0] == k.PERICIA)
    novos = []
    for p, (atual, antiga) in tabela.items():
        e = bytearray(molde)
        struct.pack_into("<II", e, 0x14, atual | antiga << 3, p)
        novos.append(bytes(e))
    fica = [e for e in efs if struct.unpack_from("<I", e, 8)[0] != k.PERICIA] + novos
    fim = len(c)
    c += b"".join(fica)  # no fim da ficha: nada do resto muda de lugar
    struct.pack_into("<II", c, 0x2C4, fim, len(fica))
    return bytes(c)


def ler_pericias(c):
    """({pericia: (atual, antiga)} do ULTIMO efeito de cada uma, que e o que vale no motor; quantos efeitos)"""
    eo, en = struct.unpack_from("<II", c, 0x2C4)
    out, n = {}, 0
    for i in range(en):
        if struct.unpack_from("<I", c, eo + 264 * i + 8)[0] == k.PERICIA:
            x, p = struct.unpack_from("<II", c, eo + 264 * i + 0x14)
            out[p & 0xFFFF] = (x & 7, x >> 3 & 7)
            n += 1
    return out, n


# a tela de subir de nivel demora com a maquina cheia: sem ponto para gastar, repete a fase (ate 8 vezes) em vez de gastar o que ainda nao apareceu
ESPERA = """
uvVazias = 0
function uvSemVaga()
  if (chargen.extraProficiencySlots or 0) > 0 or uvVazias >= 8 then uvVazias = 0 return false end
  uvVazias = uvVazias + 1
  uvN = uvN - 1
  return true
end
"""


def fases():
    salva = r.eval_("SaveGame(1)")
    out = [(6000, "uvLog('comecou')"), (6000, salva)] + [(1500, r.eval_(f'AddXPObject("{v.MARCA}{i}",{g})')) for i, (_, g) in enumerate(XPS)]
    for i in range(len(XPS)):
        out += [(2000, "e:SelectEngine(characterScreen)"), (2000, f"Infinity_OnPortraitLClick({i + 1})"), (2500, "uvPericias()"),
                (2500, "if uvSemVaga() then return end uvLog('vagas ' .. tostring(chargen.extraProficiencySlots)) uvGasta()"), (2500, "createCharScreen:OnDoneButtonClick()"), (2500, "e:SelectEngine(worldScreen)")]
    # subir de nivel deixa o jogo pausado, e pausado o script de mundo nao roda (a 1a versao desta prova "esperou" 65 s parada)
    anda = "uvLog('pausado ' .. tostring(worldScreen:CheckIfPaused())) if worldScreen:CheckIfPaused() then worldScreen:TogglePauseGame(true) end"
    return out + [(4000, anda), (6000, salva), (65000, "uvLog('espera')"), (6000, salva), (1000, "uvLog('fim')")]


def passos(n):
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    t = v.ABRE + fase(2) + "espera:4 saves:antes,1 "
    for i in range(len(XPS)):
        t += fase(4 + 6 * i + 4) + f"foto:pontos{i} "
    return (t + fase(n - 3) + "espera:4 saves:depois,2 " + fase(n - 2) + "espera:55 " + fase(n - 1) + "espera:4 saves:repete,3 foto:fim").split()


def pontos(antes, depois):
    """estrelas postas ao subir de nivel (o que passou do maior dos dois numeros de antes)"""
    return sum(max(0, max(depois[p]) - max(antes.get(p, (0, 0)))) for p in depois)


def conferir(quando, x, n, antes=None, limite=LIMITE_MAGO):
    """lista de defeitos de uma ficha"""
    ruim = []
    for p, (atual, antiga) in PERICIAS.items():
        if x.get(p, (0, 0))[0] < max(atual, antiga):
            ruim.append(f"{quando}: pericia {p} vale {x.get(p, (0, 0))[0]}, devia valer {max(atual, antiga)}")
    for p, (a, _) in x.items():
        if a > max(limite, *PERICIAS.get(p, (0, 0))):
            ruim.append(f"{quando}: pericia {p} passou do limite: {a}")
    if antes is not None and n != antes:
        ruim.append(f"{quando}: efeitos de pericia {antes} -> {n}: acumulou")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--sem-depuracao", action="store_true", help="partida normal, sem o modo de depuracao")
    a = ap.parse_args(argv)
    extras = ["--sem-depuracao"] if a.sem_depuracao else []
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, a.destino / "base")
        gam = v.gam_de(a.destino / "base")
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == 2)
        fs = [com_pericias(d.caso(ficha, 7, k.GUERREIRO, d.SEM_KIT, (8, 5), xp), PERICIAS) for xp, _ in XPS]
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, x) for x in fs]))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(r.MOTOR + d.GASTA + ESPERA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), d.GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.destino / "base", "uvN=1", passos(len(fases())), extras)
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    ruim, quantos, lidas, relogio = [], {}, {}, {}
    for quando in ("antes", "depois", "repete"):
        s = v.ultimo(a.destino / "partida" / quando)
        if not s:
            print("SEM PROVA: a partida nao chegou ao fim")
            return 2
        relogio[quando] = struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0]
        for _, c in v.criados(v.gam_de(s).read_bytes()):
            nome = v.c.txt(c[0x280:0x2A0])
            x, n = ler_pericias(c)
            print(quando, nome, "niveis", tuple(c[0x234:0x236]), {p: x[p] for p in sorted(x)}, "efeitos", n)
            ruim += [f"{nome} {y}" for y in conferir(quando, x, n, quantos.get(nome) if quando == "repete" else None,
                                                   5 if c[0x235] > c[0x234] else LIMITE_MAGO)]
            quantos[nome] = n
            lidas[quando, nome] = x
            if quando == "depois" and pontos(lidas["antes", nome], x) != 1:  # mago 6 e mago 9 ganham um ponto cada
                ruim.append(f"{nome}: ganhou 1 ponto de pericia e pos {pontos(lidas['antes', nome], x)}: o ponto se perdeu")
    if relogio["repete"] - relogio["depois"] < 60:  # a unidade do save e o segundo de jogo
        print("SEM PROVA: o jogo ficou pausado na espera", relogio)
        return 2
    print(*ruim or ["nenhuma estrela se perdeu"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
