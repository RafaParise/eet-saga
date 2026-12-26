#!/usr/bin/env python3
"""provar_irenicus.py - P169, numa COPIA: o golpe final no Irenicus do Inferno (forma Slayer) chama o fim do BG2?

Relato publico (Beamdog, 4 topicos, 2013 a 2025): ele fica "quase morto" e a cena final nao vem. Nos arquivos: o anel JONHP1 nao deixa a vida passar de 1 para baixo, a arma HSLAYWPN
devolve 6 de vida por segundo, e o fim depende de UM bloco, hellslay.bcs#0: HPLT(Myself,2). Com 1 de vida por 1/6 de segundo, o roteiro dele (que nao olha todo instante) pode perder a hora.
A prova cria um por vez, da UM golpe que levaria toda a vida, cada vez num instante diferente do relogio, e ve se DefeatedJon ligou. Dois casos: `como-esta` e `conserto` (HPLT 8: um segundo inteiro de janela).
Nos dois, no fim, um golpe menor o deixa com 12 de vida algumas vezes: ali o fim NAO pode sair (nem cedo demais com o conserto).
Uso: python3 provar_irenicus.py COPIA DESTINO [--golpes 16] [--casos como-esta,conserto] [--so-comparar]
Saida 0 = no jogo como esta todo golpe chamou o fim; 1 = algum golpe nao chamou; 2 = sem prova (o conserto e o controle: la todos tem de chamar)
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
import provar_gatilhos_iwd as iw  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = p.r.eval_
AREA, QUEM, JANELA, CEDO, VIDA, FERIDO = "BG2700", "hellslay", 8, 4, 217, 12
VAR = "DEFEATEDJON"


def alargar(bcs, vida=JANELA):
    """o HPLT(Myself,2) do roteiro vira HPLT(Myself,vida); erro se ja nao houver exatamente um. O numero do gatilho muda de jogo para jogo: vale a forma `ID 2 0 0 0 "" ""` que abre o bloco que liga DefeatedJon"""
    novo, n = re.subn(rb"(?m)^(CR\r?\nCO\r?\nTR\r?\n\d+ )2( 0 0 0 (?:\[[^\]]*\] )?\"\" \"\" OB\r?\n)", rb"\g<1>%d\2" % vida, bcs)
    if n != 1:
        raise ValueError(f"esperava um HPLT(Myself,2), achei {n}")
    return novo


def fases(golpes, postos):
    (x, y), (x1, y1) = postos[:2]
    ele = lambda a: E(f'ActionOverride("{QUEM}",{a})')  # noqa: E731
    out = [(12000, f"uvA('SetGlobal(\"UVP169\",\"GLOBAL\",1)') uvC:MoveToArea('{AREA}')"),  # o uvC so nasce na 1a chamada do uvA: sem ela a equipe nem saia do lugar (26/12)
           (1500, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))")), *iw.IMORTAL]
    for k in range(golpes + CEDO):
        bate, nome = (E(f'ActionOverride(Player1,ApplyDamage("{QUEM}",5000,SLASHING))'), "golpe") if k < golpes else (E(f'ActionOverride(Player1,ApplyDamage("{QUEM}",{VIDA - FERIDO},SLASHING))'), "cedo")
        out += [(700, E(f'SetGlobal("{VAR}","GLOBAL",0)')), (900, E(f'CreateCreature("{QUEM}",[{x1}.{y1}],0)')), (1500 + 61 * k, ele("ChangeEnemyAlly(Myself,NEUTRAL)")),
                (3000, bate), (300, f"uvLog('{nome} {k if k < golpes else k - golpes} ' .. uvLe('{VAR}'))"), (900, ele("DestroySelf()") + " " + E('ActionOverride("helljon2",DestroySelf())'))]  # o golpe certo o troca pelo corpo helljon2
    return [(ms, "uvSolta() " + a) for ms, a in out] + [(500, "uvLog('fim')")]


def ler(linhas, nome="golpe"):
    """{golpe: chamou o fim}"""
    return {int(m[1]): float(m[2]) > 0 for x in linhas if (m := re.match(nome + r" (\d+) (\S+)", x))}


def julgar(tudo, golpes, cedo):
    """(saida, [linha]). cedo = {caso: {vez: o fim saiu com 12 de vida}}"""
    linhas = [f"{caso}: {sum(d.values())} de {len(d)} golpes chamaram o fim" + (f"; falharam {[k for k, v in d.items() if not v]}" if not all(d.values()) else "") for caso, d in tudo.items()]
    linhas += [f"{caso}: com {FERIDO} de vida o fim saiu {sum(d.values())} de {len(d)} vezes (tem de ser 0)" for caso, d in cedo.items()]
    if any(any(d.values()) or len(d) != CEDO for d in cedo.values()):
        return 2, linhas
    if any(len(d) != golpes for d in tudo.values()) or not all(tudo.get("conserto", {0: True}).values()):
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
    for caso in a.casos:
        if not a.so_comparar:
            try:
                iw.troca_arquivo(arq, alargar(original) if caso == "conserto" else original)
                r = p.rodar(a.copia, a.destino, {caso: fases(a.golpes, iw.espacados(l, AREA.lower(), 2, passo=60))}, {caso: "log:UVREF.golpe.0[^0-9] " * 2 + "log:UVREF.fim " * (2 + a.golpes // 4)},
                            base=pe.can.BASE, ganchos=pe.GANCHOS, juntos=1, extra=pe.AJUDA, prazo=500)
                print(*(z for z in r[caso] if z.startswith("ERRO")), sep="\n", end="")
            finally:
                iw.troca_arquivo(arq, antes) if antes is not None else arq.unlink(missing_ok=True)
        log = pe.linhas_de(a.destino / caso)
        tudo[caso], cedo[caso] = ler(log), ler(log, "cedo")
    s, linhas = julgar(tudo, a.golpes, cedo)
    print(*linhas, ["certo", "DEFEITO: ha golpe final que nao chama o fim", "SEM PROVA"][s], sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())
