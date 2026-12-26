from decimal import Decimal


# ==========================================
# ANALISADOR DE DOCUMENTOS
# ==========================================

def analisar_documento(dados):

    alertas = []

    produtos = dados.get("produtos", [])

    valor_documento = dados.get(
        "valor_total",
        Decimal("0.00")
    )

    # ======================================
    # VERIFICAR CAMPOS PRINCIPAIS
    # ======================================

    campos = [
        "numero",
        "serie",
        "emitente",
        "destinatario"
    ]

    for campo in campos:

        if not dados.get(campo):

            alertas.append(
                f"Campo ausente: {campo}"
            )

    # ======================================
    # VERIFICAR PRODUTOS
    # ======================================

    if not produtos:

        alertas.append(
            "Documento sem produtos."
        )

    soma_produtos = Decimal("0.00")

    for produto in produtos:

        codigo = produto.get(
            "codigo",
            "SEM CODIGO"
        )

        quantidade = produto.get(
            "quantidade",
            Decimal("0")
        )

        valor_unitario = produto.get(
            "valor_unitario",
            Decimal("0")
        )

        valor_total = produto.get(
            "valor_total",
            Decimal("0")
        )

        # Verificar quantidade
        if quantidade <= 0:

            alertas.append(
                f"Produto {codigo}: quantidade invalida."
            )

        # Verificar valor unitario
        if valor_unitario < 0:

            alertas.append(
                f"Produto {codigo}: valor unitario negativo."
            )

        # Verificar valor total
        if valor_total < 0:

            alertas.append(
                f"Produto {codigo}: valor total negativo."
            )

        # Conferir calculo do produto
        valor_calculado = (
            quantidade * valor_unitario
        )

        if abs(valor_calculado - valor_total) > Decimal("0.01"):

            alertas.append(
                f"Produto {codigo}: divergencia no calculo."
            )

        soma_produtos += valor_total

    # ======================================
    # CONFERIR TOTAL DO DOCUMENTO
    # ======================================

    if abs(soma_produtos - valor_documento) > Decimal("0.01"):

        alertas.append(
            "Divergencia entre soma dos produtos "
            "e valor do documento."
        )

    # ======================================
    # DEFINIR STATUS
    # ======================================

    quantidade_alertas = len(alertas)

    if quantidade_alertas > 0:

        status = "ATENCAO"

    else:

        status = "SEM ALERTAS"

    # ======================================
    # CLASSIFICACAO AUTOMATICA DE RISCO
    # ======================================

    if quantidade_alertas == 0:

        risco = "BAIXO"

    elif quantidade_alertas <= 2:

        risco = "MEDIO"

    else:

        risco = "ALTO"

    # ======================================
    # RESULTADO FINAL
    # ======================================

    return {
        "status": status,
        "quantidade_alertas": quantidade_alertas,
        "risco": risco,
        "alertas": alertas
    }
