#!/usr/bin/env python3
"""provar_imoen_epilogo.py - P50 e P82, numa COPIA: no epilogo do Siege (BD6200) a Imoen aparece e a historia anda? (01/01/2027)

O EET troca a Imoen criada na hora por MoveGlobal("BD6200","imoen2"), que so acha quem ainda esta na lista do save. O EndlessBG1 (c#st2so2, fim do BG1) leva a
Imoen verdadeira ao BG0110, guarda as coisas dela no bau e manda DestroySelf. Se ela sai da lista ali e nada a repoe, o epilogo para em BD_PLOT 660.
A chegada e a do jogo: a porta do BD6000 deixa a equipe em [1048.616]. O roteiro da area dispara assim que ela carrega e a Imoen chama a conversa UMA vez; nas duas primeiras partidas
(01/01) o heroi chegava longe e so depois saltava para perto: a conversa se perdia ate no controle, por culpa da prova.
Entre o fim do BG1 e o epilogo a partida passa pelo palacio (BD0103, BD_PLOT 54), como todo jogo: e la que o roteiro cria outra Imoen (bdimoen). Pulando de 51 para 650 a prova
"achou" a Imoen sumida so no caso membro (01/01, rodada 5): defeito da prova.
  direto   controle: o save vai ao epilogo sem passar pelo fim do BG1 (a Imoen segue na lista)
  fora     fim do BG1 com ela fora da equipe, depois o epilogo
  membro   fim do BG1 com ela na equipe, depois o epilogo
  saiu     (so com --so) ela entra e sai da equipe antes da cena: parou = basta ter entrado; andou = e sair e ser apagada na mesma cena
Com --recarga ANTES (o DESTINO de uma rodada anterior), `fora` e `membro` partem do save que ela gravou no palacio: o jogo esquece as areas ja visitadas, como para quem joga o Siege
inteiro. Sem isso a Imoen do palacio ainda esta na memoria no epilogo, com o mesmo nome da verdadeira.
Com --caminho, `fora` e `membro` vao do palacio ao epilogo SEM recarregar, passando por areas do Siege (BD4600, BD5200, ou as que se disser): e a partida de quem joga de uma vez so.
02/01/2027: `membro` para 6 em 6 sem recarregar e anda 2 em 2 recarregando. Ela chega, diz "Ei! Aqui!", a vida sobe (a cura a alcanca) e some, sem area e com o roteiro antigo (IMOEN_).
NEGADAS em partida ou no save: (1) a marca K#PartySoD cair na do palacio: esta na certa; (2) o IMOEN_ apaga-la por ser depois do capitulo 7: com esse bloco desligado na BD6200 ela some igual; (3) qualquer bloco do IMOEN_: com ele VAZIO a historia para igual.
Com --troca PASTA cada arquivo da PASTA entra no lugar do de mesmo nome do override, so nesta prova: e assim que se testa a proxima causa. Aqui parada e parada: nao ha segunda chance pela recarga.
Toda partida grava de novo no fim do epilogo; `imoen_no_save.py` diz quem levou a marca K#PartySoD (sem ela o IMOEN_ manda DestroySelf depois do capitulo 7).
Uso: python3 ferramentas/provar_imoen_epilogo.py COPIA DESTINO [--so CASO ...] [--recarga ANTES] [--troca PASTA]      (~2,5 min por caso, uma partida por vez; pela eet-vaga.sh)
Saida 0 = em todos ela veio e falou (BD_PLOT passou de 660); 1 = em algum a historia parou; 2 = algum caso nao chegou ao epilogo, ou o controle falhou: nao prova nada.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imoen_no_save as de  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_gatilhos_iwd as i  # noqa: E402

E = i.E
CASOS = ("direto", "fora", "membro")
SEPARA = ("saiu",)  # so com --so: entra na equipe e sai ANTES da cena do BG1, que entao so a apaga, como no `fora`
VOLTAS = 14
FOLGA = 5000  # ms entre o ultimo save e o fim. Ate 02/01/2027 o "fim do BG1" casava com a espera do "fim", e `fora` e `membro` eram cortadas antes de gravar no epilogo
CAMINHO = ("BD4600", "BD5200")  # do Siege, sem morador hostil e sem cena nem saida forcada no roteiro (32 lidas em 02/01/2027). A BD3000 tem cena que puxa a equipe de volta e a BD6100 e a cena FINAL: nas duas a partida nao chegava ao epilogo. A BD7210 e a toca do dragao verde, que dorme "neutro": matou o heroi de 12 de vida, e a historia parada parecia a da Imoen
CHEGA = 'ActionOverride(Player1,LeaveAreaLUA("BD6200","",[1048.616],2))'


def poe(**k):
    return " ".join(E(f'SetGlobal("{a}","GLOBAL",{b})') for a, b in k.items())


def vai(area, x, y, ms=12000):
    return [(ms, f"uvC:MoveToArea('{area}')"), (2500, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))"))]


def rapidos(pasta):
    """os saves rapidos da partida, do mais velho ao mais novo: o jogo guarda X, X-2, X-3; o primeiro e o do palacio"""
    return sorted((pasta / "s1").glob("000000001-*"), key=lambda s: (len(s.name), s.name))


def medida(pasta):
    """linhas: em cada save rapido, por onde a partida passou, quantas IMOEN2 ha, onde, e qual leva a marca K#PartySoD"""
    for n, s in enumerate(rapidos(pasta), 1):
        sav = next(x for x in s.iterdir() if x.suffix.lower() == ".sav").read_bytes()
        passou = [a for a in sorted({x.decode().upper() for x in re.findall(rb"(BD\d{4})\.ARE", sav, re.I)})]
        quem = [f"{c['area'] or 'sem area'} ({c['onde']}, roteiro {c['roteiro']}, marca {c['proprias'].get('K#PARTYSOD', 0)})" for c in de.procura(s, "imoen2")]
        yield f"save {n}: areas guardadas {' '.join(passou) or 'nenhuma'}; {len(quem)} IMOEN2: " + "; ".join(quem)


