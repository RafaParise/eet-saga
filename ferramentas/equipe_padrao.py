#!/usr/bin/env python3
"""equipe_padrao.py - poe a equipe criada pelo Rafael na lista de personagens prontos do EET, no nivel 1 (docs/EQUIPE-CRIADA.md).

Le os .chr dele (nunca muda os originais) e grava copias convertidas em JOGO/characters, a pasta dos prontos do jogo. A copia crua
sairia errada: os indices do icone e do estado da sub-raca, as vozes (numero de texto), e alguns itens mudam de um jogo para o outro.
O que faz em cada ficha: refaz o pacote da sub-raca com o que esta INSTALADO neste jogo (magias SR_* e uvs_*), poe sub-raca em quem
nao tinha, troca as vozes pelo texto com o mesmo som, troca item que nao existe, tira o lote de TIRA, leva os retratos para JOGO/override
e a biografia (.bio) para JOGO/characters e para o dialog.tlk pt_BR (fim do arquivo), e um bloco no comeco dos scripts de mundo a entrega
ao personagem quando o jogo comeca. Motivo: a etapa de som da criacao (CScreenCreateChar::CompleteCharacterSounds) apaga o campo 74 e
grava o texto padrao, venha o que vier no .chr. Rodar DEPOIS do ultimo mod (eet-end), que regrava o dialog.tlk e os scripts.
Atributos, classe, kit, proficiencias, magias escolhidas e aparencia ficam como ele fez.

Tambem grava override/M_UVPRON.lua, a lista {nome: corpo e as sete cores} de todo pronto: o motor nao conta ao Lua a cor fora da lista dele (as do Rupert).

Uso: python3 ferramentas/equipe_padrao.py JOGO [--de PASTA_DOS_CHR] [--aplicar | --desfazer]      (sem opcao: so mostra)
     python3 ferramentas/equipe_padrao.py JOGO --so-lista --aplicar       (refaz so o M_UVPRON.lua, sem tocar nas fichas)
Saida 0 = certo; 1 = alguma ficha com problema; 2 = falta o componente 600 do univo_eet neste jogo.
"""
import argparse
import collections
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from consertar_tlk_eet import gravar as gravar_tlk, ler as ler_tlk  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
import retratos_da_equipe  # noqa: E402
from retratos import base_do_nome, recortar  # noqa: E402

DOCS = Path.home() / "Documentos/Baldur's Gate - Enhanced Edition"
BGEE = Path(__file__).resolve().parent.parent / "Baldur's Gate Enhanced Edition"
MAGIA = {1: "sr_aasim", 2: "sr_tiefl", 3: "sr_drow", 4: "sr_ewild", 5: "sr_dwgld", 6: "sr_duerg", 7: "sr_hlstr", 8: "sr_hlgho", 9: "sr_svirf",
         11: "sr_emoon", 12: "uvs_sol", 13: "uvs_bosq", 14: "uvs_avar", 15: "uvs_escu", 16: "uvs_leve", 17: "uvs_roch", 18: "uvs_mlua",
         19: "uvs_mbos", 20: "uvs_mdro", 21: "uvs_omon", 22: "uvs_ocin"}
PADRAO = {2: 11, 3: 18, 4: 15, 5: 16, 6: 17, 7: 21}  # raca -> sub-raca de quem nao escolheu
RACA = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 5, 8: 5, 9: 6, 11: 2, 12: 2, 13: 2, 14: 2, 15: 4, 16: 5, 17: 6, 18: 3, 19: 3, 20: 3, 21: 7, 22: 7}
TROCA = {"T-HAMM03": "BDHAMM03", "RGCLC15A": "CLCK15"}
TIRA = {"OGBERSER": "T-HAMM03"}  # ficha -> item de que sai UM lote, o menor (Rafael, 23/12/2026: a Boddil comecava com 569 lb de 500)
REGISTRO = ".equipe-padrao.json"
LISTA = Path("override") / "M_UVPRON.lua"
BIO = 74  # lugar da biografia entre as falas (SNDSLOT.IDS)
NOVAS = Path(__file__).resolve().parent.parent / "docs/biografias"  # P360 a P368: os textos revistos; so entram com o arquivo LIDAS.txt la, posto depois de o Rafael ler
NOMES = {"ODSHADOW": "Valkyrja Seamfinder", "OEPRIEST": "Astrid Ironthew", "OFSORCER": "Kaira Underbough", "OGBERSER": "Bodil Hornraven"}  # o sobrenome oficial (docs/BIOGRAFIAS.md); entra junto com o texto
VAR_BIO = "UVBIO"  # variavel local da ficha: qual biografia e a dele; zera depois de entregue
TLKS = ("dialog.tlk", "dialogf.tlk")
BG1 = 200000  # deslocamento dos textos do BG:EE dentro do EET


