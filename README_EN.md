# 📊 Intelligent Fiscal XML Reader

**[🇧🇷 Português](README.md) | 🇺🇸 English | [🇪🇸 Español](README_ES.md)**

## 📌 About the Project

The **Intelligent Fiscal XML Reader** is a Python application designed to read, process, store, and automatically analyze XML documents.

The system integrates Python, SQL Server, and Streamlit to transform XML data into structured information, indicators, charts, and Excel reports.

This project demonstrates skills in Python development, ERP integration, SQL Server, data analysis, and process automation.

## 🎯 Objective

Develop a tool capable of:

- Reading XML files.
- Recognizing supported XML structures.
- Extracting document and product information.
- Storing data in SQL Server.
- Displaying indicators in an interactive dashboard.
- Detecting mathematical inconsistencies.
- Classifying documents by review priority.
- Exporting Excel reports.
- Recording operational import history.

## 🚀 Features

- Reading fictional XML documents.
- Automatic recognition of supported XML structures.
- Document and product extraction.
- SQL Server import.
- Duplicate prevention based on file names.
- Interactive Streamlit dashboard.
- Filters by issuer, status, and risk.
- Automated inconsistency detection.
- Internal risk classification.
- Formatted Excel reports.
- Operational import history.
- Monitoring indicators and charts.

## 🛠️ Technologies

| Technology | Purpose |
|---|---|
| Python 3.14 | Development |
| SQL Server | Data storage |
| Streamlit | Dashboard |
| Pandas | Data processing |
| Plotly | Visualizations |
| PyODBC | SQL Server integration |
| OpenPyXL | Excel reports |
| ElementTree | XML processing |

---

# 📸 System Demonstration

## 📊 1. Main Dashboard

The dashboard provides an overview of imported XML documents.

It displays:

- Total number of documents.
- Total document value.
- Number of line items.
- Total product quantity.
- Values grouped by issuer.
- Product ranking by value.

![Main Dashboard](imagens/01_dashboard_principal.png)

---

## 📋 2. Imported Documents and Products

The application displays documents stored in SQL Server and their associated products.

The tables include:

- Document number and series.
- Issuer and recipient.
- Total value.
- Import date.
- Product code and description.
- Quantity, unit price, and total price.

![Imported Documents and Products](imagens/02_documentos_e_produtos_importados.png)

---

## 🤖 3. Automated XML Analysis

The analyzer uses Python-based rules to detect potential data inconsistencies.

The dashboard displays:

- Number of analyzed documents.
- Documents without alerts.
- Documents requiring review.
- Total number of alerts.
- Filters by status and risk level.
- Document status distribution chart.

![Automated XML Analysis](imagens/03_analise_xml.png)

---

## 🎯 4. Risk Classification and Alert Details

Documents are classified according to the number of detected alerts.

| Number of Alerts | Risk Level |
|---|---|
| 0 | LOW |
| 1–2 | MEDIUM |
| 3 or more | HIGH |

The application internally uses the labels BAIXO, MEDIO, and ALTO.

The dashboard provides risk indicators and charts.

Users can expand each document to view:

- Document number.
- Risk classification.
- Number of alerts.
- Detected inconsistencies.
- Review recommendations.

![Risk Classification](imagens/04_classificacao_risco.png)

---

## 📋 5. Import History

The application maintains an operational history of XML processing attempts.

Each record includes:

- Date and time.
- File name.
- Processing status.
- Explanatory message.

The dashboard provides filters, indicators, and charts for imported, skipped, and failed files.

![Import History](imagens/05_historico_exportacoes.png)

---

## 📥 6. Data Export

The application provides two Excel report types:

**Fiscal XML Report**
- Imported documents.
- Associated products.

**Inconsistency Report**
- Analysis summary.
- Risk classification.
- Detailed alerts.

Reports can be downloaded directly from the dashboard.

![Data Export](imagens/06_exportar_dados.png)

---

## 📊 7. Fiscal XML Excel Report

The fiscal report contains documents and products exported from SQL Server.

The spreadsheets include:

- Formatted headers.
- Automatic filters.
- Adjusted column widths.
- Organized data for analysis.

![Fiscal XML Excel Report](imagens/08_arquivo_relatorio_xml_fiscal.png)

---

## ⚠️ 8. Inconsistency Excel Report

The inconsistency report presents analyzed documents and their risk classifications.

Risk levels are highlighted using:

- Green for LOW.
- Yellow for MEDIUM.
- Red for HIGH.

A separate worksheet contains individual alert details.

![Inconsistency Excel Report](imagens/09_arquivo_relatorio_inconsistencia.png)

---

# ⚙️ Installation and Execution

## 1. Create a virtual environment

```powershell
py -m venv .venv
```

## 2. Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. Prepare the database

Execute the following script in SQL Server Management Studio:

```text
banco/criar_tabelas.sql
```

## 4. Configure the connection

The project uses Windows Integrated Authentication.

Environment variables:

- `SQL_SERVER`
- `SQL_DATABASE`
- `SQL_TRUST_CERT`

For local development, when necessary:

```powershell
$env:SQL_TRUST_CERT = "yes"
```

This setting bypasses server certificate validation and should not be used as a production default.

## 5. Import XML files

```powershell
.\.venv\Scripts\python.exe src/importar_sql.py
```

## 6. Run the dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open:

http://localhost:8501

---

# ⚠️ Limitations

This project uses fictional XML documents for demonstration.

Reading NF-e-like XML structures does not constitute official fiscal validation, document authorization, or digital signature verification.

Risk classification is rule-based and does not use a trained artificial intelligence model.

Duplicate prevention is based on file names.

---

# 👨‍💻 Developer

**Gustavo Schiavinato**

Professional portfolio project demonstrating Python, SQL Server, ERP, system integration, and automation skills.