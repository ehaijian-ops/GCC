USE [FGHIS5]
GO

/****** Object:  Table [dbo].[mzmx_history]    Script Date: 2025/4/26 1:13:52 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[mzmx_history](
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
    [num2] [VARCHAR](50) NULL,
 CONSTRAINT [PK_mzmx_history] PRIMARY KEY CLUSTERED 
(
    [ID] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON) ON [PRIMARY]
) ON [PRIMARY]
GO

ALTER TABLE [dbo].[mzmx_history] ADD  CONSTRAINT [DF_mzmx_history_isKfItem]  DEFAULT ((0)) FOR [isKfItem]
GO


