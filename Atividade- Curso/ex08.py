# 08. Triângulo Lógico

a = float(input("Lado A: "))
b = float(input("Lado B: "))
c = float(input("Lado C: "))

if (a + b > c) and (a + c > b) and (b + c > a):
    
    if a == b == c:
        if a > 10:
            print("Triângulo Equilátero com lado maior que 10!")
        else:
            print("Triângulo Equilátero comum")
    
    elif a != b and a != c and b != c:
        soma = a + b + c
        if soma % 5 == 0:
            print(f"Triângulo Escaleno com soma {soma} múltipla de 5!")
        else:
            print("Triângulo Escaleno comum")
    
    else:
        print("Triângulo Isósceles")

else:
    print("Triângulo impossível")
