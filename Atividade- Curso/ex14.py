# 14. Multiplicador Seletivo

numero = int(input("Digite um número inteiro: "))

condicao = (numero % 3 == 0 or numero % 5 == 0 or numero % 7 == 0) and (numero < 100)

resultado = (numero * 10) * condicao + numero * (not condicao)

print(f"Resultado final: {resultado}")