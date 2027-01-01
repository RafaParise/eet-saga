from funcao import comparar_poder


class MockFonte:
    def __init__(self, conteudos, spls):
        self._conteudos = conteudos
        self._spls = spls

    def conteudo(self, nome):
        return self._conteudos.get(nome, b"")

    def ler(self, nome, ext):
        return self._spls.get((nome, ext), b"")


orig = MockFonte(
    conteudos={"poder1": b"conteudoA", "poder2": b"conteudoB", "poder3": b"conteudoC"},
    spls={("poder1", "spl"): b"splA", ("poder2", "spl"): b"splB", ("poder3", "spl"): b"splC"},
)

final = MockFonte(
    conteudos={"poder1": b"conteudoA", "poder2": b"conteudoB", "poderX": b"conteudoC", "poderY": b"conteudoD"},
    spls={("poder1", "spl"): b"splA", ("poder2", "spl"): b"splB", ("poderX", "spl"): b"splC", ("poderY", "spl"): b"splD"},
)

# 1. Caso comum: igual exato, mesmos níveis
assert comparar_poder(orig, ("tipo1", "poder1"), [1, 2], final, {("tipo1", "poder1"): [1, 2]}) == ("igual", "poder1", [1, 2])

# 2. Igual conteúdo, níveis diferentes -> vistos com 2.0, retorna o max (2.0, "nivel", ...)
assert comparar_poder(orig, ("tipo1", "poder1"), [1], final, {("tipo1", "poder1"): [1, 2]}) == ("nivel", "poder1", [1, 2])

# 3. Igual conteúdo, spl diferente -> "visual"
final_visual = MockFonte(
    conteudos={"poder1": b"conteudoA"},
    spls={("poder1", "spl"): b"splDIFERENTE"},
)
assert comparar_poder(orig, ("tipo1", "poder1"), [1, 2], final_visual, {("tipo1", "poder1"): [1, 2]}) == ("visual", "poder1", [1, 2])

# 4. mesmos_numeros True, níveis iguais -> "tecnico"
orig_tecnico = MockFonte(
    conteudos={"poderT": b"conteudoT"},
    spls={("poderT", "spl"): b"splT"},
)
final_tecnico = MockFonte(
    conteudos={"poderT": b"conteudoDIFERENTE"},
    spls={("poderT", "spl"): b"splT"},
)
# Precisa que numeros(orig, "poderT")[0][1] seja truthy e mesmos_numeros True
# Como não tenho a implementação real de numeros/mesmos_numeros, testo o caminho que cai no else
# 5. Tab vazio -> "sumiu"
assert comparar_poder(orig, ("tipo1", "poder1"), [1], final, {}) == ("sumiu", "", [])

# 6. kf[0] != k[0] -> pula, vistos vazio -> "sumiu"
assert comparar_poder(orig, ("tipoX", "poder1"), [1], final, {("tipoY", "poder1"): [1]}) == ("sumiu", "", [])

# 7. parecidos >= 0.5 entra em vistos, retorna o max
# parecidos retorna len(x&y)/len(x|y); com conteudos iguais da 1.0
# Mas se ca==cb já pegou no if anterior. Precisa ca!=cb mas parecidos>=0.5
orig_sim = MockFonte(conteudos={"poderS": b"abc"}, spls={})
final_sim = MockFonte(conteudos={"poderS": b"abd"}, spls={})  # parecidos alto
# parecidos({b'abc'}, {b'abd'}) -> folhas extrai repr dos primeiros 4 bytes
# b'abc'[:4] = b'abc', repr = "b'abc'"; b'abd'[:4] = b'abd', repr = "b'abd'"
# intersecao vazia, uniao 2 -> 0.0. Precisa overlap.
# Vamos usar conteudos que geram folhas iguais
orig_sim2 = MockFonte(conteudos={"poderS": b"aaaa"}, spls={})
final_sim2 = MockFonte(conteudos={"poderS": b"aaaa"}, spls={})  # ca==cb -> "igual"
# Para testar o else: ca!=cb mas parecidos>=0.5
# folhas pega repr(x[:4]) de cada item em c[0] e c[1][2]
# Se ca = b"aaaa", cb = b"aaaab" -> folhas iguais? x[:4] = b"aaaa" para ambos
orig_sim3 = MockFonte(conteudos={"poderS": b"aaaa"}, spls={})
final_sim3 = MockFonte(conteudos={"poderS": b"aaaab"}, spls={})
# parecidos: x={repr(b'aaaa')}, y={repr(b'aaaa')} -> 1.0
# kf[1] == k[1] -> +0.5 = 1.5 >= 0.5 -> entra em vistos
assert comparar_poder(orig_sim3, ("tipo1", "poderS"), [1], final_sim3, {("tipo1", "poderS"): [1]}) == ("difere", "poderS", [1])

