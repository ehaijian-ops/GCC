USE [FGHIS5]
GO

/****** Object:  Table [dbo].[tz_report_history]    Script Date: 2025/4/26 1:16:14 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[tz_report_history](
    [id] [INT] IDENTITY(1,1) NOT NULL,
    [year] [SMALLINT] NOT NULL,
    [month] [SMALLINT] NOT NULL,
    [employee_id] [VARCHAR](50) NOT NULL,
    [count_mz] [INT] NULL,
    [count_zy] [INT] NULL,
    [je_sum] [DECIMAL](16, 4) NULL,
    [je_kd] [DECIMAL](16, 4) NULL,
    [je_zx] [DECIMAL](16, 4) NULL,
    [je_mzkd] [DECIMAL](16, 4) NULL,
    [je_mzzx] [DECIMAL](16, 4) NULL,
    [je_zykd] [DECIMAL](16, 4) NULL,
    [je_zyzx] [DECIMAL](16, 4) NULL,
    [begin_date] [VARCHAR](10) NULL,
    [end_date] [VARCHAR](10) NULL,
    [memo] [VARCHAR](500) NULL,
    [hash] [VARCHAR](50) NULL,
    [permission_hash] [VARCHAR](50) NULL,
    [create_at] [INT] NULL,
 CONSTRAINT [PK_tz_report_history] PRIMARY KEY CLUSTERED 
(
    [id] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON) ON [PRIMARY]
) ON [PRIMARY]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_count_mz]  DEFAULT ((0)) FOR [count_mz]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_count_zy]  DEFAULT ((0)) FOR [count_zy]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_je_sum]  DEFAULT ((0)) FOR [je_sum]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_je_kd]  DEFAULT ((0)) FOR [je_kd]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_je_zx]  DEFAULT ((0)) FOR [je_zx]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_je_mzkd]  DEFAULT ((0)) FOR [je_mzkd]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_je_mzzx]  DEFAULT ((0)) FOR [je_mzzx]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_je_zykd]  DEFAULT ((0)) FOR [je_zykd]
GO

ALTER TABLE [dbo].[tz_report_history] ADD  CONSTRAINT [DEFAULT_tz_report_history_je_zyzx]  DEFAULT ((0)) FOR [je_zyzx]
GO


