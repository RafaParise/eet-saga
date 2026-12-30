#!/usr/bin/env python3
"""medir_regras_vida.py - P276, numa COPIA: sete regras de vida e experiencia do Player's Handbook, medidas numa partida so, pelo save.

Cura acima do maximo; morrer com 0; experiencia repartida com seis vivos e com um morto; 10% a mais por atributo principal; o que o descanso devolve;
regeneracao com Constituicao 20 e 25 (contra o relogio do proprio save). A dificuldade fica na normal, para o dano sair como escrito.
Uso: python3 medir_regras_vida.py COPIA_DO_JOGO DESTINO [--tph ARQUIVO.tph] [--so-comparar]   (~6 min)
     --tph: poe o que o conserto muda so durante a partida (regeneracao_constituicao.tph)
Mostra uma linha por regra: igual ao livro, ou diferente e quanto. Saida 0 = todas medidas (igual ou nao); 2 = alguma ficou sem medida.
"""
import argparse
import contextlib
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_desarme as des  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_ida_ao_vale as ida  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

INI = ("Game Options/Difficulty Level=3", "Game Options/Heal Party on Rest=0")
OGRO, XP_OGRO = "OGRE01", 0x14
PARADAS = ("antes", "matou6", "ferido", "passou", "dormiu", "zero", "matou5")
ESPERA = 140  # segundos parados para a regeneracao; com tres partidas no PC o jogo anda a meia velocidade, e a conta usa o relogio do save


def magias():
    """{nome: SPL}: um efeito cada, em quem lanca; UVRMATA fere o alvo dado"""
    m = {"UVRCURA": des.magia(17, 50, 0), "UVRCON20": des.magia(10, 20, 1), "UVRCON25": des.magia(10, 25, 1), "UVRFICA1": des.magia(12, 1, 1), "UVRFICA2": des.magia(12, 2, 1),
         "UVRFIC20": des.magia(12, 20, 1), "UVRDANO1": des.magia(12, 1, 0)}
    mata = bytearray(des.magia(12, 500, 0))
    mata[0x72 + 0xC], mata[0x9A + 2] = 1, 2  # alvo: a criatura dada
    return {**m, "UVRMATA": bytes(mata)}


def fases():
    ev = r.eval_
    salva = (12000, ev("SaveGame(1)"))  # folga para o roteiro copiar este save antes do proximo

    def em(quem, *spl):
        return " ".join(ev(f'ActionOverride("{quem}",ApplySpellRES("{s}",Myself))') for s in spl)
    ogro = (4000, f"C:CreateCreature('{OGRO}')")
    mata = (4000, ev('ActionOverride("UVT0",ApplySpellRES("UVRMATA","Ogre"))'))
    return [(3000, em("UVT0", "UVRCURA")), salva, ogro, mata, salva,  # 1 a 5
            (3000, em("UVT0", "UVRCON25") + " " + em("UVT1", "UVRCON20")), (3000, " ".join(em(f"UVT{i}", "UVRFIC20") for i in range(4))), salva, (ESPERA * 1000, "uvLog('espera')"), salva,  # 6 a 10
            (9000, ev("RestParty()")), salva, (3000, em("UVT4", "UVRFICA1") + " " + em("UVT3", "UVRFICA2")), (4000, em("UVT4", "UVRDANO1") + " " + em("UVT3", "UVRDANO1")), salva,  # 11 a 15
            ogro, mata, salva, (1000, "uvLog('fim')")]  # 16 a 19


def lua():
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    onde = [i for i, (_, x) in enumerate(fases(), 1) if "SaveGame" in x]
    antes = {"passou": f"log:UVREF.fase.{onde[3] - 1}[.] espera:{ESPERA - 25} ", "dormiu": "espera:1 "}
    # so existem 4 saves em rodizio: pedir o 5o esperava 30 s a toa e copiava a parada seguinte (26/12)
    partes = [antes.get(nome, "") + f"log:UVREF.fase.{i}[.] espera:3 saves:{nome},1" for nome, i in zip(PARADAS, onde)]
    return (v.ABRE + " ".join(partes) + " foto:fim").split()


