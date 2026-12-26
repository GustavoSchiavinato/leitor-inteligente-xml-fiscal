import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from io import BytesIO
from datetime import datetime
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# ==========================================
# CONFIGURACOES DO PROJETO
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

sys.path.insert(
    0,
    str(BASE_DIR / "src")
)

from conexao_banco import conectar_banco

from leitor_unificado import ler_documento
from analisador_fiscal import analisar_documento

# ==========================================
# CONFIGURACAO DA PAGINA
# ==========================================

st.set_page_config(
    page_title="Leitor Inteligente de XML Fiscal",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# CONEXAO E CONSULTA AO SQL SERVER
# ==========================================

@st.cache_data(ttl=60)
def carregar_dados():

    conexao = conectar_banco()

    try:

        cursor = conexao.cursor()

        # ----------------------------------
        # CONSULTAR DOCUMENTOS
        # ----------------------------------

        cursor.execute("""
            SELECT
                IdDocumento,
                NomeArquivo,
                TipoDocumento,
                Numero,
                Serie,
                Emitente,
                Destinatario,
                ValorTotal,
                DataImportacao
            FROM dbo.DocumentosFiscais
        """)

        colunas_documentos = [
            coluna[0]
            for coluna in cursor.description
        ]

        registros_documentos = [
            tuple(linha)
            for linha in cursor.fetchall()
        ]

        documentos = pd.DataFrame(
            registros_documentos,
            columns=colunas_documentos
        )

        # ----------------------------------
        # CONSULTAR PRODUTOS
        # ----------------------------------

        cursor.execute("""
            SELECT
                p.IdProduto,
                p.IdDocumento,
                d.Numero,
                p.CodigoProduto,
                p.Descricao,
                p.Quantidade,
                p.ValorUnitario,
                p.ValorTotal
            FROM dbo.ProdutosFiscais p
            INNER JOIN dbo.DocumentosFiscais d
                ON p.IdDocumento = d.IdDocumento
        """)

        colunas_produtos = [
            coluna[0]
            for coluna in cursor.description
        ]

        registros_produtos = [
            tuple(linha)
            for linha in cursor.fetchall()
        ]

        produtos = pd.DataFrame(
            registros_produtos,
            columns=colunas_produtos
        )

        return documentos, produtos

    finally:

        conexao.close()

# ==========================================
# FORMATAR PLANILHAS EXCEL
# ==========================================

def formatar_planilha(ws):

    azul = PatternFill(
        start_color="2563EB",
        end_color="2563EB",
        fill_type="solid"
    )

    branco = Font(
        color="FFFFFF",
        bold=True
    )

    # Formatar cabecalho
    for celula in ws[1]:

        celula.fill = azul
        celula.font = branco

        celula.alignment = Alignment(
            horizontal="center"
        )

    # Ajustar largura das colunas
    for coluna in ws.columns:

        maior_tamanho = 0

        letra = get_column_letter(
            coluna[0].column
        )

        for celula in coluna:

            if celula.value is not None:

                tamanho = len(
                    str(celula.value)
                )

                maior_tamanho = max(
                    maior_tamanho,
                    tamanho
                )

        ws.column_dimensions[letra].width = min(
            maior_tamanho + 3,
            60
        )

    # Congelar cabecalho
    ws.freeze_panes = "A2"

    # Adicionar filtros
    ws.auto_filter.ref = ws.dimensions

    # Destacar classificacao de risco
    for linha in ws.iter_rows(
        min_row=2
    ):

        for celula in linha:

            if celula.value == "ALTO":

                celula.fill = PatternFill(
                    start_color="FECACA",
                    end_color="FECACA",
                    fill_type="solid"
                )

            elif celula.value == "MEDIO":

                celula.fill = PatternFill(
                    start_color="FEF08A",
                    end_color="FEF08A",
                    fill_type="solid"
                )

            elif celula.value == "BAIXO":

                celula.fill = PatternFill(
                    start_color="BBF7D0",
                    end_color="BBF7D0",
                    fill_type="solid"
                )

# ==========================================
# GERAR EXCEL EM MEMORIA
# ==========================================

def gerar_excel(documentos, produtos):

    arquivo = BytesIO()

    with pd.ExcelWriter(
        arquivo,
        engine="openpyxl"
    ) as writer:

        documentos.to_excel(
            writer,
            sheet_name="Documentos",
            index=False
        )

        produtos.to_excel(
            writer,
            sheet_name="Produtos",
            index=False
        )
        for planilha in writer.book.worksheets:
            formatar_planilha(planilha)

    arquivo.seek(0)

    return arquivo.getvalue()

# ==========================================
# FORMATAR VALORES MONETARIOS
# ==========================================

# ==========================================
# GERAR RELATORIO DE INCONSISTENCIAS
# ==========================================

def gerar_excel_alertas(df_analise):

    arquivo = BytesIO()

    # Resumo dos documentos analisados
    colunas_resumo = [
        "Arquivo",
        "Numero",
        "Status",
        "Risco",
        "Alertas"
    ]

    resumo = df_analise[
        colunas_resumo
    ].copy()

    # Criar uma linha para cada alerta
    detalhes = []

    for _, documento in df_analise.iterrows():

        if documento["Alertas"] > 0:

            alertas = documento["Detalhes"].split("; ")

            for alerta in alertas:

                detalhes.append({
                    "Arquivo": documento["Arquivo"],
                    "Numero": documento["Numero"],
                    "Risco": documento["Risco"],
                    "DescricaoAlerta": alerta
                })

    df_detalhes = pd.DataFrame(
        detalhes,
        columns=[
            "Arquivo",
            "Numero",
            "Risco",
            "DescricaoAlerta"
        ]
    )

    # Gerar Excel
    with pd.ExcelWriter(
        arquivo,
        engine="openpyxl"
    ) as writer:

        resumo.to_excel(
            writer,
            sheet_name="Resumo_Analise",
            index=False
        )

        df_detalhes.to_excel(
            writer,
            sheet_name="Detalhes_Alertas",
            index=False
        )
        for planilha in writer.book.worksheets:
            formatar_planilha(planilha)

    arquivo.seek(0)

    return arquivo.getvalue()

# ==========================================
# CARREGAR HISTORICO DE IMPORTACOES
# ==========================================

def carregar_historico():

    caminho = (
        BASE_DIR
        / "logs"
        / "historico_importacoes.csv"
    )

    if not caminho.exists():

        return pd.DataFrame(
            columns=[
                "DataHora",
                "Arquivo",
                "Status",
                "Mensagem"
            ]
        )

    return pd.read_csv(
        caminho,
        sep=";",
        encoding="utf-8"
    )

def formatar_moeda(valor):

    valor_formatado = f"{valor:,.2f}"

    valor_formatado = (
        valor_formatado
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    return f"R$ {valor_formatado}"

# ==========================================
# ANALISAR XMLS
# ==========================================

def analisar_arquivos_xml():

    pasta_xml = BASE_DIR / "dados" / "xml"

    resultados = []

    for arquivo in sorted(pasta_xml.glob("*.xml")):

        try:
            dados = ler_documento(arquivo)

            analise = analisar_documento(dados)

            resultados.append({
                "Arquivo": arquivo.name,
                "Numero": dados["numero"],
                "Status": analise["status"],
                "Risco": analise["risco"],
                "Alertas": analise["quantidade_alertas"],
                "Detalhes": (
                    "; ".join(analise["alertas"])
                    if analise["alertas"]
                    else "Nenhuma inconsistencia encontrada"
                )
            })

        except Exception as erro:

            resultados.append({
                "Arquivo": arquivo.name,
                "Numero": "",
                "Status": "ERRO DE LEITURA",
                "Risco": "NAO AVALIADO",
                "Alertas": 1,
                "Detalhes": str(erro)
            })

    return pd.DataFrame(
        resultados,
        columns=[
            "Arquivo",
            "Numero",
            "Status",
            "Risco",
            "Alertas",
            "Detalhes"
        ]
    )

# ==========================================
# TITULO DO DASHBOARD
# ==========================================

st.title("📊 Leitor Inteligente de XML Fiscal")

st.caption(
    "Dashboard de documentos XML importados "
    "para o SQL Server"
)

st.divider()


# ==========================================
# CARREGAR DADOS
# ==========================================

try:

    df_documentos, df_produtos = carregar_dados()

    if df_documentos.empty:

        st.warning(
            "Nenhum documento encontrado no banco de dados."
        )

        st.stop()

    # --------------------------------------
    # CONVERTER VALORES NUMERICOS
    # --------------------------------------

    df_documentos["ValorTotal"] = pd.to_numeric(
        df_documentos["ValorTotal"]
    )

    df_produtos["ValorTotal"] = pd.to_numeric(
        df_produtos["ValorTotal"]
    )

    df_produtos["Quantidade"] = pd.to_numeric(
        df_produtos["Quantidade"]
    )

    df_produtos["ValorUnitario"] = pd.to_numeric(
        df_produtos["ValorUnitario"]
    )

    # ======================================
    # FILTROS LATERAIS
    # ======================================

    st.sidebar.title("🔎 Filtros")

    emitentes = sorted(
        df_documentos["Emitente"]
        .dropna()
        .unique()
        .tolist()
    )

    emitentes_selecionados = st.sidebar.multiselect(
        "Selecione o emitente",
        options=emitentes,
        default=emitentes
    )

    documentos_filtrados = df_documentos[
        df_documentos["Emitente"].isin(
            emitentes_selecionados
        )
    ].copy()

    ids_documentos = documentos_filtrados[
        "IdDocumento"
    ].tolist()

    produtos_filtrados = df_produtos[
        df_produtos["IdDocumento"].isin(
            ids_documentos
        )
    ].copy()

    # ======================================
    # INDICADORES PRINCIPAIS
    # ======================================

    total_documentos = len(
        documentos_filtrados
    )

    valor_total_documentos = (
        documentos_filtrados["ValorTotal"].sum()
    )

    total_itens = len(
        produtos_filtrados
    )

    quantidade_produtos = (
        produtos_filtrados["Quantidade"].sum()
    )

    st.subheader("📌 Indicadores gerais")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            label="Documentos",
            value=total_documentos
        )

    with col2:

        st.metric(
            label="Valor total",
            value=formatar_moeda(
                valor_total_documentos
            )
        )

    with col3:

        st.metric(
            label="Itens",
            value=total_itens
        )

    with col4:

        st.metric(
            label="Quantidade total",
            value=f"{quantidade_produtos:g}"
        )

    st.divider()

    # ======================================
    # GRAFICOS
    # ======================================

    col_grafico1, col_grafico2 = st.columns(2)

    # --------------------------------------
    # GRAFICO POR EMITENTE
    # --------------------------------------

    with col_grafico1:

        st.subheader("📊 Valores por emitente")

        valores_emitente = (
            documentos_filtrados
            .groupby(
                "Emitente",
                as_index=False
            )["ValorTotal"]
            .sum()
        )

        if not valores_emitente.empty:

            fig_emitente = px.bar(
                valores_emitente,
                x="Emitente",
                y="ValorTotal",
                color="Emitente",
                title="Valor dos documentos por emitente"
            )

            fig_emitente.update_layout(
                showlegend=False
            )

            st.plotly_chart(
                fig_emitente,
                use_container_width=True
            )

        else:

            st.info(
                "Nenhum emitente encontrado."
            )

    # --------------------------------------
    # RANKING DE PRODUTOS
    # --------------------------------------

    with col_grafico2:

        st.subheader("📈 Ranking de produtos")

        ranking = (
            produtos_filtrados
            .groupby(
                ["CodigoProduto", "Descricao"],
                as_index=False
            )["ValorTotal"]
            .sum()
            .sort_values(
                "ValorTotal",
                ascending=False
            )
            .head(10)
        )

        if not ranking.empty:

            fig_produtos = px.bar(
                ranking,
                x="Descricao",
                y="ValorTotal",
                color="Descricao",
                title="Produtos com maiores valores"
            )

            fig_produtos.update_layout(
                showlegend=False
            )

            st.plotly_chart(
                fig_produtos,
                use_container_width=True
            )

        else:

            st.info(
                "Nenhum produto encontrado."
            )

    st.divider()

    # ======================================
    # TABELA DE DOCUMENTOS
    # ======================================

    st.subheader("📋 Documentos importados")

    st.dataframe(
        documentos_filtrados,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ======================================
    # TABELA DE PRODUTOS
    # ======================================

    st.subheader("📦 Produtos importados")

    st.dataframe(
        produtos_filtrados,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ======================================
    # ANALISE INTELIGENTE DOS XMLS
    # ====================================
    # ==

    st.divider()

    st.subheader("🤖 Análise inteligente dos XMLs")

    df_analise = analisar_arquivos_xml()

    # Respeitar o filtro de emitente
    arquivos_filtrados = documentos_filtrados[
        "NomeArquivo"
    ].tolist()

    df_analise = df_analise[
        df_analise["Arquivo"].isin(
            arquivos_filtrados
        )
    ].copy()

    # ======================================
    # FILTRO POR STATUS
    # ======================================

    status_disponiveis = sorted(
        df_analise["Status"].unique().tolist()
    )

    status_selecionados = st.multiselect(
        "Filtrar por status da análise",
        options=status_disponiveis,
        default=status_disponiveis
    )

    # ======================================
    # FILTRO POR RISCO
    # ======================================

    riscos_disponiveis = sorted(
        df_analise["Risco"].unique().tolist()
    )

    riscos_selecionados = st.multiselect(
        "Filtrar por nível de risco",
        options=riscos_disponiveis,
        default=riscos_disponiveis
    )

    df_analise_filtrada = df_analise[
        df_analise["Status"].isin(status_selecionados)
        &
        df_analise["Risco"].isin(riscos_selecionados)
    ].copy()

    # ======================================
    # INDICADORES
    # ======================================

    total_analisados = len(df_analise_filtrada)

    sem_alertas = len(
        df_analise_filtrada[
            df_analise_filtrada["Status"] == "SEM ALERTAS"
        ]
    )

    precisam_revisao = len(
        df_analise_filtrada[
            df_analise_filtrada["Status"] != "SEM ALERTAS"
        ]
    )

    total_alertas = int(
        df_analise_filtrada["Alertas"].sum()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "📄 Documentos analisados",
        total_analisados
    )

    col2.metric(
        "🟢 Sem alertas",
        sem_alertas
    )

    col3.metric(
        "🟡 Precisam de revisão",
        precisam_revisao
    )

    col4.metric(
        "🔴 Total de alertas",
        total_alertas
    )

    # ======================================
    # GRAFICO DE STATUS DA ANALISE
    # ======================================

    st.subheader("📊 Distribuição dos documentos por status")

    dados_status = pd.DataFrame({
        "Status": [
            "Sem alertas",
            "Precisam de revisão"
        ],
        "Quantidade": [
            sem_alertas,
            precisam_revisao
        ]
    })

    fig_status = px.pie(
        dados_status,
        names="Status",
        values="Quantidade",
        hole=0.55,
        color="Status",
        color_discrete_map={
            "Sem alertas": "#22C55E",
            "Precisam de revisão": "#F59E0B"
        }
    )

    fig_status.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig_status.update_layout(
        showlegend=True,
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        )
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )
    # ======================================
    # CLASSIFICACAO DE RISCO
    # ======================================

    st.divider()

    st.subheader("🎯 Classificação de risco")

    risco_baixo = len(
        df_analise_filtrada[
            df_analise_filtrada["Risco"] == "BAIXO"
        ]
    )

    risco_medio = len(
        df_analise_filtrada[
            df_analise_filtrada["Risco"] == "MEDIO"
        ]
    )

    risco_alto = len(
        df_analise_filtrada[
            df_analise_filtrada["Risco"] == "ALTO"
        ]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("🟢 Risco baixo", risco_baixo)

    col2.metric("🟡 Risco medio", risco_medio)

    col3.metric("🔴 Risco alto", risco_alto)

    dados_risco = pd.DataFrame({
        "Risco": ["BAIXO", "MEDIO", "ALTO"],
        "Quantidade": [
            risco_baixo,
            risco_medio,
            risco_alto
        ]
    })

    fig_risco = px.bar(
        dados_risco,
        x="Risco",
        y="Quantidade",
        color="Risco",
        color_discrete_map={
            "BAIXO": "#22C55E",
            "MEDIO": "#F59E0B",
            "ALTO": "#EF4444"
        },
        title="Distribuicao dos documentos por risco"
    )

    fig_risco.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_risco,
        use_container_width=True
    )

    # ======================================
    # EXIBIR RESULTADOS
    # ======================================

    st.dataframe(
        df_analise_filtrada,
        use_container_width=True,
        hide_index=True
    )

    # ======================================
    # DETALHAMENTO DOS ALERTAS
    # ======================================

    documentos_alerta = df_analise_filtrada[
        df_analise_filtrada["Status"] != "SEM ALERTAS"
    ]

    if not documentos_alerta.empty:

        st.warning(
            "Foram encontrados documentos "
            "que precisam de revisão."
        )

        for _, documento in documentos_alerta.iterrows():

            risco = documento["Risco"]

            if risco == "ALTO":
                icone = "🔴"
            elif risco == "MEDIO":
                icone = "🟡"
            elif risco == "BAIXO":
                icone = "🟢"
            else:
                icone = "⚪"

            with st.expander(
                f"{icone} {documento['Arquivo']} "
                f"| Risco: {risco}"
            ):

                st.write(
                    f"**Número:** {documento['Numero']}"
                )

                st.write(
                    f"**Classificação:** {risco}"
                )

                st.write(
                    f"**Quantidade de alertas:** "
                    f"{documento['Alertas']}"
                )

                st.markdown("### Inconsistências identificadas")

                for alerta in documento["Detalhes"].split("; "):
                    st.write(f"⚠️ {alerta}")

                st.markdown("### Recomendação")

                if risco == "ALTO":

                    st.error(
                        "Priorizar a revisão deste documento. "
                        "Conferir quantidades, valores unitários "
                        "e totais informados."
                    )

                elif risco == "MEDIO":

                    st.warning(
                        "Revisar os campos sinalizados "
                        "antes de utilizar os dados."
                    )

                else:

                    st.info(
                        "Verificar os alertas apresentados."
                    )

    else:

        st.success(
            "Nenhum documento com alertas "
            "nos filtros selecionados."
        )

    st.caption(
        "Análise automatizada baseada em regras "
        "simplificadas. Não substitui validação fiscal."
    )

    # ======================================
    # HISTORICO DE IMPORTACOES
    # ======================================

    st.divider()

    # ======================================
    # HISTORICO DE IMPORTACOES
    # ======================================

    st.subheader("📋 Histórico de importações")

    df_historico = carregar_historico()

    if df_historico.empty:

        st.info(
            "Nenhum histórico de importação encontrado."
        )

    else:

        # ==================================
        # FILTRO POR STATUS
        # ==================================

        status_historico = sorted(
            df_historico["Status"]
            .dropna()
            .unique()
            .tolist()
        )

        status_historico_selecionados = st.multiselect(
            "Filtrar histórico por status",
            options=status_historico,
            default=status_historico
        )

        historico_filtrado = df_historico[
            df_historico["Status"].isin(
                status_historico_selecionados
            )
        ].copy()

        # ==================================
        # INDICADORES
        # ==================================

        total_registros = len(historico_filtrado)

        total_importados = int(
            (historico_filtrado["Status"] == "IMPORTADO").sum()
        )

        total_ignorados = int(
            (historico_filtrado["Status"] == "IGNORADO").sum()
        )

        total_erros = int(
            (historico_filtrado["Status"] == "ERRO").sum()
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "📋 Registros",
            total_registros
        )

        col2.metric(
            "🟢 Importados",
            total_importados
        )

        col3.metric(
            "🔵 Ignorados",
            total_ignorados
        )

        col4.metric(
            "🔴 Erros",
            total_erros
        )

        # ==================================
        # GRAFICO DO HISTORICO
        # ==================================

        dados_historico = pd.DataFrame({
            "Status": [
                "IMPORTADO",
                "IGNORADO",
                "ERRO"
            ],
            "Quantidade": [
                total_importados,
                total_ignorados,
                total_erros
            ]
        })

        fig_historico = px.bar(
            dados_historico,
            x="Status",
            y="Quantidade",
            color="Status",
            color_discrete_map={
                "IMPORTADO": "#22C55E",
                "IGNORADO": "#2563EB",
                "ERRO": "#EF4444"
            },
            title="Distribuição dos resultados de importação"
        )

        fig_historico.update_layout(
            showlegend=False
        )

        st.plotly_chart(
            fig_historico,
            use_container_width=True
        )

        # ==================================
        # TABELA DO HISTORICO
        # ==================================

        st.dataframe(
            historico_filtrado,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Histórico operacional de processamento "
            "dos arquivos XML."
        )

    # ======================================
    # EXPORTACAO PARA EXCEL
    # ======================================

    st.subheader("📥 Exportar dados")

    arquivo_excel = gerar_excel(
        documentos_filtrados,
        produtos_filtrados
    )

    nome_arquivo = (
        "relatorio_xml_fiscal_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".xlsx"
    )

    st.download_button(
        label="📥 Baixar relatório Excel",
        data=arquivo_excel,
        file_name=nome_arquivo,
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        use_container_width=True
    )

    # ======================================
    # EXPORTAR ANALISE DE INCONSISTENCIAS
    # ======================================

    st.markdown("### 🤖 Relatório de inconsistências")

    arquivo_alertas = gerar_excel_alertas(
        df_analise_filtrada
    )

    nome_alertas = (
        "relatorio_inconsistencias_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".xlsx"
    )

    st.download_button(
        label="📥 Baixar relatório de inconsistências",
        data=arquivo_alertas,
        file_name=nome_alertas,
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        use_container_width=True
    )

    # ======================================
    # INFORMACOES FINAIS
    # ======================================

    st.success(
        "Dados carregados com sucesso do SQL Server!"
    )

    st.caption(
        "Projeto desenvolvido em Python, "
        "Streamlit, Pandas, Plotly e SQL Server."
    )

    st.caption(
        "Documentos ficticios utilizados para demonstracao. "
        "O dashboard nao realiza validacao fiscal oficial."
    )


# ==========================================
# TRATAMENTO DE ERROS
# ==========================================

except Exception as erro:

    st.error(
        f"Erro ao carregar dados: {erro}"
    )
