# 01. Gestão de Estoque Crítico

categoria = input("Digite a categoria do produto: ").strip().lower()
quantidade = int(input("Digite a quantidade em estoque: "))

if categoria == "acessórios":
    limite = 15
elif categoria == "periférico":
    limite = 25
else:
    limite = 10

if quantidade < limite:
    print(f"REPOSIÇÃO SOLICITADA")
else:
    print(f"ESTOQUE INTEGRAL")
