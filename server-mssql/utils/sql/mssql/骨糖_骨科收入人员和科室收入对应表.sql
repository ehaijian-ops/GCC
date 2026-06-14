USE [FGHIS5]
GO

/****** Object:  Table [dbo].[骨糖_骨科收入人员和科室收入对应表]    Script Date: 2025/4/26 1:19:37 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[骨糖_骨科收入人员和科室收入对应表](
    [表ID] [INT] IDENTITY(1,1) NOT NULL,
    [科室代码] [VARCHAR](50) NULL,
    [科室名称] [VARCHAR](MAX) NULL,
    [科室id] [INT] NULL,
    [对应工号] [VARCHAR](500) NULL,
    [对应工号姓名] [VARCHAR](6000) NULL,
 CONSTRAINT [PK_骨糖_骨科收入人员和科室收入对应表] PRIMARY KEY CLUSTERED 
(
    [表ID] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON) ON [PRIMARY]
) ON [PRIMARY] TEXTIMAGE_ON [PRIMARY]
GO


