USE [FGHIS5]
GO

/****** Object:  Table [dbo].[zymx]    Script Date: 2025/4/26 1:14:47 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[zymx](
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
    [cPayItemnum] [VARCHAR](20) NULL,
    [cPayItemName] [VARCHAR](100) NULL,
    [cCasher] [VARCHAR](20) NULL,
    [cCasherNum] [VARCHAR](8) NULL,
    [state] [VARCHAR](1) NOT NULL,
    [合并科室] [VARCHAR](100) NULL,
    [hash] [VARCHAR](50) NOT NULL,
    [开单医生] [VARCHAR](20) NULL,
    [yzid] [INT] NULL,
    [isKfItem] [SMALLINT] NOT NULL,
    [num2] [VARCHAR](50) NULL,
    [开单医生工号] [VARCHAR](50) NULL,
    [住院号] [VARCHAR](50) NULL,
    [手术医生编码] [VARCHAR](50) NULL,
    [手术医生名称] [VARCHAR](50) NULL
) ON [PRIMARY]
GO

ALTER TABLE [dbo].[zymx] ADD  CONSTRAINT [DF_zymx_isKfItem]  DEFAULT ((0)) FOR [isKfItem]
GO


