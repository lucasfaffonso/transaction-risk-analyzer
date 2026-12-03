"""Regras determinísticas e pontuação de risco."""
from datetime import timedelta
import model


def contar_transacoes_recentes(
    contexto,
    documento,
    data_hora,
):
    inicio = data_hora - timedelta(minutes=contexto.JANELA_TENTATIVAS_MINUTOS)

    return model.contar_transacoes_recentes(
        documento,
        inicio,
        data_hora,
    )


def analisar_risco(
    contexto,
    documento,
    valor,
    data_hora,
):
    pontuacao = 0
    motivos = []

    if contexto.documento_na_lista_risco(documento):
        pontuacao += 50

        motivos.append(
            {
                "motivo": "Documento presente na lista de risco",
                "pontos": 50,
            }
        )

    if 0 <= data_hora.hour < 6:
        pontuacao += 20

        motivos.append(
            {
                "motivo": "Transação realizada em horário incomum",
                "pontos": 20,
            }
        )

    if valor >= contexto.VALOR_ALTO:
        pontuacao += 30

        motivos.append(
            {
                "motivo": "Valor elevado da transação",
                "pontos": 30,
            }
        )

    if (
        contexto.contar_transacoes_recentes(
            documento,
            data_hora,
        )
        >= contexto.LIMITE_TENTATIVAS - 1
    ):
        pontuacao += 40

        motivos.append(
            {
                "motivo": "Múltiplas tentativas em curto período",
                "pontos": 40,
            }
        )

    if pontuacao <= 29:
        nivel = "BAIXO"
        status = "APROVADA"

    elif pontuacao <= 59:
        nivel = "MÉDIO"
        status = "APROVADA COM ALERTA"

    elif pontuacao <= 89:
        nivel = "ALTO"
        status = "EM ANÁLISE"

    else:
        nivel = "CRÍTICO"
        status = "BLOQUEADA"

    return (
        pontuacao,
        nivel,
        status,
        motivos,
    )
