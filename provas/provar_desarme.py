#!/usr/bin/env python3
"""provar_desarme.py - o motor deixa quem não é ladrão desarmar armadilha? em partida, numa CÓPIA (P275; univo-core, 26/12/2026)

Lido no executável (CGameSprite::RemoveTraps): não há conferência de classe; vale a perícia Achar Armadilhas (já com os bônus) mais 1d10 contra a dificuldade de desarmar, e 100 é
impossível. Aqui, na Torre de Durlag (BG0514), com o clérigo da equipe:
  (1) com perícia 0, um baú ainda não revelado: falha, a armadilha dispara nele (perde vida) e ninguém ganha experiência;
  (2) por roteiro, sem ninguém da equipe (o próprio objeto se desarma): uma do chão, um baú e uma porta, sem experiência;
  (3) com a perícia dada por uma magia de prova: uma do chão, um baú e uma porta, com experiência;
  (4) as mesmas três de novo: nada muda, a experiência vem uma vez só; e o ladrão da equipe, como controle, desarma outro baú, com a experiência dele.
Nenhuma das armadilhas foi revelada antes: a marca de revelada sai no relatório. A equipe tem vida mínima 1 e os inimigos do mapa morrem pelo console (sem isto o protagonista morre na chegada).
Uso: python3 provar_desarme.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]     ~3 min
Saída 0 = os quatro; 1 = algum não; 2 = sem prova
"""
import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

AREA, QUEM, LADRAO, DOM = "BG0514", "UVT2", "UVT1", "UVDESAR"
MINIMA, VAGA = "UVVIDA1", 3  # UVT2 é o 4º da equipe
SEM = {"Container 10": (3292, 315)}
ROTEIRO = ("webtrap2", "Crate01", "Trap03")
CONTROLE = {"Chest03": (2638, 591)}
COM = {"webtrap1": (2008, 1251), "Chest02": (3016, 719), "Door008": (2413, 2404)}
PARADAS = ("antes", "sem", "com", "repete")
# (início da tabela, quantos, tamanho, marca de armada): chão, baú, porta
TABELAS = ((0x5C, 0x5A, "H", 0xC4, 0x6C), (0x70, 0x74, "H", 0xC0, 0x30), (0xA8, 0xA4, "I", 0xC8, 0x70))


