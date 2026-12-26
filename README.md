# 📊 Leitor Inteligente de XML Fiscal

**🇧🇷 Português | [🇺🇸 English](README_EN.md) | [🇪🇸 Español](README_ES.md)**

## 📌 Sobre o projeto

O **Leitor Inteligente de XML Fiscal** é uma aplicação desenvolvida em Python para leitura, processamento, armazenamento e análise automatizada de documentos XML.

O sistema integra Python, SQL Server e Streamlit, permitindo transformar dados XML em informações estruturadas, indicadores, gráficos e relatórios Excel.

O projeto foi desenvolvido para demonstrar conhecimentos em desenvolvimento Python, integração de sistemas ERP, SQL Server, análise de dados e automação de processos.

## 🎯 Objetivo

Desenvolver uma ferramenta capaz de:

- Ler arquivos XML.
- Identificar estruturas XML suportadas.
- Extrair informações de documentos e produtos.
- Armazenar dados no SQL Server.
- Apresentar indicadores em um dashboard.
- Identificar inconsistências matemáticas.
- Classificar documentos por nível de atenção.
- Exportar relatórios para Excel.
- Registrar o histórico operacional das importações.

## 🚀 Funcionalidades

- Leitura de XMLs fictícios.
- Identificação automática das estruturas suportadas.
- Extração de documentos e produtos.
- Importação para SQL Server.
- Prevenção de duplicações pelo nome do arquivo.
- Dashboard interativo com Streamlit.
- Filtros por emitente, status e risco.
- Análise automatizada de inconsistências.
- Classificação interna de risco.
- Exportação de relatórios Excel formatados.
- Histórico operacional de importações.
- Indicadores e gráficos de acompanhamento.

## 🛠️ Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python 3.14 | Desenvolvimento |
| SQL Server | Armazenamento |
| Streamlit | Dashboard |
| Pandas | Manipulação de dados |
| Plotly | Visualizações |
| PyODBC | Integração com SQL Server |
| OpenPyXL | Exportação Excel |
| ElementTree | Processamento XML |

---

# 📸 Demonstração do sistema

## 📊 1. Dashboard principal

O dashboard apresenta uma visão geral dos documentos XML importados.

Os indicadores permitem acompanhar:

- Quantidade de documentos cadastrados.
- Valor total dos documentos.
- Quantidade de itens.
- Quantidade total de produtos.
- Valores agrupados por emitente.
- Ranking de produtos por valor.

![Dashboard principal](imagens/01_dashboard_principal.png)

---

## 📋 2. Documentos e produtos importados

A aplicação permite consultar os documentos armazenados no SQL Server e seus respectivos produtos.

As tabelas apresentam informações como:

- Número e série do documento.
- Emitente e destinatário.
- Valor total.
- Data de importação.
- Código e descrição dos produtos.
- Quantidade, valor unitário e valor total.

![Documentos e produtos importados](imagens/02_documentos_e_produtos_importados.png)

---

## 🤖 3. Análise automatizada dos XMLs

O analisador utiliza regras programadas em Python para identificar possíveis inconsistências nos dados.

A interface apresenta:

- Quantidade de documentos analisados.
- Documentos sem alertas.
- Documentos que precisam de revisão.
- Total de alertas encontrados.
- Filtros por status e nível de risco.
- Gráfico de distribuição dos documentos por status.

![Análise automatizada dos XMLs](imagens/03_analise_xml.png)

---

## 🎯 4. Classificação de risco e detalhamento dos alertas

Os documentos são classificados automaticamente conforme a quantidade de alertas encontrados.

| Quantidade de alertas | Risco |
|---|---|
| 0 | BAIXO |
| 1 a 2 | MÉDIO |
| 3 ou mais | ALTO |

O dashboard apresenta indicadores e gráficos por nível de risco.

Também permite expandir os documentos para visualizar:

- Número do documento.
- Classificação de risco.
- Quantidade de alertas.
- Inconsistências identificadas.
- Recomendações de revisão.

![Classificação de risco e alertas](imagens/04_classificacao_risco.png)

---

## 📋 5. Histórico de importações

O sistema mantém um histórico operacional das tentativas de processamento dos arquivos XML.

São registrados:

- Data e hora.
- Nome do arquivo.
- Status do processamento.
- Mensagem explicativa.

O dashboard permite filtrar os registros e visualizar indicadores de arquivos importados, ignorados e com erros.

![Histórico de importações](imagens/05_historico_exportacoes.png)

---

## 📥 6. Exportação de dados

A aplicação disponibiliza dois tipos de relatórios:

**Relatório XML Fiscal**
- Documentos importados.
- Produtos associados.

**Relatório de inconsistências**
- Resumo das análises.
- Classificação de risco.
- Detalhamento dos alertas.

Os relatórios são gerados diretamente pelo dashboard.

![Exportação de dados](imagens/06_exportar_dados.png)

---

## 📊 7. Relatório XML Fiscal em Excel

O relatório fiscal apresenta os documentos e produtos exportados do SQL Server.

As planilhas possuem:

- Cabeçalhos formatados.
- Filtros automáticos.
- Colunas ajustadas.
- Organização dos dados para consulta.

![Relatório XML Fiscal](imagens/08_arquivo_relatorio_xml_fiscal.png)

---

## ⚠️ 8. Relatório de inconsistências em Excel

O relatório de inconsistências apresenta os documentos analisados e seus níveis de risco.

A formatação destaca visualmente:

- Risco BAIXO em verde.
- Risco MÉDIO em amarelo.
- Risco ALTO em vermelho.

O arquivo também possui uma aba com os detalhes individuais dos alertas encontrados.

![Relatório de inconsistências](imagens/09_arquivo_relatorio_inconsistencia.png)

---

# ⚙️ Como executar o projeto

## 1. Criar o ambiente virtual

```powershell
py -m venv .venv
```

## 2. Instalar as dependências

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. Preparar o banco de dados

Execute no SQL Server Management Studio:

```text
banco/criar_tabelas.sql
```

## 4. Configurar a conexão

O projeto utiliza autenticação integrada do Windows.

Variáveis de ambiente:

- `SQL_SERVER`
- `SQL_DATABASE`
- `SQL_TRUST_CERT`

Para testes locais, quando necessário:

```powershell
$env:SQL_TRUST_CERT = "yes"
```

Essa configuração dispensa a validação do certificado do servidor e não deve ser utilizada como padrão em produção.

## 5. Importar os XMLs

```powershell
.\.venv\Scripts\python.exe src/importar_sql.py
```

## 6. Executar o dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Acesse:

http://localhost:8501

---

# ⚠️ Limitações

Este projeto utiliza documentos XML fictícios para demonstração.

A leitura de estruturas semelhantes à NF-e não representa validação fiscal oficial, autorização de documentos ou verificação de assinatura digital.

A classificação de risco utiliza regras internas de consistência e não um modelo de inteligência artificial treinado.

A prevenção de duplicações é baseada no nome do arquivo.

---

# 👨‍💻 Desenvolvedor

**Gustavo Schiavinato**

Projeto desenvolvido para portfólio profissional, demonstrando conhecimentos em Python, SQL Server, ERP, integração de sistemas e automação.