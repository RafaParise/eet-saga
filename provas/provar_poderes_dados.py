#!/usr/bin/env python3
"""provar_poderes_dados.py - P317, numa COPIA: um poder de cada familia, dado a um personagem que nao e o dono, aparece no botao, e lancado pela barra e funciona?

O heroi da base entra com os poderes na ficha (o mesmo registro que o EEKeeper escreve: conhecido e memorizado entre os natos), e os cliques sao os do jogador: habilidades especiais, o poder e, se pede alvo, a criatura.
Todos os da lista tinham defeito de botao ou de icone; o poderes_atribuiveis.tph entra so durante a prova. Com --sem-conserto o jogo fica como estava: a prova tem de sair 1.
Quem julga e o save tirado depois de cada um: o efeito do poder na ficha de quem devia, ou a vida que o alvo perdeu. No fim o save e reaberto e salvo outra vez,
e os poderes tem de estar na ficha dos dois. Cada um tem dois usos: o botao nao muda de lugar.
Uso: python3 provar_poderes_dados.py COPIA DESTINO [--sem-conserto] [--so-comparar]    (~4 min)    fotos em DESTINO/dados/m*.png
Saida 0 = certo; 1 = diferenca; 2 = falta prova
"""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import poderes_atribuiveis as pa
import provar_menu_duplo as md
import provar_poderes_lancados as t

HEROI, ALVO = "heroi", "uvalvop"
#        poder: (familia, quem mostra, efeito que tem de estar na ficha; 12 = perdeu vida)
PODERES = {"IWPR801": ("sacerdote (Icewind Dale)", HEROI, 325), "BGWI927": ("mago (Black Pits)", HEROI, 20), "IBODHI4": ("chefe (Bodhi)", ALVO, 12), "DRGRBRHT": ("monstro (dragao verde)", ALVO, 12),
           "IWWI089": ("criatura do fogo (Icewind Dale)", ALVO, 12), "IWIN281": ("nato (Icewind Dale)", ALVO, 157), "BGWI930": ("mago, com alvo (Black Pits)", ALVO, 5)}
CONTROLE = {"SPPR111": ("controle: sacerdote de nivel 1, que nunca teve defeito", HEROI, None)}  # None = qualquer efeito do feitico na ficha
TODOS = {**PODERES, **CONTROLE}
USOS = 2  # com sobra, o botao nao some depois de usado, e cada poder fica sempre no mesmo lugar da barra
CENTRO = (638, 360)  # o pe da criatura quando a camera vai a ela, na tela de 1280 x 720: poder que exige criatura nao aceita o clique no peito (30/12)


def consertados(copia, pasta):
    """{arquivo relativo: bytes} dos poderes desta prova depois do poderes_atribuiveis.tph, com o WeiDU de verdade"""
    jogo, _, ruins, _ = pa.medir(copia)
    ruins = {n: z for n, z in ruins.items() if n.upper() in PODERES}
    raiz = Path(pasta)
    for d in ("override", "lang/pt_BR", "m"):
        (raiz / d).mkdir(parents=True)
    (raiz / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (raiz / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 18 + 26) + b"\0" * 26)
    (raiz / "lang/en_US").symlink_to("pt_BR")
    for n in ruins:
        (raiz / f"override/{n}.spl").write_bytes(jogo["l"].ler(n, "spl"))
    (raiz / "m/a.tph").write_text(pa.consertos(jogo, ruins), encoding="utf-8")
    (raiz / "m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~m/a.tph~\n")
    (raiz / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"], cwd=raiz, capture_output=True, text=True,
                       errors="replace", stdin=subprocess.DEVNULL, timeout=90)
    if r.returncode or "ERROR" in r.stdout:
        raise RuntimeError(r.stdout[-2000:])
    return {f"override/{n}.spl": (raiz / f"override/{n}.spl").read_bytes() for n in ruins}


