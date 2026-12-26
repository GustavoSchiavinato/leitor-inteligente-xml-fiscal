import os
import pyodbc


# ==========================================
# CONFIGURACOES DO SQL SERVER
# ==========================================

SERVIDOR = os.getenv(
    "SQL_SERVER",
    r".\SQLEXPRESS"
)

BANCO = os.getenv(
    "SQL_DATABASE",
    "DB_XML_Fiscal_IA"
)


# ==========================================
# CONEXAO COM O BANCO
# ==========================================

def conectar_banco():

    confiar_certificado = os.getenv(
        "SQL_TRUST_CERT",
        "no"
    ).strip().lower()

    if confiar_certificado not in ("yes", "no"):
        raise ValueError(
            "SQL_TRUST_CERT deve ser 'yes' ou 'no'."
        )

    conexao = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVIDOR};"
        f"DATABASE={BANCO};"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        f"TrustServerCertificate={confiar_certificado};"
    )

    return conexao

# ==========================================
# TESTE DE CONEXAO
# ==========================================

if __name__ == "__main__":

    try:

        conexao = conectar_banco()

        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                (SELECT COUNT(*) FROM dbo.DocumentosFiscais),
                (SELECT COUNT(*) FROM dbo.ProdutosFiscais)
        """)

        resultado = cursor.fetchone()

        print("=" * 50)
        print("CONEXAO COM SQL SERVER")
        print("=" * 50)

        print("Conexao realizada com sucesso!")
        print(f"Banco: {BANCO}")

        print(
            f"Documentos cadastrados: {resultado[0]}"
        )

        print(
            f"Produtos cadastrados: {resultado[1]}"
        )

        cursor.close()
        conexao.close()

    except pyodbc.Error as erro:

        print("Erro ao conectar ao SQL Server:")
        print(erro)