def do_palacio(antes, caso):
    """a pasta do save rapido que a rodada `antes` gravou no palacio"""
    achou = rapidos(Path(antes) / caso)
    if not achou:
        sys.exit(f"{antes}/{caso}/s1: nenhum save rapido")
    return achou[0]


def epilogo():
    out = [(300, poe(CHAPTER=13, BD_PLOT=650)), (12000, E(CHEGA))]
    for n in range(VOLTAS):
        out.append((4000, E('ActionOverride("imoen2",SetGlobal("UVIMOEN","GLOBAL",1))') + " " + E('ActionOverride(Player1,SetGlobal("UVVIVO","GLOBAL",1))') + f" uvLog('epilogo {n} plot ' .. uvLe('BD_PLOT') .. ' imoen ' .. uvLe('UVIMOEN') .. ' vivo ' .. uvLe('UVVIVO'))"))
    return out + [(6000, E("SaveGame(1)"))]


def fases(caso, recarga=False, caminho=()):
    if recarga:
        out = [(300, "uvSempreUltima = true"), (500, "uvLog('recarga plot ' .. uvLe('BD_PLOT'))")] + epilogo()
        return [(ms, "uvSolta() " + x) for ms, x in out] + [(FOLGA, "uvLog('fim')")]
    out = [(300, "uvSempreUltima = true " + poe(SPRITE_IS_DEADSAREVOK=1))]
    if caso != "direto":
        out += [(300, poe(CHAPTER=7, ENDOFBG1=0))] + vai("BG0108", 700, 480)
        if caso in ("membro", "saiu"):  # a mesma entrada do caso sarevok-imoen do provar_gatilhos_iwd
            out += [(200, E('MoveGlobal("BG0108","imoen2",[720.520])')), (1500, E('ActionOverride("imoen2",SetNumTimesTalkedTo(1))')), (2500, E('ActionOverride("imoen2",JoinParty())'))]
        if caso == "saiu":
            out += [(3000, E('ActionOverride("imoen2",LeaveParty())'))]
        out += [(60000, "uvLog('cena do BG1') " + E("StartCutSceneMode()") + " " + E('StartCutSceneEx("c#st2so2",TRUE)')),
                (20000, E("EndCutSceneMode()")), (500, "uvLog('chegou com plot ' .. uvLe('BD_PLOT'))")]  # o 51 so vem depois da tela de capitulo (01/01: lido cedo, dava 0)
    if caso != "direto":  # longe dela, para a conversa do palacio nao abrir; a cena de entrada conta como ja vista
        out += [(300, poe(BD_PLOT=54) + " " + E('SetGlobal("BD_INTRO_IMOEN_CUT","BD0103",1)'))] + vai("BD0103", 1005, 747)
        out += [(4000, E('ActionOverride("imoen2",SetGlobal("UVRECRIADA","GLOBAL",1))')), (1500, "uvLog('palacio imoen ' .. uvLe('UVRECRIADA'))")]
    out += [(4000, E(f'SetGlobal("{i.pe.MARCA}","GLOBAL",1)') + " " + E("SaveGame(1)"))]
    if caminho:
        out += i.IMORTAL
        for a in caminho:
            out += [(12000, f"uvC:MoveToArea('{a}')"), (500, f"uvLog('caminho {a}')")]
        out += [(4000, E("SaveGame(1)"))]  # antes do epilogo: quantas IMOEN2 ha, e onde (EET, 02/01/2027)
    out += epilogo()
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(FOLGA, "uvLog('fim')")]


