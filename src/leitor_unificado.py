from pathlib import Path
from decimal import Decimal, InvalidOperation
import xml.etree.ElementTree as ET


BASE_DIR = Path(__file__).resolve().parent.parent
PASTA_XML = BASE_DIR / "dados" / "xml"

NS_URI = "http://www.portalfiscal.inf.br/nfe"
NS = {"nfe": NS_URI}


# ==========================================
# FUNCOES AUXILIARES
# ==========================================

def texto(elemento, caminho, namespaces=None):

    valor = elemento.findtext(
        caminho,
        namespaces=namespaces
    )

    return valor.strip() if valor else ""


def numero_decimal(valor):

    numero = Decimal(valor)

    if not numero.is_finite():
        raise ValueError("Numero invalido.")

    return numero


def formatar_moeda(valor):

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# ==========================================
# XML SIMPLIFICADO
# ==========================================

def ler_simplificado(raiz):

    produtos = []

    for item in raiz.findall("produtos/produto"):

        produtos.append({
            "codigo": texto(item, "codigo"),
            "descricao": texto(item, "descricao"),
            "quantidade": numero_decimal(
                texto(item, "quantidade")
            ),
            "valor_unitario": numero_decimal(
                texto(item, "valorUnitario")
            ),
            "valor_total": numero_decimal(
                texto(item, "valorTotal")
            )
        })

    return {
        "tipo": "XML ficticio simplificado",
        "numero": texto(raiz, "numero"),
        "serie": texto(raiz, "serie"),
        "emitente": texto(raiz, "emitente/nome"),
        "destinatario": texto(raiz, "destinatario/nome"),
        "valor_total": numero_decimal(
            texto(raiz, "valorTotal")
        ),
        "produtos": produtos
    }


# ==========================================
# XML COM ESTRUTURA DE NF-e
# ==========================================

def ler_estrutura_nfe(raiz):

    if raiz.tag == f"{{{NS_URI}}}nfeProc":

        info = raiz.find(
            "nfe:NFe/nfe:infNFe",
            NS
        )

    else:

        info = raiz.find(
            "nfe:infNFe",
            NS
        )

    if info is None:
        raise ValueError(
            "Grupo infNFe nao encontrado."
        )

    produtos = []

    for item in info.findall("nfe:det", NS):

        produtos.append({
            "codigo": texto(
                item, "nfe:prod/nfe:cProd", NS
            ),
            "descricao": texto(
                item, "nfe:prod/nfe:xProd", NS
            ),
            "quantidade": numero_decimal(
                texto(item, "nfe:prod/nfe:qCom", NS)
            ),
            "valor_unitario": numero_decimal(
                texto(item, "nfe:prod/nfe:vUnCom", NS)
            ),
            "valor_total": numero_decimal(
                texto(item, "nfe:prod/nfe:vProd", NS)
            )
        })

    return {
        "tipo": "Estrutura semelhante a NF-e",
        "numero": texto(
            info, "nfe:ide/nfe:nNF", NS
        ),
        "serie": texto(
            info, "nfe:ide/nfe:serie", NS
        ),
        "emitente": texto(
            info, "nfe:emit/nfe:xNome", NS
        ),
        "destinatario": texto(
            info, "nfe:dest/nfe:xNome", NS
        ),
        "valor_total": numero_decimal(
            texto(
                info,
                "nfe:total/nfe:ICMSTot/nfe:vNF",
                NS
            )
        ),
        "produtos": produtos
    }


# ==========================================
# IDENTIFICACAO AUTOMATICA
# ==========================================

def ler_documento(caminho):

    arvore = ET.parse(caminho)
    raiz = arvore.getroot()

    if raiz.tag == "documentoFiscalTeste":
        return ler_simplificado(raiz)

    if raiz.tag in (
        f"{{{NS_URI}}}NFe",
        f"{{{NS_URI}}}nfeProc"
    ):
        return ler_estrutura_nfe(raiz)

    raise ValueError(
        "Tipo de XML nao suportado."
    )


# ==========================================
# EXIBICAO
# ==========================================

def mostrar_documento(dados):

    print("\n" + "=" * 50)
    print(dados["tipo"])
    print("=" * 50)

    print(f"Numero: {dados['numero']}")
    print(f"Serie: {dados['serie']}")
    print(f"Emitente: {dados['emitente']}")
    print(f"Destinatario: {dados['destinatario']}")

    print(
        f"Valor total: "
        f"{formatar_moeda(dados['valor_total'])}"
    )

    print("\nPRODUTOS")

    for produto in dados["produtos"]:

        print(
            f"\n{produto['codigo']} - "
            f"{produto['descricao']}"
        )

        print(
            f"Quantidade: {produto['quantidade']}"
        )

        print(
            f"Valor unitario: "
            f"{formatar_moeda(produto['valor_unitario'])}"
        )

        print(
            f"Valor total: "
            f"{formatar_moeda(produto['valor_total'])}"
        )

    soma = sum(
        (
            produto["valor_total"]
            for produto in dados["produtos"]
        ),
        Decimal("0.00")
    )

    print("\nRESUMO")

    print(
        f"Soma dos produtos: "
        f"{formatar_moeda(soma)}"
    )

    print(
        f"Valor do documento: "
        f"{formatar_moeda(dados['valor_total'])}"
    )

    diferenca = abs(
        soma - dados["valor_total"]
    )

    if diferenca <= Decimal("0.01"):
        print("Conferencia simplificada: valores correspondem.")
    else:
        print("Aviso: diferenca entre produtos e total.")


# ==========================================
# EXECUCAO
# ==========================================

if __name__ == "__main__":

    arquivos = sorted(
        PASTA_XML.glob("*.xml")
    )

    if not arquivos:
        print("Nenhum XML encontrado.")

    for arquivo in arquivos:

        try:

            print(f"\nArquivo: {arquivo.name}")

            dados = ler_documento(arquivo)

            mostrar_documento(dados)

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
