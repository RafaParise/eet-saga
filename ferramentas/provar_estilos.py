#!/usr/bin/env python3
"""provar_estilos.py - P313, em partida, numa COPIA: os seis jeitos de lutar com a mesma ficha, nos niveis 1, 10 e 20, contra o que a estilos_conta.py diz (30/12/2026)

Seis guerreiros iguais (nivel, Forca, pericia, armadura e encanto da tabela NIVEIS da conta) mudam so o que tem nas maos: montante, alabarda, lanca, longa e curta, longa sozinha, longa e escudo. Cada um luta com um inimigo que nao morre e revida.
Do registro que o motor escreve de cada golpe ("Extra Feedback") saem, sem depender de sorte: o menor dado que acerta e o maior que erra (o acerto de cada mao, e o do inimigo contra ele: o dano levado), e a parte fixa do dano (Forca, pericia, estilo e o 2580).
Os ataques por rodada sao contados entre dois saves. No nivel 20 mais dois: um larga o montante pela longa, outro perde a Forca por feitico; 12 s depois da ordem nenhum dos dois pode ter o bonus das duas maos
(a ordem espera o golpe em curso, e o 2580 avisa que o bonus sobra de 3 a 4 s depois da troca; com 6 s, em 30/12, 1 golpe de 20 ainda o tinha).
Uso: python3 ferramentas/provar_estilos.py COPIA DESTINO [--niveis 1,10,20] [--por] [--so-comparar]      (~5 min por nivel; precisa das bibliotecas do univo-core em ~/Projetos/univo-core/entregas-eet)
  --por: a copia ainda nao tem o 2580: ele e feito agora pelo WeiDU numa pasta temporaria, e entra so durante a prova
Saida 0 = tudo como a conta, e nenhum estilo dominado fora dos de SABIDO; 1 = diferente; 2 = falta prova.
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import estilos_conta as conta  # noqa: E402
from estilos_do_livro import CERTO  # noqa: E402
from forca_duas_maos import a_mais  # noqa: E402
import saves_rapidos as sr  # noqa: E402

# na ordem de conta.MAOS: (arma, pericia, na outra mao, pericia dela, pericia do estilo)
ARMAS = {"arma unica (longa)": ("SW1H04", 90, "", 0, 113), "escudo (longa)": ("SW1H04", 90, "SHLD05", 0, 112), "duas maos (montante)": ("SW2H01", 93, "", 0, 111), "duas maos (alabarda)": ("HALB01", 99, "", 0, 111),
         "duas maos (lanca)": ("SPER01", 98, "", 0, 111), "duas armas (longa e curta)": ("SW1H04", 90, "SW1H07", 91, 114)}
PONTOS = {1: 2, 10: 5, 20: 5}  # os que dao o acerto e o dano de pericia da conta (wspecial.2da)
TROCA = (("larga o montante", "duas maos (montante)"), ("perde a Forca", "duas maos (alabarda)"))  # so no nivel 20
GENTE = (216454, 209482, 209475, 209474, 9489, 209488, 9478, 80763)  # nome na tela de quem se mede: um para cada, para separar os golpes no registro
INIMIGOS = (6309, 6627, 6629, 8765, 15977, 25153, 9410, 12837)
ESCUDO, ESPERA, VOLTAS, FRACO = 2, 16000, 9, "UVESFRA"
SABIDO = {(1, "escudo (longa)", "arma unica (longa)")}  # dominado de proposito, ate o primeiro escudo melhor: docs/ARMAS-LIVROS.md, "Fica um caso, no nivel 1"
GOLPES = 25  # menos que isto de uma mao = sem prova


def item(i, enc):
    return f"UVE{enc}{i[:2]}{i[-2:]}"[:8]


def encantado(b, enc):
    """a copia com este encanto: acerto e dano em cada golpe, ou a CA do escudo"""
    b = bytearray(b)
    o, n = struct.unpack_from("<IH", b, 0x64)
    struct.pack_into("<I", b, 0x60, enc)
    b[0x18] |= 0x40  # magica: nao quebra no meio
    b[0x1E:0x22] = bytes(4)  # sem proibicao de classe e raca
    for k in range(n):
        h = o + 0x38 * k
        for z in (0x14, 0x1A):
            struct.pack_into("<h", b, h + z, struct.unpack_from("<h", b, h + z)[0] + enc)
    if not n:
        e, i, m = struct.unpack_from("<IHH", b, 0x6A)
        z = next(e + 48 * (i + k) for k in range(m) if struct.unpack_from("<H", b, e + 48 * (i + k))[0] == 0 and struct.unpack_from("<i", b, e + 48 * (i + k) + 8)[0] == 0)
        struct.pack_into("<i", b, z + 4, struct.unpack_from("<i", b, z + 4)[0] + enc)
    return bytes(b)


def feito(l, copia):
    """{arquivo: bytes} do 2580 feito agora"""
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp:
        t = Path(tmp)
        for x in ("override", "lang/pt_BR", "univo_eet/lib"):
            (t / x).mkdir(parents=True)
        k = bytearray((copia / "chitin.key").read_bytes()[:24])
        struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
        (t / "chitin.key").write_bytes(k)
        shutil.copy(copia / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
        (t / "lang/en_US").symlink_to("pt_BR")
        for n in {x[0].lower() for x in ARMAS.values()}:
            (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
        for n in ("weapprof", "splprot", "strmod", "strmodex"):
            (t / f"override/{n}.2da").write_bytes(l.ler(n, "2da"))
        for n in ("forca_duas_maos.tph", "feitico.tpa"):
            shutil.copy(AQUI.parent / "mods/univo_eet/lib" / n, t / "univo_eet/lib")
        (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~univo_eet/lib/forca_duas_maos.tph~\n")
        (t / "WeiDU.log").touch()
        r = subprocess.run([str(copia / "weidu") if (copia / "weidu").exists() else "weidu", "m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        if r.returncode or re.search("ERROR", r.stdout):
            sys.exit("WeiDU: " + r.stdout[-900:])
        return {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir() if p.name.lower() not in ("weapprof.2da", "strmod.2da", "strmodex.2da")}


def casos(nivel):
    """[(o que e, maos)]"""
    return [(m, m) for m in conta.MAOS] + (list(TROCA) if nivel == 20 else [])


def pessoas(d, m, molde, nivel):
    """(arquivos, [(quem, lugar)])"""
    _, _, _, enc, _, ca, (tac0_i, ca_i, *_) = conta.NIVEIS[nivel]
    forca, arq, cria = conta.FORCA[nivel][0], {}, []
    for i, (que, maos) in enumerate(casos(nivel)):
        arma, p1, outra, p2, estilo = ARMAS[maos]
        x, y = m.LUGARES[i]
        ficha = {**d.FICHA, 0x46: ca & 255, 0x47: ca >> 8 & 255, 0x48: ca & 255, 0x49: ca >> 8 & 255, 0x52: 21 - nivel, 0x53: 1, 0x234: nivel, 0x235: 0, 0x236: 0, 0x238: forca, 0x239: 0, 0x23C: 10, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        efs = [*d.pt.IMORTAL, (233, PONTOS[nivel], p1), *([(233, PONTOS[nivel], p2)] if p2 else []), (233, 2, estilo)]
        if que == TROCA[0][0]:
            efs += [(233, PONTOS[nivel], 90)]
        itens = [(d.pt.ARMA1, item(arma, enc))] + ([(ESCUDO, item(outra, enc))] if outra else []) + ([(d.pt.ARMA2, item("SW1H04", enc))] if que == TROCA[0][0] else [])
        f = bytearray(d.pt.bicho(molde, f"uvza{i:02}", efs, ficha=ficha, itens=itens))
        struct.pack_into("<II", f, 8, *[GENTE[i]] * 2)
        g = bytearray(d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL, ficha={**d.FICHA, 0x46: ca_i, 0x48: ca_i, 0x52: tac0_i, 0x53: 5, 0x238: 10, 0x239: 0, 0x23C: 10}, itens=[(d.pt.ARMA1, "SW1H04")]))
        struct.pack_into("<II", g, 8, *[INIMIGOS[i]] * 2)
        for b in (f, g):
            b[0x248:0x270] = b"None\0\0\0\0" * 5
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": bytes(g)}
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def fases(E, cena_de, salva, cria, nivel):
    n = len(casos(nivel))
    junto = lambda xs, ms=100: [(ms, " ".join(E(x) for x in xs[i:i + 8])) for i in range(0, len(xs), 8)]  # noqa: E731
    guarda = lambda k: [(z, x or E("SaveGame(1)")) for z, x in salva(k)]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    luta = [y for i in range(n) for y in (f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))', f'ActionOverride("uvzc{i:02}",Attack("uvza{i:02}"))')]
    out = [*antes, *junto([f'ActionOverride("uv{z}{i:02}",SelectWeaponAbility(SLOT_WEAPON0,0))' for i in range(n) for z in ("za", "zc")]), (6000, "uvLog('armados')"), *junto(luta), (7000, "uvLog('ETAPA comeca')"),
           *guarda(1), (100, "uvLog('ETAPA luta')"), *((ESPERA, f"uvLog('espera{k}.')") for k in range(VOLTAS)), *guarda(2), (100, "uvLog('ETAPA acabou')")]
    if nivel == 20:
        a, b = n - 2, n - 1
        out += [(100, " ".join(E(x) for x in (f'ActionOverride("uvza{a:02}",SelectWeaponAbility(SLOT_WEAPON1,0))', f'ActionOverride("uvza{b:02}",ReallyForceSpellRES("{FRACO}",Myself))'))), (300, "uvLog('ETAPA passa')"),
                # a folga da fase vem DEPOIS dela: ate 30/12 o rotulo saia junto com a ordem
                (12000, " ".join(E(f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))') for i in (a, b))), (100, "uvLog('ETAPA depois')"), *((ESPERA, f"uvLog('fraca{k}.')") for k in range(3))]
    return [*out, fim]


def corte(golpes):
    """(o maior dado que errou, o menor que acertou), sem o 1 e o 20, que nao perguntam a CA, nem o ataque de oportunidade, que soma 4"""
    erra, acerta = ([c["Roll"] for c, ok in golpes if ok is z and 1 < c["Roll"] < 20 and not c.get("Attack of Opportunity")] for z in (False, True))
    return max(erra, default=1), min(acerta, default=20)


def fixo(dano):
    """a parte do dano que nao e dado nem bonus contra o tamanho; o "Roll" ja traz o encanto da arma. As partes do parentese contam uma a uma: com uma arma so o motor escreve "Hand bonus:0" e soma as partes
    assim mesmo (30/12/2026: dado 5, Forca 10, pericia 4, 2580 5, estilo 1 e 5 contra grandes deram 30 de dano)"""
    return sum(v for k, v in dano.items() if k in ("DamageMod", "Proficiency", "Melee bonus", "Effects", "Strength", "Berserk", "Hated Race") or k.startswith("Estilo"))


def espera_no_jogo(log):
    """os segundos de jogo entre a ordem da troca e o rotulo 'depois', pelo relogio da partida (15 por segundo); None se nao da para saber"""
    giro, onde = None, {}
    for x in re.finditer(r"m_sGlobalName=UVQGIRO,m_nValue=(\d+)|UVREF ETAPA (passa|depois)\b", log):
        if x[1]:
            giro = int(x[1])
        elif giro is not None:
            onde[x[2]] = giro
    return (onde["depois"] - onde["passa"]) / 15 if len(onde) == 2 else None


def limpo(log):
    """'Estilo de Arma de Duas Maos: +1' do jeito que o mc.registro le"""
    return re.sub(r"Estilo ([^:/()]*): (?=[+-])", lambda m: "Estilo " + m[1].replace("ã", "a") + ":", log)


def precisa(tac0, ca):
    """o menor dado que acerta, preso entre 2 e 20"""
    return min(20, max(2, tac0 - ca))


def julgar(nivel, golpes, nomes, rodadas):
    """[(certo? ou None, texto)]; golpes = mc.registro; nomes = {i: (nome da pessoa, nome do inimigo)}"""
    out = []
    atk, ac_p, dn_p, enc, escudo, ca, (tac0_i, ca_i, *_) = conta.NIVEIS[nivel]
    forca, f_ac, f_dn = conta.FORCA[nivel]
    da = lambda i, k, etapa: [(c, ok, dano) for e, q, c, ok, dano in golpes if q == nomes[i][k] and e == etapa]  # noqa: E731
    for i, (que, maos) in enumerate(casos(nivel)):
        estilo = conta.MAOS[maos][0]
        dd, de, ad, ae, base, *_ = CERTO[f"{estilo}-2"]
        tac0, mais = 21 - nivel - f_ac - ac_p - enc, a_mais(forca) if estilo == "TWOHANDED" else 0
        if (que, maos) in TROCA:
            depois = [x for x in da(i, 0, "depois") if x[2]]
            quer = dn_p + (f_dn if que == TROCA[0][0] else 0) + (0 if que == TROCA[0][0] else dd)
            tem = [fixo(x[2]) for x in depois]
            out.append((None if len(depois) < 5 else set(tem) == {quer}, f"nivel {nivel}, {que}: 12 s depois da ordem o dano fixo, golpe a golpe, e {tem}, a conta da {quer} ({len(depois)} golpes)"))
            continue
        meus = da(i, 0, "luta")
        for mao, soma_ac, soma_dn in (("Right", ad, dd), ("Left", ae, de)) if estilo == "TWOWEAPON" else (("Right", ad, dd),):
            x = [(c, ok, dano) for c, ok, dano in meus if mao in c]
            erra, acerta = corte([(c, ok) for c, ok, _ in x])
            quer = precisa(tac0 + soma_ac, ca_i)
            diz = f"nivel {nivel}, {que}, mao {'direita' if mao == 'Right' else 'esquerda'}"
            out.append((None if len(x) < GOLPES / (2 if mao == "Left" else 1) else erra < quer <= max(acerta, 2), f"{diz}: erra com {erra}, acerta com {acerta}; a conta pede {quer} ({len(x)} golpes)"))
            tem, certo = sorted({fixo(z) for *_, z in x if z}), dn_p + f_dn + mais + soma_dn
            out.append((None if not tem else tem == [certo], f"{diz}: dano fixo {tem}, a conta da {certo} (2580: +{mais})"))
        direita = sum("Right" in c for c, *_ in meus)
        por = direita / rodadas if rodadas else 0
        out.append((None if not rodadas else abs(por - atk) <= .15 * atk, f"nivel {nivel}, {que}: {por:.2f} golpes da mao direita por rodada, a conta usa {atk} ({rodadas:.1f} rodadas)"))
        x = da(i, 1, "luta")
        erra, acerta = corte([(c, ok) for c, ok, _ in x])
        quer = precisa(tac0_i, ca + base - (escudo if estilo == "SWORDANDSHIELD" else 0))
        out.append((None if len(x) < GOLPES else erra < quer <= max(acerta, 2), f"nivel {nivel}, {que}: o inimigo erra com {erra}, acerta com {acerta}; a conta pede {quer} ({len(x)} golpes)"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--niveis", default="1,10,20")
    ap.add_argument("--por", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    import medir_arma_vigiada as g
    import medir_ataques_arco as m
    import medir_regras_combate as mc
    import provar_chamados as ch
    import provar_poderes_lancados as t
    import provar_talentos_dados as d
    niveis, l, linhas = [int(x) for x in a.niveis.split(",")], d.mm.gm.Leitor(a.copia), []
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        novos = feito(l, a.copia) if a.por else {}
        if not a.por and not l.ler("uvf2v", "spl"):
            print("SEM PROVA: a copia nao tem o 2580; instale ou use --por")
            return 2
        ler = lambda i: novos.get(f"{i.lower()}.itm") or l.ler(i.lower(), "itm")  # noqa: E731
        for nivel in niveis:
            enc, nome = conta.NIVEIS[nivel][3], f"n{nivel}"
            fraco = bytearray(d.pr.magia([]))
            struct.pack_into("<H", fraco, 0x72 + 0x1E, 1)
            arq, cria = pessoas(d, m, d.mm.alvo(l, "a"), nivel)
            arq |= novos | {f"{item(i, enc)}.itm".lower(): encantado(ler(i), enc) for x in ARMAS.values() for i in (x[0], x[2]) if i} | {f"{FRACO}.spl".lower(): bytes(fraco) + g.efeito(44, 10, 1, modo=1)}
            shutil.rmtree(a.destino / nome, ignore_errors=True)
            t.por_base(d, a.destino / f"base-{nome}")
            passos = "log:UVREF.salvo1[.] saves:s1,0 foto:luta " + "".join(f"log:UVREF.espera{k}[.] " for k in range(VOLTAS)) + "log:UVREF.salvo2[.] saves:s2,0 " + ("".join(f"log:UVREF.fraca{k}[.] " for k in range(3)) if nivel == 20 else "") + "log:UVREF.fim"
            ditas = d.p.rodar(a.copia, a.destino, {nome: fases(d.E, ch.fases, ch.salva, cria, nivel)}, {nome: passos}, base=a.destino / f"base-{nome}", juntos=1, extra=mc.OUVE, prazo=600, postos={a.copia / "override" / n: b for n, b in arq.items()})[nome]
            print(*(f"   {nome}: {y}" for y in ditas if y.startswith(("ERRO", "nao"))), sep="\n", flush=True)
    for nivel in niveis:
        aqui = a.destino / f"n{nivel}"
        if not (aqui / "jogo.log").is_file():
            linhas.append((None, f"nivel {nivel}: sem partida"))
            continue
        nomes = {i: tuple(g.nome_na_tela(a.copia, x[i]) for x in (GENTE, INIMIGOS)) for i in range(len(casos(nivel)))}
        hora = {k: sr.relogio(s) if (s := sr.mais_novo(aqui.glob(f"{k}/000000001-*"))) else 0 for k in ("s1", "s2")}  # s2 guarda tambem o save anterior
        rodadas = (hora["s2"] - hora["s1"]) / 6 if all(hora.values()) else 0
        log = (aqui / "jogo.log").read_text(encoding="utf-8", errors="replace")
        golpes = mc.registro(limpo(log), {q: q for par in nomes.values() for q in par})
        if nivel == 20:
            s = espera_no_jogo(log)
            linhas.append((True if s and s >= 10 else None, f"nivel 20: da ordem da troca ao primeiro golpe contado passaram {s} s de jogo (10 ou mais)"))
        linhas += julgar(nivel, golpes, nomes, rodadas)
        for x, y in conta.dominados({q: conta.conta(nivel, q, 2) for q in conta.MAOS}):
            linhas.append(((nivel, x, y) in SABIDO, f"nivel {nivel}: pela conta, {x} e dominado por {y}" + (" (sabido, com motivo escrito)" if (nivel, x, y) in SABIDO else "")))
    for certo, texto in linhas:
        print({True: "certo    ", False: "ERRADO   ", None: "SEM PROVA"}[certo], texto)
    print(f"{sum(x is True for x, _ in linhas)} de {len(linhas)}")
    return 1 if any(x is False for x, _ in linhas) else 2 if any(x is None for x, _ in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
