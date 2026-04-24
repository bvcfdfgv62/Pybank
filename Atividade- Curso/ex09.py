# 09. Menu de Operações Diversas

n1 = float(input("Número 1: "))
n2 = float(input("Número 2: "))
opcao = input("Opção (A, B, C): ").strip().upper()

if opcao == 'A':
    soma = n1 + n2
    if soma > 100:
        print("Valor Excedido")
    else:
        print(f"Soma: {soma}")

elif opcao == 'B':
    if n2 == 0:
        print("Erro: divisão por zero")
    else:
        res = n1 / n2
        if res % 1 == 0:
            print(f"Resultado {res} é inteiro")
        else:
            print(f"Resultado {res} é fracionado")

elif opcao == 'C':
    print(f"Multiplicação: {n1 * n2}")
    print(f"Potência: {n2 ** 4}")

else:
    print("Opção inválida")
