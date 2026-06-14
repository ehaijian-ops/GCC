#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import numpy as np
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from authentication import AuthChecker, get_current_employee_id
from models import MzmxModel
from schemas import ReportForm, MergeForm, ReportViewForm, ListForm
from utils.helper import is_kf_item, report_row_to_dict, get_list_query, get_summary_query_params, EXCLUDED_IDS_NEW, EXCLUDED_IDS_OLD, KF_DEPT_NUM_OLD, KF_DEPT_NUM_NEW, SURGERY_ITEM_IDS_OLD, SURGERY_ITEM_IDS_NEW
from utils.mssql_client import get_db

router = APIRouter()


@router.post("/kaidan", summary="开单科室", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def sp_kaidan(form: ReportForm, employee_id: str = Depends(get_current_employee_id),
                    db: Session = Depends(get_db)):
    """
    执行门诊科室报表-开单科室储存过程 (TZ_MZKD)
    """
    formdata = form.model_dump()
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()
    excluded_ids = EXCLUDED_IDS_NEW if form.version == '20250315' else EXCLUDED_IDS_OLD
    try:
        cursor.execute(f"""SET NOCOUNT ON;EXEC TZ_MZKD
            '{formdata["version"]}','{formdata["begin_date"]}', '{formdata["end_date"]}', '{employee_id}', '{formdata["search_hash"]}'
            """)
        connection.commit()

        cursor.execute(f"select count(1) from mzmx where hash='{formdata["search_hash"]}' "
                       f"and type='开单' and cChItemnum NOT IN ({','.join(map(str, excluded_ids))})")
        row = cursor.fetchone()
        total = list(row)[0]
    except Exception as e:
        print(f"Error executing stored procedure: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        connection.close()
        db.close()

    return {"items": [], "total": total}


@router.post("/zhixing", summary="执行科室", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def sp_zhixing(form: ReportForm, employee_id: str = Depends(get_current_employee_id),
                     db: Session = Depends(get_db)):
    """
    执行门诊科室报表-执行科室储存过程 (TZ_MZZX)
    """
    formdata = form.model_dump()
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()
    excluded_ids = EXCLUDED_IDS_NEW if form.version == '20250315' else EXCLUDED_IDS_OLD
    try:
        cursor.execute(f"""SET NOCOUNT ON;EXEC TZ_MZZX
            '{formdata["version"]}','{formdata["begin_date"]}', '{formdata["end_date"]}', '{employee_id}', '{formdata["search_hash"]}'
            """)
        connection.commit()

        cursor.execute(f"select count(1) from mzmx where hash='{formdata["search_hash"]}' "
                       f"and type='执行' and cChItemnum NOT IN ({','.join(map(str, excluded_ids))})")
        row = cursor.fetchone()
        total = list(row)[0]
    except Exception as e:
        print(f"Error executing stored procedure: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        connection.close()
        db.close()

    return {"items": [], "total": total}


@router.post("/kaidan_old", summary="开单科室_旧版", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def sp_kaidan_old(form: ReportForm, employee_id: str = Depends(get_current_employee_id),
                    db: Session = Depends(get_db)):
    """
    执行门诊科室报表-开单科室储存过程 (YY_MZSRYWB_QYZSR_KDKS)
    """
    formdata = form.model_dump()
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()
    excluded_ids = EXCLUDED_IDS_NEW if form.version == '20250315' else EXCLUDED_IDS_OLD

    items = []
    try:
        cursor.execute(f"""SET NOCOUNT ON;EXEC YY_MZSRYWB_QYZSR_KDKS
            '{formdata["begin_date"]}', '{formdata["end_date"]}', '{employee_id}', '{formdata["search_hash"]}'
            """)
        rows = cursor.fetchall()
        connection.commit()
        for row in rows:
            items.append(list(row))

        cursor.execute(f"select count(1) from mzmx where hash='{formdata["search_hash"]}' "
                       f"and type='开单' and cChItemnum NOT IN ({','.join(map(str, excluded_ids))})")
        row = cursor.fetchone()
        total = list(row)[0]
    except Exception as e:
        print(f"Error executing stored procedure: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        connection.close()
        db.close()

    return {"items": items, "total": total}


@router.post("/zhixing_old", summary="执行科室_旧版", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def sp_zhixing(form: ReportForm, employee_id: str = Depends(get_current_employee_id),
                     db: Session = Depends(get_db)):
    """
    执行门诊科室报表-开单科室储存过程 (YY_MZSRYWB_QYZSR)
    """
    formdata = form.model_dump()
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()
    excluded_ids = EXCLUDED_IDS_NEW if form.version == '20250315' else EXCLUDED_IDS_OLD
    items = []
    try:
        cursor.execute(f"""SET NOCOUNT ON;EXEC YY_MZSRYWB_QYZSR
            '{formdata["begin_date"]}', '{formdata["end_date"]}', '{employee_id}', '{formdata["search_hash"]}'
            """)
        rows = cursor.fetchall()
        connection.commit()
        for row in rows:
            items.append(list(row))

        cursor.execute(f"select count(1) from mzmx where hash='{formdata["search_hash"]}' "
                       f"and type='执行' and cChItemnum NOT IN ({','.join(map(str, excluded_ids))})")
        row = cursor.fetchone()
        total = list(row)[0]
    except Exception as e:
        print(f"Error executing stored procedure: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        connection.close()
        db.close()

    return {"items": items, "total": total}


@router.post("/merge", summary="合并流水", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def merge(form: MergeForm, db: Session = Depends(get_db)):
    """
    合并指定 search_hash 的 type=[开单 & 执行] 的记录
    特殊需求：药品 & 耗材 记录不参与分成，不合并这些记录，提升合并效率
    """
    excluded_ids = EXCLUDED_IDS_NEW if form.version == '20250315' else EXCLUDED_IDS_OLD
    kf_dept_num = KF_DEPT_NUM_NEW if form.version == '20250315' else KF_DEPT_NUM_OLD
    surgery_item_ids = SURGERY_ITEM_IDS_NEW if form.version == '20250315' else SURGERY_ITEM_IDS_OLD
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()
    try:
        db.execute(text(f"delete from mzmx where hash='{form.search_hash}' and type='合并'"))
        db.commit()
        sql = f"""
            SELECT 
                kd.jkdate,
                kd.ddate,
                kd.num,
                kd.cOptype,
                kd.cInClass,
                kd.cChItem,
                kd.cChItemnum,
                kd.CR,
                kd.cDeptNum,
                kd.cPFDeptNum,
                kd.je,
                kd.Price,
                kd.cPayMent,
                kd.cPayMentnum,
                kd.cPayItem,
                kd.cPayItemnum,
                kd.cPayItemName,
                kd.cCasher,
                kd.cCasherNum,
                kd.cdeptnumbm,
                kd.cdeptnamebm,
                kd.state,
                kd.kdys,
                kd.isKfItem,
                kd.num2,
                kd.合并科室 as cDeptName,
                zx.合并科室 AS cPFDeptName
            FROM mzmx kd INNER JOIN mzmx zx 
            ON kd.num2 = zx.num2 AND kd.type = '开单' AND zx.type = '执行'
            WHERE kd.hash='{form.search_hash}' AND zx.hash='{form.search_hash}'
            AND kd.cChItemnum NOT IN ({','.join(map(str, excluded_ids))}) AND zx.cChItemnum NOT IN ({','.join(map(str, excluded_ids))})
            """
        cursor.execute(sql)
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        # 如果 rows 为空，则直接返回
        if len(rows) == 0:
            return {"status": "OK", "summary": [], 'message': '没有可用数据, 无需合并'}

        i = 0
        params = []
        for row in rows:
            merged_row = dict(zip(columns, row))
            merged_row["type"] = "合并"
            merged_row["hash"] = form.search_hash
            merged_row["jeDept"] = float(merged_row["je"]) * 0.3
            merged_row["jePFDept"] = float(merged_row["je"]) * 0.7

            merged_row["cDeptName"] = merged_row["cDeptName"].strip()
            merged_row["cPFDeptName"] = merged_row["cPFDeptName"].strip()

            # 强制转换 cChItemnum 为整数确保类型匹配
            merged_row["cChItemnum"] = int(merged_row["cChItemnum"])
            merged_row["cPayItemnum"] = str(merged_row["cPayItemnum"])

            # 特殊需求6: 《康复科》 & 《康复医学科住院》 合并为 《康复医学科》
            dept_name = merged_row["cDeptName"]
            pf_dept_name = merged_row["cPFDeptName"]
            if dept_name in ("康复科", "康复医学科住院"):
                merged_row["cDeptNum"] = kf_dept_num
                merged_row["cDeptName"] = "康复医学科"
            if pf_dept_name in ("康复科", "康复医学科住院"):
                merged_row["cPFDeptNum"] = kf_dept_num
                merged_row["cPFDeptName"] = "康复医学科"

            # 针对新版数据处理科室更换
            if form.version == '20250315':
                # [2025.8.22]需求5: 治疗费-麻醉 101032  /  检查费-麻醉 101033  /  手术费-麻醉 101029，除了[局部麻醉](项目ID:6660)，其他的执行科室都修改为[麻醉科](替换原有的麻醉费，除局部麻醉外执行科室为麻醉科的规则) 
                # 括号里的需求没看懂，暂时先这样
                # [2025.5.29]特殊需求2: [麻醉费(101009)]类别的数据，除了[局部麻醉](项目ID:6660)，其他的执行科室都修改为[麻醉科]
                if merged_row["cChItemnum"] in (101009, 101032, 101033, 101029) and merged_row["cPayItemnum"] != "6660":
                    merged_row["cPFDeptName"] = "麻醉科"

                # 特殊需求5: 新版门诊数据中："静脉注射(采血)" 费用[开单科室不是急诊科或骨科急诊]，执行科室改为门诊
                # 注意：这里只改了名称，没有改id, 因为统计报表是按名称来统计的
                if merged_row["cPayItemnum"] == "4613" and merged_row["cDeptName"] not in ("急诊科", "骨科急诊"):
                    merged_row["cPFDeptName"] = "门诊"

                # [2025.5.29]特殊需求1: 开单科室[骨科急诊]，执行科室[骨科]的相关门诊费用，将执行科室修改为[骨科急诊]
                if merged_row["cDeptName"] == "骨科急诊" and merged_row["cPFDeptName"] == "骨科":
                    merged_row["cPFDeptName"] = "骨科急诊"

                # [2025.5.29]特殊需求3: [局部麻醉](项目ID:6660)的执行科室就是开单科室
                if merged_row["cPayItemnum"] == "6660":
                    merged_row["cPFDeptName"] = merged_row["cDeptName"]

                # [2025.5.29]特殊需求4: 门诊数据中[骨科急诊]、[急诊科]和[健康体检科]开单的采血费，执行科室修改为[急诊科]
                if merged_row["cPayItemnum"] == "4613" and merged_row["cDeptName"] in ("骨科急诊", "急诊科", "健康体检科"):
                    merged_row["cPFDeptName"] = "急诊科"

                # [2025.5.29]特殊需求5: 手术费、治疗费、挂号费、诊疗费，开单是[骨科急诊]或[急诊科]的，执行科室=开单科室
                if merged_row["cChItemnum"] in (101008, 101018, 101034, 101014, 101020, 101005, 101007) and merged_row["cDeptName"] in ("骨科急诊", "急诊科"):
                    merged_row["cPFDeptName"] = merged_row["cDeptName"]

                # [2025.5.29]特殊需求6: 门诊数据：治疗费中皮下注射和肌肉注射，开单科室不是[骨科急诊]和[急诊科]的，执行科室修改为[门诊]
                if merged_row["cPayItemnum"] in ("3607", "4802") and merged_row["cDeptName"] not in ("骨科急诊", "急诊科"):
                    merged_row["cPFDeptName"] = "门诊"

            # 特殊需求1：药品 & 耗材全部分给执行科室，开单科室不参与分成 (2022-04-11日之前提的需求)
            # 特殊需求1：药品 & 耗材全部不参与分成，前端也不显示这些项目的统计信息 (2022-04-11日提的需求)
            if merged_row["cChItemnum"] in excluded_ids:
                merged_row["jeDept"] = 0
                merged_row["jePFDept"] = 0
            # 特殊需求2：手术费 开单和执行科室对调（因为开单医生需要分7成，开单医生就是执行手术的医生）
            # 门诊的手术费无需翻转
            # elif merged_row["cChItemnum"] in surgery_item_ids:
            #     tmp = merged_row["cDeptName"]
            #     merged_row["cDeptName"] = merged_row["cPFDeptName"]
            #     merged_row["cPFDeptName"] = tmp
            # 特殊需求3: 康复科收费项目做标记，用于后续生成康复科收费项目专用统计报表
            merged_row["isKfItem"] = is_kf_item(merged_row["cPayItemnum"], form.version)

            # 特殊需求4: 门诊明细中，开单科室是 "骨科急诊" 执行科室是 "急诊科" 的所有项目55分成
            if merged_row["cDeptName"] == "骨科急诊" and merged_row["cPFDeptName"] == "急诊科":
                merged_row["jeDept"] = float(merged_row["je"]) * 0.5
                merged_row["jePFDept"] = float(merged_row["je"]) * 0.5

            params.append(merged_row)

            i += 1
            if i % 1000 == 0:
                db.execute(MzmxModel.__table__.insert(), params)
                db.commit()
                params.clear()

        if len(params) > 0:
            db.execute(MzmxModel.__table__.insert(), params)
            db.commit()

        merge_summary = []
        cursor.execute(f"select count(1) as total, type from mzmx "
                       f"where hash='{form.search_hash}' and cChItemnum NOT IN ({','.join(map(str, excluded_ids))}) group by type")
        rows = cursor.fetchall()
        for row in rows:
            merge_summary.append(list(row))

        if len(set([row[0] for row in merge_summary])) != 1:
            # 数据异常：合并记录总数与明细数据总数不匹配
            # print(merge_summary)
            db.execute(text(f"delete from mzmx where hash='{form.search_hash}'"))
            db.commit()
            raise HTTPException(status_code=400, detail="数据异常：合并记录总数与明细数据总数不匹配")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"合并数据失败: {e}")
    finally:
        cursor.close()
        connection.close()
        db.close()

    return {"status": "OK", "summary": merge_summary}


@router.post("/report", summary="科室报表", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def report(form: ReportViewForm, db: Session = Depends(get_db)):
    """按 op_type (开单 or 执行) 显示所有科室的绩效"""
    department_field = "cDeptName" if form.type == "开单" else "cPFDeptName"
    je_field = "jeDept" if form.type == "开单" else "jePFDept"

    # 从 hash 中提取版本号，如果取不到版本号则统一为旧版本
    version = form.search_hash.split("-")[-1]

    if version == "20250315":
        sql = f"""
            SELECT {department_field},
            sum(isnull(case when cChItemnum in (101006) then {je_field} end,0)) AS 贵重材料费,
            sum(isnull(case when cChItemnum in (101012) then {je_field} end,0)) AS 检验费,
            sum(isnull(case when cChItemnum in (101015,101016) then {je_field} end,0)) AS 中西药费,
            sum(isnull(case when cChItemnum in (101002) then {je_field} end,0)) AS 材料费,
            sum(isnull(case when cChItemnum in (101008, 101018, 101034) then {je_field} end,0)) AS 手术费,
            sum(isnull(case when cChItemnum in (101014, 101020) then {je_field} end,0)) AS 治疗费,
            sum(isnull(case when cChItemnum in (101004) then {je_field} end,0)) AS 床位费,
            sum(isnull(case when cChItemnum in (101005) then {je_field} end,0)) AS 挂号费,
            sum(isnull(case when cChItemnum in (101001) then {je_field} end,0)) AS 病理费,
            sum(isnull(case when cChItemnum in (101003) then {je_field} end,0)) AS 护理费,
            sum(isnull(case when cChItemnum in (101011) then {je_field} end,0)) AS 输血费,
            sum(isnull(case when cChItemnum in (101010) then {je_field} end,0)) AS 输氧费,
            sum(isnull(case when cChItemnum in (101007) then {je_field} end,0)) AS 诊疗费,
            sum(isnull(case when cChItemnum in (101013,101021,101022,101023,101024,101025,101026,101027,101028, 101030) then {je_field} end,0)) AS 检查费,
            sum(isnull(case when cChItemnum in (101009,101032,101033,101029) then {je_field} end,0)) AS 麻醉费,
            sum(isnull(case when cChItemnum  not in (101006,101012,101015,101016,101002,101008,101018,101034,101014,101020,101004,101005,101001,101003,101011,101010,101007,101013,101021,101022,101023,101024,101025,101026,101027,101028,101030,101009,101032,101033,101029) then {je_field} end,0)) AS 其他类别费用
        FROM mzmx
        WHERE hash='{form.search_hash}' AND type='合并'
        GROUP BY {department_field}
        ORDER BY {department_field} ASC;
        """
    else:
        sql = f"""
            SELECT {department_field},
                sum(isnull(case when cChItemnum in (32) then {je_field} end,0)) AS 贵重材料费,
                sum(isnull(case when cChItemnum in (12) then {je_field} end,0)) AS 检验费,
                sum(isnull(case when cChItemnum in (1,2) then {je_field} end,0)) AS 中西药费,
                sum(isnull(case when cChItemnum in (50) then {je_field} end,0)) AS 材料费,
                sum(isnull(case when cChItemnum in (30) then {je_field} end,0)) AS 手术费,
                sum(isnull(case when cChItemnum in (10) then {je_field} end,0)) AS 治疗费,
                sum(isnull(case when cChItemnum in (41) then {je_field} end,0)) AS 床位费,
                sum(isnull(case when cChItemnum in (4) then {je_field} end,0)) AS 挂号费,
                sum(isnull(case when cChItemnum in (62) then {je_field} end,0)) AS 病理费,
                sum(isnull(case when cChItemnum in (42) then {je_field} end,0)) AS 护理费,
                sum(isnull(case when cChItemnum in (16) then {je_field} end,0)) AS 输血费,
                sum(isnull(case when cChItemnum in (17) then {je_field} end,0)) AS 输氧费,
                sum(isnull(case when cChItemnum in (31) then {je_field} end,0)) AS 诊疗费,
                sum(isnull(case when cChItemnum in (11) then {je_field} end,0)) AS 检查费,
                sum(isnull(case when cChItemnum in (28) then {je_field} end,0)) AS 麻醉费,
                sum(isnull(case when cChItemnum  not in  (32,12,1,2,50,30,10,41,4,62,42,16,17, 31,11,28) then {je_field} end,0)) AS 其他类别费用
            FROM mzmx
            WHERE hash='{form.search_hash}' AND type='合并'
            GROUP BY {department_field}
            ORDER BY {department_field} ASC;
            """


    data = []
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()
    cursor.execute(sql)
    rows = cursor.fetchall()
    for row in rows:
        data.append(list(row))

    if len(data) == 0:
        raise HTTPException(status_code=400, detail="没有可用数据")

    # 对二维数组实现横向和纵向求和
    departments = np.array(data)[:, 0]  # 取第一列科室名称备用
    values = np.array(data)[:, 1:]  # 数值部分备用

    # 对数值部分进行横向求和，并附加到每一行
    row_sums = np.sum(values, axis=1)
    values_with_row_sums = np.hstack((values, row_sums.reshape(-1, 1)))

    # 对新的行进行纵向求和，并将求和结果附加到最后一行
    column_sums = np.sum(values_with_row_sums, axis=0)
    new_data_np = np.vstack((values_with_row_sums, column_sums))

    # 第一列插入科室名称
    new_departments = np.append(departments, "合计")
    new_arr = np.insert(new_data_np, 0, new_departments, axis=1)

    items = []
    for row in new_arr:
        items.append(report_row_to_dict(list(row)))

    cursor.close()
    connection.close()
    db.close()

    return {"items": items}


@router.post("/list", summary="报表明细", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def detail_list(form: ListForm, db: Session = Depends(get_db)):
    export = form.export if form.export == 1 else 0
    page = form.page if form.page > 0 else 1
    size = form.size if form.size > 0 else 10
    offset = (page - 1) * size
    try:
        query = get_list_query(form, MzmxModel, db)
        items = query.offset(offset).limit(size).all() if export != 1 else query.all()
        has_next = True if len(items) == size else False
    finally:
        db.close()
    return {
        "items": items,
        "has_next": has_next,
    }


@router.post("/summary", summary="报表明细统计信息", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def summary(form: ListForm, db: Session = Depends(get_db)):
    try:
        data = get_summary_query_params(form, "mzmx")
        row = db.execute(data["statement"], data["params"]).fetchone()
        if row is None:
            row = [0, 0, 0, 0]
        return {
            "total_count": row[0],
            "je": row[1],
            "jeDept": row[2],
            "jePFDept": row[3]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()
