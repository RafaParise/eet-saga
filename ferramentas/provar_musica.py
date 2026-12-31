#!/usr/bin/env python3
"""provar_musica.py COPIA DESTINO [--musicas bp4,d1] [--todas] [--voltas]: numa COPIA, os finais das musicas de batalha abrem depois do musica_etiquetas.py.

O mesmo roteiro duas vezes, no mesmo save: "antes" com as partituras da copia, "depois" com as consertadas (so durante a prova; voltam sozinhas).
Para cada musica: poe no lugar da de combate (SetMusic), toca na hora (StartMusic FORCE) e pede a do dia (PLAY), que faz o motor abrir o final.
Conta no jogo.log os "Failed to load file (install:/music/...)" de cada uma. Copia ja consertada: so ha o "depois".
--voltas: em vez disso, a repeticao das musicas do IWD (musica_voltas.py). A partitura vira uma sonda: um trecho, a linha que manda voltar (para NAOA)
e dois trechos que nao existem, NAOB e NAOA. O jogo reclama de NAOA = obedeceu a volta; de NAOB = seguiu reto; de nenhum = parou ali.
  Saida 0 = so volta com o conserto; 1 = com o conserto nao volta; 2 = ja voltava sem ele (conserto a toa) ou nao tocou.
A espera de cada musica sai da duracao gravada no proprio som (perto de 1 min e meio por vez com as 6 do padrao).
Saida 0 = no "antes" cada musica acusa o erro e no "depois" nenhuma; 1 = sobrou erro; 2 = sem prova (nao tocou, ou o "antes" nao acusa).
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import musica_etiquetas as m  # noqa: E402
import musica_voltas as mv  # noqa: E402
import prova_rapida as p  # noqa: E402

PADRAO = "bp4,bc1,bd4,bl1,d1,w1"
COMBATE, DIA, FORCA, TOCA = 3, 0, 1, 2  # MUSIC.IDS e MFLAGS.IDS
TOCANDO = 5  # segundos de combate antes de pedir a do dia
ABERTURA = 20  # segundos antes da 1a musica: com o jogo ainda engasgado de carregar, 5 s de relogio deram 1 giro do jogo em vez de 11 (30/12, o bp4)
GIRO = "m_sGlobalName=UVQGIRO,"
FALHA = re.compile(r"UVREF toca ([^\s.]+)|Failed to load file \(install:/music/([^)]+)\)")


def numeros(override):
    """{partitura em minuscula: numero} do SONGLIST.2da"""
    tab = next(x for x in override.iterdir() if x.name.lower() == "songlist.2da")
    saida = {}
    for linha in tab.read_text(errors="replace").splitlines()[3:]:
        c = linha.split()
        if len(c) > 2 and c[0].isdigit():
            saida.setdefault(c[2].lower().removesuffix(".mus"), int(c[0]))
    return saida


def duracao(som):
    """segundos do .acm (Interplay) ou do Ogg que alguns .acm sao; 6 se nao der para ler"""
    b = som.read_bytes() if som.is_file() else b""
    if b[:4] == b"OggS":
        v, fim = b.find(b"\x01vorbis"), b.rfind(b"OggS")
        total, taxa = struct.unpack_from("<q", b, fim + 6)[0], struct.unpack_from("<I", b, v + 12)[0] if v > 0 else 0
    elif len(b) > 14:
        amostras, canais, taxa = struct.unpack_from("<IHH", b, 4)
        total = amostras / max(canais, 1)
    else:
        return 6.0
    return total / taxa if taxa and 0 < total / taxa < 120 else 6.0


def linhas_de(partitura):
    return [x for x in partitura.decode("latin1").splitlines()[2:] if x.strip() and not x.lstrip().startswith("#")]


def primeiro(musica, x):
    """segundos do 1o trecho da partitura x"""
    dados = (musica / f"{x}.mus").read_bytes()
    pasta, trecho = dados.split(b"\n", 1)[0].strip().decode("latin1").lower(), linhas_de(dados)[0].split()[0].lower()
    return duracao(musica / pasta / f"{pasta}{trecho}.acm")


def fases(musicas, num, espera, sair=None):
    """espera = {musica: segundos}. sair = a musica que faz de "a do dia": TOCANDO segundos depois de comecar pede ela, e o motor abre o final.
    Medido em 30/12/2026: a do dia tem de ter musica (o save pode estar sem); com 1 s tocando e a do save, nada abriu. O erro do final aparece perto de
    4 s depois de a musica comecar, antes ate do pedido da do dia: o que conta e ela tocar esse tempo de verdade"""
    e, saida = p.r.eval_, []
    if sair:
        saida.append((500, e(f"SetMusic({DIA},{num[sair]})")))
    antes = ABERTURA
    for x in musicas:
        saida.append((int(antes * 1000), f"uvLog('toca {x}.') " + e(f"SetMusic({COMBATE},{num[x]})") + " " + e(f"StartMusic({COMBATE},{FORCA})")))
        if sair:
            saida.append((TOCANDO * 1000, e(f"StartMusic({DIA},{TOCA})")))
        antes = espera[x]
    return saida + [(int(antes * 1000), "uvLog('toca nada.') uvLog('fim')")]


def passos(musicas):
    """um passo por musica: cada espera do log vale 40 s, e um so no fim matava a partida no meio"""
    return " ".join(f"log:UVREF.toca.{x}[.]" for x in (*musicas, "nada")) + " log:UVREF.fim"


def consertadas(musica, nomes):
    """{arquivo: bytes} das partituras com a etiqueta em minuscula"""
    mudar, _ = m.planejar(musica)
    saida = {}
    for x in nomes:
        b = bytearray((musica / f"{x}.mus").read_bytes())
        for pos, tag in mudar.get(f"{x}.mus", ()):
            b[pos:pos + len(tag)] = tag.lower().encode("latin1")
        saida[musica / f"{x}.mus"] = bytes(b)
    return saida


def sondas(musica, plano):
    """(antes, depois, espera) do --voltas"""
    antes, depois, espera = {}, {}, {}
    for mus, (velho, novo, _) in plano.items():
        x, par = Path(mus).stem, []
        for texto in (velho, novo):
            todas = linhas_de(texto.encode("latin1"))
            volta = next((c for c in (i.lower().split("@tag")[0].split() for i in todas) if len(c) == 3), None)
            if volta is None:
                break
            alvo = next(c for c in (i.split()[0] for i in todas) if c.lower() == volta[2])
            par.append("\n".join([texto.splitlines()[0].strip(), "4", alvo, f"{volta[0].upper()} {volta[1].upper()} NAOA", "NAOB", "NAOA", ""]).encode("latin1"))
        if len(par) == 2:
            antes[musica / mus], depois[musica / mus] = par
            espera[x] = sum(duracao(musica / x / f"{x}{i.lower()}.acm") for i in (alvo, volta[0])) + 6
    return antes, depois, espera


def rumo(arquivos):
    """o que o jogo fez na linha de volta, pelos arquivos de que reclamou"""
    achou = next((n for a in arquivos or () for n in ("NAOA", "NAOB") if a.upper().endswith(n + ".ACM")), None)
    return "nao tocou" if arquivos is None else {"NAOA": "voltou", "NAOB": "seguiu reto", None: "parou"}[achou]


def veredito_voltas(musicas, antes, depois):
    linhas, pior = [], 0
    for x in musicas:
        a, d = rumo(antes.get(x)), rumo(depois.get(x))
        r, t = (2, "SEM PROVA") if "nao tocou" in (a, d) else (1, "ERRADO") if d != "voltou" else (2, "A TOA") if a == "voltou" else (0, "certo")
        pior = r if r and pior != 1 else pior
        linhas.append(f"{t}: {x} | antes {a} {antes.get(x)} | depois {d} {depois.get(x)}")
    return pior, linhas


def falhas(log):
    """{musica: [arquivos que nao abriram]} na ordem do roteiro; so entra musica que tocou"""
    saida, agora = {}, None
    for toca, arq in FALHA.findall(log):
        if toca:
            agora = saida.setdefault(toca, [])
        elif agora is not None and arq not in agora:
            agora.append(arq)
    saida.pop("nada", None)
    return saida


def giros(log):
    """{musica: giros do jogo enquanto ela era a da vez}: o tempo que ela tocou de verdade, sem os engasgos"""
    saida = {}
    for pedaco in log.split("UVREF toca ")[1:]:
        saida[re.match(r"[^\s.]*", pedaco)[0]] = pedaco.count(GIRO)
    return saida


def curtas(musicas, antes, depois):
    """as que no "depois" tocaram bem menos que no "antes": ali a falta de erro nao prova nada"""
    return {x for x in musicas if depois.get(x, 0) < 0.6 * antes.get(x, 0)}


def veredito(musicas, antes, depois, curta=()):
    """(saida, linhas). antes = None: copia que ja veio consertada. curta: as que tocaram de menos no "depois\""""
    linhas, pior = [], 0
    for x in musicas:
        a, d = None if antes is None else antes.get(x), depois.get(x)
        if d is None or (antes is not None and not a):
            r, t = 2, "SEM PROVA: " + ("nao tocou" if d is None or a is None else "o antes nao acusa erro")
        elif not d and x in curta:
            r, t = 2, "SEM PROVA: tocou de menos no depois"
        else:
            r, t = (1, "ERRADO") if d else (0, "certo")
        pior = r if r and pior != 1 else pior
        linhas.append(f"{t}: {x} | antes {a if antes is not None else 'ja consertada'} | depois {d}")
    return pior, linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--musicas", default=PADRAO)
    ap.add_argument("--todas", action="store_true", help="todas as que o conserto muda")
    ap.add_argument("--voltas", action="store_true", help="prova o musica_voltas.py")
    a = ap.parse_args(argv)
    musica, num = a.copia.resolve() / "music", numeros(a.copia / "override")
    if a.voltas:
        antes, depois, espera = sondas(musica, mv.planejar(musica))
        lista, mudar = list(espera), {f"{x}.mus" for x in espera}
        if not lista:
            print("nada a voltar: a copia ja veio consertada; aqui so a leitura vale (musica_voltas.py)")
            return 0
    else:
        mudar, _ = m.planejar(musica)
        lista = [Path(x).stem for x in mudar] if a.todas and mudar else a.musicas.split(",")
        antes, depois = {}, consertadas(musica, lista)
        espera = {x: 2 * primeiro(musica, x) + 5 for x in lista}
    if sem := [x for x in lista if x not in num]:
        print("fora do SONGLIST:", *sem)
        return 2
    dia = None if a.voltas else next(x for x in num if x not in lista and (musica / f"{x}.mus").is_file() and f"{x}.mus" not in mudar and len(linhas_de((musica / f"{x}.mus").read_bytes())) > 3)  # nem muda (g3blank), nem uma que acuse por si
    if longa := [x for x in lista if espera[x] > 35]:
        print("nao cabe nos 40 s de cada passo:", *longa)
        return 2
    roteiro, res, giro = fases(lista, num, espera, dia), {}, {}
    prazo = 120 + sum(ms for ms, _ in roteiro) // 1000 * 2
    for nome, postos in (("antes", antes), ("depois", depois)):
        if nome == "antes" and not any(f"{x}.mus" in mudar for x in lista):
            res[nome] = None
            continue
        r = p.rodar(a.copia, a.destino, {nome: roteiro}, {nome: passos(lista)}, base=a.base, juntos=1, prazo=prazo, postos=postos)
        print(*(x for x in r[nome] if x.startswith("ERRO")), sep="\n", end="")
        log = a.destino / nome / "jogo.log"
        texto = log.read_text(errors="replace") if log.is_file() else ""
        res[nome], giro[nome] = falhas(texto), giros(texto)
    saida, linhas = veredito_voltas(lista, res["antes"], res["depois"]) if a.voltas else veredito(lista, res["antes"], res["depois"], curtas(lista, giro.get("antes", {}), giro["depois"]))
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
