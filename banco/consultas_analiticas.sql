USE DB_XML_Fiscal_IA;
GO

-- ==========================================
-- 1. INDICADORES GERAIS
-- ==========================================

SELECT
    COUNT(*) AS TotalDocumentos,
    COALESCE(SUM(ValorTotal), 0) AS ValorTotalDocumentos
FROM dbo.DocumentosFiscais;


-- ==========================================
-- 2. QUANTIDADE DE PRODUTOS
-- ==========================================

SELECT
    COUNT(*) AS TotalItens,
    COALESCE(SUM(Quantidade), 0) AS QuantidadeTotal
FROM dbo.ProdutosFiscais;


-- ==========================================
-- 3. DOCUMENTOS POR EMITENTE
-- ==========================================

SELECT
    Emitente,
    COUNT(*) AS QuantidadeDocumentos,
    SUM(ValorTotal) AS ValorTotal
FROM dbo.DocumentosFiscais
GROUP BY Emitente
ORDER BY ValorTotal DESC;


-- ==========================================
-- 4. PRODUTOS COM MAIORES VALORES
-- ==========================================

SELECT TOP (10)
    CodigoProduto,
    Descricao,
    SUM(Quantidade) AS QuantidadeTotal,
    SUM(ValorTotal) AS ValorTotal
FROM dbo.ProdutosFiscais
GROUP BY
    CodigoProduto,
    Descricao
ORDER BY ValorTotal DESC;


-- ==========================================
-- 5. DOCUMENTOS E PRODUTOS
-- ==========================================

SELECT
    d.Numero,
    d.Serie,
    d.Emitente,
    p.CodigoProduto,
    p.Descricao,
    p.Quantidade,
    p.ValorUnitario,
    p.ValorTotal
FROM dbo.DocumentosFiscais d
INNER JOIN dbo.ProdutosFiscais p
    ON d.IdDocumento = p.IdDocumento
ORDER BY
    d.Numero,
    p.IdProduto;