def txt(b):
    return b.split(b"\0")[0].decode("latin-1")


def nome8(s):
    return s.encode("latin-1")[:8].ljust(8, b"\0")


class Ficha:
    """CRE V1.0 com efeitos V2, desmontado em listas e remontado inteiro"""

    def __init__(self, d):
        if d[:8] != b"CRE V1.0" or d[0x33] != 1:
            raise ValueError("ficha sem CRE V1.0 com efeitos V2")
        def v(o, tam):
            o, n = struct.unpack_from("<II", d, o)
            return [d[o + tam * i:o + tam * (i + 1)] for i in range(n)]
        self.cab = bytearray(d[:0x2D4])
        self.sabe, self.itens, self.efeitos = v(0x2A0, 12), v(0x2BC, 20), v(0x2C4, 264)
        memo = v(0x2B0, 12)
        self.grupos = []
        for g in v(0x2A8, 16):
            i, n = struct.unpack_from("<II", g, 8)
            self.grupos.append((g[:8], memo[i:i + n]))
        o, = struct.unpack_from("<I", d, 0x2B8)
        self.posicoes = d[o:o + 80]

    def bytes(self):
        memo, info = [], []
        for cab, ms in self.grupos:
            info.append(cab + struct.pack("<II", len(memo), len(ms)))
            memo += ms
        corpo, cab = b"", bytearray(self.cab)
        for off, partes in ((0x2A0, self.sabe), (0x2A8, info), (0x2B0, memo), (0x2C4, self.efeitos), (0x2BC, self.itens)):
            struct.pack_into("<II", cab, off, 0x2D4 + len(corpo), len(partes))
            corpo += b"".join(partes)
        struct.pack_into("<I", cab, 0x2B8, 0x2D4 + len(corpo))
        return bytes(cab) + corpo + self.posicoes

    def inata(self, nome, vezes):
        self.sabe.append(nome8(nome) + struct.pack("<HH", 0, 2))
        for i, (cab, ms) in enumerate(self.grupos):
            if struct.unpack_from("<H", cab, 0)[0] == 0 and struct.unpack_from("<H", cab, 6)[0] == 2:
                self.grupos[i] = (cab, ms + [nome8(nome) + struct.pack("<I", 1)] * vezes)
                return
        self.grupos.append((struct.pack("<4H", 0, 1, 1, 2), [nome8(nome) + struct.pack("<I", 1)] * vezes))


def efeito(op, p1=0, p2=0, recurso="", pai="", variavel="", especial=0):
    e = bytearray(264)
    struct.pack_into("<5I", e, 8, op, 2, 0, p1 & 0xFFFFFFFF, p2 & 0xFFFFFFFF)
    struct.pack_into("<I", e, 0x1C, 9)
    struct.pack_into("<H", e, 0x24, 100)
    e[0x28:0x30] = nome8(recurso)
    struct.pack_into("<I", e, 0x40, especial)
    for o in (0x80, 0x84, 0x9C):
        struct.pack_into("<i", e, o, -1)
    e[0x8C:0x94] = nome8(pai.upper())
    e[0xA0:0xC0] = variavel.encode()[:32].ljust(32, b"\0")
    struct.pack_into("<I", e, 0xC4, 1)
    return bytes(e)


