from funcao import frases

# Caso comum: dois comandos simples
assert frases('Global("X","GLOBAL",1) !Dead("y")') == ('global("x","global",1)', '!dead("y")')

# Texto vazio
assert frases("") == ()

# Apenas espaços
assert frases("   ") == ()

# Apenas comentário
assert frases("// comentario") == ()

# Comando com aspas e espaços dentro
assert frases('SetGlobal("My Var","GLOBAL",42)') == ('setglobal("my var","global",42)',)

# Comando aninhado: fundo=1 no ')' interno, fundo=0 no ')' externo
assert frases('ActionOverride("Player1",MoveToPoint([100,200]))') == ('actionoverride("player1",movetopoint([100,200]))',)

# Parêntese extra de fechamento vira comando separado
assert frases('Global("X","GLOBAL",1))') == ('global("x","global",1)', ')')

# Parêntese de abertura extra mantido no comando
assert frases('(Global("X","GLOBAL",1))') == ('(global("x","global",1))',)

# Múltiplos comandos com comentário no meio
assert frases('Global("A","G",1) // comentario\n!Dead("B")') == ('global("a","g",1)', '!dead("b")')

# Comando com parênteses vazios
assert frases('Empty()') == ('empty()',)

# Caixa alta vira baixa
assert frases('GLOBAL("X","G",1)') == ('global("x","g",1)',)

# Espaços entre comandos são ignorados
assert frases('Global("X","G",1)   !Dead("Y")') == ('global("x","g",1)', '!dead("y")')

# Comando incompleto (sem fechar parêntese) fica no atual e é adicionado no final
assert frases('Global("X","GLOBAL",1') == ('global("x","global",1',)

# Comentário após comando (fora de aspas) é removido
assert frases('Global("X","GLOBAL",1) // comentario') == ('global("x","global",1)',)


# Comando com número negativo
assert frases('SetGlobal("X","G",-5)') == ('setglobal("x","g",-5)',)

print("CERTO")