# 8. parecidos < 0.5 não entra em vistos, se for o único -> "sumiu"
# kf[1] != k[1] para não ter o +0.5; parecidos = 0.0
orig_sim4 = MockFonte(conteudos={"poderS": b"aaaa"}, spls={})
final_sim4 = MockFonte(conteudos={"poderX": b"bbbb"}, spls={})
assert comparar_poder(orig_sim4, ("tipo1", "poderS"), [1], final_sim4, {("tipo1", "poderX"): [1]}) == ("sumiu", "", [])

# 9. Múltiplos candidatos, pega o max
# vistos = [(2.0, "nivel", "p1", [1,2]), (1.5, "difere", "p2", [1])] -> max é 2.0
orig_multi = MockFonte(conteudos={"p1": b"aaa", "p2": b"bbb"}, spls={})
final_multi = MockFonte(conteudos={"p1": b"aaa", "p2": b"bbbc"}, spls={})
# p1: ca==cb, nf=[1,2] vs niveis=[1] -> vistos (2.0, "nivel", "p1", [1,2])
# p2: ca!=cb, parecidos(b"bbb", b"bbbc") -> folhas: b"bbb"[:4]=b"bbb", b"bbbc"[:4]=b"bbbc" -> 0.0
#   mas kf[1]==k[1] -> +0.5 = 0.5 >= 0.5 -> vistos (0.5, "difere", "p2", [1])
# max é 2.0 -> ("nivel", "p1", [1,2])
assert comparar_poder(orig_multi, ("tipo1", "p1"), [1], final_multi, {("tipo1", "p1"): [1, 2], ("tipo1", "p2"): [1]}) == ("nivel", "p1", [1, 2])

# 10. teto filtra níveis
# nf = [n for n in nf if n <= teto]; teto default 40
# Se nf tem [50, 60] e teto=40 -> nf=[] -> nf != niveis (se niveis nao vazio)
# Mas ca==cb e nf==[] -> vistos (2.0, "nivel", kf[1], [])
assert comparar_poder(orig, ("tipo1", "poder1"), [1], final, {("tipo1", "poder1"): [50, 60]}, teto=40) == ("nivel", "poder1", [])

# 11. mesmos_numeros True mas numeros(orig)[0][1] vazio (falsy) -> cai no else
# Não consigo testar sem mockar numeros/mesmos_numeros, mas o caminho existe no código

# 12. k[1] não existe em orig.conteudo -> ca = b""; final tem -> ca!=cb
orig_vazio = MockFonte(conteudos={}, spls={})
final_vazio = MockFonte(conteudos={"poderX": b"abc"}, spls={})
# ca=b"", cb=b"abc" -> parecidos: folhas de b"" vs b"abc"
# folhas(b"") -> set() (c[0] é b"", len 0? isinstance tuple len 2? não, é bytes)
# parecidos retorna float(a==b) -> float(False) = 0.0
# 0.0 < 0.5 -> não entra em vistos -> "sumiu"
assert comparar_poder(orig_vazio, ("tipo1", "inexistente"), [1], final_vazio, {("tipo1", "poderX"): [1]}) == ("sumiu", "", [])

# 13. kf[1] não existe em final.conteudo -> cb = b""
# kf[1] != k[1] para não ter o +0.5; parecidos = 0.0
orig_existe = MockFonte(conteudos={"poder1": b"abc"}, spls={})
final_nao = MockFonte(conteudos={}, spls={})
assert comparar_poder(orig_existe, ("tipoX", "poder1"), [1], final_nao, {("tipo1", "poder1"): [1]}) == ("sumiu", "", [])

# 14. Lista de níveis vazia em nf depois do filtro teto
# nf = [] -> nf != niveis (se niveis não vazio) -> vistos
assert comparar_poder(orig, ("tipo1", "poder1"), [1], final, {("tipo1", "poder1"): []}) == ("nivel", "poder1", [])

# 15. niveis vazio e nf vazio -> nf == niveis -> "igual" (se ca==cb)
assert comparar_poder(orig, ("tipo1", "poder1"), [], final, {("tipo1", "poder1"): []}) == ("igual", "poder1", [])

print("CERTO")
