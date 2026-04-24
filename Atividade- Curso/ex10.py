# 10. Verificador de Acesso Multi-Nível

c_fisica = input("A chave foi inserida? (s/n): ").strip().lower()
biometria = input("A biometria foi confirmada? (s/n): ").strip().lower()

if c_fisica not in ['s', 'n'] or biometria not in ['s', 'n']:
    print("Entrada inválida")
else:
    senha_mestre = input("Senha mestre: ").strip()

    if not senha_mestre.isdigit():
        print("Entrada inválida")
    else:
        senha_mestre = int(senha_mestre)

        chave_ok = (c_fisica == 's' and biometria == 's')
        senha_ok = (senha_mestre == 9999)

        if senha_ok:
            print("ACESSO DE EMERGÊNCIA: protocolo de segurança ativado")
        elif chave_ok:
            print("ACESSO PADRÃO, bem-vindo Diretor")
        else:
            print("Acesso negado. Credenciais inválidas")
