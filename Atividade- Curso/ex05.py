# 05. Validador de Identidade

user1 = input("Digite o primeiro valor: ").strip()
user2 = input("Digite o segundo valor: ").strip()

if user1 == user2:
    print("Mesmo Valor")
else:
    print("Valores Diferentes")

if user1 is not user2:
    print("Objetos Diferentes no Heap")
