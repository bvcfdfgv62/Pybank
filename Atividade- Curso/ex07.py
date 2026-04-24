# 07. Tentativas de login

login_ativo = False

print("Iniciando verificação de login...")

try:
    if login_ativo and (10 / 0):
        print("Acesso liberado")
    else:
        print("Acesso negado (login inativo)")
except ZeroDivisionError:
    print("Erro: divisão por zero ocorreu")

print("\nExplicação:")
print("O operador 'and' faz curto-circuito.")
print("Como login_ativo é False, a expressão (10 / 0) NÃO é executada.")
print("Por isso, o programa não gera erro.")