def com_poderes(cre, poderes):
    """a ficha com cada poder na lista de NATOS, conhecido e memorizado USOS vezes no nivel 1, seja qual for o tipo do feitico: e o que o EEKeeper grava.
    Por roteiro (AddSpecialAbility) o de mago ou de sacerdote ia para o livro de feiticos, e quem nao tem livro ficava sem ele (visto em jogo, 30/12)."""
    b = bytearray(cre)
    ko, kn, io, n_i, mo, mn = struct.unpack_from("<6I", b, 0x2A0)
    nome = lambda p: p.encode().ljust(8, b"\0")  # noqa: E731
    sabe = b[ko:ko + 12 * kn] + b"".join(nome(p) + struct.pack("<HH", 0, 2) for p in poderes)
    info = [list(struct.unpack_from("<HHHHII", b, io + 16 * k)) for k in range(n_i)]
    prontos = [b[mo + 12 * a:mo + 12 * (a + q)] for *_, a, q in info]
    natos = next((k for k, x in enumerate(info) if x[0] == 0 and x[3] == 2), None)
    if natos is None:  # quem nunca teve poder nato nao tem a linha: ela nasce aqui
        natos = len(info)
        info.append([0, 0, 0, 2, 0, 0])
        prontos.append(b"")
    prontos[natos] += b"".join(nome(p) + struct.pack("<I", 1) for p in poderes for _ in range(USOS))
    linhas, onde = b"", 0
    for k, x in enumerate(info):
        q = len(prontos[k]) // 12
        cabe = [max(v, q) for v in x[1:3]] if k == natos else x[1:3]
        linhas += struct.pack("<HHHHII", x[0], *cabe, x[3], onde, q)
        onde += q
    struct.pack_into("<II", b, 0x2A0, len(b), len(sabe) // 12)
    b += sabe
    struct.pack_into("<II", b, 0x2A8, len(b), len(info))
    b += linhas
    struct.pack_into("<II", b, 0x2B0, len(b), onde)
    return bytes(b + b"".join(prontos))


def dar_ao_heroi(gam, poderes):
    """o .gam com a ficha nova do heroi no fim do arquivo: nada do que ja estava muda de lugar"""
    b = bytearray(gam)
    p, = struct.unpack_from("<I", b, 0x20)
    nova = com_poderes(md.heroi(gam), poderes)
    struct.pack_into("<II", b, p + 4, len(b), len(nova))
    return bytes(b + nova)


def fases(E, onde):
    x, y = onde
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')),
           (300, E(f'ActionOverride(Player1,CreateCreature("{ALVO}",[{x}.{y}],0))') + " " + E(f"ActionOverride(Player1,JumpToPoint([{x - 110}.{y + 20}]))")), (2500, E("SaveGame(1)")), (1500, "uvLog('salvo0.')")]
    for k in range(1, len(TODOS) + 1):
        out += [(1000, E(f"MoveViewPoint([{x}.{y}],INSTANT)")), (1000, f"buttonArray:OnLButtonPressed({md.ESPECIAIS})"), (900, f"uvLog('barra{k}.')"),
                (2200, f"buttonArray:OnLButtonPressed({k - 1})"), (700, f"uvLog('mira{k}.')"), (12000, E("SaveGame(1)")), (1500, f"uvLog('salvo{k}.')")]
    return out + [(800, "uvLog('fim')")]


def passos():
    p = ["log:UVREF.salvo0[.]", "saves:s0,0"]  # a gravacao rapida gira em quatro lugares: copiar depois de cada uma
    for k, (_, quem, _) in enumerate(TODOS.values(), 1):
        p += [f"log:UVREF.barra{k}[.]", f"foto:b{k}", f"log:UVREF.mira{k}[.]"] + ([f"foto:m{k}", f"clique:{CENTRO[0]},{CENTRO[1]}"] if quem == ALVO else []) + ["espera:3", f"foto:d{k}", f"log:UVREF.salvo{k}[.]", f"saves:s{k},0"]
    return " ".join([*p, "log:UVREF.fim"])


def volta(E):
    """reabre o save do fim: a barra com todos os poderes, e salva outra vez"""
    return [(1500, f"buttonArray:OnLButtonPressed({md.ESPECIAIS})"), (900, "uvLog('barra.')"), (3000, E("SaveGame(2)")), (1500, "uvLog('salvo.')"), (800, "uvLog('fim')")]