def pacote(spl, nome, ja_tinha=()):
    """da magia da sub-raca instalada: (efeitos permanentes para a ficha, {inata: vezes por dia}).
    O 318 no proprio nome e uma condicao (ex.: so ladrao): o que vem depois so vale para quem ja tinha a inata dali."""
    ho, = struct.unpack_from("<I", spl, 0x64)
    fo, = struct.unpack_from("<I", spl, 0x6A)
    n, i0 = struct.unpack_from("<HH", spl, ho + 0x1E)
    fixos, inatas = [], collections.Counter()
    for i in range(i0, i0 + n):
        f = spl[fo + 48 * i:fo + 48 * i + 48]
        op, p1, p2, rec = *struct.unpack_from("<H", f, 0), *struct.unpack_from("<iI", f, 4), txt(f[0x14:0x1C])
        if op == 318 and rec.lower() == nome:
            depois = {txt(spl[fo + 48 * k + 0x14:fo + 48 * k + 0x1C]).upper() for k in range(i, i0 + n)
                      if struct.unpack_from("<H", spl, fo + 48 * k)[0] == 171}
            if depois and not depois & set(ja_tinha):
                break
        elif op == 171:
            inatas[rec.upper()] += 1
        elif f[0xC] == 9:  # timing 1 = atributo, ja somado na ficha
            fixos.append(efeito(op, p1, p2, rec, nome, especial=struct.unpack_from("<I", f, 0x2C)[0]))
    return fixos, inatas


def variavel(e):
    return txt(e[0xA0:0xC0]).upper() if struct.unpack_from("<I", e, 8)[0] == 187 else ""


def vozes(pasta_tlk):
    """[som de cada texto] de um dialog.tlk"""
    d = Path(pasta_tlk).read_bytes()
    n, = struct.unpack_from("<I", d, 0x0A)
    return [txt(d[18 + 26 * i + 2:18 + 26 * i + 10]).upper() for i in range(n)]


def voz(ref, sons_de, som_para):
    """numero do mesmo som no EET: o texto do BG1 fica 200000 adiante (o som troca de nome: FEMALE8C -> BGFEML8C); -1 = nao tem"""
    if ref + BG1 in som_para.values_:
        return ref + BG1
    som = sons_de[ref] if ref < len(sons_de) else ""
    return som_para.get(som, -1) if som else -1


class Sons(dict):
    """{som: numero do texto}; values_ = todos os numeros que tem som"""

    def __init__(self, sons):
        super().__init__()
        self.values_ = set()
        for i, s in enumerate(sons):
            if s:
                self.setdefault(s, i)
                self.values_.add(i)


def converter(chr_, jogo, sons_de, som_para):
    """(chr novo, nome, notas, problemas)"""
    o, n = struct.unpack_from("<II", chr_, 0x28)
    f, notas, ruins = Ficha(chr_[o:o + n]), [], []
    if tuple(f.cab[0x234:0x235]) != (1,) or struct.unpack_from("<I", f.cab, 0x18)[0]:
        ruins.append("nao esta no nivel 1 com XP 0")
    raca = f.cab[0x272]
    num = next((struct.unpack_from("<i", e, 0x14)[0] for e in f.efeitos if variavel(e) == "SUBRACE"), 0)
    if num not in MAGIA:
        num = PADRAO.get(raca, 0)
        notas.append(f"sem sub-raca: recebe a {num}")
    if num and RACA[num] != raca:
        ruins.append(f"sub-raca {num} nao e da raca {raca}")
    velho = [variavel(e) == "SUBRACE" or txt(e[0x8C:0x94]).upper().startswith(("SR_", "UVS_")) for e in f.efeitos]
    lugar = velho.index(True) if True in velho else 0  # a cor da sub-raca fica ANTES das do Rupert: a ultima da lista e a que vale
    f.efeitos = [e for e, v in zip(f.efeitos, velho) if not v]
    tira = lambda m: txt(m[:8]).upper().startswith(("SRFF", "SRSV", "SRSN", "SRBL", "UVD"))  # noqa: E731
    antigas = {txt(m[:8]).upper() for m in f.sabe}
    f.sabe = [m for m in f.sabe if not tira(m)]
    f.grupos = [(c, [m for m in ms if not tira(m)]) for c, ms in f.grupos]
    if num:
        fixos, inatas = pacote(jogo.ler(MAGIA[num], "spl"), MAGIA[num], antigas)
        f.sabe = [m for m in f.sabe if txt(m[:8]).upper() not in inatas]
        f.grupos = [(c, [m for m in ms if txt(m[:8]).upper() not in inatas]) for c, ms in f.grupos]
        f.efeitos[lugar:lugar] = fixos
        f.efeitos += [efeito(187, num, variavel="SUBRACE", especial=1)]
        for nome, vezes in inatas.items():
            f.inata(nome, vezes)
        notas.append(f"sub-raca {num}: {len(fixos)} efeitos, inatas {dict(inatas)}")
    for i, it in enumerate(f.itens):
        nome = txt(it[:8]).upper()
        if nome and not jogo.ler(nome.lower(), "itm"):
            novo = TROCA.get(nome, "")
            if novo and jogo.ler(novo.lower(), "itm"):
                f.itens[i] = nome8(novo) + it[8:]
                notas.append(f"item {nome} -> {novo}")
            else:
                ruins.append(f"item {nome} nao existe no jogo")
    ruins += [f"magia {txt(m[:8])} nao existe no jogo" for m in f.sabe if not jogo.ler(txt(m[:8]).lower(), "spl")]
    mudas = 0
    struct.pack_into("<i", f.cab, 0xA4 + 4 * BIO, -1)  # numero de texto do usuario do outro jogo; ver por_biografias
    for i in range(100):
        ref, = struct.unpack_from("<i", f.cab, 0xA4 + 4 * i)
        if ref > 0:
            novo = voz(ref, sons_de, som_para)
            mudas += novo < 0
            struct.pack_into("<i", f.cab, 0xA4 + 4 * i, novo)
    if mudas:
        notas.append(f"{mudas} fala(s) sem o mesmo som neste jogo ficam mudas")
    cre = f.bytes()
    cab = bytearray(chr_[:o])
    struct.pack_into("<I", cab, 0x2C, len(cre))
    return bytes(cab) + cre, txt(chr_[8:0x28]), notas, ruins