def magia(efeito=91, valor=100, tipo=0):
    """SPL sem nome nem figura, um efeito por 10 minutos em quem lança; o padrão é +100 em Achar Armadilhas"""
    s = bytearray(0x72 + 0x28 + 0x30)
    s[0:8] = b"SPL V1  "
    struct.pack_into("<II", s, 8, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<HI", s, 0x1C, 4, 0)
    struct.pack_into("<I", s, 0x34, 1)
    struct.pack_into("<II", s, 0x50, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IHI", s, 0x64, 0x72, 1, 0x9A)
    h = 0x72
    s[h], s[h + 2], s[h + 0xC] = 1, 4, 5
    struct.pack_into("<HHH", s, h + 0xE, 1, 1, 0)
    struct.pack_into("<HH", s, h + 0x1E, 1, 0)
    struct.pack_into("<HBBiiBBI", s, 0x9A, efeito, 1, 0, valor, tipo, 0, 0, 600)
    s[0x9A + 0x12] = 100
    return bytes(s)


def fases():
    ev = r.eval_

    def vai(x, y, quem):
        return (2500, True, ev(f'ActionOverride("{quem}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{quem}",JumpToPoint([{x}.{y}]))') + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)"))

    def desarma(alvo, quem):
        return (6000, True, ev(f'ActionOverride("{quem}",RemoveTraps("{alvo}"))'))

    def todas(alvos, quem=QUEM):
        return [x for alvo, onde in alvos.items() for x in (vai(*onde, quem), desarma(alvo, quem))]
    salva = (6000, True, ev("SaveGame(1)"))
    # o console só existe depois da 1ª ordem; e RemoveTraps com alvo que não está na área DERRUBA o jogo (CGameSprite::RemoveTraps lê o alvo vazio; queda de 26/12, 17h58)
    mata = " ".join([ev("Kill(NearestEnemyOf(Player1))"), ev(f'ActionOverride("{QUEM}",Kill(NearestEnemyOf(Myself)))')] * 10)
    imune = " ".join(ev(f'ActionOverride(Player{i},ApplySpellRES("{MINIMA}",Myself))') for i in range(1, 7))
    return [(3000, True, imune), (12000, True, f"game:SelectAll() uvC:MoveToArea('{AREA}')"), (3000, True, mata), (9000, True, mata), salva,  # 1 a 5
            *todas(SEM), (4000, True, " ".join(ev(f'ActionOverride("{q}",RemoveTraps("{q}"))') for q in ROTEIRO)), salva,  # 6 a 9
            (3000, True, ev(f'ActionOverride("{QUEM}",ApplySpellRES("{DOM}",Myself))')), *todas(COM), salva,  # 10 a 17
            *todas(COM), *todas(CONTROLE, LADRAO), salva, (1000, False, "uvLog('fim')")]  # 18 a 27


def lua():
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(i, como="log"):
        return f"{como}:UVREF.fase.{i}[.] "
    return (v.ABRE + fase(2, "pula") + fase(5) + "foto:chegou saves:antes,1 " + fase(9) + "foto:sem saves:sem,2 " + fase(13) + fase(17) + "foto:com saves:com,3 " + fase(21) + fase(26) + "foto:repete saves:repete,4").split()


def ler(save):
    """{xp e vida: {vaga: valor}, armada e revelada: {nome: 0 ou 1}} do save"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    xp, vida, revelada, mortos = {}, {}, {}, []
    for q in range(o, o + 352 * n, 352):
        vaga, c = struct.unpack_from("<H", g, q + 2)[0], struct.unpack_from("<I", g, q + 4)[0]
        xp[vaga], vida[vaga] = struct.unpack_from("<I", g, c + 0x18)[0], struct.unpack_from("<h", g, c + 0x24)[0]  # a vida do save vem sem o bônus de Constituição: negativa não é morto
        if struct.unpack_from("<I", g, c + 0x20)[0] & 0x800:
            mortos.append(vaga)
    b = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes()
    k, armada = 8, {}
    while k < len(b):
        t, = struct.unpack_from("<I", b, k)
        nome = b[k + 4:k + 4 + t].split(b"\0")[0].decode("latin-1").upper()
        _, c = struct.unpack_from("<II", b, k + 4 + t)
        k += 12 + t
        if nome == AREA + ".ARE":
            a = zlib.decompress(b[k:k + c])
            for ot, nt, f, tam, marca in TABELAS:
                comeco, quantos = struct.unpack_from("<I", a, ot)[0], struct.unpack_from("<" + f, a, nt)[0]
                for e in range(comeco, comeco + tam * quantos, tam):
                    nome = a[e:e + 32].split(b"\0")[0].decode("latin-1")
                    armada.setdefault(nome, struct.unpack_from("<H", a, e + marca)[0])
                    revelada.setdefault(nome, struct.unpack_from("<H", a, e + marca + 2)[0])
        k += c
    return {"xp": xp, "vida": vida, "armada": armada, "revelada": revelada, "mortos": mortos}


def comparar(s):
    ruim = []
    a, sem, com, rep = (s[x] for x in PARADAS)
    todas = [*SEM, *ROTEIRO, *COM, *CONTROLE]
    if any(x["mortos"] for x in s.values()):
        return [f"SEM PROVA: alguém da equipe morreu: { {n: x['mortos'] for n, x in s.items()} }"]
    if any(a["armada"].get(q) != 1 for q in todas):
        return [f"SEM PROVA: deviam começar armadas: { {q: a['armada'].get(q) for q in todas} }"]
    if sem["vida"][VAGA] >= a["vida"][VAGA]:
        ruim.append(f"Container 10: com perícia 0 a armadilha não disparou em quem tentou (vida {a['vida'][VAGA]} -> {sem['vida'][VAGA]}, armada {sem['armada']['Container 10']})")
    for q in ROTEIRO:
        if sem["armada"][q]:
            ruim.append(f"{q}: o roteiro não a desligou")
    # os dois Horrores de Elmo ao lado do baú (2000 cada) morrem com o raio da armadilha: esses 4000 são deles, não do desarme
    if sum(sem["xp"].values()) - sum(a["xp"].values()) not in (0, 2000, 4000):
        ruim.append(f"experiência sem desarmar: {a['xp']} -> {sem['xp']}")
    for q in COM:
        if com["armada"][q]:
            ruim.append(f"{q}: com a perícia, o clérigo não a desarmou")
    if sum(com["xp"].values()) <= sum(sem["xp"].values()):
        ruim.append("desarmar não deu experiência")
    ganho, controle = ({q: y["xp"][q] - x["xp"][q] for q in x["xp"]} for x, y in ((sem, com), (com, rep)))
    if rep["armada"]["Chest03"]:
        ruim.append("controle: nem o ladrão desarmou o baú")
    elif max(controle.values()) * 2 > max(ganho.values()):  # um baú do ladrão contra os três do clérigo: se os três pagassem de novo, seria mais
        ruim.append(f"a experiência veio de novo: {ganho} e depois {controle}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        spls = {a.copia / "override" / f"{DOM}.SPL": magia(), a.copia / "override" / f"{MINIMA}.SPL": magia(208, 1)}
        if any(x.exists() for x in spls) or not a.copia.resolve().name.startswith("_prova"):
            print("SEM PROVA: só numa cópia _prova-*, e sem outra prova destas em curso")
            return 2
        try:
            for x, b in spls.items():
                x.write_bytes(b)
            p.jogar(a, lua(), passos(), 5)
        finally:
            for x in spls:
                x.unlink(missing_ok=True)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    print(*re.findall(r"UVREF ERRO.*", registro.read_text(encoding="utf-8", errors="replace")), sep="\n")
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        s[nome] = ler(x)
        print(nome, "xp", s[nome]["xp"], "vida", s[nome]["vida"], "armada/revelada", {q: (s[nome]["armada"].get(q), s[nome]["revelada"].get(q)) for q in (*SEM, *ROTEIRO, *COM, *CONTROLE)})
    ruim = comparar(s)
    print(*ruim or ["o motor deixa o clérigo desarmar chão, baú e porta com a perícia, dá experiência uma vez só, e o roteiro desliga as três sem dar nada"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
