#!/usr/bin/env python3
"""textos_certos.py - P154 da EET: gera o textos_certos.tph (texto e arquivo dos feitiços certos) e prova com o WeiDU de verdade num jogo em miniatura

O remendo sai só do texto_efeito_motivos.json: lê o texto que o jogo tem na hora, troca a linha errada e grava no mesmo número de texto (o pergaminho usa o mesmo).
Linha que não estiver como o JSON diz fica como está, e o WeiDU avisa. Nenhum texto inteiro do jogo entra aqui.
Uso: python3 textos_certos.py --gerar                         escreve textos_certos.tph
     python3 textos_certos.py --provar [PASTA_NOVA] [--jogo J]  instala, compara os feitiços todos, repete e desinstala (só lê o jogo; sem pasta, usa uma e apaga)
Saída 0 = certo; 1 = algo diferente; 2 = não deu para montar.
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texto_efeito as t  # noqa: E402

TPH = Path(__file__).with_name("textos_certos.tph")
ROTULO = {"alcance": "Alcance", "duração": "Duração", "área": "Área de Efeito", "teste": "Jogada de Salvamento"}
# pergaminho com texto próprio, de outra versão da magia: passa a usar o texto do feitiço que ele lança
PERGAMINHOS = {"scrl8i": "spwi707", "scrl9b": "spwi807", "scrl9n": "spwi905", "sppr203c": "sppr203", "cdid716": "sppr716", "scrl5h": "spwi411", "sppr727z": "sppr706", "ubscp402": "sppr402"}

CABECA = r"""// textos_certos.tph - P154: o texto dos feitiços diz o que o arquivo faz. GERADO por textos_certos.py; não editar à mão.

DEFINE_PATCH_FUNCTION uv_troca STR_VAR txt = ~~ de = ~~ para = ~~ feito = ~~ RET txt BEGIN
  TEXT_SPRINT velho ~%txt%~
  INNER_PATCH_SAVE txt ~%velho%~ BEGIN
    REPLACE_TEXTUALLY CASE_SENSITIVE EVALUATE_REGEXP ~%de%~ ~%para%~
  END
  achou = 0 - 1
  INNER_PATCH ~%txt%~ BEGIN
    achou = INDEX_BUFFER (CASE_SENSITIVE EXACT_MATCH ~%feito%~)
  END
  PATCH_IF achou < 0 BEGIN
    PATCH_WARN ~textos_certos: %SOURCE_FILE% sem a linha esperada para "%feito%"; ficou como estava~
  END
END

DEFINE_PATCH_FUNCTION uv_junta STR_VAR txt = ~~ mais = ~~ RET txt BEGIN
  achou = 0 - 1
  INNER_PATCH_SAVE limpo ~%txt%~ BEGIN
    achou = INDEX_BUFFER (CASE_SENSITIVE EXACT_MATCH ~%mais%~)
    fim = BUFFER_LENGTH
    segue = fim > 0
    WHILE segue BEGIN
      READ_BYTE (fim - 1) letra
      PATCH_IF letra = 32 || letra = 10 || letra = 13 || letra = 9 BEGIN
        fim -= 1
        DELETE_BYTES fim 1
        segue = fim > 0
      END ELSE BEGIN
        segue = 0
      END
    END
  END
  PATCH_IF achou < 0 BEGIN
    TEXT_SPRINT txt ~%limpo%

%mais%~
  END
END
"""

ARQUIVOS = r"""
// ---- arquivos que um mod mudou: voltam ao jogo original ----