def sem_lote(chr_, item):
    """(a ficha sem o menor lote do item, quantos sairam); quem so tem um lote fica como esta"""
    o, n = struct.unpack_from("<II", chr_, 0x28)
    f = Ficha(chr_[o:o + n])
    lotes = [(struct.unpack_from("<H", it, 10)[0], -i) for i, it in enumerate(f.itens) if txt(it[:8]).upper() == item]
    if len(lotes) < 2:
        return chr_, 0
    qtd, i = min(lotes)
    del f.itens[-i]
    lugares = [x if x == 0xFFFF or x < -i else 0xFFFF if x == -i else x - 1 for x in struct.unpack_from("<38H", f.posicoes)]
    f.posicoes = struct.pack("<38H", *lugares) + f.posicoes[76:]  # os 4 ultimos bytes sao a arma escolhida, nao lugar de item
    cre, cab = f.bytes(), bytearray(chr_[:o])
    struct.pack_into("<I", cab, 0x2C, len(cre))
    return bytes(cab) + cre, qtd


def retrato(chr_, pastas):
    """(base do nome, imagem original ou None) do retrato grande da ficha"""
    o, = struct.unpack_from("<I", chr_, 0x28)
    nome = txt(chr_[o + 0x3C:o + 0x44]) or txt(chr_[o + 0x34:o + 0x3C])
    arq = next((p for d in pastas if d.is_dir() for p in d.iterdir() if p.name.lower() == nome.lower() + ".bmp"), None)
    return base_do_nome(nome) if nome else "", arq


def biografia(chr_):
    """os bytes da biografia: a revista (NOVAS), se ele ja a leu; senao o .bio de mesmo nome ao lado do .chr (o jogo guarda a biografia fora da ficha), sem ligar para maiusculas; None se nao ha"""
    nova = NOVAS / (chr_.stem.upper() + ".txt")
    if (NOVAS / "LIDAS.txt").exists() and nova.exists():
        pars = [x.strip() for x in nova.read_text(encoding="utf-8").split("\n") if x.strip()]
        return "\r\n".join("  " + x for x in pars).encode()  # o desenho dos .bio dele: um paragrafo por linha, recuado
    return next((p.read_bytes() for p in chr_.parent.iterdir() if p.name.lower() == chr_.stem.lower() + ".bio" and p.stat().st_size), None)


