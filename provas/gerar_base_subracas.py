#!/usr/bin/env python3
"""gerar_base_subracas.py - P84, passo B: escreve univo_subracas/lib/base.tpa e os arquivos dela, a base que dispensa o mod Subrace (pc-linux, 25/12/2026).

Le o estado FINAL ja provado em jogo (a copia com Subrace + 600 + 740 + 750 + univo_subracas) e o escreve como receita nossa: tabela de efeitos, tela, roteiro e textos.
Numeros que mudam a cada instalacao (texto, icone, condicao, estado, projetil) viram nome e sao calculados na hora.
Uso: python3 gerar_base_subracas.py JOGO_FINAL      reescreve univo_subracas/base/, lib/base.tpa e tra/base.tra
"""
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MOD = AQUI / "univo_subracas"
# numero da sub-raca: (magia, raca do jogo)
SUB = {1: ("sr_aasim", 1), 2: ("sr_tiefl", 1), 3: ("sr_drow", 2), 4: ("sr_ewild", 2), 11: ("sr_emoon", 2), 5: ("sr_dwgld", 4), 6: ("sr_duerg", 4), 7: ("sr_hlstr", 5), 8: ("sr_hlgho", 5), 9: ("sr_svirf", 6)}
RACA = {1: 9550, 2: 9552, 3: 9555, 4: 9551, 5: 9554, 6: 9553, 7: 53191}  # descricao da raca pura no BG2 e no EET
GIGANTE = ("+4 na Classe de Armadura contra gigantes", "+2 na Classe de Armadura contra gigantes")  # o efeito 219 do motor vale sempre 2, diga o arquivo o que disser (provar_inimigos_raca.py, 25/12/2026)
CLASSICO = 100000  # texto do proprio BG2: o numero nao muda
DROWS = """bddrowf2 bddrowfm chevil06 cuguard drofod01 drofod03 drow01 drow03 drow06 loveone3 ohbdro01 sendro01 sendro03 sendro05 senfod01 sengua05 suraam uddrow27 uddrow28 udlesa udrunner udsola01
  udsola02 bdkaelet bdshapur chevil07 cuardul cuphaer drofod02 drofod04 drow02 drow04 drow05 drow07 gortan3 gorwom04 ohbdro04 sendro02 senfod02 udardul uddrow29 uddrow31 udimrae udphae01 udphae02 vicpri01
  bdumar drowsor drowspe drowvan malavon malavons ginafae nym dirtllew l#nsnym"""


class Final:
    def __init__(self, jogo):
        self.j = Path(jogo)
        self.ov = {p.name.lower(): p for p in (self.j / "override").iterdir()}
        d = (self.j / "lang/pt_BR/dialog.tlk").read_bytes()
        self.d, (self.n, self.b) = d, struct.unpack_from("<II", d, 10)
        self.tra = {}

    def pega(self, nome):
        return self.ov[nome].read_bytes()

    def texto(self, r):
        a, n = struct.unpack_from("<II", self.d, 18 + 26 * r + 18)
        return self.d[self.b + a:self.b + a + n].decode("utf-8").replace("\r\n", "\n").replace(*GIGANTE)

    def ref(self, r, prefixo="uv_s"):
        """nome da variavel de um texto; guarda a fala no base.tra"""
        fala = self.texto(r)
        num = next((n for n, x in self.tra.items() if x == fala), None)
        if num is None:
            num = 800 + len(self.tra)
            self.tra[num] = fala
        return f"%{prefixo}{num}%"