def julgar(poder, antes, depois):
    """erro, ou None. antes e depois = {HEROI: ficha, ALVO: ficha}"""
    _, quem, op = TODOS[poder]
    if quem not in antes or quem not in depois:
        return f"{quem} nao esta no save"
    if op == 12:
        a, b = (struct.unpack_from("<h", f[quem], 0x24)[0] for f in (antes, depois))
        return None if b < a else f"o alvo tinha {a} de vida e ficou com {b}"
    return None if any((op is None or e[0] == op) and e[4] == poder for e in marcas(depois[quem])) else f"o efeito {op} de {poder} nao esta na ficha de {quem}"


def marcas(f):
    """[(op, p1, p2, prazo, feitico de onde veio)]"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [(*struct.unpack_from("<I", f, z + 8), *struct.unpack_from("<ii", f, z + 0x14), struct.unpack_from("<I", f, z + 0x20)[0], md.txt(f[z + 0x8C:z + 0x94]).upper()) for z in range(o, o + 264 * n, 264)]


def main():
    copia, destino = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import provar_resistencias as q
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if "--so-comparar" not in sys.argv:
        destino.mkdir(parents=True, exist_ok=True)
        for x in ("dados", "volta", "base", "base2"):
            d.r.shutil.rmtree(destino / x, ignore_errors=True)
        with tempfile.TemporaryDirectory(prefix="poderes-", dir=Path.home() / ".cache") as z:
            postos = {} if "--sem-conserto" in sys.argv else {copia / n: b for n, b in consertados(copia, z + "/j").items()}
        # neutro, 900 de vida, nao passa em salvaguarda
        postos[copia / f"override/{ALVO}.cre"] = q.bicho(q.mm.alvo(q.mm.gm.Leitor(copia), "a"), ALVO, ficha={0x271: 1, 0x272: 1, **{0x54 + i: 30 for i in range(5)}, 0x24: 0x84, 0x25: 3, 0x26: 0x84, 0x27: 3})
        t.por_base(d, destino / "base")
        gam = d.v.gam_de(destino / "base")
        gam.write_bytes(dar_ao_heroi(gam.read_bytes(), TODOS))
        for y in d.p.rodar(copia, destino, {"dados": fases(d.E, (1700, 880))}, {"dados": passos()}, postos=postos, base=destino / "base", juntos=1)["dados"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
        fim = salvos(d, destino / f"dados/s{len(TODOS)}", 1)
        if fim:
            d.r.shutil.copytree(fim[-1], destino / "base2")
            for y in d.p.rodar(copia, destino, {"volta": volta(d.E)}, {"volta": "log:UVREF.barra[.] foto:todos log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, postos=postos, base=destino / "base2", juntos=1)["volta"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
    ss = [z[-1] for k in range(len(TODOS) + 1) if (z := salvos(d, destino / f"dados/s{k}", 1))]
    if len(ss) != len(TODOS) + 1:
        print(f"SEM PROVA: {len(ss)} saves de {len(TODOS) + 1}")
        return 2
    fichas = [{HEROI: md.heroi(d.v.gam_de(s).read_bytes()), **q.por_nome(s)} for s in ss]
    ruim = 0
    for k, (p, (familia, *_)) in enumerate(TODOS.items(), 1):
        erro = julgar(p, fichas[k - 1], fichas[k])
        ruim |= bool(erro)
        print(f"{'ERRO' if erro else 'ok':5} {familia}: {p}" + (f": {erro}" if erro else ""))
    reaberto = salvos(d, destino / "volta/s0", 2)
    if not reaberto:
        print("SEM PROVA: o save nao reabriu")
        return 2
    for nome, f in (("no save", fichas[-1][HEROI]), ("no save reaberto", md.heroi(d.v.gam_de(reaberto[-1]).read_bytes()))):
        falta = sorted(set(TODOS) - {n.upper() for n in t.natos(f)})
        ruim |= bool(falta)
        print(f"{'ERRO' if falta else 'ok':5} os {len(TODOS)} poderes {nome}" + (f": faltam {falta}" if falta else ""))
    return int(ruim)


def salvos(d, pasta, lugar):
    """saves daquele lugar, do mais velho ao mais novo pelo relogio do jogo"""
    return sorted(Path(pasta).glob(f"{lugar:09}-*"), key=lambda s: struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0])


if __name__ == "__main__":
    sys.exit(main())