def com_nome(chr_, ficha):
    """a ficha com o sobrenome novo, se as biografias revistas ja valem"""
    if ficha.upper() not in NOMES or not (NOVAS / "LIDAS.txt").exists():
        return chr_
    return chr_[:8] + NOMES[ficha.upper()].encode().ljust(32, b"\0") + chr_[0x28:]


def ler_registro(pasta):
    """(arquivos nossos, {ficha: numero do texto}, bloco nos scripts, scripts mudados); aceita o registro antigo, que era so a lista"""
    reg = pasta / REGISTRO
    d = json.loads(reg.read_text()) if reg.exists() else []
    d = {"arquivos": d} if isinstance(d, list) else d
    return set(d["arquivos"]), d.get("biografias", {}), d.get("bloco", "").encode("latin-1"), d.get("scripts", [])


def texto_bio(b):
    return b.decode("utf-8-sig", "replace").replace("\r\n", "\n").strip().encode()


def por_biografias(lang, bios, antigas):
    """grava cada texto nos dois TLK no mesmo numero (reusa os nossos de antes); devolve {ficha: numero}"""
    tlks = {n: ler_tlk(lang / n) for n in TLKS}
    if len({len(e) for _, e in tlks.values()}) != 1:
        raise ValueError("dialog.tlk e dialogf.tlk com quantidade diferente de textos")
    fim, refs = len(tlks[TLKS[0]][1]), {}
    for nome in sorted(bios):
        refs[nome] = antigas.get(nome, fim)
        fim += refs[nome] == fim
    for n, (lingua, entradas) in tlks.items():
        for nome, ref in sorted(refs.items(), key=lambda x: x[1]):
            entradas[ref:ref + 1] = [(struct.pack("<H16x", 1), bios[nome])]
        gravar_tlk(lang / n, lingua, entradas)
    return refs


def tirar_biografias(lang, refs):
    """tira os nossos textos do fim do TLK; se algo entrou depois deles, so esvazia (tirar mudaria o numero dos outros)"""
    for n in TLKS:
        lingua, entradas = ler_tlk(lang / n)
        for ref in sorted(refs.values(), reverse=True):
            if ref == len(entradas) - 1:
                entradas.pop()
            elif ref < len(entradas):
                entradas[ref] = (bytes(18), b"")
        gravar_tlk(lang / n, lingua, entradas)


def com_variavel(chr_, num):
    """a ficha com VAR_BIO = num"""
    o, n = struct.unpack_from("<II", chr_, 0x28)
    f = Ficha(chr_[o:o + n])
    f.efeitos.append(efeito(187, num, variavel=VAR_BIO, especial=1))
    cre, cab = f.bytes(), bytearray(chr_[:o])
    struct.pack_into("<I", cab, 0x2C, len(cre))
    return bytes(cab) + cre


def baf_biografias(refs):
    """um bloco por lugar na equipe e biografia; Continue() deixa o resto do script do mundo rodar no mesmo passo"""
    return "\n".join(f"""IF
  TriggerOverride(Player{j},Global("{VAR_BIO}","LOCALS",{i}))
THEN
  RESPONSE #100
    SetPlayerSound(Player{j},{ref},{BIO})
    ActionOverride(Player{j},SetGlobal("{VAR_BIO}","LOCALS",0))
    Continue()
END
""" for i, ref in enumerate(refs.values(), 1) for j in range(1, 7))


def compilar(pasta, baf):
    """so os blocos (sem o SC do comeco e do fim) do BAF, compilado pelo WeiDU do proprio jogo"""
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "uvbio.baf").write_text(baf)
        p = subprocess.run(["./weidu", "--noautoupdate", "--no-exit-pause", "--use-lang", "pt_BR", "--log", f"{t}/log", "--out", t, f"{t}/uvbio.baf"],
                           cwd=pasta, capture_output=True, text=True, errors="replace")
        sai = next((x for x in Path(t).iterdir() if x.name.lower() == "uvbio.bcs"), None)
        if p.returncode or not sai:
            raise RuntimeError(f"o WeiDU nao compilou as biografias: {p.stdout[-800:]}")
        d = sai.read_bytes()
    assert d.startswith(b"SC\n") and d.rstrip().endswith(b"SC") and d.count(b"CR\nCO\n") == baf.count("IF\n")
    return d[3:d.rstrip().rindex(b"SC")]


