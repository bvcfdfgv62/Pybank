# 17. Cálculo de Imposto Express
valor = float(input("Valor da compra: ").replace(",", "."))

taxa = (valor > 500) * 0.15 or 0.05
total = valor * (1 + taxa)

print(f"Valor final: R$ {total:.2f}")
