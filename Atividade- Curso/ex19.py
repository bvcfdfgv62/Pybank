# 19. Simulador de Login Simples
u_dig = input("Usuário: ").strip()
s_dig = input("Senha: ").strip()

login_ok = (u_dig == "root") and (s_dig == "1234")
print(f"Sucesso: {login_ok}")
