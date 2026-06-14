DECLARE @hash CHAR(100) = '' -- 在此输入当前hash
DECLARE @num INT = 0 -- 在此输入要检查的num值
SELECT id, num, type,cChItem, cDeptName, cPFDeptName,合并科室,hash FROM zymx WHERE num=@num AND hash=@hash ORDER BY id asc
SELECT 
    kd.num,
	kd.ddate,
	kd.jkdate,
	kd.cChItem,
    kd.合并科室 as cDeptName,
    zx.合并科室 AS cPFDeptName,
	kd.hash
FROM zymx kd INNER JOIN zymx zx 
ON kd.num = zx.num AND kd.type = '开单' AND zx.type = '执行'
WHERE kd.hash=@hash AND zx.hash=@hash AND kd.num=@num
