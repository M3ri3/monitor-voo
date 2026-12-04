import os
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import date, timedelta

# =====================================================================
# CONFIGURAÇÕES (Preencha com seu Gmail e a Senha de App de 16 letras.
# Antes de subir pro GitHub, apague seus dados daqui e use os Secrets!)
# =====================================================================
GMAIL_USUARIO = os.getenv("GMAIL_USUARIO") or "seu.email@gmail.com"
GMAIL_SENHA_APP = os.getenv("GMAIL_SENHA_APP") or "COLE_SUA_SENHA_DE_16_LETRAS_AQUI"

ORIGEM = "THE"         # Teresina
DESTINO = "RIO"        # Busca automática para Galeão (GIG) e Santos Dumont (SDU)
PRECO_IDEAL = 700.0    # Meta principal
PRECO_TETO = 850.0     # Margem de tolerância máxima
DATA_INICIO = date(2027, 1, 2)
DATA_FIM = date(2027, 1, 12)

# Deixe True só no 1º teste para receber um e-mail confirmando que funciona!
MODO_TESTE_EMAIL = False


def enviar_email(assunto, corpo_texto):
    senha_limpa = GMAIL_SENHA_APP.replace(" ", "")
    msg = MIMEMultipart()
    msg["From"] = GMAIL_USUARIO
    msg["To"] = GMAIL_USUARIO
    msg["Subject"] = assunto
    msg.attach(MIMEText(corpo_texto, "plain", "utf-8"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as servidor:
            servidor.login(GMAIL_USUARIO, senha_limpa)
            servidor.send_message(msg)
        print("✅ E-mail de alerta enviado com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao enviar e-mail: {e}")


def limpar_preco(preco_str):
    apenas_digitos = "".join(c for c in preco_str if c.isdigit() or c in ",.")
    if not apenas_digitos:
        return None
    if "," in apenas_digitos and "." in apenas_digitos:
        apenas_digitos = apenas_digitos.replace(".", "").replace(",", ".")
    elif "," in apenas_digitos:
        apenas_digitos = apenas_digitos.replace(",", ".")
    elif "." in apenas_digitos and len(apenas_digitos.split(".")[-1]) == 3:
        apenas_digitos = apenas_digitos.replace(".", "")
    try:
        return float(apenas_digitos)
    except ValueError:
        return None


def buscar_voos():
    if MODO_TESTE_EMAIL:
        enviar_email(
            "🤖 Teste OK: Monitor de Voos THE -> RIO",
            "Seu script Python está conectado ao Gmail e pronto para vigiar as passagens de 02/01 a 12/01!"
        )

    try:
        from fast_flights import FlightData, Passengers, get_flights
    except ImportError as erro:
        print(f"❌ Erro na biblioteca fast-flights: {erro}")
        print("Rode no terminal: pip install --upgrade --force-reinstall fast-flights")
        return

    dia_atual = DATA_INICIO
    achados = []

    while dia_atual <= DATA_FIM:
        data_str = dia_atual.strftime("%Y-%m-%d")
        print(f"Consultando Google Voos para {data_str}...")
        try:
            resultado = get_flights(
                flight_data=[
                    FlightData(date=data_str, from_airport=ORIGEM, to_airport=DESTINO)
                ],
                trip="one-way",
                seat="economy",
                passengers=Passengers(adults=1),
                fetch_mode="fallback",
            )

            for voo in resultado.flights:
                preco = limpar_preco(voo.price)
                if preco is not None and preco <= PRECO_TETO:
                    tag = "🔥 SUPER OFERTA" if preco <= PRECO_IDEAL else "✅ DENTRO DO TETO"
                    achados.append(
                        f"{tag}\n"
                        f"Data: {dia_atual.strftime('%d/%m/%Y')} ({voo.departure} -> {voo.arrival})\n"
                        f"Companhia: {voo.name} | {voo.stops} parada(s) | Duração: {voo.duration}\n"
                        f"Preço: R$ {preco:.2f}\n"
                        f"----------------------------------------"
                    )
        except Exception as e:
            print(f"Aviso ao consultar {data_str}: {e}")

        time.sleep(2)
        dia_atual += timedelta(days=1)

    if achados:
        assunto = f"🚨 PROMOÇÃO DE VOO THE -> RIO! ({len(achados)} opção(ões) encontrada(s))"
        corpo = (
            "Passagens encontradas dentro do seu orçamento (até R$ 850):\n\n"
            + "\n".join(achados[:10])
            + "\n\nAcesse google.com/travel/flights para emitir."
        )
        enviar_email(assunto, corpo)
    else:
        print("Nenhum voo encontrado abaixo de R$ 850 nesta varredura.")


if __name__ == "__main__":
    buscar_voos()