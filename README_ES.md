# 📊 Lector Inteligente de XML Fiscal

**[🇧🇷 Português](README.md) | [🇺🇸 English](README_EN.md) | 🇪🇸 Español**

## 📌 Acerca del proyecto

El **Lector Inteligente de XML Fiscal** es una aplicación desarrollada en Python para leer, procesar, almacenar y analizar automáticamente documentos XML.

El sistema integra Python, SQL Server y Streamlit para transformar datos XML en información estructurada, indicadores, gráficos e informes Excel.

Este proyecto demuestra conocimientos en desarrollo Python, integración de sistemas ERP, SQL Server, análisis de datos y automatización de procesos.

## 🎯 Objetivo

Desarrollar una herramienta capaz de:

- Leer archivos XML.
- Identificar estructuras XML compatibles.
- Extraer información de documentos y productos.
- Almacenar datos en SQL Server.
- Presentar indicadores en un panel interactivo.
- Detectar inconsistencias matemáticas.
- Clasificar documentos según su prioridad de revisión.
- Exportar informes Excel.
- Registrar el historial operativo de importaciones.

## 🚀 Funcionalidades

- Lectura de documentos XML ficticios.
- Reconocimiento automático de estructuras compatibles.
- Extracción de documentos y productos.
- Importación a SQL Server.
- Prevención de duplicados basada en nombres de archivo.
- Panel interactivo con Streamlit.
- Filtros por emisor, estado y riesgo.
- Detección automatizada de inconsistencias.
- Clasificación interna de riesgo.
- Exportación de informes Excel formateados.
- Historial operativo de importaciones.
- Indicadores y gráficos de seguimiento.

## 🛠️ Tecnologías

| Tecnología | Aplicación |
|---|---|
| Python 3.14 | Desarrollo |
| SQL Server | Almacenamiento |
| Streamlit | Panel interactivo |
| Pandas | Procesamiento de datos |
| Plotly | Visualizaciones |
| PyODBC | Integración con SQL Server |
| OpenPyXL | Informes Excel |
| ElementTree | Procesamiento XML |

---

# 📸 Demostración del sistema

## 📊 1. Panel principal

El panel presenta una visión general de los documentos XML importados.

Incluye:

- Cantidad de documentos.
- Valor total de los documentos.
- Cantidad de artículos.
- Cantidad total de productos.
- Valores agrupados por emisor.
- Clasificación de productos por valor.

![Panel principal](imagens/01_dashboard_principal.png)

---

## 📋 2. Documentos y productos importados

La aplicación permite consultar documentos almacenados en SQL Server y sus productos asociados.

Las tablas presentan:

- Número y serie del documento.
- Emisor y destinatario.
- Valor total.
- Fecha de importación.
- Código y descripción de productos.
- Cantidad, precio unitario y valor total.

![Documentos y productos](imagens/02_documentos_e_produtos_importados.png)

---

## 🤖 3. Análisis automatizado de XML

El analizador utiliza reglas programadas en Python para detectar posibles inconsistencias.

El panel presenta:

- Cantidad de documentos analizados.
- Documentos sin alertas.
- Documentos que requieren revisión.
- Cantidad total de alertas.
- Filtros por estado y nivel de riesgo.
- Gráfico de distribución por estado.

![Análisis de XML](imagens/03_analise_xml.png)

---

## 🎯 4. Clasificación de riesgo y detalles de alertas

Los documentos se clasifican según la cantidad de alertas detectadas.

| Cantidad de alertas | Riesgo |ema utiliza las etiquetas BAIXO, MEDIO y ALTO.

El panel presenta indicadores y gráficos de riesgo.

También permite expandir documentos para consultar:

- Número del documento.
- Clasificación de riesgo.
- Cantidad de alertas.
- Inconsistencias detectadas.
- Recomendaciones de revisión.

![Clasificación de riesgos y alertas](imagens/04_classificacao_risco.png)

---

## 📋 5. Historial de importaciones

El sistema mantiene un historial operativo de los intentos de procesamiento de archivos XML.

Cada registro incluye:

- Fecha y hora.
- Nombre del archivo.
- Estado del procesamiento.
- Mensaje explicativo.

El panel permite filtrar registros y visualizar indicadores y gráficos de archivos importados, omitidos y con errores.

![Historial de importaciones](imagens/05_historico_exportacoes.png)

---

## 📥 6. Exportación de datos

La aplicación ofrece dos tipos de informes Excel:

**Informe XML Fiscal**
- Documentos importados.
- Productos asociados.

**Informe de inconsistencias**
- Resumen de análisis.
- Clasificación de riesgo.
- Detalles de alertas.

Los informes se descargan directamente desde el panel.

![Exportación de datos](imagens/06_exportar_dados.png)

---

## 📊 7. Informe XML Fiscal en Excel

El informe fiscal contiene documentos y productos exportados desde SQL Server.

Las hojas de cálculo incluyen:

- Encabezados formateados.
- Filtros automáticos.
- Columnas ajustadas.
- Datos organizados para consulta.

![Informe XML Fiscal](imagens/08_arquivo_relatorio_xml_fiscal.png)

---

## ⚠️ 8. Informe de inconsistencias en Excel

El informe de inconsistencias presenta los documentos analizados y sus niveles de riesgo.

La clasificación se destaca mediante colores:

- Verde para riesgo BAJO.
- Amarillo para riesgo MEDIO.
- Rojo para riesgo ALTO.

Una hoja adicional contiene los detalles individuales de las alertas.

![Informe de inconsistencias](imagens/09_arquivo_relatorio_inconsistencia.png)

---

# ⚙️ Instalación y ejecución

## 1. Crear un entorno virtual

```powershell
py -m venv .venv
```

## 2. Instalar dependencias

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. Preparar la base de datos

Ejecutar en SQL Server Management Studio:

```text
banco/criar_tabelas.sql
```

## 4. Configurar la conexión

El proyecto utiliza autenticación integrada de Windows.

Variables de entorno:

- `SQL_SERVER`
- `SQL_DATABASE`
- `SQL_TRUST_CERT`

Para desarrollo local, cuando sea necesario:

```powershell
$env:SQL_TRUST_CERT = "yes"
```

Esta configuración omite la validación del certificado del servidor y no debe utilizarse como valor predeterminado en producción.

## 5. Importar archivos XML

```powershell
.\.venv\Scripts\python.exe src/importar_sql.py
```

## 6. Ejecutar el panel

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abrir:

http://localhost:8501

---

# ⚠️ Limitaciones

Este proyecto utiliza documentos XML ficticios para demostración.

La lectura de estructuras similares a NF-e no constituye validación fiscal oficial, autorización de documentos ni verificación de firmas digitales.

La clasificación de riesgo utiliza reglas internas y no un modelo de inteligencia artificial entrenado.

La prevención de duplicados se basa en nombres de archivo.

---

# 👨‍💻 Desarrollador

**Gustavo Schiavinato**

Proyecto de portafolio profesional que demuestra conocimientos en Python, SQL Server, ERP, integración de sistemas y automatización.
