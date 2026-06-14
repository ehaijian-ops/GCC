USE [FGHIS5]
GO

/****** Object:  Table [dbo].[tz_report_user]    Script Date: 2025/4/26 1:17:00 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[tz_report_user](
    [employee_id] [VARCHAR](50) NOT NULL,
    [password_hash] [VARCHAR](64) NOT NULL,
    [access_token] [VARCHAR](255) NULL,
    [last_login_at] [INT] NULL,
    [last_login_ip] [VARCHAR](50) NULL,
    [user_agent] [VARCHAR](1000) NULL,
 CONSTRAINT [PK_tz_report_user] PRIMARY KEY CLUSTERED 
(
    [employee_id] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON) ON [PRIMARY]
) ON [PRIMARY]
GO


INSERT INTO [dbo].[tz_report_user] ([employee_id], [password_hash], [access_token], [last_login_at], [last_login_ip], [user_agent])
VALUES
( '6666', '4d4f26369171994f3a46776ee2d88494fb9955800a5bb6261c016c4bb9f30b56', 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI2NjY2IiwiZXhwIjoxNzEwNTYxODgwfQ.M9sb7ewf96vqHJIUnUO9udYGFM3eoJ2y9GtpMdWONyE', 1710475480, '127.0.0.1', 'Mozilla/5.0 (Windows NT 6.3; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.160 Safari/537.36' )

