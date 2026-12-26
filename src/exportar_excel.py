from pathlib import Path
import sys

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

PASTA_XML = BASE_DIR / "dados" / "xml"
PASTA_RELATORIOS = BASE_DIR / "relatorios"

# Permitir importar o leitor unificado
sys.path.insert(0, str(Path(__file__).resolve().parent))

from leitor_unificado import ler_documento


def exportar_excel():

    PASTA_RELATORIOS.mkdir(
        parents=True,
        exist_ok=True
    )

    documentos = []
    produtos = []

    arquivos = sorted(
        PASTA_XML.glob("*.xml")
    )

    for arquivo in arquivos:

        try:
            dados = ler_documento(arquivo)

        except Exception as erro:
            print(
                f"Erro ao processar {arquivo.name}: {erro}"
            )
            continue

        documentos.append({
            "Arquivo": arquivo.name,
            "Tipo": dados["tipo"],
            "Numero": dados["numero"],
            "Serie": dados["serie"],
            "Emitente": dados["emitente"],
            "Destinatario": dados["destinatario"],
            "Valor Total": float(dados["valor_total"])
        })

        for produto in dados["produtos"]:

            produtos.append({
                "Arquivo": arquivo.name,
                "Numero Documento": dados["numero"],
                "Codigo Produto": produto["codigo"],
                "Descricao": produto["descricao"],
                "Quantidade": float(
                    produto["quantidade"]
                ),
                "Valor Unitario": float(
                    produto["valor_unitario"]
                ),
                "Valor Total": float(
                    produto["valor_total"]
                )
            })

    if not documentos:
        print("Nenhum documento valido encontrado.")
        return

    df_documentos = pd.DataFrame(documentos)
    df_produtos = pd.DataFrame(produtos)

    caminho = (
        PASTA_RELATORIOS
        / "relatorio_xml_fiscal.xlsx"
    )

    with pd.ExcelWriter(
        caminho,
        engine="openpyxl"
    ) as writer:

        df_documentos.to_excel(
            writer,
            sheet_name="Documentos",
            index=False
        )

        df_produtos.to_excel(
            writer,
            sheet_name="Produtos",
            index=False
        )

    print("=" * 50)
    print("EXPORTACAO PARA EXCEL")
    print("=" * 50)

    print(
        f"Documentos exportados: "
        f"{len(df_documentos)}"
    )

    print(
        f"Produtos exportados: "
        f"{len(df_produtos)}"
    )

    print(f"\nArquivo salvo em:\n{caminho}")


if __name__ == "__main__":
    exportar_excel()
