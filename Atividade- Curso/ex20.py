# 20. Verificador de Conteúdo em String

email = input("Digite o e-mail: ").strip()

tem_arroba = "@" in email
apenas_um = email.count("@") == 1
antes_arroba = email.find("@") > 0
depois_arroba = email.find("@") < len(email) - 1

valido = tem_arroba and apenas_um and antes_arroba and depois_arroba

print(f"O e-mail enviado é válido? {valido}")