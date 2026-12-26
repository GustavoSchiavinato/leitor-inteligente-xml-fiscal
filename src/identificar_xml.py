from pathlib import Path
import xml.etree.ElementTree as ET


BASE_DIR = Path(__file__).resolve().parent.parent
PASTA_XML = BASE_DIR / "dados" / "xml"

NAMESPACE_NFE = "http://www.portalfiscal.inf.br/nfe"


def identificar_tipo_xml(caminho):

    arvore = ET.parse(caminho)
    raiz = arvore.getroot()

    if raiz.tag == "documentoFiscalTeste":
        return "XML ficticio simplificado"

    if raiz.tag == f"{{{NAMESPACE_NFE}}}NFe":
        return "Estrutura semelhante a NF-e"

    if raiz.tag == f"{{{NAMESPACE_NFE}}}nfeProc":
        return "Estrutura semelhante a NF-e processada"

    return "Formato nao reconhecido"


def executar():

    arquivos = sorted(PASTA_XML.glob("*.xml"))

    print("=" * 50)
    print("IDENTIFICADOR DE XML FISCAL")
    print("=" * 50)

    if not arquivos:
        print("Nenhum XML encontrado.")
        return

    for arquivo in arquivos:

        try:
            tipo = identificar_tipo_xml(arquivo)

            print(f"\nArquivo: {arquivo.name}")
            print(f"Tipo identificado: {tipo}")

        except (ET.ParseError, OSError) as erro:
            print(f"\nErro ao ler {arquivo.name}: {erro}")


if __name__ == "__main__":
    executar()
