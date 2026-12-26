from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation
import xml.etree.ElementTree as ET


# ==========================================
# CAMINHOS DO PROJETO
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

PASTA_XML = BASE_DIR / "dados" / "xml"


# ==========================================
# FORMATAR VALORES EM REAIS
# ==========================================

def formatar_moeda(valor):

    numero = Decimal(str(valor))

    if not numero.is_finite():
        raise ValueError("Valor monetario invalido.")

    return (
        f"R$ {numero:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# ==========================================
# OBTER CAMPO OBRIGATORIO
# ==========================================

def obter_campo(elemento, caminho):

    valor = elemento.findtext(caminho)

    if valor is None or not valor.strip():
        raise ValueError(
            f"Campo obrigatorio ausente: {caminho}"
        )

    return valor.strip()


# ==========================================
# LER XML
# ==========================================

def ler_xml(caminho):

    arvore = ET.parse(caminho)

    raiz = arvore.getroot()

    if raiz.tag != "documentoFiscalTeste":
        raise ValueError(
            "Formato XML ainda nao suportado."
        )

    # Informacoes do documento
    numero = obter_campo(raiz, "numero")

    serie = obter_campo(raiz, "serie")

    data_emissao = obter_campo(
        raiz,
        "dataEmissao"
    )

    emitente = obter_campo(
        raiz,
        "emitente/nome"
    )

    destinatario = obter_campo(
        raiz,
        "destinatario/nome"
    )

    valor_total = Decimal(
        obter_campo(raiz, "valorTotal")
    )

    if not valor_total.is_finite() or valor_total < 0:
        raise ValueError("Valor total do documento invalido.")

    data_formatada = datetime.strptime(
        data_emissao,
        "%Y-%m-%d"
    ).strftime("%d/%m/%Y")

    print("=" * 50)

    print("LEITOR INTELIGENTE DE XML FISCAL")

    print("=" * 50)

    print(f"\nArquivo: {Path(caminho).name}")

    print("\nDADOS DO DOCUMENTO")

    print(f"Numero: {numero}")

    print(f"Serie: {serie}")

    print(f"Data de emissao: {data_formatada}")

    print("\nPARTICIPANTES")

    print(f"Emitente: {emitente}")

    print(f"Destinatario: {destinatario}")

    # ======================================
    # LEITURA DOS PRODUTOS
    # ======================================

    produtos = raiz.findall(
        "produtos/produto"
    )

    print("\nPRODUTOS DO DOCUMENTO")

    if not produtos:
        raise ValueError(
            "Nenhum produto encontrado."
        )

    soma_produtos = Decimal("0.00")

    for indice, produto in enumerate(
        produtos,
        start=1
    ):

        codigo = obter_campo(
            produto,
            "codigo"
        )

        descricao = obter_campo(
            produto,
            "descricao"
        )

        quantidade = Decimal(
            obter_campo(produto, "quantidade")
        )

        valor_unitario = Decimal(
            obter_campo(produto, "valorUnitario")
        )

        valor_item = Decimal(
            obter_campo(produto, "valorTotal")
        )

        valores = (
            quantidade,
            valor_unitario,
            valor_item
        )

        if any(
            not valor.is_finite() or valor < 0
            for valor in valores
        ):
            raise ValueError(
                f"Valores invalidos no produto {codigo}."
            )

        if quantidade == 0:
            raise ValueError(
                f"Quantidade zerada no produto {codigo}."
            )

        soma_produtos += valor_item

        print(f"\nProduto {indice}")

        print(f"Codigo: {codigo}")

        print(f"Descricao: {descricao}")

        print(f"Quantidade: {quantidade}")

        print(
            f"Valor unitario: "
            f"{formatar_moeda(valor_unitario)}"
        )

        print(
            f"Valor total: "
            f"{formatar_moeda(valor_item)}"
        )

        valor_calculado = (
            quantidade * valor_unitario
        )

        if abs(valor_calculado - valor_item) > Decimal("0.01"):
            print(
                "ALERTA: Quantidade x valor unitario "
                "nao corresponde ao total do produto."
            )

    # ======================================
    # CONFERENCIA DOS TOTAIS
    # ======================================

    print("\n" + "=" * 50)

    print("RESUMO DO DOCUMENTO")

    print("=" * 50)

    print(
        f"Quantidade de produtos: {len(produtos)}"
    )

    print(
        f"Soma dos produtos: "
        f"{formatar_moeda(soma_produtos)}"
    )

    print(
        f"Valor informado no XML: "
        f"{formatar_moeda(valor_total)}"
    )

    if abs(soma_produtos - valor_total) <= Decimal("0.01"):

        print("\nCONFERENCIA: VALORES CORRESPONDEM")

    else:

        print("\nALERTA: DIVERGENCIA ENTRE OS VALORES")

    print("\nLeitura concluida com sucesso!")


# ==========================================
# EXECUCAO PRINCIPAL
# ==========================================

if __name__ == "__main__":

    arquivos = sorted(
        PASTA_XML.glob("*.xml")
    )

    if not arquivos:

        print(
            "Nenhum arquivo XML encontrado em dados/xml."
        )

    else:

        for arquivo in arquivos:

            try:

                ler_xml(arquivo)

            except (
                ET.ParseError,
                OSError,
                ValueError,
                InvalidOperation
            ) as erro:

                print(
                    f"Erro ao processar "
                    f"{arquivo.name}: {erro}"
                )
