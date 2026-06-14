USE [FGHIS5]
GO

-- 注意开单和执行的 num, num2 要一一对应，否者无法生成合并数据

-- 声明变量
DECLARE @i INT = 1;
DECLARE @type VARCHAR(4) = '开单';  -- 将类型设为"开单"以便与存储过程条件匹配
DECLARE @jkdate DATE = '2025-03-15';
DECLARE @ddate DATE = '2025-03-15';
-- DECLARE @hash VARCHAR(50) = 'zy-test-hash-' + CONVERT(VARCHAR(10), GETDATE(), 112);
DECLARE @hash VARCHAR(50) = '202503';

-- 循环插入100条记录
WHILE @i <= 100
BEGIN
    INSERT INTO zymx_origin (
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
        [state],
        [合并科室],
        [hash],
        [开单医生],
        [yzid],
        [isKfItem],
        [num2],
        [开单医生工号],
        [住院号],
        [手术医生编码],
        [手术医生名称]
    )
    VALUES (
        @type,
        @jkdate,
        @ddate,
        @i,  -- num递增
        '住院',
        '应收',
        '检查费',
        12,
        '收',
        2256,
        106,
        '骨科',
        '病理科',
        10.2500,
        NULL,
        NULL,
        10.2500,
        '',
        '1',  -- 设置cPayMentnum为1以便与存储过程条件匹配
        '',
        '3402',
        '骨科住院检查',
        '吴慧慧',
        'W1046',
        '0',
        '骨科',
        @hash,
        '刘亦恒',
        @i + 1000,  -- 为yzid设置一个唯一值
        0,
        CAST(@i AS VARCHAR(10)),
        'W1046',
        '1234567890',
        '1234567890',
        '刘亦恒'
    );
    
    SET @i = @i + 1;
END

-- 新增记录类型为"执行"并插入额外100条记录
SET @i = 1;
SET @type = '执行';

WHILE @i <= 100
BEGIN
    INSERT INTO zymx_origin (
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
        [state],
        [合并科室],
        [hash],
        [开单医生],
        [yzid],
        [isKfItem],
        [num2],
        [开单医生工号],
        [住院号],
        [手术医生编码],
        [手术医生名称]
    )
    VALUES (
        @type,
        @jkdate,
        @ddate,
        @i,  -- num递增
        '住院',
        '应收',
        '检查费',
        12,
        '收',
        2256,
        106,
        '骨科',
        '病理科',
        10.2500,
        NULL,
        NULL,
        10.2500,
        '',
        '1',  -- 设置cPayMentnum为1以便与存储过程条件匹配
        '',
        '3402',
        '骨科住院检查',
        '吴慧慧',
        'W1046',
        '0',
        '骨科',
        @hash,
        '刘亦恒',
        @i + 1000,  -- 为yzid设置一个唯一值
        0,
        CAST(@i AS VARCHAR(10)),
        'W1046',
        '1234567890',
        '1234567890',
        '刘亦恒'
    );
    
    SET @i = @i + 1;
END
