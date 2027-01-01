from funcao import tabelas

# caso comum: tabela simples com título, cabeçalho e duas linhas
assert tabelas("{|\n|+ Titulo\n|-\n! A !! B\n|-\n| 1 || 2\n|-\n| 3 || 4\n|}") == [("Titulo", [["A", "B"], ["1", "2"], ["3", "4"]])]

# texto vazio
assert tabelas("") == []

# texto sem tabela
assert tabelas("apenas texto") == []

# tabela sem título
assert tabelas("{|\n|-\n! X !! Y\n|-\n| a || b\n|}") == [("", [["X", "Y"], ["a", "b"]])]

# tabela com uma única célula
assert tabelas("{|\n|-\n| apenas\n|}") == [("", [["apenas"]])]

# célula com quebra de linha (linha continua no último item)
assert tabelas("{|\n|-\n| linha1\ncontinua\n|}") == [("", [["linha1 continua"]])]

# células separadas por || e !!
assert tabelas("{|\n|-\n! H1 !! H2\n|-\n| c1 || c2\n|}") == [("", [["H1", "H2"], ["c1", "c2"]])]

# limpa remove markup wiki e html
assert tabelas("{|\n|-\n| [[link|texto]]\n|}") == [("", [["texto"]])]

# limpa remove {{br}} e <br>
assert tabelas("{|\n|-\n| a{{br}}b\n|}") == [("", [["a b"]])]

# limpa remove tags html e aspas
assert tabelas("{|\n|-\n| <b>negrito</b> ''italico''\n|}") == [("", [["negrito italico"]])]

# limpa normaliza travessões e espaços
assert tabelas("{|\n|-\n| a\u2013b\u2014c\u2212d\n|}") == [("", [["a-b-c-d"]])]

# múltiplas tabelas no mesmo texto
assert tabelas("{|\n|-\n| t1\n|}\ntexto\n{|\n|-\n| t2\n|}") == [("", [["t1"]]), ("", [["t2"]])]

# tabela com célula vazia
assert tabelas("{|\n|-\n| || vazio\n|}") == [("", [["", "vazio"]])]

# título com markup
assert tabelas("{|\n|+ [[Titulo|T]]\n|-\n| x\n|}") == [("T", [["x"]])]

# linha |- sem células antes não cria linha vazia
assert tabelas("{|\n|-\n|-\n| a\n|}") == [("", [["a"]])]

print("CERTO")