def julga(caso, linhas, recarga=False):
    """('andou' | 'parou' | 'sem prova', o que se viu)"""
    vistos = [tuple(map(int, m.groups("1"))) for x in linhas if (m := re.match(r"epilogo \d+ plot (-?\d+) imoen (\d+)(?: vivo (\d+))?", x))]
    if recarga and "recarga plot 54" not in linhas:
        return "sem prova", "o save do palacio nao abriu no plot 54"
    if not recarga and caso != "direto" and not any(x == "chegou com plot 51" for x in linhas):
        return "sem prova", "a cena do fim do BG1 nao levou ao Siege"
    if not recarga and caso != "direto" and "palacio imoen 1" not in linhas:
        return "sem prova", "a Imoen que o palacio cria nao apareceu la"
    if not vistos or max(a for a, *_ in vistos) < 660:
        return "sem prova", f"o epilogo nao comecou: {vistos}"
    topo = max(a for a, *_ in vistos)  # Imoen ausente = nenhuma ordem chegou a ela; a foto diz se ela esta la sem obedecer
    if topo == 660 and not any(v for *_, v in vistos):
        return "sem prova", "o heroi nao obedeceu nenhuma ordem no epilogo: morto ou preso (olhar a foto)"
    return ("andou" if topo > 660 else "parou"), f"BD_PLOT {topo}, Imoen {'na area' if any(b for _, b, _ in vistos) else 'ausente'}"


def trocados(copia, pasta):
    """{arquivo da copia: bytes} de cada arquivo da pasta; nome que o override nao tem para tudo: trocar o que nao existe nao testa nada"""
    ha = {x.name.lower(): x for x in (copia / "override").iterdir()}
    novos = {x.name.lower(): x.read_bytes() for x in Path(pasta).iterdir() if x.is_file()}
    if not novos or (falta := sorted(set(novos) - set(ha))):
        sys.exit(f"--troca {pasta}: " + (f"o override nao tem {falta}" if novos else "vazia"))
    return {ha[n]: b for n, b in novos.items()}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--so", nargs="+", choices=CASOS + SEPARA, default=list(CASOS))
    a.add_argument("--recarga", type=Path, metavar="ANTES")
    a.add_argument("--caminho", nargs="*", metavar="AREA", help=f"do palacio ao epilogo por areas do Siege, sem recarregar (sem dizer quais: {' '.join(CAMINHO)})")
    a.add_argument("--troca", type=Path, metavar="PASTA", help="arquivos que entram no override so nesta prova")
    o = a.parse_args(argv)
    if o.caminho is not None:
        o.caminho = tuple(o.caminho) or CAMINHO
    if o.caminho and (o.recarga or "direto" in o.so):
        a.error("--caminho e so para fora e membro (dizer --so), e sem --recarga")
    if o.recarga and "direto" in o.so:
        a.error("--recarga e so para fora e membro: dizer --so")
    base = {c: do_palacio(o.recarga, c) for c in o.so} if o.recarga else i.can.BASE if hasattr(i, "can") else p.BASE
    passos = "log:UVREF.epilogo.1 " + "log:UVREF.epilogo.1 " * 6 + f"foto:chegada log:UVREF.epilogo.11 foto:depois {p.FIM} {p.FIM} saves:s1,1 foto:fim"
    saiu = p.rodar(o.copia, o.destino, {c: fases(c, bool(o.recarga), o.caminho) for c in o.so}, {c: passos for c in o.so}, base=base,
                   ganchos={**i.pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=i.pe.AJUDA + i.ULTIMA,
                   postos=(lambda: trocados(o.copia.resolve(), o.troca)) if o.troca else None)
    viu = {c: julga(c, z, bool(o.recarga)) for c, z in saiu.items()}
    for c, (q, por) in viu.items():
        print(f"{c}: {q} ({por})", *(x for x in saiu[c] if x.startswith("ERRO")), *(medida(o.destino / c) if o.caminho else ()), sep="\n  ")
    if not o.recarga and not o.caminho and (de_novo := [c for c, (q, _) in viu.items() if q == "parou" and c != "direto"]):
        # a Imoen do palacio ainda na memoria engana: quem decide e a partida que recomeca do save do palacio, como para quem joga o Siege inteiro (02/01/2027: a bateria nao fazia isso)
        print("de novo, a partir do save do palacio:", *de_novo)
        r = main([str(o.copia), str(o.destino / "recarga"), "--so", *de_novo, "--recarga", str(o.destino), *(["--troca", str(o.troca)] if o.troca else [])])
        if r:
            return r
        viu |= dict.fromkeys(de_novo, ("andou", "pela recarga"))
    if any(q == "sem prova" for q, _ in viu.values()) or viu.get("direto", ("andou",))[0] != "andou":
        return 2
    return int(any(q == "parou" for q, _ in viu.values()))


if __name__ == "__main__":
    sys.exit(main())
