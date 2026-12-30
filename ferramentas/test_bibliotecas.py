"""test_bibliotecas.py - as bibliotecas do jogo convivem: a prova liga todas, e quem olha quem a chamou nao se engana quando outra entra no meio (30/12/2026)"""
import re
import struct
import subprocess
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import crash_eet  # noqa: E402
import foto_jogo as f  # noqa: E402

FONTES = sorted(p for p in AQUI.glob("*/*.c") if "LD_PRELOAD" in p.read_text() or "mprotect" in p.read_text())


def corpo(t, nome):
    m = re.search(rf"^[^\n;]*\b{nome}\([^;\n]*\) \{{(.*?)(?:^\}}|\}}\s*$)", t, re.M | re.S)
    return m[1] if m else ""


def trocas(t):
    """{endereco do motor: funcao nossa que entra no lugar}"""
    end = {n: int(x, 16) for n, x in re.findall(r"^#define (\w+) (0x[0-9a-f]+)", t, re.M)}
    pares = re.findall(r"\{(\w+), \d+, \{[^}]*\}, \(void \*\)(\w+)", t) + re.findall(r"troca\(base \+ (\w+), (?:\(void \*\))?(\w+)", t)
    return {end[n]: nova for n, nova in pares if n in end}


def olha_a_volta(t, nome):
    """a funcao usa o endereco de retorno, direto ou por macro"""
    macros = [m for m, x in re.findall(r"^#define (\w+)(?:\([^)]*\))? (.*)", t, re.M) if "__builtin_return_address" in x]
    return any(re.search(rf"\b{k}\b", corpo(t, nome)) for k in ("__builtin_return_address", *macros))


def enganadas(fontes):
    """[quem decide pelo endereco de retorno numa funcao que outra biblioteca tambem troca, sem passar por uv_veio_de]. fontes = {nome: texto}"""
    onde, ruim = {}, []
    for n, t in fontes.items():
        for e, nova in trocas(t).items():
            onde.setdefault(e, []).append((n, nova))
    for e, quem in onde.items():
        if len(quem) > 1 and any(olha_a_volta(fontes[n], k) for n, k in quem):
            ruim += [f"{n}: {k} ({e:#x})" for n, k in quem if "uv_veio_de" not in corpo(fontes[n], k)]
    return ruim


def test_as_fontes_foram_lidas():
    t = {p.stem: trocas(p.read_text()) for p in FONTES}
    assert set(t) >= {"convidados", "desarme", "gestos", "pericias", "virtude"}
    comuns = [e for e in {e for x in t.values() for e in x} if sum(e in x for x in t.values()) > 1]
    assert set(comuns) >= {0x445340, 0x4464a0, 0x444d10}


def test_quem_olha_quem_chamou_sabe_da_outra():
    assert enganadas({p.stem: p.read_text() for p in FONTES}) == []


@pytest.mark.parametrize("de, por", [("gestos", "uv_veio_de = (uintptr_t)__builtin_return_address(0);"), ("virtude", "(&uv_veio_de && uv_veio_de ? uv_veio_de - base : VOLTA)")])
def test_sem_o_aviso_o_teste_reprova(de, por):
    fontes = {p.stem: p.read_text() for p in FONTES}
    assert por in fontes[de]
    fontes[de] = fontes[de].replace(por, "VOLTA" if de == "virtude" else "").replace("    uv_veio_de = 0;\n", "")
    assert enganadas(fontes)


def test_a_prova_liga_todas_e_a_pedida_toma_o_lugar(monkeypatch):
    monkeypatch.setattr(crash_eet, "com_convidados", lambda j: {"LD_PRELOAD": "/c/convidados.so /c/virtude.so /c/gestos.so"})
    assert f.bibliotecas("j", "/c/convidados.so /c/virtude.so") == "/c/convidados.so /c/virtude.so /c/gestos.so"
    assert f.bibliotecas("j", "/velha/virtude.so /x/abriu.so") == "/c/convidados.so /velha/virtude.so /c/gestos.so /x/abriu.so"
    assert f.bibliotecas("j", "/c/virtude.so", isola=True) == "/c/virtude.so"
    assert f.bibliotecas("j", "None") == "/c/convidados.so /c/virtude.so /c/gestos.so"


def sem_chamada(exe, enderecos):
    """[endereco que nenhum call/jmp direto alcanca e que nao esta em tabela nenhuma]: o gancho ali nunca dispara, porque o compilador copiou a funcao para dentro de quem a usa"""
    b = Path(exe).read_bytes()
    secoes = subprocess.run(["readelf", "-SW", str(exe)], capture_output=True, text=True, check=True).stdout
    va, em, tam = (int(x, 16) for x in re.search(r"\] \.text +PROGBITS +(\w+) (\w+) (\w+)", secoes).groups())
    _, tab, n = (int(x, 16) for x in re.search(r"\] \.rela\.dyn +RELA +(\w+) (\w+) (\w+)", secoes).groups())  # as tabelas de funcoes; o arquivo inteiro nao serve: os nomes tambem guardam o endereco
    tabelas = b[tab:tab + n]
    alvos = {va + m.start() + 5 + struct.unpack_from("<i", b, em + m.start() + 1)[0] for m in re.finditer(rb"(?=[\xe8\xe9].{4})", b[em:em + tam], re.S)}
    entrada = [e for e in enderecos if b[em + e - va:em + e - va + 4] == b"\xf3\x0f\x1e\xfa"]  # o remendo no meio de uma funcao nao se chama
    return sorted(e for e in entrada if e not in alvos and struct.pack("<Q", e) not in tabelas)


def test_todo_gancho_tem_quem_o_chame():
    exe = next((e for d in ("_prova-congelada", "_prova-final") if (e := Path.home() / "Jogos" / d / "BaldursGateII").is_file()), None)
    if not exe:
        pytest.skip("sem o executavel do jogo aqui")
    quais = {e for p in FONTES for e in trocas(p.read_text())}
    assert len(quais) > 20
    assert [hex(e) for e in sem_chamada(exe, quais)] == []
    assert sem_chamada(exe, {0x41a8a0}) == [0x41a8a0]  # a UseContainer: um dia inteiro atras de um gesto que nao vinha
