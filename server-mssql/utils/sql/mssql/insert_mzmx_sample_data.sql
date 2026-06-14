USE [FGHIS5]
GO

-- 注意开单和执行的 num, num2 要一一对应，否者无法生成合并数据

-- 声明变量
DECLARE @i INT = 1;
DECLARE @type VARCHAR(4) = '开单';  -- 开单 或 执行
DECLARE @jkdate DATE = '2025-03-15';
DECLARE @ddate DATE = '2025-03-15';
DECLARE @hash VARCHAR(50) = 'test-hash-' + CONVERT(VARCHAR(10), GETDATE(), 112);

-- 循环插入100条记录
WHILE @i <= 100
BEGIN
    INSERT INTO mzmx_origin (
        [type],
        [jkdate],
        [ddate],
        [num],
        [cOptype],
        [cInClass],
        [cChItem],
        [cChItemnum],
        [CR],
        [cDeptNum],
        [cPFDeptNum],
        [cDeptName],
        [cPFDeptName],
        [je],
        [jeDept],
        [jePFDept],
        [Price],
        [cPayMent],
        [cPayMentnum],
        [cPayItem],
        [cPayItemnum],
        [cPayItemName],
        [cCasher],
        [cCasherNum],
        [cdeptnumbm],
        [cdeptnamebm],
        [state],
        [kdys], 
        [合并科室],
        [hash],
        [isKfItem],
        [num2]
    )
    VALUES (
        @type,
        @jkdate,
        @ddate,
        @i,  -- num递增
        '门诊',
        '应收',
        '检查费',
        11,
        '收',
        2256,
        106,
        '骨科',
        '病理科',
        8.1900,
        NULL,
        NULL,
        8.1900,
        '',
        '1',  -- 设置cPayMentnum为1以便与存储过程条件匹配
        '',
        '3401',
        '其他推拿',
        '吴慧慧',
        'W1046',
        2256,
        '骨科',
        '0',
        '刘亦恒',
        '骨科',
        @hash + '-' + CAST(@i AS VARCHAR(10)),
        0,
        CAST(@i AS VARCHAR(10))
    );
    
    SET @i = @i + 1;
END


-- 修改部分记录类型为"执行"并插入额外100条记录
SET @i = 1;
SET @type = '执行';

-- 循环插入100条记录
WHILE @i <= 100
BEGIN
    INSERT INTO mzmx_origin (
        [type],
        [jkdate],
        [ddate],
        [num],
        [cOptype],
        [cInClass],
        [cChItem],
        [cChItemnum],
        [CR],
        [cDeptNum],
        [cPFDeptNum],
        [cDeptName],
        [cPFDeptName],
        [je],
        [jeDept],
        [jePFDept],
        [Price],
        [cPayMent],
        [cPayMentnum],
        [cPayItem],
        [cPayItemnum],
        [cPayItemName],
        [cCasher],
        [cCasherNum],
        [cdeptnumbm],
        [cdeptnamebm],
        [state],
        [kdys], 
        [合并科室],
        [hash],
        [isKfItem],
        [num2]
    )
    VALUES (
        @type,
        @jkdate,
        @ddate,
        @i,  -- num递增
        '门诊',
        '应收',
        '检查费',
        11,
        '收',
        2256,
        106,
        '骨科',
        '病理科',
        8.1900,
        NULL,
        NULL,
        8.1900,
        '',
        '1',  -- 设置cPayMentnum为1以便与存储过程条件匹配
        '',
        '3401',
        '其他推拿',
        '吴慧慧',
        'W1046',
        2256,
        '骨科',
        '0',
        '刘亦恒',
        '骨科',
        @hash + '-' + CAST(@i AS VARCHAR(10)),
        0,
        CAST(@i AS VARCHAR(10))
    );
    
    SET @i = @i + 1;
END
