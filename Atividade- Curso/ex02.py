# 02. Fintech
from decimal import Decimal

d1 = Decimal("0.1")
d2 = Decimal("0.1")
d3 = Decimal("0.1")

soma = d1 + d2 + d3

if soma == Decimal("0.3"):
    print("Bônus Ativado")
else:
    print(f"Erro de cálculo, soma deu {soma}")

print(f"Soma correta: {soma == Decimal('0.3')}")