// Forma de Aparição: 2 rodadas por nível, do 1º ao 20º (estava em 1 turno fixo). Os efeitos ficam os que estão.
ACTION_IF FILE_EXISTS_IN_GAME ~spwi315.spl~ BEGIN
  COPY_EXISTING ~spwi315.spl~ ~override~
    READ_LONG 0x64 hab
    READ_SHORT 0x68 quantas
    READ_LONG 0x6a efe
    READ_SHORT (hab + 0x1e) n
    READ_SHORT (hab + 0x20) pri
    PATCH_IF quantas = 1 && efe > hab BEGIN
      total = (BUFFER_LENGTH - efe) / 0x30
      FOR (nivel = 2; nivel <= 20; ++nivel) BEGIN
        fim = BUFFER_LENGTH
        INSERT_BYTES fim (0x30 * n)
        FOR (i = 0; i < 0x30 * n; i += 4) BEGIN
          WRITE_LONG (fim + i) (LONG_AT (efe + 0x30 * pri + i))
        END
      END
      INSERT_BYTES (hab + 0x28) (0x28 * 19)
      efe += 0x28 * 19
      WRITE_LONG 0x6a efe
      WRITE_SHORT 0x68 20
      FOR (nivel = 2; nivel <= 20; ++nivel) BEGIN
        este = hab + 0x28 * (nivel - 1)
        FOR (i = 0; i < 0x28; i += 4) BEGIN
          WRITE_LONG (este + i) (LONG_AT (hab + i))
        END
        WRITE_SHORT (este + 0x10) nivel
        WRITE_SHORT (este + 0x20) (total + n * (nivel - 2))
      END
      FOR (nivel = 1; nivel <= 20; ++nivel) BEGIN
        READ_SHORT (hab + 0x28 * (nivel - 1) + 0x20) pri
        FOR (i = pri; i < pri + n; ++i) BEGIN
          PATCH_IF LONG_AT (efe + 0x30 * i + 0x0e) = 60 BEGIN
            WRITE_LONG (efe + 0x30 * i + 0x0e) (12 * nivel)
          END
        END
      END
    END
  BUT_ONLY
END

// duração trocada só onde o valor é o errado
ACTION_FOR_EACH caso IN ~spwi916 180 300~ ~sppr313 8 6~ BEGIN
  OUTER_PATCH_SAVE f ~%caso%~ BEGIN REPLACE_TEXTUALLY ~ .*~ ~~ END
  OUTER_PATCH_SAVE de ~%caso%~ BEGIN REPLACE_TEXTUALLY ~^[^ ]* \([0-9]*\) .*~ ~\1~ END
  OUTER_PATCH_SAVE para ~%caso%~ BEGIN REPLACE_TEXTUALLY ~^.* ~ ~~ END
  ACTION_IF FILE_EXISTS_IN_GAME ~%f%.spl~ BEGIN
    COPY_EXISTING ~%f%.spl~ ~override~
      READ_LONG 0x6a efe
      FOR (e = efe; e + 0x30 <= SOURCE_SIZE; e += 0x30) BEGIN
        PATCH_IF LONG_AT (e + 0x0e) = de BEGIN
          WRITE_LONG (e + 0x0e) para
        END
      END
    BUT_ONLY
  END
END

// Redemoinho: pega aliados e inimigos, como no Icewind Dale 1
ACTION_IF FILE_EXISTS_IN_GAME ~whirlw.pro~ BEGIN
  COPY_EXISTING ~whirlw.pro~ ~override~
    PATCH_IF SOURCE_SIZE > 0x203 BEGIN
      READ_LONG 0x200 marcas
      WRITE_LONG 0x200 (marcas BAND BNOT 0x40)
    END
  BUT_ONLY
END

// Salamandra de Fogo: 1d8+1, como o texto diz
ACTION_IF FILE_EXISTS_IN_GAME ~plysala.itm~ BEGIN
  COPY_EXISTING ~plysala.itm~ ~override~
    READ_LONG 0x64 golpe
    PATCH_IF SHORT_AT (golpe + 0x1a) = 0 BEGIN
      WRITE_SHORT (golpe + 0x1a) 1
    END
  BUT_ONLY
