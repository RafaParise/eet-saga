"""cada pagina do diario que o mod escreve tem um papel no livro, o da tabela 'Para quem monta' (FALAS-LUTH.md, secao 11), e so uma vez

Sexta rodada (P290 e P291; 28/12/2026). Antes so contava as paginas de fciwdelm.d, uvluth1.d e uvcais.d; agora cobra TODA pagina que o mod
escreve: JOURNAL @n em dlg/*.d (morte.d tambem) e AddJournalEntry(@n,...) em lib/*.tph e lib/*.baf.
Como se acha o caso de cada numero: pelo texto. O texto do .tra tem de ser, palavra por palavra, uma pagina aprovada da secao 11 (com as trocas
da secao 12, "Paginas do diario que mudam com isto", e as paginas de Athkatla para quem nao foi a 1281, de VOLTA-PELO-LUTH.md). O papel do caso
sai da tabela; o papel do numero, de lib/paginas.tph. Um texto que serve a dois casos de papeis diferentes (7b e 7c) precisa de um numero para
cada caso, e o gatilho de quem escreve diz qual: com o Icewind Dale 2 completo e o fecho do 2; sem ele, o do 1.
Hoje TEM de reprovar: @620 e @622 sem papel, e @621 um texto so para 7b e 7c. Conserto: CONSERTO-PAGINAS-DA-MORTE.md.

NAO RODEI aqui: test_toda_pagina_tem_papel (precisa do jogo em ~/Jogos/_teste-limpo e do WeiDU). Rodei os outros tres contra uma copia do
pacote de 28/12, antes e depois do conserto (antes: reprova so test_toda_pagina_escrita_tem_o_papel_da_tabela, por @620, @621 e @622; depois: passa), e o caso falso de test_um_texto_para_dois_papeis_reprova.
"""
import re
from pathlib import Path

import pytest
from instalar import AQUI
from test_luth1281 import FALAS, arq, tra
from test_cais import TRA as CAIS
from test_velho import TRA

JOGO = Path.home() / "Jogos/_teste-limpo"
MORTE = {int(n): t for n, t in re.findall(r"@(\d+)\s*=\s*~([^~]*)~", (AQUI / "tra/morte.tra").read_text(encoding="utf-8"))}
TEXTOS = {**tra(), **TRA, **CAIS, **MORTE}
junto = lambda x: " ".join(re.sub(r"[>*/.]", " ", x).split())  # noqa: E731  (o mesmo do test_morte.py)


def escritas():
    """{numero: [(arquivo:linha, gatilho)]}: toda pagina que o mod escreve no diario. O gatilho e o da resposta (.d) ou o do bloco (.tph/.baf)"""
    onde = {}
    for p in sorted((AQUI / "dlg").glob("*.d")) + sorted((AQUI / "lib").glob("*.tph")) + sorted((AQUI / "lib").glob("*.baf")):
        linhas = p.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, l in enumerate(linhas):
            l = re.sub(r"//.*", "", l)
            for m in re.finditer(r"JOURNAL @(\d+)|AddJournalEntry\(@(\d+)", l):
                if m[1]:  # numa conversa: o gatilho da resposta, o ultimo IF ~...~ antes do JOURNAL
                    gatilho = ([""] + re.findall(r"IF ~([^~]*)~", l[:m.start()]))[-1]
                else:  # num roteiro: as linhas entre o IF de cima e a pagina
                    k = max((j for j in range(i + 1) if linhas[j].strip() == "IF"), default=i)
                    gatilho = " ".join(linhas[k + 1:i])
                onde.setdefault(int(m[1] or m[2]), []).append((f"{p.relative_to(AQUI)}:{i + 1}", gatilho))
    return onde


