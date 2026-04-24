# 06. Calculadora de Frete

valor_compra = float(input("Digite o valor da compra: ").replace(",", "."))
regiao = int(input("Digite a região (1-Sul, 2-Norte, 3-Oeste): "))

match regiao:
    case 1:
        limite = 100
    case 2:
        limite = 250
    case 3:
        print("Paga frete de R$ 50,00")
        exit()
    case _:
        print("Região inválida")
        exit()

if valor_compra > limite:
    print("Frete Grátis")
else:
    print("Paga Frete")