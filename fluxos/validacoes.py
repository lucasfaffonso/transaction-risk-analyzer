"""Validação e normalização de dados de entrada."""
import math
from .configuracao import (
    MAX_EMAIL_LOGIN,
    MAX_SENHA_LOGIN,
    MAX_PEDIDO_ID,
    MAX_NOME_COMPRADOR,
    MAX_DOCUMENTO_COMPRADOR,
    MAX_EMAIL_COMPRADOR,
    MAX_ID_BANCO,
)


def extrair_credenciais_login(dados):
    if not isinstance(dados, dict):
        return None

    email = dados.get("email")
    senha = dados.get("senha")

    if (
        not isinstance(email, str)
        or not isinstance(senha, str)
        or len(email) > MAX_EMAIL_LOGIN
        or len(senha) > MAX_SENHA_LOGIN
    ):
        return None

    return (
        email.strip().lower(),
        senha,
    )


def validar_payload_transacao(dados):
    if not isinstance(dados, dict):
        return None, {
            "sucesso": False,
            "campo": "body",
            "mensagem": "O corpo da requisição deve ser um objeto JSON.",
        }

    pedido_id = dados.get("pedido_id", "")

    if pedido_id is None:
        pedido_id = ""

    if isinstance(pedido_id, bool) or not isinstance(
        pedido_id,
        (str, int),
    ):
        return None, {
            "sucesso": False,
            "campo": "pedido_id",
            "mensagem": "O ID da transação deve ser texto.",
        }

    pedido_id = str(pedido_id).strip()

    if not pedido_id:
        return None, {
            "sucesso": False,
            "campo": "pedido_id",
            "mensagem": "Informe o ID da transação.",
        }

    if len(pedido_id) > MAX_PEDIDO_ID:
        return None, {
            "sucesso": False,
            "campo": "pedido_id",
            "mensagem": (
                f"O ID da transação deve ter no máximo " f"{MAX_PEDIDO_ID} caracteres."
            ),
        }

    limites_texto = {
        "comprador_nome": MAX_NOME_COMPRADOR,
        "comprador_tipo_pessoa": 2,
        "comprador_documento": MAX_DOCUMENTO_COMPRADOR,
        "comprador_email": MAX_EMAIL_COMPRADOR,
        "forma_pagamento": 10,
    }

    payload = {
        "pedido_id": pedido_id,
    }

    for campo, limite in limites_texto.items():
        valor = dados.get(campo, "")

        if valor is None:
            valor = ""

        if not isinstance(valor, str):
            return None, {
                "sucesso": False,
                "campo": campo,
                "mensagem": "Este campo deve ser texto.",
            }

        if len(valor) > limite:
            return None, {
                "sucesso": False,
                "campo": campo,
                "mensagem": (f"Este campo deve ter no máximo " f"{limite} caracteres."),
            }

        payload[campo] = valor.strip()

    payload["comprador_tipo_pessoa"] = payload["comprador_tipo_pessoa"].upper()

    payload["comprador_documento"] = (
        payload["comprador_documento"]
        .replace(".", "")
        .replace("-", "")
        .replace("/", "")
    )

    payload["comprador_email"] = payload["comprador_email"].lower()

    payload["forma_pagamento"] = payload["forma_pagamento"].upper()

    valor_bruto = dados.get("valor")

    if isinstance(valor_bruto, bool) or not isinstance(
        valor_bruto,
        (int, float, str),
    ):
        return None, {
            "sucesso": False,
            "campo": "transacao_valor",
            "mensagem": "Informe um valor numérico válido.",
        }

    try:
        valor = float(valor_bruto)

    except (
        OverflowError,
        TypeError,
        ValueError,
    ):
        return None, {
            "sucesso": False,
            "campo": "transacao_valor",
            "mensagem": "Informe um valor numérico válido.",
        }

    if not math.isfinite(valor):
        return None, {
            "sucesso": False,
            "campo": "transacao_valor",
            "mensagem": "O valor deve ser um número finito.",
        }

    valor = round(
        valor,
        2,
    )

    if valor <= 0:
        return None, {
            "sucesso": False,
            "campo": "transacao_valor",
            "mensagem": "O valor deve ser maior que zero.",
        }

    payload["valor"] = valor

    return payload, None


def validar_campos_texto_payload(
    dados,
    limites,
):
    if not isinstance(dados, dict):
        return False, None

    for campo, limite in limites.items():
        valor = dados.get(campo)

        if valor is not None and (not isinstance(valor, str) or len(valor) > limite):
            return False, campo

    return True, None


def extrair_id_positivo_payload(
    dados,
    campo,
):
    if not isinstance(dados, dict):
        return None

    valor = dados.get(campo)

    if isinstance(valor, bool):
        return None

    if isinstance(valor, int):
        identificador = valor

    elif (
        isinstance(valor, str)
        and valor
        and len(valor) <= 19
        and valor.isascii()
        and valor.isdecimal()
    ):
        identificador = int(valor)

    else:
        return None

    if 0 < identificador <= MAX_ID_BANCO:
        return identificador

    return None


def validar_email(email):
    if not isinstance(email, str):
        return (
            False,
            "E-mail inválido.",
        )

    email = email.strip().lower()

    partes = email.split("@")

    if len(partes) != 2:
        return (
            False,
            "E-mail inválido.",
        )

    usuario, dominio = partes

    if usuario == "" or dominio == "":
        return (
            False,
            "E-mail inválido.",
        )

    if "." not in dominio or dominio.startswith(".") or dominio.endswith("."):
        return (
            False,
            "E-mail inválido.",
        )

    return (
        True,
        email,
    )


def validar_documento(
    documento,
    tipo_pessoa,
):
    if not isinstance(documento, str):
        return (
            False,
            "Documento inválido.",
        )

    if not isinstance(tipo_pessoa, str):
        return (
            False,
            "Tipo de pessoa inválido.",
        )

    documento = documento.strip().replace(".", "").replace("-", "").replace("/", "")

    tipo_pessoa = tipo_pessoa.strip().upper()

    if tipo_pessoa not in [
        "PF",
        "PJ",
    ]:
        return (
            False,
            "Tipo de pessoa inválido.",
        )

    if not documento.isdigit():
        return (
            False,
            "Documento deve conter apenas números.",
        )

    if tipo_pessoa == "PF" and len(documento) != 11:
        return (
            False,
            "CPF precisa ter 11 dígitos.",
        )

    if tipo_pessoa == "PJ" and len(documento) != 14:
        return (
            False,
            "CNPJ precisa ter 14 dígitos.",
        )

    return (
        True,
        documento,
    )


def validar_telefone(telefone):
    if not isinstance(telefone, str):
        return (
            False,
            "Telefone inválido.",
        )

    telefone = (
        telefone.strip()
        .replace("(", "")
        .replace(")", "")
        .replace("-", "")
        .replace(" ", "")
    )

    if not telefone.isdigit():
        return (
            False,
            "Telefone deve conter apenas números.",
        )

    if len(telefone) not in [
        10,
        11,
    ]:
        return (
            False,
            "Telefone deve ter 10 ou 11 dígitos.",
        )

    return (
        True,
        telefone,
    )