def papeis_do_mod(texto=None):
    """{numero: papel} de uv_abre_fecha em lib/paginas.tph; o papel sem espacos, como na tabela: 'meio',6"""
    t = texto if texto is not None else (AQUI / "lib/paginas.tph").read_text(encoding="utf-8")
    bloco = t.split("ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_abre_fecha BEGIN")[1].split("\nEND")[0]
    return {int(k): v.replace(" ", "") for k, v in re.findall(r"(\d+) => ~([^~]*)~", bloco)}


def aprovado():
    """(textos, papeis): textos = {caso: [texto aprovado, junto]}; papeis = {caso: papel da tabela 'Para quem monta'}"""
    doc = FALAS.read_text(encoding="utf-8")
    s11 = doc.split("\n## 11.")[1].split("\n## 12.")[0]
    s12 = doc.split("\n## 12.")[1].split("\n## 13.")[0]
    textos = {}
    for m in re.finditer(r"(?m)^\*\*(\d[a-d])\. [^\n]*\n((?:>[^\n]*\n?)+)", s11):
        textos[m[1]] = [junto(m[2])]
    muda = s12.split("### Páginas do diário que mudam com isto")[1].split("\n### ")[0]
    for m in re.finditer(r"(?m)^- \*\*([^*]+)\*\* (.*)$", muda):
        for caso in re.findall(r"\d[a-d]", m[1]):
            textos[caso] = [junto(m[2])]
    volta = (AQUI.parent / "VOLTA-PELO-LUTH.md").read_text(encoding="utf-8")
    for m in re.finditer(r"(?m)^Página (\d[a-d]) para esse caso[^:]*: (\*\*[^*]+\*\*)\n((?:>[^\n]*\n?)+)", volta):
        textos[m[1]].append(junto(m[2] + " " + m[3]))
    troca = re.search(r'A página 4c[^\n]*por nada: "([^"]*)"', volta)  # a 4c de quem nao foi a 1281: a de sempre com uma frase trocada
    if troca:
        de = "Vamos para lá, quase trinta anos depois daquele inverno, com goblins e orcs em marcha sobre a cidade."
        textos["4c"].append(junto(re.sub(r"[>*]", " ", textos_brutos(s11)["4c"]).replace(de, troca[1])))
    tabela = s11.split("### Para quem monta")[1]
    papeis = {}
    for casos, papel in re.findall(r"(?m)^\| ([0-9a-d ]+) \|[^|]*\| `\{([^}]*)\}` \|", tabela):
        for caso in casos.split():
            papeis[caso] = papel.replace(" ", "")
    return textos, papeis


def textos_brutos(s11):
    return {m[1]: " ".join(m[2].split()) for m in re.finditer(r"(?m)^\*\*(\d[a-d])\. [^\n]*\n((?:>[^\n]*\n?)+)", s11)}