END
"""


def _regex(s):
    return re.sub(r"([.*+?\[\]^$\\])", r"\\\1", s)


def _til(s):
    if "~" in s or "%" in s:
        raise ValueError(f"til ou porcento não passam no WeiDU: {s}")
    return s


def edicoes(c):
    """[linhas do WeiDU] de um caso"""
    out = []
    troca = lambda de, para, feito: out.append(f"        LPF uv_troca STR_VAR txt de = ~{_til(de)}~ para = ~{_til(para)}~ feito = ~{_til(feito)}~ RET txt END")  # noqa: E731
    if c.get("novo"):
        r = ROTULO[c["campo"]]
        troca(rf"^\([ 	]*{r}[ 	]*:\)[ 	]*{_regex(c['texto'])}[ 	]*$", rf"\1 {c['novo']}", f"{r}: {c['novo']}")
    for de, para in c.get("troca", []):
        troca(_regex(de), para, para)
    if c.get("novo_nome"):
        troca("^" + _regex(c["nome"]), c["novo_nome"], c["novo_nome"])
    if c.get("junta"):
        out.append(f"        LPF uv_junta STR_VAR txt mais = ~{_til(c['junta'])}~ RET txt END")
    return out


def por_feitico(casos):
    """[(só este?, [casos], [feitiços])]: feitiços com a mesma lista de casos num bloco só; os de texto próprio primeiro, antes de o texto comum mudar"""
    d = {}
    for c in casos:
        if c["destino"] == "texto":
            for n in c["feiticos"]:
                d.setdefault(n, []).append(c)
    grupos = {}
    for n, cs in d.items():
        grupos.setdefault(tuple(map(id, cs)), (cs, []))[1].append(n)
    out = [(any(c.get("so_este") for c in cs), cs, ns) for cs, ns in grupos.values()]
    return sorted(out, key=lambda x: not x[0])


def gerar(casos):
    s = [CABECA]
    for so, cs, ns in por_feitico(casos):
        grava = "        PATCH_IF mudou BEGIN SAY_EVALUATED 0x50 ~%txt%~ END\n      BUT_ONLY" if so else "      BUT_ONLY\n    ACTION_IF mudou BEGIN STRING_SET_EVALUATE ref ~%txt%~ END"
        nome = next((c["novo_nome"] for c in cs if c.get("novo_nome")), None)
        s.append("\n".join([f"// {cs[0]['nome']}: " + ", ".join(c["campo"] for c in cs) + (" (texto próprio: o outro feitiço da mesma linha está certo)" if so else ""),
                            "ACTION_FOR_EACH f IN " + " ".join(f"~{n}~" for n in ns) + " BEGIN", "  ACTION_IF FILE_EXISTS_IN_GAME ~%f%.spl~ BEGIN", "    COPY_EXISTING ~%f%.spl~ ~override~",
                            "        READ_LONG 0x08 refnome", "        READ_LONG 0x50 ref", "        READ_STRREF 0x50 txt", "        TEXT_SPRINT antes ~%txt%~", *[x for c in cs for x in edicoes(c)],
                            "        mudou = NOT (~%txt%~ STRING_COMPARE ~%antes%~ = 0)", grava, *([f"    ACTION_IF mudou BEGIN STRING_SET_EVALUATE refnome ~{_til(nome)}~ END"] if nome else []), "  END", "END", ""]))
    s.append("// ---- pergaminhos com texto de outra versão: passam a usar o do feitiço que lançam ----")
    for p, n in PERGAMINHOS.items():
        s.append(f"ACTION_IF FILE_EXISTS_IN_GAME ~{p}.itm~ && FILE_EXISTS_IN_GAME ~{n}.spl~ BEGIN\n  COPY_EXISTING ~{n}.spl~ ~override~\n    READ_LONG 0x50 ref\n  BUT_ONLY\n  COPY_EXISTING ~{p}.itm~ ~override~\n    WRITE_LONG 0x54 ref\n  BUT_ONLY\nEND")
    return "\n".join(s) + "\n" + ARQUIVOS


def ler_textos(p):
    b = Path(p).read_bytes()
    n, o = struct.unpack_from("<II", b, 10)
    e = [struct.unpack_from("<II", b, 18 + 26 * i + 18) for i in range(n)]
    return [b[o + a:o + a + c].decode("utf-8", "replace") for a, c in e]


def esperado(texto, cs):
    for c in cs:
        texto = t.corrigido(texto, c)
        if c.get("novo_nome"):
            texto = texto.replace(c["nome"], c["novo_nome"], 1)
    return texto


class Emendado:
    """o jogo lido, com os arquivos e os textos da miniatura por cima"""

    def __init__(self, l, arquivos, textos):
        self.l, self.a, self.t = l, arquivos, textos

    def __getattr__(self, k):
        return getattr(self.l, k)

    def ler(self, n, ext):
        return self.a.get(f"{n}.{ext}") or self.l.ler(n, ext)

    def txt(self, i):
        return self.t[i].strip() if 0 <= i < len(self.t) else ""


def provar(jogo, m, casos):
    from lojas_itens import Leitor
    if m.exists():
        print("a pasta da miniatura já existe: dê uma nova", file=sys.stderr)
        return 2
    l, erros = Leitor(jogo), []
    grupos = por_feitico(casos)
    quer = [f"{n}.spl" for _s, _c, ns in grupos for n in ns] + ["spwi315.spl", "spwi916.spl", "sppr313.spl", "whirlw.pro", "plysala.itm"] + [f"{p}.itm" for p in PERGAMINHOS] + [f"{n}.spl" for n in PERGAMINHOS.values()]
    antes = {x: b for x in dict.fromkeys(quer) if (b := l.ler(*x.split(".")))}
    faltam = sorted(set(quer) - set(antes))
    (m / "override").mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (m / x).symlink_to((jogo / x).resolve())
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk", "engine.lua", "weidu.conf"):
        (m / x).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(jogo / x, m / x)
    (m / "lang/en_US").mkdir()  # com uma pasta de idioma só, o WeiDU não acha nem ela
    shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
    for x, b in antes.items():
        (m / "override" / (l.over[x].name if x in l.over else x)).write_bytes(b)
    (m / "certos").mkdir()
    (m / "certos/textos_certos.tph").write_text(gerar(casos), encoding="utf-8")
    (m / "certos/certos.tp2").write_text("BACKUP ~certos/backup~\nAUTHOR ~univo~\nBEGIN ~textos certos~\nINCLUDE ~certos/textos_certos.tph~\n", encoding="utf-8")

    def weidu(modo):
        r = subprocess.run([str(jogo / "weidu"), "certos/certos.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                           cwd=m, capture_output=True, text=True, errors="replace", timeout=300, stdin=subprocess.DEVNULL)
        avisos = [x for x in r.stdout.splitlines() if "textos_certos:" in x]
        certo = ("SUCCESSFULLY REMOVED" if "un" in modo else "SUCCESSFULLY INSTALLED") in r.stdout  # ele devolve 0 até em FATAL ERROR
        if not certo:
            print("\n".join(avisos) or r.stdout[-2500:], r.stderr[-500:], sep="\n", file=sys.stderr)
        return certo

    def le():
        d = {}
        for p in (m / "override").iterdir():
            if p.name.lower() in d:
                raise SystemExit(f"dois arquivos com o mesmo nome: {p.name}")
            d[p.name.lower()] = p.read_bytes()
        return d, ler_textos(m / "lang/pt_BR/dialog.tlk"), ler_textos(m / "lang/pt_BR/dialogf.tlk")

    a0 = le()
    if not weidu("--force-install"):
        return 1
    d1 = le()
    ref = lambda b, o=0x50: struct.unpack_from("<i", b, o)[0]  # noqa: E731
    quero, nomes = {}, {}
    for so, cs, ns in grupos:
        for n in ns:
            if f"{n}.spl" in antes:
                r = ref(antes[f"{n}.spl"])
                novo, velho = d1[1][ref(d1[0][f"{n}.spl"])], a0[1][r]
                if novo != esperado(velho, cs):
                    erros.append(f"{n}: o texto não ficou como a correção pede")
                if so == (ref(d1[0][f"{n}.spl"]) == r):
                    erros.append(f"{n}: número do texto {'devia' if so else 'não devia'} mudar")
                if not so:
                    quero[r] = novo
                nomes |= {ref(antes[f"{n}.spl"], 8): c["novo_nome"] for c in cs if c.get("novo_nome")}
    for k, q in ((1, "dialog"), (2, "dialogf")):
        mudou = {i for i, x in enumerate(a0[k]) if d1[k][i] != x}
        if mudou != set(quero) | set(nomes) or any(d1[k][i] != x for i, x in {**quero, **nomes}.items()):
            erros.append(f"{q}: textos mudados fora da lista: {sorted(mudou ^ (set(quero) | set(nomes)))[:10]}")
    e = Emendado(l, d1[0], d1[1])
    l0, me, tem, esconde, _lo, _on = t.f.carregar(jogo)
    ids, todos, chave = t.f.projeteis(l), t.alvos(l0, me, tem, esconde), {(c["campo"], n): c for c in casos for n in c["feiticos"]}
    resta, fora = 0, []
    for n in sorted(todos):
        velhas = t.comparar(l, ids, n, t.g.descricao(l, n)) or {}
        for campo, x in (t.comparar(e, ids, n, t.g.descricao(e, n)) or {}).items():
            c = chave.get((campo, n))
            if x == velhas.get(campo) and not (c and (c["texto"], c["arquivo"]) == x):
                fora.append(f"{n} {campo}")  # já não batia, com números que a lista não tem: é este jogo que é de outro dia
            elif t.com_destino([(campo, "", *x, [n], None)], casos)[0][1] is None or c["destino"] == "texto":
                erros.append(f"{n}: {campo} ainda não bate: {x}")
            resta += bool(c and c["destino"] == "jogo")
    for p, n in PERGAMINHOS.items():
        if f"{p}.itm" in antes and f"{n}.spl" in antes and ref(d1[0][f"{p}.itm"], 0x54) != ref(d1[0][f"{n}.spl"]):
            erros.append(f"{p}: não usa o texto do {n}")
    if not weidu("--force-install") or le() != d1:
        erros.append("instalar de novo mudou o resultado")
    fim = weidu("--force-uninstall") and le()
    if not fim or fim[0] != a0[0] or any(fim[k][:len(a0[k])] != a0[k] for k in (1, 2)):
        erros.append("desinstalar não devolveu o de antes")
    print(f"{len(todos)} feitiços comparados, {len(quero)} textos e {len(nomes)} nome trocados, {sum(d1[0][x] != b for x, b in a0[0].items())} arquivos mudados, {resta} casos só para ver em jogo, {len(fora)} linhas que a lista não conhece {fora}, {len(faltam)} arquivos que este jogo não tem {faltam}, {len(erros)} erros", *erros, sep="\n")
    return int(bool(erros))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--provar", type=Path, nargs="?", const=Path())
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-iwd2ui")
    o = ap.parse_args(argv)
    casos = json.loads(t.MOTIVOS.read_text(encoding="utf-8"))
    if o.gerar:
        TPH.write_text(gerar(casos), encoding="utf-8")
        print(TPH, len(por_feitico(casos)), "blocos")
    if o.provar == Path():
        with tempfile.TemporaryDirectory() as d:
            return provar(o.jogo, Path(d) / "mini", casos)
    if o.provar:
        return provar(o.jogo, o.provar, casos)
    if not o.gerar:
        ap.error("diga --gerar ou --provar PASTA")
    return 0


if __name__ == "__main__":
    sys.exit(main())
