from pathlib import Path
from decimal import Decimal
import pyodbc

from conexao_banco import conectar_banco
from leitor_unificado import ler_documento
import csv
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
PASTA_XML = BASE_DIR / "dados" / "xml"


def importar_documento(conexao, arquivo):

    dados = ler_documento(arquivo)

    cursor = conexao.cursor()

    try:

        # Verificar se o arquivo ja foi importado
        cursor.execute(
            """
            SELECT IdDocumento
            FROM dbo.DocumentosFiscais
            WHERE NomeArquivo = ?
            """,
            arquivo.name
        )

        existente = cursor.fetchone()

        if existente:
            print(f"IGNORADO: {arquivo.name} ja cadastrado.")
            return False

        # Inserir documento
        cursor.execute(
            """
            INSERT INTO dbo.DocumentosFiscais
            (
                NomeArquivo,
                TipoDocumento,
                Numero,
                Serie,
                Emitente,
                Destinatario,
                ValorTotal
            )
            OUTPUT INSERTED.IdDocumento
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            arquivo.name,
            dados["tipo"],
            dados["numero"],
            dados["serie"],
            dados["emitente"],
            dados["destinatario"],
            str(dados["valor_total"])
        )

        id_documento = cursor.fetchone()[0]

        # Inserir produtos
        for produto in dados["produtos"]:

            cursor.execute(
                """
                INSERT INTO dbo.ProdutosFiscais
                (
                    IdDocumento,
                    CodigoProduto,
                    Descricao,
                    Quantidade,
                    ValorUnitario,
                    ValorTotal
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                id_documento,
                produto["codigo"],
                produto["descricao"],
                str(produto["quantidade"]),
                str(produto["valor_unitario"]),
                str(produto["valor_total"])
            )

        # Confirmar documento e produtos juntos
        conexao.commit()

        print(
            f"IMPORTADO: {arquivo.name} | "
            f"Documento ID: {id_documento} | "
            f"Produtos: {len(dados['produtos'])}"
        )

        return True

    except Exception:
        conexao.rollback()
        raise

    finally:
        cursor.close()

# ==========================================
# REGISTRAR HISTORICO DE IMPORTACAO
# ==========================================

def registrar_historico(nome_arquivo, status, mensagem):

    pasta_logs = BASE_DIR / "logs"

    pasta_logs.mkdir(
        parents=True,
        exist_ok=True
    )

    caminho_log = pasta_logs / "historico_importacoes.csv"

    arquivo_existe = (
        caminho_log.exists()
        and caminho_log.stat().st_size > 0
    )

    with open(
        caminho_log,
        mode="a",
        newline="",
        encoding="utf-8"
    ) as arquivo:

        escritor = csv.writer(
            arquivo,
            delimiter=";"
        )

        if not arquivo_existe:

            escritor.writerow([
                "DataHora",
                "Arquivo",
                "Status",
                "Mensagem"
            ])

        escritor.writerow([
            datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            nome_arquivo,
            status,
            mensagem
        ])

def executar_importacao():

    arquivos = sorted(PASTA_XML.glob("*.xml"))

    if not arquivos:
        print("Nenhum arquivo XML encontrado.")
        return

    conexao = conectar_banco()
    conexao.autocommit = False

    importados = 0
    ignorados = 0
    erros = 0

    try:

        print("=" * 50)
        print("IMPORTACAO XML PARA SQL SERVER")
        print("=" * 50)

        for arquivo in arquivos:

            try:

                resultado = importar_documento(
                    conexao,
                    arquivo
                )

                if resultado:

                    importados += 1

                    registrar_historico(
                        arquivo.name,
                        "IMPORTADO",
                        "Documento importado com sucesso."
                    )

                else:

                    ignorados += 1

                    registrar_historico(
                        arquivo.name,
                        "IGNORADO",
                        "Documento ja cadastrado no banco."
                    )

            except Exception as erro:

                erros += 1

                print(
                    f"ERRO: {arquivo.name} | {erro}"
                )

                registrar_historico(
                    arquivo.name,
                    "ERRO",
                    str(erro)
                )

        print("\nRESUMO DA IMPORTACAO")

        print(f"Importados: {importados}")
        print(f"Ignorados: {ignorados}")
        print(f"Erros: {erros}")

    finally:
        conexao.close()


if __name__ == "__main__":
    executar_importacao()

# ==========================================
# REGISTRAR HISTORICO DE IMPORTACAO
# ==========================================

def registrar_historico(nome_arquivo, status, mensagem):

    pasta_logs = BASE_DIR / "logs"

    pasta_logs.mkdir(
        parents=True,
        exist_ok=True
    )

    caminho_log = pasta_logs / "historico_importacoes.csv"

    arquivo_existe = caminho_log.exists()

    with open(
        caminho_log,
        mode="a",
        newline="",
        encoding="utf-8-sig" if not arquivo_existe else "utf-8"
    ) as arquivo:

        escritor = csv.writer(
            arquivo,
            delimiter=";"
        )

        if not arquivo_existe:

            escritor.writerow([
                "DataHora",
                "Arquivo",
                "Status",
                "Mensagem"
            ])

        escritor.writerow([
            datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            nome_arquivo,
            status,
            mensagem
        ])