def falhas(onde, mod, textos, papeis):
    """a lista do que esta errado, cada uma dizendo onde; vazia = certo"""
    erros = []
    for n, lugares in sorted(onde.items()):
        aqui = ", ".join(x for x, _ in lugares)
        if n not in TEXTOS:
            erros.append(f"@{n} ({aqui}): o numero nao esta em nenhum .tra")
            continue
        casos = sorted(c for c, ts in textos.items() if junto(TEXTOS[n]) in ts)
        if not casos:
            erros.append(f"@{n} ({aqui}): o texto nao e nenhuma pagina aprovada da secao 11 ou 12")
            continue
        sem = [c for c in casos if c not in papeis]
        if sem:
            erros.append(f"@{n} ({aqui}): o caso {' '.join(sem)} nao esta na tabela 'Para quem monta'")
            continue
        quer = {papeis[c] for c in casos}
        if len(quer) > 1:  # um texto para casos de papeis diferentes: so o gatilho de quem escreve desempata
            gat = " ".join(g for _, g in lugares)
            com = re.search(r'(?<!!)Global\("IWDEET_IWD2_COMPLETE","GLOBAL",1\)', gat) is not None
            sem2 = '!Global("IWDEET_IWD2_COMPLETE","GLOBAL",1)' in gat
            alvo = {"'fecha',7"} if com and not sem2 else {"'fecha',6"} if sem2 and not com else set()
            if not (alvo and alvo <= quer):
                erros.append(f"@{n} ({aqui}): um texto so para {' e '.join(casos)}, que tem papeis diferentes ({' / '.join(sorted(quer))});"
                             " precisa de um numero para cada caso, e o gatilho de quem escreve dizendo qual")
                continue
            quer = alvo
        if n not in mod:
            erros.append(f"@{n} ({aqui}), caso {' '.join(casos)}: sem papel em lib/paginas.tph (a tabela pede {{{quer.pop()}}})")
        elif mod[n] not in quer:
            erros.append(f"@{n} ({aqui}), caso {' '.join(casos)}: lib/paginas.tph da {{{mod[n]}}}, a tabela pede {{{quer.pop()}}}")
    erros += [f"@{n}: tem papel em lib/paginas.tph e ninguem escreve a pagina" for n in sorted(set(mod) - set(onde))]
    return erros


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_a_tabela_e_lida_inteira():
    """se o documento mudar de forma, o teste nao pode passar por nao achar nada"""
    textos, papeis = aprovado()
    casos = {"1a", "1b", "1c", "1d", "2a", "2b", "2c", "2d", "3a", "3b", "3c", "4a", "4b", "4c", "5a", "5b", "6a", "6b", "7a", "7b", "7c", "7d"}
    assert set(papeis) == casos and set(textos) == casos
    assert len(textos["4a"]) == len(textos["4b"]) == len(textos["4c"]) == 2


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_toda_pagina_escrita_tem_o_papel_da_tabela():
    onde = escritas()
    assert {620, 621, 622} - set(onde) == set(), "a leitura nao achou as paginas da morte: o teste estaria cego"
    erros = falhas(onde, papeis_do_mod(), *aprovado())
    assert not erros, "\n" + "\n".join(erros)


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_um_texto_para_dois_papeis_reprova():
    """o caso falso: o 6b com um so numero para 6a e 6b (papeis iguais) passa; a 7b e a 7c num so numero, com papel 'fecha 6', reprova"""
    textos, papeis = aprovado()
    morte = next(n for n, t in MORTE.items() if t.startswith("As páginas em branco"))
    falso = {morte: [("dlg/falso.d:1", "")]}
    assert any("um texto so para 7b e 7c" in e for e in falhas(falso, {morte: "'fecha',6"}, textos, papeis))
    assert any("sem papel" in e for e in falhas({620: [("dlg/falso.d:1", "")]}, {}, textos, papeis))
    assert falhas({410: [("dlg/falso.d:1", "")]}, {410: "'fecha',7"}, textos, papeis) == []
    assert any("da {'meio',7}" in e for e in falhas({410: [("dlg/falso.d:1", "")]}, {410: "'meio',7"}, textos, papeis))
    assert any("ninguem escreve" in e for e in falhas({}, {410: "'fecha',7"}, textos, papeis))


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_toda_pagina_tem_papel(uma_vez, duas_vezes):
    l = arq(uma_vez, "m_uvlivp.lua").decode()
    papel = {int(a): b for a, b in re.findall(r"uvLivroPaginas\[(\d+)\] = \{([^}]*)\}", l)}
    escritas_ = set(escritas())
    t = (AQUI / "lib/paginas.tph").read_text()
    com = dict(re.findall(r"(\d{3}) => ~('[^~]*)~", t))
    assert {int(k) for k in com} == escritas_ == {n for n in (*TRA, *tra(), *CAIS, *MORTE) if 240 <= n < 250 or 400 <= n < 500 or 504 <= n < 600 or 620 <= n < 630}
    assert len(papel) == len(escritas_) and sorted(papel.values()) == sorted(com.values())
    assert arq(duas_vezes, "m_uvlivp.lua").decode().count("univo_vidente") == 1
