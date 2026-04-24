# 15. Alternador de Status

ativo = True
print(f"Início: {ativo} (Identidade: {ativo is True})")

ativo = ativo ^ True

print(f"Fim: {ativo} (Identidade: {ativo is True})")
