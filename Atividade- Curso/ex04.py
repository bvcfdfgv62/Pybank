# 04. Simulador de Investimento

from decimal import Decimal

valor_inicial = Decimal(input("Digite o valor inicial: ").replace(",", "."))
taxa_rendimento = Decimal(input("Digite a taxa (%): ").replace(",", "."))

rendimento = valor_inicial * (taxa_rendimento / Decimal("100"))

parte_inteira = int(rendimento.to_integral_value())

if parte_inteira % 2 == 0:
    taxa_custodia = Decimal("10.00")
else:
    taxa_custodia = Decimal("5.00")

lucro_liquido = rendimento - taxa_custodia

print(f"Lucro líquido final: R$ {lucro_liquido:.2f}")
