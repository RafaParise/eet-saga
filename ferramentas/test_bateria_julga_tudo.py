"""provar_final.sh: toda conferencia de leitura que roda tem a saida julgada no fim (29/12/2026: a do 2270 rodava e a nota ia para o lixo)."""
import re
from pathlib import Path


def test_toda_leitura_e_julgada():
    s = Path(__file__).with_name("provar_final.sh").read_text(encoding="utf-8")
    s, resumo = s.split("\nresumo)", 1)
    assert '"$Q"/*.saida >/dev/null && ruim=1' in resumo  # o resumo julga toda saida, e por isso a cobertura, que so roda nele, fica fora da conta
    rodam = set(re.findall(r"(?:^|[\s;&{])r ([a-z0-9-]+) python3", s, re.M))
    juiz = next(x for x in s.splitlines() if 'cat "$Q"/{' in x)
    julgadas = set(re.findall(r"\$Q/([a-z0-9-]+)\.saida", juiz)) | {y for x in re.findall(r"\{([a-z0-9,-]+)\}\.saida", juiz) for y in x.split(",")}
    assert len(rodam) > 50 and not rodam - julgadas, sorted(rodam - julgadas)
