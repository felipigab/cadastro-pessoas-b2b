import os
import logging
import requests
from dotenv import load_dotenv
from supabase import create_client


load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

ZAPI_INSTANCE_ID = os.getenv("ZAPI_INSTANCE_ID")
ZAPI_INSTANCE_TOKEN = os.getenv("ZAPI_INSTANCE_TOKEN")
ZAPI_CLIENT_TOKEN = os.getenv("ZAPI_CLIENT_TOKEN")


def validate_env():
    required_vars = {
        "SUPABASE_URL": SUPABASE_URL,
        "SUPABASE_KEY": SUPABASE_KEY,
        "ZAPI_INSTANCE_ID": ZAPI_INSTANCE_ID,
        "ZAPI_INSTANCE_TOKEN": ZAPI_INSTANCE_TOKEN,
        "ZAPI_CLIENT_TOKEN": ZAPI_CLIENT_TOKEN,
    }

    missing_vars = [name for name, value in required_vars.items() if not value]

    if missing_vars:
        raise EnvironmentError(
            f"Variáveis de ambiente ausentes: {', '.join(missing_vars)}"
        )


def get_supabase_client():
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def get_contacts(supabase, limit=3):
    response = (
        supabase
        .table("contatos")
        .select("nome_contato, telefone")
        .limit(limit)
        .execute()
    )

    return response.data


def send_message(phone, name):
    url = (
        f"https://api.z-api.io/instances/{ZAPI_INSTANCE_ID}"
        f"/token/{ZAPI_INSTANCE_TOKEN}/send-text"
    )

    message = f"Olá, {name} tudo bem com você?"

    payload = {
        "phone": phone,
        "message": message
    }

    headers = {
        "Content-Type": "application/json",
        "Client-Token": ZAPI_CLIENT_TOKEN
    }

    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=15
        )

        print("\n--- RESPOSTA DA Z-API ---")
        print("Contato:", name)
        print("Telefone:", phone)
        print("Status code:", response.status_code)
        print("Resposta:", response.text)
        print("-------------------------\n")

        response.raise_for_status()

        logging.info(f"Requisição enviada para {name} - {phone}")
        return response.json()

    except requests.exceptions.RequestException as error:
        logging.error(f"Erro ao enviar mensagem para {name} - {phone}")
        logging.error(error)
        return None


def main():
    validate_env()

    supabase = get_supabase_client()
    contacts = get_contacts(supabase)

    if not contacts:
        logging.warning("Nenhum contato encontrado no Supabase.")
        return

    logging.info(f"{len(contacts)} contato(s) encontrado(s).")

    for contact in contacts:
        name = contact.get("nome_contato")
        phone = contact.get("telefone")

        if not name or not phone:
            logging.warning(f"Contato inválido ignorado: {contact}")
            continue

        send_message(phone, name)


if __name__ == "__main__":
    main()