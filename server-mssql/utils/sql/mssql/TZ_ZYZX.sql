USE [FGHIS5]
GO

/****** Object:  StoredProcedure [dbo].[TZ_ZYZX]    Script Date: 2025/4/26 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

-- =============================================
-- 描述：住院执行存储过程
-- 创建日期：2025/4/26
-- =============================================
CREATE PROCEDURE [dbo].[TZ_ZYZX]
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
        
    -- 将符合条件的记录从zymx_origin表插入到zymx表中
    INSERT INTO [dbo].[zymx] (
        [type], [jkdate], [ddate], [num], [cOptype], [cInClass], 
        [cChItem], [cChItemnum], [CR], [cDeptNum], [cPFDeptNum], 
        [cDeptName], [cPFDeptName], [je], [jeDept], [jePFDept], 
        [Price], [cPayMent], [cPayMentnum], [cPayItem], [cPayItemnum], 
        [cPayItemName], [cCasher], [cCasherNum], [state], [合并科室], 
        [hash], [开单医生], [yzid], [isKfItem], [num2],
        [开单医生工号], [住院号], [手术医生编码], [手术医生名称]
    )
    SELECT 
        [type], [jkdate], [ddate], [num], [cOptype], [cInClass], 
        [cChItem], [cChItemnum], [CR], [cDeptNum], [cPFDeptNum], 
        [cDeptName], [cPFDeptName], [je], [jeDept], [jePFDept], 
        [Price], [cPayMent], [cPayMentnum], [cPayItem], [cPayItemnum], 
        [cPayItemName], [cCasher], [cCasherNum], [state], [合并科室], 
        @search_hash, [开单医生], [yzid], [isKfItem], [num2],
        [开单医生工号], [住院号], [手术医生编码], [手术医生名称]
    FROM [dbo].[zymx_origin]
    WHERE 
        [type] = '执行' 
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

-- 调用住院执行存储过程
-- EXEC [dbo].[TZ_ZYZX] 
--    @version = '20250315',
--    @begin_date = '2025-03-01', 
--    @end_date = '2025-03-31', 
--    @employee_id = '6666', 
--    @search_hash = '1771232123-zyzx-test-hash';
