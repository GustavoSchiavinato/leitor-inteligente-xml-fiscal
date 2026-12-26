IF DB_ID('DB_XML_Fiscal_IA') IS NULL
BEGIN
    CREATE DATABASE DB_XML_Fiscal_IA;
END;
GO

USE DB_XML_Fiscal_IA;
GO

IF OBJECT_ID('dbo.DocumentosFiscais', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.DocumentosFiscais (
        IdDocumento INT IDENTITY(1,1) PRIMARY KEY,
        NomeArquivo NVARCHAR(255) NOT NULL,
        TipoDocumento NVARCHAR(100) NOT NULL,
        Numero NVARCHAR(30) NOT NULL,
        Serie NVARCHAR(20) NOT NULL,
        Emitente NVARCHAR(255) NOT NULL,
        Destinatario NVARCHAR(255) NOT NULL,
        ValorTotal DECIMAL(18,2) NOT NULL,
        DataImportacao DATETIME2 NOT NULL
            DEFAULT SYSDATETIME(),

        CONSTRAINT UQ_DocumentosFiscais_NomeArquivo
            UNIQUE (NomeArquivo)
    );
END;
GO

IF OBJECT_ID('dbo.ProdutosFiscais', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.ProdutosFiscais (
        IdProduto INT IDENTITY(1,1) PRIMARY KEY,
        IdDocumento INT NOT NULL,
        CodigoProduto NVARCHAR(50) NOT NULL,
        Descricao NVARCHAR(255) NOT NULL,
        Quantidade DECIMAL(18,4) NOT NULL,
        ValorUnitario DECIMAL(18,4) NOT NULL,
        ValorTotal DECIMAL(18,2) NOT NULL,

        CONSTRAINT FK_ProdutosFiscais_Documentos
            FOREIGN KEY (IdDocumento)
            REFERENCES dbo.DocumentosFiscais(IdDocumento)
    );
END;
GO