def ler(save):
    """{tempo: segundos de jogo, xp, vida, max: {vaga: n}, mortos: [vagas]}"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    s = {"tempo": struct.unpack_from("<I", g, 8)[0], "xp": {}, "vida": {}, "max": {}, "mortos": []}
    for e in range(o, o + 352 * n, 352):
        vaga, c = struct.unpack_from("<H", g, e + 2)[0], struct.unpack_from("<I", g, e + 4)[0]
        s["xp"][vaga] = struct.unpack_from("<I", g, c + 0x18)[0]
        s["vida"][vaga], s["max"][vaga] = struct.unpack_from("<hh", g, c + 0x24)
        if struct.unpack_from("<I", g, c + 0x20)[0] & 0x800:
            s["mortos"].append(vaga)
    return s


def comparar(s, valor):
    """[(regra, livro, medido, igual?)]; medido None = nao deu para medir"""
    a, m6, fer, pas, dor, zero, m5 = (s[x] for x in PARADAS)

    def ganho(x, y, que="xp"):
        return {k: y[que][k] - x[que][k] for k in x[que]}
    out = [("cura nao passa do maximo", "0 acima", a["vida"][1] - a["max"][1], a["vida"][1] == a["max"][1])]
    seis = ganho(a, m6)
    partes = set(seis.values())
    out.append((f"experiencia repartida entre os seis (criatura de {valor})", valor // 6, sorted(partes) if sum(seis.values()) else None, partes == {valor // 6}))
    out.append(("10% a mais com atributo principal 16", "110%", f"{100 * max(partes) * 6 / valor:.0f}%" if valor else None, valor and max(partes) * 6 > valor * 1.05))
    t = pas["tempo"] - fer["tempo"]
    for vaga, con, livro in ((1, 25, 60), (2, 20, 360), (4, 18, 0)):
        g = pas["vida"][vaga] - fer["vida"][vaga]
        espera = t // livro if livro else 0
        out.append((f"regeneracao com Constituicao {con}, {t} s de jogo", espera, g if t > 50 else None, abs(g - espera) <= (1 if livro else 0)))
    for vaga in (3, 4):
        g = dor["vida"][vaga] - pas["vida"][vaga]
        out.append((f"descanso de 8 horas, vaga {vaga}", "1 (3 em repouso completo)", g if dor["tempo"] - pas["tempo"] > 1000 else None, g in (1, 3)))
    if zero["mortos"] in ([5], []):
        out.append(("morre com 0 e vive com 1", "sim", f"com 0: {'morto' if 5 in zero['mortos'] else 'vivo'}; com 1: vivo", zero["mortos"] == [5]))
    else:
        out.append(("morre com 0 e vive com 1", "sim", f"mortos: {zero['mortos']}", False))
    cinco = ganho(zero, m5)
    vivos = {x for k, x in cinco.items() if k != 5}
    out.append(("experiencia com um morto: so os cinco vivos", valor // 5, f"vivos {sorted(vivos)}, morto {cinco[5]}" if any(cinco.values()) and 5 in zero["mortos"] else None, vivos == {valor // 5} and not cinco[5]))
    return out


def jogar(a, spl, texto, roteiro):
    """uma partida na copia, com as magias `spl` postas so enquanto ela dura e a dificuldade normal; False = nem comecou"""
    spls = {a.copia / "override" / f"{n}.SPL": b for n, b in spl.items()}
    if any(x.exists() for x in spls) or not a.copia.resolve().name.startswith("_prova"):
        print("SEM PROVA: so numa copia _prova-*, e sem outra medida destas em curso")
        return False
    a.base, a.equipe = ida.BASE, ida.equipe()
    normal = v.partida
    v.partida = lambda c, d, s, f, t, x=(): normal(c, d, s, f, t, [*x, *(z for i in INI for z in ("--ini", i))])
    try:
        for x, b in spls.items():
            x.write_bytes(b)
        p.jogar(a, texto, roteiro, 5)
    finally:
        v.partida = normal
        for x in spls:
            x.unlink(missing_ok=True)
    return True


MUDA = {"regeneracao_constituicao.tph": ("hpconbon.2da",), "duas_armas.tph": ("stylbonu.2da",), "forca_arremesso.tph": ("dagg05.itm",)}  # o que cada conserto muda do que se mede


@contextlib.contextmanager
def com_consertos(copia, tphs):
    """a copia com o que os .tph mudam, feito num jogo de rascunho; na saida tudo volta ao que era"""
    import roteiro_consertado as rc
    velho, ov = {}, copia / "override"
    try:
        for f in tphs:
            novo = rc.consertar(copia, f, ("bd0103",), outros=MUDA[f.name])
            for nome in MUDA[f.name]:
                alvo = next((z for z in ov.iterdir() if z.name.lower() == nome), ov / nome)
                velho.setdefault(alvo, alvo.read_bytes() if alvo.exists() else None)
                alvo.write_bytes(novo[nome][0])
        yield
    finally:
        for alvo, b in velho.items():
            alvo.write_bytes(b) if b is not None else alvo.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--tph", type=Path, nargs="*", default=[])
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    from chave_jogo import K
    valor = struct.unpack_from("<I", K(a.copia).pega(OGRO, 0x3F1), XP_OGRO)[0]
    if not a.so_comparar:
        with com_consertos(a.copia, a.tph):
            if not jogar(a, magias(), lua(), passos()):
                return 2
    print(*re.findall(r"UVREF ERRO.*", (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")), sep="\n")
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        s[nome] = ler(x)
        print(nome, s[nome])
    linhas = comparar(s, valor)
    for regra, livro, medido, igual in linhas:
        print("SEM MEDIDA" if medido is None else "igual    " if igual else "DIFERENTE", "|", regra, "| livro:", livro, "| jogo:", medido)
    return 2 if any(z[2] is None for z in linhas) else 0


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
