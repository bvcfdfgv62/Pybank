# 13. Detector de Pico de Pressão

dado = input("Digite o dado do sensor: ").strip()

e_vazio = (dado == "")
e_numero = dado.replace(".", "", 1).isdigit()

valor = float((dado * e_numero) or "0")

e_perigo = valor > 100

status = (
    e_vazio * "ERRO DE SENSOR" or
    (not e_numero) * "ERRO DE SENSOR" or
    e_perigo * "PERIGO" or
    "OK"
)

print(f"Status do Sistema: {status}")