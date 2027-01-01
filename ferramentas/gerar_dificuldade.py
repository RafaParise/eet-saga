#!/usr/bin/env python3
"""gerar_dificuldade.py - P181: o feitico com teto de nivel ou de vida pega, em Legado de Bhaal, as MESMAS criaturas da dificuldade normal. Componente 1250 do univo_eet.

A dificuldade soma 12 a cada nivel que nao seja zero e troca a vida por 3 x vida + 80 (CGameSprite::NightmareUpgrade). O feitico comparava com o numero inchado.
  marca    toda ficha que a dificuldade incha ganha um estado de feitico pela faixa do nivel original: 0-11, 12-23, 24-35, 36 ou mais
  inchada  marca da faixa n E nivel >= 12 x (n+1): sem ambiguidade em nenhum nivel, e na dificuldade normal nunca acontece
  sombra   copia do feitico com as faixas + 12, a vida x 3 + 80 e o Dissipar contra o nivel de verdade; o original, na inchada, chama a sombra e para ali
Fora da marca: quem a dificuldade nao incha (bandeira 22) e quem pode entrar na equipe (o motor desfaz o inchaco e a pessoa sobe de nivel de verdade).
As decisoes, uma por arquivo, ficam em docs/feiticos-dificuldade.json; arquivo com teto e sem decisao reprova.
Uso: python3 ferramentas/gerar_dificuldade.py listar|montar|conferir JOGO     (montar escreve em JOGO/univo_eet; quem instala e o instalar_na_prova.sh; ~20 s)
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga  # noqa: E402
import linhas_fixas  # noqa: E402
import classes_do_livro as cl  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

DECISOES = Path(__file__).resolve().parent.parent / "docs/feiticos-dificuldade.json"
SOBE, FAIXAS = 12, 4
DADOS = {12, 17, 18, 67, 127, 146, 148, 151, 331, 333}  # nestes, os dois campos sao os dados do dano ou da cura, nao faixa de nivel
VIDA_MAIOR, VIDA_MENOR, ALIADOS = 144, 145, 49  # linhas do SPLPROT: CURRENTHP>=n, CURRENTHP<n e ALLIES
PALAVRA = {209, 210, 217}
MARCA, NIVEL1 = [f"UV_NIVEL{i}" for i in range(FAIXAS)], 34
CONJURADOR = 50


def vida(n):
    return 3 * n + 80


class Efeito:
    """um efeito de 48 bytes, com os campos que aqui importam"""
    F = "<HBBiiBBIBB8siiIii"

    def __init__(self, b):
        self.op, self.alvo, self.poder, self.p1, self.p2, self.tempo, self.resiste, self.dura, self.ate, self.de, res, self.maximo, self.minimo, self.salva, self.bonus, self.especial = struct.unpack(self.F, b)
        self.res = res.split(b"\0")[0].decode("latin1").upper()

    @classmethod
    def novo(cls, op, p1=0, p2=0, res="", tempo=0, dura=0, ate=100, de=0, poder=0, resiste=2, **outros):
        e = cls(struct.pack(cls.F, op, 2, poder, p1, p2, tempo, resiste, dura, ate, de, res.encode("latin1"), 0, 0, 0, 0, 0))
        e.__dict__.update(outros)
        return e

    def copia(self, **muda):
        e = Efeito(self.bytes())
        e.__dict__.update(muda)
        return e

    def bytes(self):
        return struct.pack(self.F, self.op, self.alvo, self.poder, self.p1, self.p2, self.tempo, self.resiste, self.dura, self.ate, self.de, self.res.encode("latin1"),
                           self.maximo, self.minimo, self.salva, self.bonus, self.especial)

    @property
    def teto(self):
        return self.op not in DADOS and self.maximo > 0

    @property
    def piso(self):
        return self.op not in DADOS and self.minimo > 0


class Arquivo:
    """SPL ou ITM partido em cabecalho, efeitos globais e habilidades, para trocar os efeitos sem contar posicao na mao"""

    def __init__(self, b):
        self.item = b[:4] == b"ITM "
        self.passo = 56 if self.item else 40
        oh, nh, oe, jg, ng = struct.unpack_from("<IHIHH", b, 0x64)
        self.cab = bytearray(b[:min(oh, oe)] if nh else b[:oe])
        ef = [Efeito(b[z:z + 48]) for z in range(oe, len(b) - 47, 48)]
        self.globais = ef[jg:jg + ng]
        self.habs = []
        for i in range(nh):
            h = bytearray(b[oh + self.passo * i:oh + self.passo * (i + 1)])
            n, j = struct.unpack_from("<HH", h, 0x1E)
            self.habs.append((h, ef[j:j + n]))

    def bytes(self):
        cab, corpo, efs = bytearray(self.cab), b"", list(self.globais)
        struct.pack_into("<IHIHH", cab, 0x64, len(cab), len(self.habs), len(cab) + self.passo * len(self.habs), 0, len(self.globais))
        for h, es in self.habs:
            h = bytearray(h)
            struct.pack_into("<HH", h, 0x1E, len(es), len(efs))
            corpo += bytes(h)
            efs += es
        return bytes(cab) + corpo + b"".join(e.bytes() for e in efs)


def dissipa_por_nivel(e):
    return e.op == 58 and e.p2 & 0xFFFF in (1, 2)


def precisa(a, nome):
    """por que este arquivo precisa de decisao: teto de nivel, vida, dissipar"""
    es = [e for _, hs in a.habs for e in hs]
    out = set()
    if any(e.teto for e in es + a.globais):
        out.add("nivel")
    if any(e.op in (318, 324, 326) and e.p2 in (VIDA_MAIOR, VIDA_MENOR) for e in es) or any(e.op in PALAVRA for e in es):
        out.add("vida")
    if any(dissipa_por_nivel(e) for e in es):
        out.add("dissipar")
    return out


def dado(n, faces):
    """[(soma, de, ate)] de n dados com estas faces, em centesimos: divide uma duracao sorteada em faixas de chance"""
    p = {0: 1.0}
    for _ in range(n):
        q = {}
        for s, x in p.items():
            for f in faces:
                q[s + f] = q.get(s + f, 0) + x / len(faces)
        p = q
    ate, out, antes = 0.0, [], 0
    for s, q in sorted(p.items()):
        ate += 100 * q
        if round(ate) > antes:
            out.append((s, antes, round(ate)))
            antes = round(ate)
    return out


def palavra(e, sombra):
    """a Palavra de Poder com efeitos comuns: o motor compara a vida la dentro e recusaria a inchada. -> (efeitos, {feitico auxiliar: efeitos})"""
    igual = {"poder": e.poder, "resiste": e.resiste, "salva": e.salva, "bonus": e.bonus, "ate": e.ate, "de": e.de}
    if e.op == 209:
        return [Efeito.novo(324, vida(60), VIDA_MAIOR, sombra), Efeito.novo(13, 0, 4, tempo=1, **igual)], {}
    if e.op == 217:
        return [Efeito.novo(324, vida(20), VIDA_MAIOR, sombra), Efeito.novo(39, 0, e.p2, dura=30, **igual)], {}
    aux, chama = {}, [Efeito.novo(324, vida(90), VIDA_MAIOR, sombra)]
    # O texto promete 4d4, 2d4 e 1d4 rodadas, mas CUtil::UtilRandInt soma 1, 2 ou 3 ao dado e corta em 4: saem 8 a 16, 6 a 8, e sempre 4 (visto em jogo em 25/12)
    for i, (de, ate, dados, faces) in enumerate(((0, 30, 4, (2, 3, 4, 4)), (30, 60, 2, (3, 4, 4, 4)), (60, 90, 1, (4,)))):
        nome = f"{sombra}{'ABC'[i]}"
        # a faixa de chance do motor vai de 0 a 99, com as duas pontas dentro
        aux[nome] = ([Efeito.novo(324, vida(de), VIDA_MENOR, nome)] if de else []) + [
            Efeito.novo(45, dura=6 * soma, poder=e.poder, resiste=e.resiste, de=a, ate=b - 1 if b < 100 else 100) for soma, a, b in dado(dados, faces)]
        chama.append(Efeito.novo(326, vida(ate), VIDA_MENOR, nome, tempo=1, salva=e.salva, bonus=e.bonus, ate=e.ate, de=e.de))
    return chama, aux


def subir(e, nome, sombra):
    """o efeito na sombra"""
    e = e.copia()
    if e.op not in DADOS:
        e.minimo += SOBE * (e.minimo > 0)
        e.maximo += SOBE * (e.maximo > 0)
    if e.op in (318, 324, 326) and e.p2 in (VIDA_MAIOR, VIDA_MENOR):
        e.p1 = vida(e.p1)
    if e.op in (206, 318, 321, 324) and e.res == nome:
        e.res = sombra
    return e


CABECA = (b"SPL V1  " + b"\xff" * 8).ljust(0x72, b"\0")


def fazer_sombra(a, nome, sombra, nivel=0, so_teto=False, hab=None):
    """{nome: Arquivo} da sombra (e dos auxiliares dela). Item: uma sombra por habilidade (hab)"""
    s = Arquivo.__new__(Arquivo)
    s.item, s.passo, s.globais, s.habs, aux = False, 40, [], [], {}
    cab = bytearray(CABECA if a.item else a.cab)
    if a.item:
        struct.pack_into("<ii", cab, 8, -1, -1)
        struct.pack_into("<H", cab, 0x1C, 1)
        struct.pack_into("<I", cab, 0x34, max(nivel, 1))
    struct.pack_into("<i", cab, 0x50, -1)  # sem descricao: ninguem a le
    s.cab = cab
    for h, es in a.habs if hab is None else [a.habs[hab]]:
        novos = []
        for e in es:
            if e.alvo != 2 or so_teto and not (e.teto or dissipa_por_nivel(e) or e.op in PALAVRA):
                continue  # o que cai em quem lanca continua no original
            if e.op in PALAVRA:
                efs, mais = palavra(e, sombra)
                novos += efs
                aux |= mais
            else:
                novos.append(subir(e, nome, sombra))
        k = bytearray(40)
        k[0], k[2], k[0xC] = 1, 2, 1
        struct.pack_into("<HHHHH", k, 0xE, 100, 0, 0, 0, 0)
        struct.pack_into("<H", k, 0x10, struct.unpack_from("<H", h, 0x10)[0] if not a.item else 1)
        struct.pack_into("<H", k, 0x26, 1)
        s.habs.append((k, novos))
    s.habs[0][0][0x10:0x12] = b"\1\0"
    if any(dissipa_por_nivel(e) for _, es in s.habs for e in es):
        s.habs = list(_por_nivel(s.habs))
    out = {sombra: s}
    for n, es in aux.items():
        x = Arquivo.__new__(Arquivo)
        x.item, x.passo, x.globais, x.cab = False, 40, [], bytearray(cab)
        k = bytearray(s.habs[0][0])
        x.habs = [(k, es)]
        out[n] = x
    return out


def _por_nivel(habs):
    """o Dissipar 'pelo nivel de quem lanca' vira um numero escrito: uma habilidade por nivel de conjurador, com o nivel + 12"""
    pisos = [struct.unpack_from("<H", h, 0x10)[0] for h, _ in habs]
    for n in range(1, CONJURADOR + 1):
        i = max((j for j, p in enumerate(pisos) if p <= n), default=0)
        if n not in pisos and not any(e.op == 58 and e.p2 & 0xFFFF == 1 for e in habs[i][1]):
            continue
        h = bytearray(habs[i][0])
        struct.pack_into("<H", h, 0x10, n)
        yield h, [e.copia(p1=(n if e.p2 & 0xFFFF == 1 else e.p1) + SOBE, p2=e.p2 & ~0xFFFF | 2) if dissipa_por_nivel(e) else e for e in habs[i][1]]


def desviar(a, nome, sombras, inchada, so_teto=False):
    """o original chama a sombra na inchada e, fora do modo so_teto, para ali"""
    for i, (h, es) in enumerate(a.habs):
        if i in sombras:
            poder = max((e.poder for e in es if e.alvo == 2), default=0)
            novo = [Efeito.novo(326, 0, inchada, sombras[i], tempo=1, poder=poder)]
            if not so_teto:
                novo.append(Efeito.novo(324, 0, inchada, nome, poder=poder))
            es[:0] = novo
    return a


def linhas_2da(texto):
    return [x.split() for x in texto.splitlines()[3:] if x.split()]


def tabela(primeira, estados):
    """linhas novas do SPLPROT e a posicao da 'inchada'. So ha OU (0x103) e a negacao dele (0x104): o E sai pela negacao"""
    out, n = [], primeira

    def poe(nome, *v):
        out.append(f"{n + len(out)}_{nome} {' '.join(str(x) for x in v)}")
        return n + len(out) - 1
    fs = []
    for i, e in enumerate(estados):
        sem, baixo = poe(f"UV_SEM_NIVEL{i}", "0x112", e, 5), poe(f"UV_NIVEL<{SOBE * (i + 1)}", NIVEL1, SOBE * (i + 1), 2)
        fs.append(poe(f"UV_INCHADA{i}", "0x104", sem, baixo))
    a, b = poe("UV_INCHADA01", "0x103", *fs[:2]), poe("UV_INCHADA23", "0x103", *fs[2:])
    tudo, nao = poe("UV_INCHADA", "0x103", a, b), poe("UV_NAO_INCHADA", "0x104", a, b)
    # inimigo que dissipa inimigo ja compara 12 a mais com 12 a mais: so muda quando quem lanca e do outro lado
    return out, tudo, poe("UV_INCHADA_CONTRARIA", "0x104", nao, ALIADOS)


def ids(texto):
    return {x.split()[1].upper(): int(x.split()[0], 0) for x in texto.splitlines() if re.match(r"\s*\d\S*\s+\S", x)}


def recrutaveis(k):
    """nomes de roteiro de quem pode entrar na equipe"""
    return sorted({l[0].upper() for t in ("pdialog", "interdia") for l in linhas_2da(k.ler(t, "2da").decode("latin1"))})


def faixa(cre, fora):
    """a faixa do nivel original, ou None se a ficha nao leva marca"""
    if cre[:8] != b"CRE V1.0" or len(cre) < 0x2D4 or struct.unpack_from("<I", cre, 0x10)[0] >> 22 & 1:
        return None
    if cre[0x280:0x2A0].split(b"\0")[0].decode("latin1").upper().strip() in fora:
        return None
    return min(cre[0x234] // SOBE, FAIXAS - 1)


def candidatos(k):
    for t in ("spl", "itm"):
        for n in k.nomes(t):
            b = k.ler(n, t)
            if b and len(b) >= 0x72 and b[:3] in (b"SPL", b"ITM") and struct.unpack_from("<H", b, 0x68)[0]:
                a = Arquivo(b)
                if a.habs and (p := precisa(a, n.upper())):
                    yield n.upper(), t, a, p


def decisoes():
    return json.loads(DECISOES.read_text()) if DECISOES.is_file() else {}


def copias_do_norte(tph=None):
    """{COPIA: ORIGINAL} do componente 1970 (itens_do_norte.tph): a copia vale pela decisao do original, porque sai dele ja adaptado"""
    t = tph if tph is not None else (DECISOES.parent.parent / "mods/univo_eet/lib/itens_do_norte.tph").read_text(encoding="utf-8")
    return {c.upper(): o.upper() for c, o in re.findall(r"~(uvj\d{3}) (\S+) \d+~", t)}


def sem_decisao(k, d):
    return [f"{n}.{t}" for n, t, _, p in candidatos(k) if f"{n}.{t}" not in d]


def montar(jogo):
    k, d, mod = Leitor(jogo), decisoes(), jogo / "univo_eet"
    faltam = sem_decisao(k, d)
    if faltam:
        sys.exit("com teto e sem decisao em docs/feiticos-dificuldade.json: " + " ".join(faltam))
    pasta = mod / "dificuldade"
    shutil.rmtree(pasta, ignore_errors=True)
    pasta.mkdir(parents=True)
    usados = set(ids(k.ler("splstate", "ids").decode("latin1")).values())
    livres = [n for n in range(1, 255) if n not in usados][-FAIXAS:]
    assert len(livres) == FAIXAS, "faltam estados de feitico"
    prot = linhas_2da(k.ler("splprot", "2da").decode("latin1"))
    assert prot[VIDA_MAIOR][0].endswith("CURRENTHP>=n") and prot[VIDA_MENOR][0].endswith("CURRENTHP<n") and prot[ALIADOS][0] == "49_ALLIES", "as linhas do SPLPROT mudaram de lugar"
    linhas, inchada, contraria = tabela(len(prot), livres)
    mapa, matar = {}, []
    adaptar = [(n, t, a) for n, t, a, _ in candidatos(k) if d[f"{n}.{t}"]["decisao"].startswith("adaptar")]
    cont = 0
    for n, t, a in sorted(adaptar, key=lambda z: z[:2]):
        so, sombras = d[f"{n}.{t}"]["decisao"] == "adaptar so o teto", {}
        for i in range(len(a.habs)) if a.item else [None]:
            if a.item and not precisa_hab(a.habs[i][1]):
                continue
            nome = f"UVD{cont:03d}"
            cont += 1
            assert not k.ler(nome.lower(), "spl"), f"{nome} ja existe"
            for m, x in fazer_sombra(a, n, nome, so_teto=so, hab=i).items():
                (pasta / f"{m}.spl").write_bytes(x.bytes())
            for j in [i] if a.item else range(len(a.habs)):
                sombras[j] = nome
            mapa.setdefault(f"{n}.{t}", []).append(nome)
            if any(e.op == 209 for _, es in a.habs for e in es):
                matar.append(nome)
        (pasta / f"{n}.{t}").write_bytes(desviar(a, n, sombras, contraria if precisa(a, n) == {"dissipar"} else inchada, so).bytes())
    (mod / "dificuldade.json").write_text(json.dumps({"inchada": inchada, "estados": livres, "contraria": contraria, "sombras": mapa, "linhas": linhas}, indent=0))
    fora = recrutaveis(k)
    t = "// gerado por ferramentas/gerar_dificuldade.py (P181): nao editar\n"
    t += "".join(f"APPEND ~splstate.ids~ ~{e} {m}~\n" for e, m in zip(livres, MARCA)) + linhas_fixas.com_reserva("".join(f"APPEND ~splprot.2da~ ~{l}~\n" for l in linhas))
    t += "COPY ~univo_eet/dificuldade~ ~override~\n"
    t += clones(k, mapa, matar)
    t += "COPY ~univo_eet/dificuldade_cre~ ~override~\n"
    fichas = mod / "dificuldade_cre"
    shutil.rmtree(fichas, ignore_errors=True)
    fichas.mkdir()
    for n in k.nomes("cre"):  # aqui, e nao no WeiDU: 10 mil fichas uma a uma levavam mais de 3 minutos
        b = k.ler(n, "cre")
        f = faixa(b, fora) if b else None
        if f is not None:
            b = marcar(b, livres[f])
            imune = {e.p2 for e in efeitos_ficha(b) if e.op in (101, 198)}
            for s in matar if 209 in imune and 13 not in imune else ():
                b = marcar(b, 0, 206, s)
            (fichas / f"{n}.cre").write_bytes(b)
    (mod / "lib/dificuldade.tph").write_text(t)
    print(f"{len(adaptar)} arquivos adaptados, {len(list(pasta.iterdir())) - len(adaptar)} sombras, linha da inchada {inchada}, estados {livres}, {len(fora)} recrutaveis fora da marca")
    return 0


def efeitos_ficha(b):
    """[Efeito] permanentes da ficha (no formato novo, so operacao, parametros e recurso)"""
    o, q = struct.unpack_from("<II", b, 0x2C4)
    if not b[0x33]:
        return [Efeito(b[z:z + 48]) for z in range(o, o + 48 * q, 48)]
    return [Efeito.novo(struct.unpack_from("<I", b, z + 8)[0], *struct.unpack_from("<ii", b, z + 0x14), res=b[z + 0x28:z + 0x30].split(b"\0")[0].decode("latin1").upper()) for z in range(o, o + 264 * q, 264)]


SECOES = (0x2A0, 0x2A8, 0x2B0, 0x2B8, 0x2BC)  # magias, circulos, decoradas, casas, itens


def marcar(b, p2, op=328, res=""):
    """a ficha com mais um efeito permanente, no fim da lista de efeitos; o que vem depois anda"""
    e = Efeito.novo(op, 0, p2, res, tempo=9, alvo=1, especial=int(op == 328))
    if b[0x33]:
        novo = bytearray(264)
        struct.pack_into("<IIIiiIIHH8s", novo, 8, op, 1, 0, 0, p2, 9, 0, 100, 0, res.encode("latin1"))
        struct.pack_into("<i", novo, 0x40, e.especial)
        struct.pack_into("<iiii", novo, 0x78, -1, -1, -1, -1)
    else:
        novo = e.bytes()
    o, q = struct.unpack_from("<II", b, 0x2C4)
    fim = o + len(novo) * q if q else len(b)
    c = bytearray(b[:fim]) + novo + b[fim:]
    for s in SECOES:
        v, = struct.unpack_from("<I", b, s)
        if v >= fim and q:
            struct.pack_into("<I", c, s, v + len(novo))
    struct.pack_into("<II", c, 0x2C4, o if q else fim, q + 1)
    return bytes(c)


def clones(k, mapa, matar):
    """quem tira o feitico pelo nome tira a sombra tambem; quem e imune so a Palavra de Poder Matar (209) continua imune, embora a sombra mate com o efeito 13"""
    t, dos_feiticos = "", {a.rsplit(".", 1)[0]: s for a, s in mapa.items() if a.endswith(".spl")}
    for tipo in ("spl", "itm"):
        for n in k.nomes(tipo):
            b = k.ler(n, tipo)
            es = [Efeito(b[z:z + 48]) for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)] if b and len(b) >= 0x72 else []
            tira = sorted({e.res for e in es if e.op == 321 and e.res in dos_feiticos and e.res != n.upper()})
            imune = {e.p2 for e in es if e.op in (101, 198)}
            faz = [f"  LPF CLONE_EFFECT INT_VAR silent = 1 match_opcode = 321 STR_VAR match_resource = ~{r}~ resource = ~{s}~ END\n" for r in tira for s in dos_feiticos[r]]
            if 209 in imune and 13 not in imune:
                op = next(e.op for e in es if e.op in (101, 198) and e.p2 == 209)
                faz += [f"  LPF CLONE_EFFECT INT_VAR silent = 1 match_opcode = {op} match_parameter2 = 209 opcode = 206 parameter1 = 0 parameter2 = 0 STR_VAR resource = ~{s}~ END\n" for s in matar]
            if faz:
                t += f"COPY_EXISTING ~{n}.{tipo}~ ~override~\n" + "".join(faz) + "BUT_ONLY\n"
    return t


def precisa_hab(es):
    return any(e.teto or dissipa_por_nivel(e) or e.op in PALAVRA for e in es)


def marcas(cre):
    """os estados de feitico permanentes da ficha"""
    return [e.p2 for e in efeitos_ficha(cre) if e.op == 328]


def partidos(k, nomes, inchada):
    """os feiticos que so sao chamados em par: na inchada com o Dissipar 12 niveis acima, na outra com o nivel escrito"""
    def nivel(n):
        b = k.ler(n.lower(), "spl")
        ns = {e.p1 for _, es in Arquivo(b).habs for e in es if e.op == 58} if b else set()
        return ns.pop() if len(ns) == 1 else None
    bons, ruins = set(), set()
    for n in nomes:
        for _, es in Arquivo(k.ler(n.lower(), "spl")).habs:
            quem = {e.p2: e.res for e in es if e.op == 326 and e.res in nomes}
            a, b = quem.get(inchada), quem.get(inchada + 1)
            certo = a and b and nivel(a) is not None and nivel(b) is not None and nivel(a) == nivel(b) + SOBE
            for e in es:
                if e.op in (146, 326) and e.res in nomes:
                    (bons if certo and e.res in (a, b) else ruins).add(e.res)
    return bons - ruins


def chama_a_sombra(es, linhas, ler):
    """o 1o efeito da habilidade desvia a ficha marcada para a sombra; antes dele so o 328, a marca de estado do 2790, que tem de vir antes da barreira e nao fere ninguem"""
    e = next((e for e in es if e.op != 328), None)
    return bool(e and e.op == 326 and e.p2 in linhas and ler(e.res.lower()))


def conferir(jogo):
    k, d = Leitor(jogo), decisoes()
    nomes = ids(k.ler("splstate", "ids").decode("latin1"))
    if any(m not in nomes for m in MARCA):
        return ["o componente 1250 nao esta instalado"]
    est = [nomes[m] for m in MARCA]
    falhas = [f"estado {e} dividido com outro" for e in est if list(nomes.values()).count(e) > 1]
    prot = linhas_2da(k.ler("splprot", "2da").decode("latin1"))
    onde = [i for i, l in enumerate(prot) if l[0].split("_", 1)[-1] == "UV_INCHADA"]
    if len(onde) != 1:
        return falhas + ["linha da inchada faltando ou repetida no SPLPROT"]
    inchada = onde[0]
    esperado, fim, contraria = tabela(inchada - 14, est)
    if fim != inchada or [l.split() for l in esperado] != prot[inchada - 14:inchada - 14 + len(esperado)]:
        falhas.append("as linhas do SPLPROT nao apontam umas para as outras")
    feitos, copias = 0, copias_do_norte()

    def desviada(es):
        return chama_a_sombra(es, (inchada, contraria), lambda n: k.ler(n, "spl"))
    # componente 2190: a copia de magia ja adaptada chama a sombra sozinha; o feitico proprio se parte em dois (inchada e nao inchada) por quem o chama
    das_fichas = {n.upper() for n in k.nomes("spl") if cl.dono("GA_" + n)}
    separados = partidos(k, das_fichas, inchada)
    for n, t, a, _ in candidatos(k):
        if re.fullmatch(r"UVD\d{3}[ABC]?", n):
            continue
        z = d.get(f"{copias.get(n.upper(), n)}.{t}")
        if not z and t == "spl" and (n in separados or n in das_fichas and all(desviada(es) for _, es in a.habs if precisa_hab(es))):
            continue
        if not z:
            falhas.append(f"{n}.{t}: teto sem decisao")
        elif z["decisao"].startswith("adaptar"):
            feitos += n.upper() not in copias
            for i, (_, es) in enumerate(a.habs):
                if not precisa_hab(es) and a.item:
                    continue
                if not desviada(es):
                    falhas.append(f"{n}.{t} habilidade {i}: nao chama a sombra")
    tirados = enxuga.sairam(jogo)  # a magia que o 2750 tirou do jogo nao tem mais o que adaptar
    if feitos != sum(v["decisao"].startswith("adaptar") and q.rsplit(".", 1)[0].lower() not in tirados for q, v in d.items()):
        falhas.append("ha decisao de adaptar sem arquivo com teto no jogo")
    fora, contadas = set(recrutaveis(k)), 0
    for n in k.nomes("cre"):
        b = k.ler(n, "cre")
        if not b or b[:8] != b"CRE V1.0" or len(b) < 0x2D4:
            continue
        f, tem = faixa(b, fora), [x for x in marcas(b) if x in est]
        contadas += f is not None
        if tem != ([] if f is None else [est[f]]):
            falhas.append(f"{n}.cre: marca {tem}, devia ser a da faixa {f}")
    print(f"{feitos} arquivos adaptados, {contadas} fichas marcadas, inchada = linha {inchada}")
    return falhas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("listar", "montar", "conferir"))
    p.add_argument("jogo", type=Path)
    a = p.parse_args(argv)
    if a.acao == "listar":
        d = decisoes()
        for n, t, _, pq in candidatos(Leitor(a.jogo)):
            z = d.get(f"{n}.{t}", {})
            print(f"{n}.{t}\t{','.join(sorted(pq))}\t{z.get('decisao', 'SEM DECISAO')}\t{z.get('motivo', '')}")
        return 0
    if a.acao == "montar":
        if not a.jogo.resolve().name.startswith("_prova"):
            sys.exit("montar so em copia _prova-*")
        return montar(a.jogo.resolve())
    falhas = conferir(a.jogo)
    print("\n".join(falhas[:40]) if falhas else "todo feitico com teto pega as mesmas criaturas nas duas dificuldades, pelos arquivos")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
