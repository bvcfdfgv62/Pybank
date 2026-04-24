# 12. Mensagem de Boas-vindas

nome = input("Digite o nome: ").strip()

e_admin = nome.lower() == "admin"
e_vazio = nome == ""
e_mulher = nome.lower().endswith("a")

display = ("ACESSO RESTRITO" * e_admin) or ("Visitante" * e_vazio) or nome


saudacao = ("bem-vinda" * e_mulher) or ("bem-vindo")

print(f"Olá, {display}. Seja {saudacao}!")