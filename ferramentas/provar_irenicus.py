#!/usr/bin/env python3
"""provar_irenicus.py - P169, numa COPIA: o golpe final no Irenicus do Inferno (forma Slayer) chama o fim do BG2?

Relato publico (Beamdog, 4 topicos, 2013 a 2025): ele fica "quase morto" e a cena final nao vem. Nos arquivos: o anel JONHP1 nao deixa a vida passar de 1 para baixo, a arma HSLAYWPN
devolve 6 de vida por segundo, e o fim depende de UM bloco, hellslay.bcs#0: HPLT(Myself,2). Com 1 de vida por 1/6 de segundo, o roteiro dele (que nao olha todo instante) pode perder a hora.
A prova cria um por vez, neutro (hostil ele paralisa o protagonista antes do golpe: 1 acerto em 8), e o protagonista bate nele com uma arma de prova (na copia) cujo dano vai como EFEITO: em 26/12 o dano comum e o ApplyDamage do console muitas vezes nem baixavam a vida
(provavel: a Pele de Pedra que o Stratagems lhe da), e a prova culpava o jogo. O dano por efeito do tipo comum tambem nao: 16 combates com acerto, 0 fim, com e sem o conserto. Agora e veneno, e um roteiro de medida
no lugar vago dele (RACE) diz se a vida baixou mesmo de BAIXO: combate em que ela nao baixou nao conta. Cada combate comeca num instante diferente do relogio.
Dois casos: `como-esta` e `conserto` (HPLT 8: um segundo inteiro de janela). Nos dois, no fim, um golpe menor o deixa com 12 de vida algumas vezes: ali o fim NAO pode sair (nem cedo demais com o conserto).
Uso: python3 provar_irenicus.py COPIA DESTINO [--golpes 16] [--casos como-esta,conserto] [--so-comparar]
Os dois casos podem rodar ao mesmo tempo, um por copia (--casos), e depois --so-comparar le os dois.
Saida 0 = no jogo como esta todo combate com acerto chamou o fim; 1 = algum nao chamou; 2 = sem prova (o conserto e o controle: la todos tem de chamar)
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
import provar_gatilhos_area as ga  # noqa: E402
import provar_gatilhos_iwd as iw  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = p.r.eval_
AREA, QUEM, JANELA, CEDO, VIDA, FERIDO = "BG2700", "hellslay", 8, 4, 217, 12
VAR, ACERTOS, MEDIDO, LEITURAS = "DEFEATEDJON", "UVHIT", "UVBAIXO", 16
BAIXO, VENENO = 30, 32 << 16


def alargar(bcs, vida=JANELA):
    """o HPLT(Myself,2) do roteiro vira HPLT(Myself,vida); erro se ja nao houver exatamente um. O numero do gatilho muda de jogo para jogo: vale a forma `ID 2 0 0 0 "" ""` que abre o bloco que liga DefeatedJon"""
    novo, n = re.subn(rb"(?m)^(CR\r?\nCO\r?\nTR\r?\n\d+ )2( 0 0 0 (?:\[[^\]]*\] )?\"\" \"\" OB\r?\n)", rb"\g<1>%d\2" % vida, bcs)
    if n != 1:
        raise ValueError(f"esperava um HPLT(Myself,2), achei {n}")
    return novo


def medidor(bcs):
    """roteiro de um bloco so: vida abaixo de BAIXO liga UVBAIXO. Vai no lugar vago dele e nao toca no hellslay.bcs, que e o que se prova"""
    cabeca = alargar(bcs, BAIXO).split(b"RS\n")[0]
    return cabeca + f'RS\nRE\n100AC\n30OB\n{ga.NADA}OB\n{ga.NADA}OB\n{ga.NADA}1 0 0 0 0"GLOBAL{MEDIDO}" "" AC\nRE\nRS\nCR\nSC\n'.encode()


def arma(espada, dano):
    """uma espada que qualquer um usa, com 5 ataques por rodada: cada acerto soma 1 em UVHIT e tira `dano` por efeito"""
    b = bytearray(espada)
    b[0x1E:0x22] = bytes(4)
    for o in (0x29, 0x2B, 0x2D, 0x2F):
        b[o] = 0
    struct.pack_into("<I", b, 0x60, 6)
    ab, na, ef, _, _ = struct.unpack_from("<IHIHH", b, 0x64)
    if na != 1 or ef != ab + 56:
        raise ValueError("espada de molde diferente do esperado")
    del b[ef:]
    struct.pack_into("<HH", b, 0x6E, 0, 1)
    struct.pack_into("<h", b, ab + 0x14, 90)
    struct.pack_into("<HH", b, ab + 0x1E, 2, 1)

    def efeito(op, alvo, p1, p2, quando, nome=b""):
        return struct.pack("<HBBiiBBiBB8s5i", op, alvo, 0, p1, p2, quando, 0, 0, 100, 0, nome, 0, 0, 0, 0, 0)
    return bytes(b) + efeito(1, 1, 5, 1, 2) + efeito(265, 2, 1, 1, 1, ACERTOS.encode()) + efeito(12, 2, dano, VENENO, 1)


def fases(golpes, postos):
    (x, y), (x1, y1) = postos[:2]
    eu = lambda a: E(f"ActionOverride(Player1,{a})")  # noqa: E731
    out = [(12000, f"uvA('SetGlobal(\"UVP169\",\"GLOBAL\",1)') uvC:MoveToArea('{AREA}')"),  # o uvC so nasce na 1a chamada do uvA: sem ela a equipe nem saia do lugar (26/12)
           (1500, eu(f"JumpToPoint([{x}.{y}])")), *iw.IMORTAL, (700, eu('GiveItemCreate("UVFERE",Myself,1,0,0)') + " " + eu('GiveItemCreate("UVMATA",Myself,1,0,0)'))]
    for k in range(golpes + CEDO):
        nome, n, item = ("golpe", k, "UVMATA") if k < golpes else ("cedo", k - golpes, "UVFERE")
        out += [(700, " ".join(E(f'SetGlobal("{v}","GLOBAL",0)') for v in (VAR, ACERTOS, MEDIDO)) + " " + eu(f'XEquipItem("{item}",Myself,SLOT_WEAPON,EQUIP)')),
                (900, E(f'CreateCreature("{QUEM}",[{x1}.{y1}],0)')), (900 + 61 * k, E(f'ActionOverride("{QUEM}",ChangeEnemyAlly(Myself,NEUTRAL))') + " " + E(f'ActionOverride("{QUEM}",ChangeAIScript("uvmede",RACE))')), (100, eu(f'AttackReevaluate("{QUEM}",200)'))]
        out += [(300, f"uvLog('{nome} {n} ' .. uvLe('{ACERTOS}') .. ' ' .. uvLe('{VAR}') .. ' ' .. uvLe('{MEDIDO}'))")] * LEITURAS
        out += [(900, eu("ClearActions(Myself)") + " " + " ".join(E(f'ActionOverride("{q}",DestroySelf())') for q in (QUEM, "helljon2")))]  # o golpe certo o troca pelo corpo helljon2
    return [(ms, "uvSolta() " + a) for ms, a in out] + [(500, "uvLog('fim')")]


def ler(linhas, nome="golpe"):
    """{combate: chamou o fim}, so dos combates em que a vida baixou mesmo (ou o fim saiu). No `cedo` so vale o que se leu com UM acerto: o segundo ja o leva a 1 de vida, e ai o fim e certo"""
    out = {}
    for x in linhas:
        if (m := re.match(nome + r" (\d+) (\S+) (\S+) (\S+)", x)) and (float(m[4]) or float(m[3])) and (nome != "cedo" or float(m[2]) <= 1):
            out[int(m[1])] = out.get(int(m[1]), False) or float(m[3]) > 0
    return out


def quantos(linhas):
    """{combate: acertos na primeira leitura em que o fim ja tinha saido}"""
    out = {}
    for x in linhas:
        if (m := re.match(r"golpe (\d+) (\S+) (\S+) ", x)) and float(m[3]):
            out.setdefault(int(m[1]), int(float(m[2])))
    return out


def julgar(tudo, golpes, cedo):
    """(saida, [linha]). cedo = {caso: {vez: o fim saiu com 12 de vida}}"""
    linhas = [f"{caso}: {sum(d.values())} de {len(d)} combates em que a vida baixou chamaram o fim" + (f"; falharam {[k for k, v in d.items() if not v]}" if not all(d.values()) else "") for caso, d in tudo.items()]
    linhas += [f"{caso}: com {FERIDO} de vida o fim saiu {sum(d.values())} de {len(d)} vezes (tem de ser 0)" for caso, d in cedo.items()]
    if any(any(d.values()) or len(d) < CEDO - 1 for d in cedo.values()):
        return 2, linhas
    if any(len(d) < golpes * 3 // 4 for d in tudo.values()) or not all(tudo.get("conserto", {0: True}).values()):
        return 2, linhas
    return int(not all(tudo.get("como-esta", {0: True}).values())), linhas


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--golpes", type=int, default=16)
    a.add_argument("--casos", type=lambda s: s.split(","), default=["como-esta", "conserto"])
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so numa copia chamada _prova-*")
    l, tudo, cedo = Leitor(a.copia), {}, {}
    arq = l.over.get(f"{QUEM}.bcs") or a.copia / "override" / f"{QUEM}.bcs"
    antes, original = arq.read_bytes() if arq.exists() else None, l.ler(QUEM, "bcs")
    itens = {a.copia / f"override/{n}.itm": arma(l.ler("sw1h01", "itm"), dano) for n, dano in (("uvmata", 5000), ("uvfere", VIDA - FERIDO))} | {a.copia / "override/uvmede.bcs": medidor(original)}
    for caso in a.casos:
        if not a.so_comparar:
            try:
                for q, dados in itens.items():
                    iw.troca_arquivo(q, dados)
                iw.troca_arquivo(arq, alargar(original) if caso == "conserto" else original)
                r = p.rodar(a.copia, a.destino, {caso: fases(a.golpes, iw.espacados(l, AREA.lower(), 2, passo=60))}, {caso: "log:UVREF.golpe.0[^0-9] " * 2 + "log:UVREF.fim " * (2 + a.golpes // 3)},
                            base=pe.can.BASE, ganchos=pe.GANCHOS, juntos=1, extra=pe.AJUDA, prazo=500)
                print(*(z for z in r[caso] if z.startswith("ERRO")), sep="\n", end="")
            finally:
                iw.troca_arquivo(arq, antes) if antes is not None else arq.unlink(missing_ok=True)
                for q in itens:
                    q.unlink(missing_ok=True)
        log = pe.linhas_de(a.destino / caso)
        tudo[caso], cedo[caso] = ler(log), ler(log, "cedo")
        print(f"{caso}: acertos ate o fim sair, por combate: {quantos(log)}")
    s, linhas = julgar(tudo, a.golpes, cedo)
    print(*linhas, ["certo", "DEFEITO: ha golpe final que nao chama o fim", "SEM PROVA"][s], sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())
