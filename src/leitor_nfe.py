from pathlib import Path
import xml.etree.ElementTree as ET


BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO = BASE_DIR / "dados" / "xml" / "nfe_exemplo.xml"


# Namespace da NF-e
NS = {
    "nfe": "http://www.portalfiscal.inf.br/nfe"
}


def obter_texto(elemento, caminho):

    valor = elemento.findtext(caminho, namespaces=NS)

    if valor is None:
        return "Nao informado"

    return valor.strip()


def ler_nfe():

    arvore = ET.parse(ARQUIVO)

    raiz = arvore.getroot()

    if raiz.tag != f"{{{NS['nfe']}}}NFe":
        raise ValueError("Raiz XML diferente de NFe.")

    info = raiz.find("nfe:infNFe", NS)

    if info is None:
        raise ValueError("Grupo infNFe nao encontrado.")

    numero = obter_texto(info, "nfe:ide/nfe:nNF")

    serie = obter_texto(info, "nfe:ide/nfe:serie")

    emitente = obter_texto(info, "nfe:emit/nfe:xNome")

    destinatario = obter_texto(info, "nfe:dest/nfe:xNome")

    valor_total = obter_texto(
        info,
        "nfe:total/nfe:ICMSTot/nfe:vNF"
    )

    print("=" * 50)
    print("LEITOR INTELIGENTE DE XML FISCAL")
    print("=" * 50)

    print("\nDADOS DA NF-e DE EXEMPLO")

    print(f"Numero: {numero}")
    print(f"Serie: {serie}")
    print(f"Emitente: {emitente}")
    print(f"Destinatario: {destinatario}")
    print(f"Valor total informado: R$ {valor_total}")

    produtos = info.findall("nfe:det", NS)

    print("\nPRODUTOS")

    for produto in produtos:

        codigo = obter_texto(
            produto,
            "nfe:prod/nfe:cProd"
        )

        descricao = obter_texto(
            produto,
            "nfe:prod/nfe:xProd"
        )

        quantidade = obter_texto(
            produto,
            "nfe:prod/nfe:qCom"
        )

        valor = obter_texto(
            produto,
            "nfe:prod/nfe:vProd"
        )

        print(f"\nCodigo: {codigo}")
        print(f"Descricao: {descricao}")
        print(f"Quantidade: {quantidade}")
        print(f"Valor: R$ {valor}")

    print("\nLeitura estrutural concluida!")


if __name__ == "__main__":

    try:
        ler_nfe()

    except (ET.ParseError, OSError, ValueError) as erro:
        print(f"Erro ao ler XML: {erro}")