def mundos(campanhas):
    """scripts de mundo de todas as campanhas da CAMPAIGN.2DA"""
    linhas = [x.split() for x in campanhas.decode("latin-1").splitlines()[3:]]
    return sorted({x[1].lower() for x in linhas if len(x) > 1 and x[1] != "*"})


def lista_lua(fichas):
    """o M_UVPRON.lua: o que a janela de aparencia (m_uvapar.lua) mostra de um pronto importado"""
    linhas = {}
    for b in fichas:
        o, = struct.unpack_from("<I", b, 0x28)
        nome = b[8:0x28].split(b"\0")[0].decode("utf-8", "replace").replace("\\", "\\\\").replace('"', '\\"')
        # ordem das sete cores na ficha: metal, secundaria, principal, pele, couro, armadura, cabelo
        linhas[nome] = f'  ["{nome}"] = {{ modelo = {struct.unpack_from("<I", b, o + 0x28)[0]}, ' + ", ".join(f"{k} = {v}" for k, v in zip("MNPSLAH", b[o + 0x2C:o + 0x33])) + " },\n"
    return ("-- gerado por ferramentas/equipe_padrao.py\nuvProntos = {\n" + "".join(linhas[n] for n in sorted(linhas)) + "}\n").encode("utf-8")


def so_lista(pasta, aplicar):
    novo = lista_lua(p.read_bytes() for p in sorted((pasta / "characters").glob("*.chr")))
    print(novo.decode("utf-8"), end="")
    if aplicar:
        (pasta / LISTA).write_bytes(novo)
        reg = json.loads((pasta / REGISTRO).read_text()) if (pasta / REGISTRO).exists() else {}
        if isinstance(reg, dict) and reg:  # o --desfazer tira este arquivo junto com os outros
            reg["arquivos"] = sorted({*reg["arquivos"], str(LISTA)})
            (pasta / REGISTRO).write_text(json.dumps(reg, indent=1))
    return 0


def trocar_bloco(d, velho, novo):
    """tira o nosso bloco antigo do script e poe o novo no comeco"""
    d = d.replace(velho, b"", 1) if velho else d
    if not d.startswith(b"SC\n"):
        raise ValueError("script de mundo sem o cabecalho SC")
    return b"SC\n" + novo + d[3:]


