USE [FGHIS5]
GO

/****** Object:  StoredProcedure [dbo].[TZ_MZKD]    Script Date: 2025/4/26 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

-- =============================================
-- 描述：门诊开单存储过程
-- 创建日期：2025/4/26
-- =============================================
CREATE PROCEDURE [dbo].[TZ_MZKD]
    @version VARCHAR(10), -- 版本号
    @begin_date VARCHAR(10), -- 开始日期，格式：YYYY-MM-DD
    @end_date VARCHAR(10),   -- 结束日期，格式：YYYY-MM-DD
    @employee_id VARCHAR(10), -- 员工ID
    @search_hash VARCHAR(50)  -- 搜索哈希值
AS
BEGIN
    SET NOCOUNT ON;
    
    -- 提取 begin_date 中的年月作为 hash 条件
    DECLARE @hash_condition VARCHAR(6)
    SET @hash_condition = SUBSTRING(REPLACE(@begin_date, '-', ''), 1, 6)
    
    -- 将符合条件的记录从mzmx_origin表插入到mzmx表中
    INSERT INTO [dbo].[mzmx] (
        [type], [jkdate], [ddate], [num], [cOptype], [cInClass], 
        [cChItem], [cChItemnum], [CR], [cDeptNum], [cPFDeptNum], 
        [cDeptName], [cPFDeptName], [je], [jeDept], [jePFDept], 
        [Price], [cPayMent], [cPayMentnum], [cPayItem], [cPayItemnum], 
        [cPayItemName], [cCasher], [cCasherNum], [cdeptnumbm], [cdeptnamebm], 
        [state], [kdys], [合并科室], [hash], [isKfItem], [num2]
    )
    SELECT 
        [type], [jkdate], [ddate], [num], [cOptype], [cInClass], 
        [cChItem], [cChItemnum], [CR], [cDeptNum], [cPFDeptNum], 
        [cDeptName], [cPFDeptName], [je], [jeDept], [jePFDept], 
        [Price], [cPayMent], [cPayMentnum], [cPayItem], [cPayItemnum], 
        [cPayItemName], [cCasher], [cCasherNum], [cdeptnumbm], [cdeptnamebm], 
        [state], [kdys], [合并科室], @search_hash, [isKfItem], [num2]
    FROM [dbo].[mzmx_origin]
    WHERE 
        [type] = '开单' 
        AND [hash] = @hash_condition 
        AND [jkdate] BETWEEN @begin_date AND @end_date
        AND (@version = '20250315' AND [cPayMentnum] = 1 OR @version != '20250315' AND [cPayMentnum] != 1)
        AND [合并科室] IN (
            SELECT [科室名称] 
            FROM [dbo].[骨糖_骨科收入人员和科室收入对应表] 
            WHERE [对应工号] LIKE '%' + @employee_id + '%'
        );
        
    -- 返回插入的记录数
    SELECT @@ROWCOUNT AS '插入记录数';
END
GO 