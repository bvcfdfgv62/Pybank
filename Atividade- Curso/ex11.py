# 11. Validador de Range Salarial

salario = float(input("Digite o salário: ").replace(",", "."))

salario_formatado = f"R$ {salario:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
print(f"Salário digitado: {salario_formatado}")

nao_e_5000 = abs(salario - 5000) > 0.0001

valido = (3000 <= salario <= 10000) and nao_e_5000

print(f"Está dentro do range permitido? {valido}")