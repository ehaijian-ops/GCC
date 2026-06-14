USE [FGHIS5]
GO

/****** Object:  Table [dbo].[mzmx]    Script Date: 2025/4/26 1:12:58 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[mzmx](
    [ID] [INT] IDENTITY(1,1) NOT NULL,
    [type] [VARCHAR](4) NOT NULL,
    [jkdate] [DATE] NULL,
    [ddate] [DATE] NULL,
    [num] [INT] NOT NULL,
    [cOptype] [VARCHAR](4) NOT NULL,
    [cInClass] [VARCHAR](4) NOT NULL,
    [cChItem] [VARCHAR](40) NULL,
    [cChItemnum] [INT] NULL,
    [CR] [VARCHAR](2) NULL,
    [cDeptNum] [INT] NULL,
    [cPFDeptNum] [INT] NULL,
    [cDeptName] [VARCHAR](150) NULL,
    [cPFDeptName] [VARCHAR](150) NULL,
    [je] [DECIMAL](16, 4) NULL,
    [jeDept] [DECIMAL](16, 8) NULL,
    [jePFDept] [DECIMAL](16, 8) NULL,
    [Price] [DECIMAL](16, 4) NULL,
    [cPayMent] [VARCHAR](1) NOT NULL,
    [cPayMentnum] [VARCHAR](1) NOT NULL,
    [cPayItem] [VARCHAR](1) NOT NULL,
    [cPayItemnum] [VARCHAR](100) NULL,
    [cPayItemName] [VARCHAR](100) NULL,
    [cCasher] [VARCHAR](20) NULL,
    [cCasherNum] [CHAR](6) NOT NULL,
    [cdeptnumbm] [INT] NULL,
    [cdeptnamebm] [VARCHAR](150) NULL,
    [state] [VARCHAR](1) NOT NULL,
    [kdys] [VARCHAR](50) NULL,
    [合并科室] [VARCHAR](100) NULL,
    [hash] [VARCHAR](50) NOT NULL,
    [isKfItem] [SMALLINT] NOT NULL,
    [num2] [VARCHAR](50) NULL
) ON [PRIMARY]
GO

ALTER TABLE [dbo].[mzmx] ADD  CONSTRAINT [DF_mzmx_isKfItem]  DEFAULT ((0)) FOR [isKfItem]
GO


