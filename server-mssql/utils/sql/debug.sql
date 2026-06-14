
TRUNCATE TABLE dbo.mzmx
TRUNCATE TABLE dbo.zymx
TRUNCATE TABLE dbo.mzmx_history
TRUNCATE TABLE dbo.zymx_history
TRUNCATE TABLE dbo.tz_report_history


SELECT COUNT(1) FROM dbo.mzmx
SELECT COUNT(1) FROM dbo.zymx
SELECT COUNT(1) FROM dbo.mzmx_history
SELECT COUNT(1) FROM dbo.zymx_history


DECLARE @hash CHAR(100) = '1713100495-cc6b30239267fbd980df50709a0b2425'
DECLARE @num INT = 22130396
-- SELECT id, num, type,cChItem, cDeptName, cPFDeptName,合并科室,hash FROM mzmx WHERE hash=@hash ORDER BY id asc
SELECT
    kd.num,
	kd.ddate,
	kd.jkdate,
	kd.cChItem,
    kd.合并科室 as cDeptName,
    zx.合并科室 AS cPFDeptName,
	kd.hash
FROM mzmx kd INNER JOIN mzmx zx
ON kd.num = zx.num AND kd.type = '开单' AND zx.type = '执行'
WHERE kd.hash=@hash AND zx.hash=@hash AND kd.cChItemnum NOT IN (1, 2, 32, 50) AND zx.cChItemnum NOT IN (1, 2, 32, 50)


SELECT kdys, SUM(jeDept) AS je FROM mzmx_history WHERE hash='1713101841-b63d9ef2e41383325c07a7ea73c220ea' AND type='合并' AND kdys='江潮胤' AND cDeptName='骨科' GROUP BY kdys
SELECT 开单医生, SUM(jeDept) AS je FROM zymx_history WHERE hash='1713101841-b63d9ef2e41383325c07a7ea73c220ea' AND type='合并' AND 开单医生='江潮胤' AND cDeptName='骨科' GROUP BY 开单医生


SELECT COUNT(1) FROM dbo.mzmx_history WHERE hash='1713279857-1c2f7c5c955489fcbfa831c6b194e294' AND type='合并'
	AND isKfItem=1 AND cPFDeptName='康复医学科住院'
SELECT COUNT(1) FROM dbo.zymx_history WHERE hash='1713279857-1c2f7c5c955489fcbfa831c6b194e294' AND type='合并'
	AND isKfItem=1 AND cPFDeptName='康复医学科住院'