def desfazer(jogo):
    reg = jogo / REGISTRO
    if not reg.exists():
        print("nada para desfazer")
        return 0
    arquivos, bios, bloco, scripts = ler_registro(jogo)
    for rel in scripts:
        (jogo / rel).write_bytes(trocar_bloco((jogo / rel).read_bytes(), bloco, b""))
    if bios:
        tirar_biografias(jogo / "lang/pt_BR", bios)
    for rel in arquivos:
        (jogo / rel).unlink(missing_ok=True)
    reg.unlink()
    print("equipe retirada dos prontos; os .chr originais nao foram tocados")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--de", default=str(DOCS / "characters"))
    ap.add_argument("--origem", default=str(BGEE), help="jogo onde os .chr foram feitos (para as vozes)")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--desfazer", action="store_true")
    ap.add_argument("--so-lista", action="store_true")
    a = ap.parse_args(argv)
    pasta = Path(a.jogo).expanduser()
    if a.desfazer:
        return desfazer(pasta)
    if a.so_lista:
        return so_lista(pasta, a.aplicar)
    jogo = Leitor(pasta)
    if not jogo.ler("uvs_omon", "spl") or not jogo.ler("sr_drow", "spl"):
        print("falta o componente 600 do univo_eet (ou o mod Subrace) neste jogo")
        return 2
    tlk = next(p for p in (Path(a.origem) / "lang" / x / "dialog.tlk" for x in ("pt_BR", "en_US")) if p.exists())
    som_para = Sons(vozes(pasta / "lang/pt_BR/dialog.tlk"))
    sons_de, saidas, bios, ruim = vozes(tlk), {}, {}, False
    for arq in sorted(Path(a.de).expanduser().glob("*.chr")):
        dado = com_nome(arq.read_bytes(), arq.stem)
        tirados = 0
        if arq.stem.upper() in TIRA:
            dado, tirados = sem_lote(dado, TIRA[arq.stem.upper()])
        novo, nome, notas, ruins = converter(dado, jogo, sons_de, som_para)
        if tirados:
            notas.append(f"sai um lote de {tirados} {TIRA[arq.stem.upper()]}")
        print(f"- {arq.name} {nome}: {'; '.join(notas)}")
        for r in ruins:
            print("    PROBLEMA:", r)
        ruim = ruim or bool(ruins)
        saidas[Path("characters") / arq.name] = novo
        bio = biografia(arq)
        if bio:
            saidas[Path("characters") / (arq.stem + ".bio")] = bio
            bios[arq.stem] = texto_bio(bio)
        else:
            print("    aviso: sem .bio ao lado do .chr: vai sem a biografia dele")
        base, foto = retrato(dado, (Path(a.de).expanduser().parent / "portraits", DOCS / "portraits"))
        if foto:  # S, M e L no recorte do jogo; a ficha usa M e L, como as dos prontos oficiais. Os seis tem recorte proprio, e a barra usa o S deles (P373)
            dele = retratos_da_equipe.recortar(foto.read_bytes())
            for t, b in (dele or recortar(foto.read_bytes())).items():
                if jogo.ler((base + t).lower(), "bmp") != b:
                    saidas[Path("override") / f"{base}{t}.bmp"] = b
            o, = struct.unpack_from("<I", novo, 0x28)
            saidas[Path("characters") / arq.name] = novo[:o + 0x34] + nome8(base + ("S" if dele else "M")) + nome8(base + "L") + novo[o + 0x44:]
        elif not jogo.ler((base + "L").lower(), "bmp"):
            print("    aviso: retrato nao encontrado em lugar nenhum")
    if not saidas:
        print("nenhum .chr em", a.de)
        return 1
    if ruim:
        print("nada gravado: resolva os problemas acima")
        return 1
    if not a.aplicar:
        print(f"simulacao: {len(saidas)} arquivos e {len(bios)} biografias no dialog.tlk; use --aplicar")
        return 0
    reg = pasta / REGISTRO
    nossos, antigas, bloco, scripts = ler_registro(pasta)
    alheio = [str(r) for r in saidas if (pasta / r).exists() and str(r) not in nossos]
    if alheio:
        print("nada gravado: estes ja existem e nao sao nossos:", alheio)
        return 1
    refs = por_biografias(pasta / "lang/pt_BR", bios, antigas)
    for i, nome in enumerate(refs, 1):
        arq = Path("characters") / (nome + ".chr")
        saidas[arq] = com_variavel(saidas[arq], i)
    prontos = {p.name.lower(): p.read_bytes() for p in (pasta / "characters").glob("*.chr")}
    prontos.update({r.name.lower(): d for r, d in saidas.items() if r.suffix.lower() == ".chr"})
    saidas[LISTA] = lista_lua(prontos.values())
    novo = compilar(pasta, baf_biografias(refs)) if refs else b""
    mudar = {}
    for m in mundos(jogo.ler("campaign", "2da")):
        d, arq = jogo.ler(m, "bcs"), jogo.over.get(m + ".bcs")
        if arq:
            mudar[str(arq.relative_to(pasta))] = trocar_bloco(d, bloco, novo)
        elif d:  # so existe dentro dos .bif: a copia no override e arquivo nosso
            saidas[Path("override") / (m + ".bcs")] = trocar_bloco(d, b"", novo)
        else:
            print(f"    aviso: a campanha usa o script {m}, que nao existe")
    reg.write_text(json.dumps({"arquivos": sorted(nossos | {str(r) for r in saidas}), "biografias": {**antigas, **refs},
                               "bloco": novo.decode("latin-1"), "scripts": sorted(mudar)}, indent=1))
    for rel, d in mudar.items():
        (pasta / rel).write_bytes(d)
    for r, d in saidas.items():
        (pasta / r).parent.mkdir(exist_ok=True)
        (pasta / r).write_bytes(d)
    print(f"gravados {len(saidas)} arquivos em {pasta}; biografias nos textos {refs}, entregues por {sorted(mudar)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
