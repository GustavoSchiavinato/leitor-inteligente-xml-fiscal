from pathlib import Path

from leitor_unificado import ler_documento
from analisador_fiscal import analisar_documento


BASE_DIR = Path(__file__).resolve().parent.parent

PASTA_XML = BASE_DIR / "dados" / "xml"


def executar():

    arquivos = sorted(
        PASTA_XML.glob("*.xml")
    )

    print("=" * 50)
    print("ANALISADOR INTELIGENTE DE XML FISCAL")
    print("=" * 50)

    for arquivo in arquivos:

        try:

            dados = ler_documento(arquivo)

            resultado = analisar_documento(dados)

            print(f"\nArquivo: {arquivo.name}")

            print(
                f"Status: {resultado['status']}"
            )

            print(
                f"Risco: {resultado['risco']}"
            )

            print(
                f"Alertas: {resultado['quantidade_alertas']}"
            )

            for alerta in resultado["alertas"]:

                print(f"- {alerta}")

        except Exception as erro:

            print(
                f"Erro ao analisar {arquivo.name}: {erro}"
            )


if __name__ == "__main__":
    executar()
