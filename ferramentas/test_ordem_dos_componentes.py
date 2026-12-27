"""Todo componente do univo_eet do 975 em diante tem lugar na ORDEM do instalar_na_prova.sh: o 1920 faltou nela, iria para a frente de todos e o --tirar o deixaria posto (27/12/2026)"""
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def test_todo_componente_tem_lugar_na_ordem():
    ordem = re.search(r'^ORDEM="([\d ]+)"', (AQUI / "instalar_na_prova.sh").read_text(encoding="utf-8"), re.M)[1].split()
    postos = [n for n in re.findall(r"^BEGIN .*DESIGNATED (\d+)", (AQUI.parent / "mods/univo_eet/univo_eet.tp2").read_text(encoding="utf-8"), re.M) if int(n) >= 975]
    assert len(postos) > 80 and sorted(postos) == sorted(ordem), set(postos) ^ set(ordem)
    assert ordem[-1] == "1690"  # fecha os roteiros
