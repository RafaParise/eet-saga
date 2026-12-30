#!/usr/bin/env python3
"""provar_poderes_dados.py - P317, numa COPIA: um poder de cada familia, dado a um personagem que nao e o dono, aparece no botao, e lancado pela barra e funciona?

O heroi da base entra com os poderes na ficha (o mesmo registro que o EEKeeper escreve: conhecido e memorizado entre os natos), e os cliques sao os do jogador: habilidades especiais, o poder e, se pede alvo, a criatura.
Todos os da lista tinham defeito de botao ou de icone; o poderes_atribuiveis.tph entra so durante a prova. Com --sem-conserto o jogo fica como estava: a prova tem de sair 1.
Quem julga e o save tirado depois de cada um: o efeito do poder na ficha de quem devia, ou a vida que o alvo perdeu. No fim o save e reaberto e salvo outra vez,
e os poderes tem de estar na ficha dos dois. Cada um tem dois usos: o botao nao muda de lugar.
Uso: python3 provar_poderes_dados.py COPIA DESTINO [--sem-conserto] [--so-comparar] [--gemeos] [--aliado] [--so A,B]    (~3 min; --gemeos, 1 min e meio)    fotos em DESTINO/dados/m*.png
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
from quem_recebeu import efeitos, sentidos

HEROI, ALVO = "heroi", "uvalvop"
#        poder: (familia, quem mostra, efeito que tem de estar na ficha; 12 = perdeu vida)
PODERES = {"UVPR801": ("sacerdote (Icewind Dale), a copia da IWPR801", HEROI, 232), "BGWI927": ("mago (Black Pits)", HEROI, 20), "IBODHI4": ("chefe (Bodhi)", ALVO, 12), "DRGRBRHT": ("monstro (dragao verde)", ALVO, 12),
           "IWWI089": ("criatura do fogo (Icewind Dale)", ALVO, 12), "IWIN281": ("nato (Icewind Dale)", ALVO, 157), "BGWI930": ("mago, com alvo (Black Pits)", ALVO, 5)}
CONTROLE = {"SPIN118": ("controle: Invisibilidade, nato que nunca teve defeito", HEROI, 20)}  # ate 30/12 era o SPPR111, de sacerdote: o botao de habilidades nem o mostra. Efeito None = qualquer um do feitico
TODOS = {**PODERES, **CONTROLE}
# feitos so para a prova, com todas as formas no botao de habilidades: (copia de, tipo, nivel)
FEITOS = {"UVGAF20": ("SPPR111", 2, 1), "UVGAF41": ("SPPR111", 4, 1), "UVGAF40": ("SPPR111", 4, 0), "UVGAF31": ("SPPR111", 3, 1), "UVGAF01": ("SPPR111", 0, 1), "UVGFE41": ("BGWI927", 4, 1),
          "UVGEP41": ("BGWI930", 4, 1), "UVGAS48": ("IWPR801", 4, 8), "UVGAV47": ("IWPR729", 4, 7),
          "UVGA8P": ("IWPR801", 4, 8, {"projetil": 473}), "UVGA8R": ("IWPR801", 4, 8, {"alcance": 1}), "UVGA8X": ("IWPR801", 4, 8, {"tira": 232}), "UVGA8B": ("IWPR801", 4, 8, {"tira": 318}),
          "UVGA8C": ("IWPR801", 4, 8, {"area": 232}), "UVGA7P": ("IWPR729", 4, 7, {"projetil": 471}), "UVGA7R": ("IWPR729", 4, 7, {"alcance": 15})}  # 30/12: quem lanca a Aura Sagrada nao a recebe, e a de Vitalidade sim: cruzar o que as separa
GEMEOS = {"UVGAF40": ("nato de nivel 0", HEROI, None), "UVGAF31": ("tipo 3, nivel 1", HEROI, None), "UVGAF01": ("tipo 0, nivel 1", HEROI, None), "UVGFE41": ("Forma Eterea, nato de nivel 1", HEROI, 20),
          "UVGEP41": ("Encantar Pessoa, nato de nivel 1", ALVO, 5), "UVGAS48": ("Aura Sagrada, nato de nivel 8", HEROI, 325), "UVGAV47": ("Aura de Vitalidade, nato de nivel 7", HEROI, 44), "UVGA8P": ("Aura Sagrada com o projetil da Vitalidade", HEROI, 325),
          "UVGA8R": ("Aura Sagrada com alcance 1", HEROI, 325), "UVGA8X": ("Aura Sagrada sem o op 232", HEROI, 325), "UVGA8B": ("Aura Sagrada sem o op 318", HEROI, 325),
          "UVGA8C": ("Aura Sagrada com o op 232 pela area", HEROI, 325), "UVGA7P": ("Vitalidade com o projetil da Sagrada", HEROI, 44), "UVGA7R": ("Vitalidade com alcance 15", HEROI, 44), "UVPASSO": ("Passo Ligeiro do meio-elfo do bosque", HEROI, 176)}
SO_INIMIGO = {"IBODHI4", "DRGRBRHT"}  # o texto diz que so atinge inimigo: o alvo, neutro, vira inimigo na hora da mira e volta ao lugar depois (30/12: contra o neutro o uso saia e o dano nao)
USOS = 2  # com sobra, o botao nao some depois de usado, e cada poder fica sempre no mesmo lugar da barra
LANCA = 9000  # ms do clique ao save: o mais lento desta lista leva 4,2 s, e o projetil anda
CENTRO = (638, 360)  # o pe da criatura quando a camera vai a ela, na tela de 1280 x 720: poder que exige criatura nao aceita o clique no peito (30/12)


def consertados(copia, pasta):
    """{arquivo relativo: bytes} dos poderes desta prova depois do poderes_atribuiveis.tph, com o WeiDU de verdade"""
    jogo, _, ruins, _ = pa.medir(copia)
    ruins = {n: z for n, z in ruins.items() if {n.upper(), pa.COPIAS.get(n, "").upper()} & PODERES.keys()}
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
    return {f"override/{n}.spl": (raiz / f"override/{n}.spl").read_bytes() for n in [*ruins, *(pa.COPIAS[n] for n in ruins if n in pa.COPIAS)]}


def gemeo(spl, tipo=4, nivel=1, muda=None):
    """o mesmo feitico com o tipo (1 mago, 2 sacerdote, 4 nato) e o nivel trocados e todas as formas no botao de habilidades: se so o gemeo lanca, o que prende e o tipo"""
    b = bytearray(spl)
    struct.pack_into("<H", b, 0x1C, tipo)
    struct.pack_into("<I", b, 0x34, nivel)
    o, n = struct.unpack_from("<IH", b, 0x64)
    for k in range(n):
        struct.pack_into("<H", b, o + 40 * k + 2, 4)
    muda = muda or {}
    for campo, onde in (("alcance", 0x0E), ("projetil", 0x26)):
        if campo in muda:
            for k in range(n):
                struct.pack_into("<H", b, o + 40 * k + onde, muda[campo])
    if "tira" in muda or "area" in muda:
        op = muda.get("tira", muda.get("area"))
        achou = [z for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b), 48) if struct.unpack_from("<H", b, z)[0] == op]
        if len(achou) != 1:
            raise ValueError(f"esperava um op {op}, achei {len(achou)}")
        if "area" in muda:  # de quem lanca (1) para todos os que o projetil alcanca (2)
            b[achou[0] + 2] = 2
        else:  # vira op 321 de um feitico que nao existe: nao faz nada
            struct.pack_into("<H", b, achou[0], 321)
            b[achou[0] + 0x14:achou[0] + 0x1C] = b"UVNADA\0\0"
    return bytes(b)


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
           (300, E(f'ActionOverride(Player1,CreateCreature("{ALVO}",[{x}.{y}],0))') + " " + E(f"ActionOverride(Player1,JumpToPoint([{x - 110}.{y + 20}]))")), *([(300, E(f'ActionOverride("{ALVO}",ChangeEnemyAlly(Myself,4))'))] if "--aliado" in sys.argv else []), (2500, E("SaveGame(1)")), (1500, "uvLog('salvo0.')")]
    for k, poder in enumerate(TODOS, 1):  # cada par e (quanto ESPERAR DEPOIS, o que fazer): em 30/12 o save saia 0,7 s depois do clique, antes do efeito, e tudo reprovava
        out += [(800, E(f"MoveViewPoint([{x}.{y}],INSTANT)")), (900, f"buttonArray:OnLButtonPressed({md.ESPECIAIS})"), (1200, f"uvLog('barra{k}.')"),
                (700, f"buttonArray:OnLButtonPressed({k - 1})"), (LANCA, f"uvLog('mira{k}.')" + (" " + E(f'ActionOverride("{ALVO}",ChangeEnemyAlly(Myself,255))') if poder in SO_INIMIGO else "")), (1500, E("SaveGame(1)")), (400, f"uvLog('salvo{k}.')")]
        if poder in SO_INIMIGO:
            out += [(300, E(f'ActionOverride("{ALVO}",ChangeEnemyAlly(Myself,128))')), (300, E(f'ActionOverride("{ALVO}",ClearActions(Myself))')), (900, E(f'ActionOverride("{ALVO}",JumpToPoint([{x}.{y}]))'))]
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


def usos(f, poder):
    """quantas vezes o poder ainda esta pronto"""
    o, n = struct.unpack_from("<2I", f, 0x2B0)
    return sum(f[z + 8] & 1 for z in range(o, o + 12 * n, 12) if md.txt(f[z:z + 8]).upper() == poder)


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
    if "--gemeos" in sys.argv:  # so a pergunta do tipo: cada um de mago ou sacerdote ao lado do gemeo nato
        TODOS.clear()
        TODOS.update(GEMEOS)
    if "--so" in sys.argv:
        quais = set(sys.argv[sys.argv.index("--so") + 1].upper().split(","))
        for n in [n for n in TODOS if n not in quais]:
            del TODOS[n]
        if len(TODOS) != len(quais):
            sys.exit("--so: ha nome que nao esta na lista")
    if "--so-comparar" not in sys.argv:
        destino.mkdir(parents=True, exist_ok=True)
        for x in ("dados", "volta", "base", "base2"):
            d.r.shutil.rmtree(destino / x, ignore_errors=True)
        with tempfile.TemporaryDirectory(prefix="poderes-", dir=Path.home() / ".cache") as z:
            postos = {} if "--sem-conserto" in sys.argv else {copia / n: b for n, b in consertados(copia, z + "/j").items()}
        # neutro, 900 de vida, nao passa em salvaguarda
        postos[copia / f"override/{ALVO}.cre"] = q.bicho(q.mm.alvo(q.mm.gm.Leitor(copia), "a"), ALVO, ficha={0x271: 1, 0x272: 1, **{0x54 + i: 30 for i in range(5)}, 0x24: 0x84, 0x25: 3, 0x26: 0x84, 0x27: 3})
        for n, (de, *como) in FEITOS.items():
            postos[copia / f"override/{n}.spl"] = gemeo(q.mm.gm.Leitor(copia).ler(de.lower(), "spl"), *como)
        if "UVPASSO" in TODOS:
            import provar_racas_consertadas as pr
            with tempfile.TemporaryDirectory(prefix="racas-", dir=Path.home() / ".cache") as z:
                postos |= {copia / n: b for n, b in pr.instalar(copia, z + "/j")[0].items()}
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
        if erro:
            erro += "; o uso foi gasto" if usos(fichas[k][HEROI], p) < usos(fichas[k - 1][HEROI], p) else "; o uso NAO foi gasto: o jogo nem comecou a lancar"
        ruim |= bool(erro)
        print(f"{'ERRO' if erro else 'ok':5} {familia}: {p}" + (f": {erro}" if erro else ""))
        if "--aliado" in sys.argv and not erro:  # a criatura ao lado, agora aliada, tem de levar o mesmo que quem lancou
            meu, dele = (sentidos(efeitos(fichas[k][x], p)) for x in (HEROI, ALVO))
            ruim |= meu != dele
            print(f"{'ok' if meu == dele else 'ERRO':5} o aliado ao lado recebe o mesmo de {p}: {len(dele)} de {len(meu)}" + ("" if meu == dele else f"; so em quem lanca {[e for e in meu if e not in dele]}, so no aliado {[e for e in dele if e not in meu]}"))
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