def tabela(b, trocas):
    """uma linha por efeito: op p1 p2 modo prazo recurso especial. `trocas(op, p1, p2)` devolve o p2 escrito"""
    o, = struct.unpack_from("<I", b, 0x6A)
    h, n = struct.unpack_from("<IH", b, 0x64)
    if n != 1:
        raise ValueError("so magia de uma forma")
    q, j = struct.unpack_from("<HH", b, h + 0x1E)
    out = []
    for z in range(o + 48 * j, o + 48 * (j + q), 48):
        op, alvo, poder, p1, p2, modo, resiste, prazo, pa, pb = struct.unpack_from("<HBBiIBBIBB", b, z)
        rec = b[z + 0x14:z + 0x1C].split(b"\0")[0].decode("latin1") or "-"
        dados = struct.unpack_from("<iiIiI", b, z + 0x1C)
        if (alvo, resiste, pa, pb) != (2, 0, 100, 0) or any(dados[:4]):
            raise ValueError(f"efeito com campo que a tabela nao leva: {op} {alvo} {resiste} {pa} {pb} {dados}")
        out.append(f"{op} {poder} {p1} {trocas(op, p1, p2)} {modo} {prazo} {rec} {2 if op == 219 else dados[4]}")
    return out


def lua_da_base(x):
    """o m_zzsubr.lua final sem as sub-racas do 600 (12 a 22), com a linha da raca pura (10) de volta e os textos por nome"""
    t = x.pega("m_zzsubr.lua").decode("utf-8").replace("\r\n", "\n")
    t = t[t.index("zZsubrTitleTable"):]
    t = re.sub(r"\n\t\['\d+'\] = \{(1[2-9]|2[0-2]), \d+\},", "", t)
    t = re.sub(r"\n\telseif \(chr == (1[2-9]|2[0-2])\) then [^\n]*", "", t)
    t = re.sub(r"\n\t+\{\d+, \d+, (1[2-9]|2[0-2])\},", "", t)
    t = re.sub(r"\n\t\{nil, \d+, \d+, (1[2-9]|2[0-2])\},", "", t)
    t = re.sub(r"\n\s*--[^\n]*", "", t)
    nomes = dict(zip(RACA, ("Humano(a)", "Elfo(a)", "Meio-elfo(a)", "Anão(a)", "Halfling", "Gnomo(a)", "Meio-orc")))
    for r, desc in RACA.items():
        if r == 1:
            continue
        num = 900 + r
        x.tra[num] = nomes[r]
        t, n = re.subn(rf"(if race == {r} then[^{{]*\{{)\s*", rf"\g<1>\n\t\t\t{{%uv_s{num}%, {desc}, 10}},\n\t\t\t", t)
        if n != 1:
            raise ValueError(f"raca {r}: {n}")
    # o 600 confere este trecho antes de emendar a tela; aqui a ficha ja mostra a sub-raca de todos
    t = t.replace("function zzSubraceString(char)\n", "function zzSubraceString(char)\n\t-- vale para todos, nao so para o protagonista ( or char.PC ~= 1 then)\n", 1)
    t = re.sub(r"\n{3,}", "\n\n", t)

    def nome(m):
        n = int(m[0])
        return m[0] if n < CLASSICO else x.ref(n)
    t = re.sub(r"\b\d{6}\b", nome, t)
    if re.search(r"\{[^}\n]*, 1[2-9]\}|~", t.replace("~=", "")):
        raise ValueError("sobrou sub-raca do 600 ou til solto no Lua")
    return "-- Sub-racas: tabelas e tela (univo_subracas). Gerado por gerar_base_subracas.py\n" + t


def regiao(t):
    return t[t.index("name 'CHARGEN_RACE'"):t.index("name 'CHARGEN_CLASS'")]


