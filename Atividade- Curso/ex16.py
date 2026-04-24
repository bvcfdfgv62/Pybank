# 16. Filtro de Nome Proibido
nome = input("Digite o nome: ").strip()
proibido = "admin" in nome.lower().strip()

mensagem = proibido * "ACESSO NEGADO" or "BEM-VINDO"
print(f"{mensagem}")