def main(argv=None):
    x = Final((argv or sys.argv[1:])[0])
    pasta = MOD / "base"
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = [r.split() for r in x.pega("splprot.2da").decode().split("\n")[3:]]
    cond = {int(re.match(r"\d+", w[0])[0]): w for w in linhas if w and w[0][0].isdigit()}
    estado = next(int(l.split()[0], 0) for l in x.pega("splstate.ids").decode().split("\n") if "CRE_BLINDED_IWD" in l)
    icone = {int(w[0]): int(w[1]) for w in (l.split() for l in x.pega("statdesc.2da").decode().split("\n")) if len(w) == 3 and w[2].upper() == "SRSUBICO"}

    def trocas(op, p1, p2):
        if op == 142 and p2 in icone:
            return f"ICONE{next(n for n, (m, _) in SUB.items() if x.ref(icone[p2], 'uv_s') == nomes[n])}"
        if op == 328 and p2 == estado:
            return "ESTADO"
        if op == 318 and p2 in cond and int(cond[p2][1], 0) == 0x106:
            return "FORA" if cond[p2][3] == "8" else "DENTRO"
        return str(p2)
    titulo = {int(n): int(r) for r, n in re.findall(r"\['(\d+)'\] = \{(\d+), \d+\}", x.pega("m_zzsubr.lua").decode())}
    nomes = {n: x.ref(titulo[n]) for n in SUB}
    magias = {m: tabela(x.pega(m + ".spl"), trocas) for m in [*(m for m, _ in SUB.values()), "srdblind", "srsvshd"]}
    # o 600 poe estes dois no drow depois
    magias["sr_drow"] = [l for l in magias["sr_drow"] if " uvdluz " not in l.lower() and " uvdesc " not in l.lower()]
    vazia = bytearray(x.pega("sr_aasim.spl")[:0x9A])
    struct.pack_into("<HH", vazia, 0x72 + 0x1E, 0, 0)
    (pasta / "vazia.spl").write_bytes(vazia)
    for n in ("srffire.spl", "srsnscoh.spl", "srsvinv.spl", "srdblind.eff", "srsvshd.eff", "srsubico.bam", "sunscoh.bam", "dff_p39.wav", "idpr113b.bam", "idpr113c.bam", "m_uvsubt.lua", "subrace.ids"):
        if n in x.ov:
            (pasta / n).write_bytes(x.pega(n))
    (pasta / "raio.pro").write_bytes((x.j / "subrace/idpro000.pro").read_bytes())
    (pasta / "m_zzsubr.lua").write_text(lua_da_base(x), encoding="utf-8")
    ler = lambda p: (x.j / p).read_bytes().decode("utf-8")  # noqa: E731
    (pasta / "raca-antes.txt").write_bytes(regiao(ler("subrace/backup/200/ui.menu")).encode())
    (pasta / "raca-depois.txt").write_bytes(regiao(ler("univo_eet/backup/760/ui.menu")).encode())
    baf = "".join(f"""IF Global("Player_Change_Subrace","GLOBAL",0) Global("Pl_SUBRACE","GLOBAL",{n}) THEN RESPONSE #100
SetGlobal("Player_Change_Subrace","GLOBAL",2)
ActionOverride(Player1,SetGlobal("SUBRACE","LOCALS",{n}))
ActionOverride(Player1,ApplySpellRES("{m.upper()}",Myself))
Continue() END
""" for n, (m, _) in sorted(SUB.items()))
    (pasta / "protagonista.baf").write_text(baf)
    tpa = (AQUI / "base_subracas.molde").read_text(encoding="utf-8")
    tpa = tpa.replace("@@TEXTOS@@", " ".join(str(n) for n in sorted(x.tra)))
    tpa = tpa.replace("@@ICONES@@", "\n".join(f"LAF uvb_icone INT_VAR ref = {nomes[n].strip('%')} RET uvb_i = indice END  OUTER_SET $uvb_ic(~{n}~) = uvb_i" for n in SUB))
    tpa = tpa.replace("@@MAGIAS@@", "\n".join(f"LAF uvb_magia INT_VAR quantos = {len(ls)} STR_VAR nome = ~{m}~ efeitos = ~\n  " + "\n  ".join(ls) + "\n~ END" for m, ls in magias.items()))
    tpa = tpa.replace("@@DROWS@@", DROWS)
    x.tra[990] = "Queimadura Solar"
    (MOD / "lib/base.tpa").write_text(tpa, encoding="utf-8")
    (MOD / "tra/base.tra").write_text("".join(f"@{n} = ~{f}~\n" for n, f in sorted(x.tra.items())), encoding="utf-8")
    print(f"{len(magias)} magias, {len(x.tra)} textos, {len(list(pasta.iterdir()))} arquivos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
