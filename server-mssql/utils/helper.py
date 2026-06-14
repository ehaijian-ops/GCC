#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import calendar
import hashlib
import json
import os
import random
import time
from typing import Type

import numpy as np
from fastapi import status, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import text, or_
from sqlalchemy.orm import Session, Query
from sqlalchemy.sql.expression import asc
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from models import MzmxModel, ZymxModel, MzmxHistoryModel, ZymxHistoryModel
from schemas import ListForm, KdysListForm, payment_item_report_config
from schemas import ReportViewForm
from utils.mssql_client import SessionLocal


# 特殊需求：药品 & 耗材 不显示, 全局定义排除的收费项目
EXCLUDED_IDS_OLD = [1, 2, 32, 50] # 老版数据
EXCLUDED_IDS_NEW = [101002, 101006, 101015, 101016] # 新版数据

# 手术费收费项目ID列表
SURGERY_ITEM_IDS_OLD = [30, 74]
SURGERY_ITEM_IDS_NEW = [101008, 101018, 101034] # 手术费, 手术费中医, 手术费-治疗

# 康复医学科ID
KF_DEPT_NUM_OLD = 2209
KF_DEPT_NUM_NEW = 1010023

def get_last_day_of_month_by_year(year: int) -> list:
    if year < 1000 or year > 9999:
        raise ValueError("只支持 1000~9999 之间的年份")

    month_days = {}
    for month in range(1, 13):
        _, days_in_month = calendar.monthrange(year, month)
        month_days[month] = days_in_month

    return ["{:04d}-{:02d}-{:02d}".format(year, month, days) for month, days in month_days.items()]


def generate_search_hash(formdata: dict, employee_id: str) -> str:
    str_to_hash = f"{time.time()}-{formdata["begin_date"]}-{formdata["end_date"]}-{employee_id}-{random.random()}"
    md5 = hashlib.md5()
    md5.update(str_to_hash.encode("utf-8"))
    return f"{int(time.time())}-{md5.hexdigest()}"


def report_row_to_dict_kdys(row: list) -> dict:
    if len(row) != 4:
        raise HTTPException(status_code=400, detail="字段和数据不匹配")
    return {
        "开单医生": row[0],
        "开单分成": row[1],
        "执行分成": row[2],
        "合计": row[3],
    }


def report_row_to_dict_kf_items(row: list) -> dict:
    if len(row) != 5:
        raise HTTPException(status_code=400, detail="字段和数据不匹配")
    return {
        "执行科室": row[0],
        "记录总数": row[1],
        "开单分成": row[2],
        "执行分成": row[3],
        "合计": row[4],
    }


def report_row_to_dict(row: list) -> dict:
    if len(row) != 18:
        raise HTTPException(status_code=400, detail="字段和数据不匹配")
    return {
        "科室": row[0],
        "贵重材料费": row[1],
        "检验费": row[2],
        "中西药费": row[3],
        "材料费": row[4],
        "手术费": row[5],
        "治疗费": row[6],
        "床位费": row[7],
        "挂号费": row[8],
        "病理费": row[9],
        "护理费": row[10],
        "输血费": row[11],
        "输氧费": row[12],
        "诊疗费": row[13],
        "检查费": row[14],
        "麻醉费": row[15],
        "其他类别费用": row[16],
        "合计": row[17]
    }


def is_cwj37_item(code: str) -> int:
    """无痛肠胃镜需要参与37分的收费项目 (cPayItemnum)"""
    codes = ["12030000105", "33010000503", "33010000504", "33010001501", "33010001508", "33010001517"]
    return 1 if code in codes else 0


def is_additional_surgery_fee(code: str) -> int:
    """
    因医保编码设置问题，外科部分住院于术费项目被错误的归类到治疗费，在处理分成报表时需按手术费做对调处理
    医院内部信息受理单日期：2024-05-21
    """
    codes = ["31140005701", "31090500701", "31070200401", "460000013", "460000007"]
    return 1 if code in codes else 0


def is_kf_item(code: str, version: str) -> int:
    """
    判断收费项目代码是否是康复科收费项目
    如果更改这些项目则需要重新生成报表才能准确反应数据
    """
    if version == '20250315':
        codes = ['340100021','340100003','340200006','311400016','340200040','340200002','340200017',
                 '340200039','340200024','340100020','MBBXA002','MBBXA001','HN340200047','HN340200044',
                 '340100012','340100027','HN340200043','34010001703','340200027','340200033','MABX8001','MBBVG001','340100005','340200031',
                 '340200001','340100019','340100025','340200021','340100009','340100014','410000011','440000004',
                 '340200036','430000012','340200012','340200011','340100024','340100007','340200025','340100015',
                 '340200023','450000009','470000005','340200004','440000008','45000000901','340200018',
                 '430000001','430000014','340200008','340100008','340100011','340200010','340200042',
                 '420000008','340200029','340100006','440000002','340200041',
                 '340100002','430000003','430000016','340100001','34010002301','340200019','340200034','340200037',
                 '340100026','340200038','340200028','340200013','430000009','340100022','340100010','430000021',
                 '340200015','340200014','340100013','340100023','340100017','340200030','340200009','340100018',
                 '340200003','340200016','340100016','430000024','340200007','340200005','340200020','340200022',
                 '340100004','340200026','430000011','340200032','340200035']
    else:
        codes = ['410000011', '340200019', '340200038', 'MBLZZ002', 'MAGGM001', '340100011', '340200003', 'HN340200045',
                '340100009', '430000024', '340100008', '340200007', '34010001703', '430000012', 'MAZRG002', '450000009',
                'MBBW6004', 'LEDZX002', '340100010', '340100027', '430000003', '340200016', '340100023', '340200028',
                '340200031',
                '340200004', '340100016', '470000005', '340200039', 'MBLZZ003', 'HN340200047', '340200010', '340100015',
                '340100002', 'MAZW6005', '340100012', 'HN340200046', 'MAEYR001', 'MBLZZ001', '340200018', '340200001',
                'MAZXU001',
                '340200041', '34010002301', '340200006', '340200026', 'MAZW6004', '340100024', 'MACZY002', 'MBZCA001',
                'MAEBZ001',
                '340200008', '430000001', '340200029', '430000011', 'MAZW6003', '430000009', '340200022', 'HN340100028',
                'MAHZZ001', '340200027', 'MBBW6005', '340200034', 'MABX8001', 'MAZX8001', '340200005', '340100003',
                'MBBXA001',
                'MBBVG001', '420000008', '340200037', '340100005', '340100006', '430000014', 'MBBXA002', '340200030',
                '340200017',
                'MBKZX007', '340200012', '340200002', 'MAMZY004', '340200024', 'MAZZZ001', 'MBKZX001', '340100025',
                '340100026',
                '45000000901', '340100004', '340200042', 'MBCZX005', 'HN340200043', '340200021', '340100021', '340100001',
                '340100018', '311400016', '340200013', '340100019', '340200009', 'MBBZX018', '440000004', '430000016',
                '440000008',
                '340200015', '340200014', '340200011', '340100022', '340200033', '340200036', 'MAMZY005', '340200020',
                '3401',
                'LEBYR003', '340100014', 'LECZX003', 'MBZRG001', 'MAGGA001', '430000021', '340200035', '341400016',
                '340100007',
                '340200025', '340100017', 'MAZW6002', '340100020', '440000002', '340200040', 'HN340200044', 'MAMZY002',
                'MAZRG001',
                '340100013', '3402', '340200032', '340200023']
    return 1 if code in codes else 0


def clear_lock():
    """删除死锁"""
    lockfile = "./runtime/lock.json"
    if not os.path.exists(lockfile):
        return
    with open(lockfile, 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)
    if int(time.time()) - data["created_at"] > 3600:
        os.remove(lockfile)


def clear_mzmx():
    clear_data('mzmx')


def clear_zymx():
    clear_data('zymx')


def clear_data(table_name: str):
    """自动删除历史数据，未使用"""
    if table_name not in ["mzmx", "zymx"]:
        return

    db = SessionLocal()
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()

    limit = 1000
    sql = (f"SELECT * FROM (SELECT TOP {limit} id, hash, ROW_NUMBER() OVER (ORDER BY ID) AS rn FROM {table_name}) "
           f"as subquery WHERE rn = {limit}")

    try:
        cursor.execute(sql)
        data = cursor.fetchone()
        connection.commit()

        if data is None:
            return

        keep_time = os.getenv("LOG_KEEP_TIME")
        pk_id, search_hash, row_number = list(data)
        # TODO: created_at 为空时会卡住，待优化
        created_at = search_hash.split("-")[0]
        exists_time = int(time.time()) - int(created_at)
        if exists_time > int(keep_time):
            sql = f"delete from {table_name} where id <= {pk_id} or hash='{search_hash}'"
            print(f"删除历史数据: {sql}")
            cursor.execute(sql)
            connection.commit()
    except Exception as e:
        print(f"删除历史数据异常: {e}")
    finally:
        cursor.close()
        connection.close()
        db.close()


def get_user_permission_hash(employee_id: str, db: Session) -> str:
    sql = f"select [科室名称] FROM [骨糖_骨科收入人员和科室收入对应表] where [对应工号] like '%{employee_id}%' ORDER BY [表ID] ASC"
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()
    cursor.execute(sql)
    rows = cursor.fetchall()
    dept_str = "".join([list(row)[0] for row in rows])
    md5 = hashlib.md5()
    md5.update(dept_str.encode("utf-8"))
    permission_hash = md5.hexdigest()
    return permission_hash


def get_report(table_name: str, department_field: str, je_field: str, search_hash: str, db: Session) -> list:
    """
    支持获取四个报表数据
    1. 门诊开单
    2. 门诊执行
    3. 住院开单
    4. 住院执行
    """
    # 从 hash 中提取版本号，如果取不到版本号则统一为旧版本
    version = search_hash.split("-")[-1]
    
    # [2025.8.22]需求2: 
    # 因医保政策改变，财务分类已调整，如麻醉费，拆分为手术费-麻醉、治疗费-麻醉、检查费-麻醉等，导致查看科室总的收入数据时，麻醉费、检查费等费用金额有误。
    # 具体分类如下：
    # 检查费：检查费 101013 / 检查费-CT 101026 / 检查费-DR 101028 / 检查费-MR 101024 / 检查费-病理 101025 / 检查费-超声 101027 / 检查费-肌电图 101022 / 检查费-脑电图 101023 / 检查费-心电图 101030 / 检查费-消化内镜 101021 
    # 麻醉费：治疗费-麻醉 101032 / 检查费-麻醉 101033 / 手术费-麻醉 101029
    # 治疗费：治疗费 101014 / 治疗费-中医 101020
    # 手术费：手术费 101008 / 手术费-中医 101018 / 手术费-治疗 101034
    # 根据上述需求，调整新版的统计报表的SQL语句，在正确的类目下包含正确的收费项目
    
    if version == '20250315':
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
                sum(isnull(case when cChItemnum  not in (101006,101012,101015,101016,101002,101008,101018,101034,101014,101020,101004,101005,101001,101003,101011,101010,101007,101013,101021,101022,101023,101024,101025,101026,101027,101028,101030,101009,101032,101033,101029) then {je_field} end,0)) AS 其他类别费用,
                sum({je_field}) AS 合计
            FROM {table_name}
            WHERE hash='{search_hash}' AND type='合并'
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
                sum(isnull(case when cChItemnum  not in  (32,12,1,2,50,30,10,41,4,62,42,16,17, 31,11,28) then {je_field} end,0)) AS 其他类别费用,
                sum({je_field}) AS 合计
            FROM {table_name}
            WHERE hash='{search_hash}' AND type='合并'
            GROUP BY {department_field}
            ORDER BY {department_field} ASC
            """

    return [list(row) for row in db.execute(text(sql)).fetchall()]


def combined_report(data_mz: list, data_zy: list) -> list:
    """
    注意：第一列是字符串，科室名称或开单医生名称
    1. 将开单和执行的报表按科室相加
    2. 将门诊和住院的报表按科室相加
    3. 将开单和执行的报表按开单医生相加
    """
    if len(data_mz) == 0:
        return data_zy
    if len(data_zy) == 0:
        return data_mz

    # 提取费用数据并转换为NumPy数组
    fees_mz = np.array([row[1:] for row in data_mz])
    fees_zy = np.array([row[1:] for row in data_zy])

    # 创建一个空字典来存储相加后的费用
    combined_fees = {}

    # 遍历两个数组，将相同科室的费用相加
    for i in range(len(data_mz)):
        dept_a = data_mz[i][0]
        for j in range(len(data_zy)):
            dept_b = data_zy[j][0]
            if dept_a == dept_b:
                # 交集相加
                combined_fees[dept_a] = fees_mz[i] + fees_zy[j]
                break

    # 差集直接填入合并数据即可
    for i in range(len(data_mz)):
        dept_a = data_mz[i][0]
        if dept_a not in combined_fees:
            combined_fees[dept_a] = fees_mz[i]
    for i in range(len(data_zy)):
        dept_b = data_zy[i][0]
        if dept_b not in combined_fees:
            combined_fees[dept_b] = fees_zy[i]

    return [[dept] + list(fees) for dept, fees in combined_fees.items()]


def vertical_sum(data: list) -> list:
    """
    对二维数组 data 进行纵向求和, 其中 data 第一列是字符串，无需处理，原样返回
    """
    departments = np.array(data)[:, 0]  # 取第一列的字符串备用， 科室名称或开单医生
    values = np.array(data)[:, 1:]  # 数值部分备用
    column_sums = np.sum(values, axis=0)  # 对数值部分进行纵向求和
    new_data_np = np.vstack((values, column_sums))  # 将求和结果附加到数据部分的最后一行
    new_departments = np.append(departments, "合计")  # 第一列的最后一行添加 “合计” 项，与数据行数保持一致
    new_arr = np.insert(new_data_np, 0, new_departments, axis=1)
    return list(new_arr)


def get_list_query(form: ListForm, model_name: Type[MzmxModel | ZymxModel | MzmxHistoryModel | ZymxHistoryModel],
                   db: Session) -> Query:
    """
    根据 ListForm 对象中的参数，获取列表查询对象
    特殊需求：药品 & 耗材 不显示
    """
    # 从 hash 中提取版本号，如果取不到版本号则统一为旧版本
    version = form.search_hash.split("-")[-1]
    excluded_ids = EXCLUDED_IDS_NEW if version == '20250315' else EXCLUDED_IDS_OLD

    if form.department_name is not None and form.department_name != "合计":
        if form.type == "开单":
            query = (db.query(model_name).order_by(asc("ID"))
                     .filter(model_name.cChItemnum.notin_(excluded_ids))
                     .filter_by(hash=form.search_hash, cDeptName=form.department_name, type="合并"))
        else:
            query = (db.query(model_name).order_by(asc("ID"))
                     .filter(model_name.cChItemnum.notin_(excluded_ids))
                     .filter_by(hash=form.search_hash, cPFDeptName=form.department_name, type="合并"))
    else:
        # 查看所有明细，不区分开单和执行，即无论 form.type 传入什么，列表都是一样的
        query = (db.query(model_name).order_by(asc("ID")).filter_by(hash=form.search_hash, type="合并"))

    return query


def get_summary_query_params(form: ListForm, table_name: str) -> dict:
    """
    根据 ListForm 对象中的参数，获取小计的查询语句和参数
    特殊需求：药品 & 耗材 不显示
    """
    # 从 hash 中提取版本号，如果取不到版本号则统一为旧版本
    version = form.search_hash.split("-")[-1]
    excluded_ids = EXCLUDED_IDS_NEW if version == '20250315' else EXCLUDED_IDS_OLD

    # 查看指定科室的统计
    if form.department_name is not None and form.department_name != "合计":
        department_field = "cDeptName" if form.type == "开单" else "cPFDeptName"
        sql = text(f"""select count(1) as total_count, sum(je) as je, sum(jeDept) as jeDept, sum(jePFDept) as jePFDept 
            from {table_name} where hash=:hash and {department_field}=:department_name and type='合并'
            and cChItemnum not in ({','.join(map(str, excluded_ids))})""")
        return {"statement": sql, "params": {"hash": form.search_hash, "department_name": form.department_name}}

    # 查看所有明细的统计，不区分开单和执行，即无论 form.type 传入什么，列表都是一样的
    sql = text(f"""select count(1) as total_count, sum(je) as je, sum(jeDept) as jeDept, sum(jePFDept) as jePFDept 
        from {table_name} where hash=:hash and type='合并' and cChItemnum not in ({','.join(map(str, excluded_ids))})""")
    return {"statement": sql, "params": {"hash": form.search_hash}}


def get_report_by_kdys(table_name: str, department_field: str, je_field: str, kdys_field: str, form: ReportViewForm,
                       db: Session) -> list:
    """
    按开单医生+科室维度获取报表数据，支持以下两个报表
    1. 门诊
    2. 住院
    """
    condition = f" and {department_field}=:department " if form.department is not None else ""
    sql = text(f"""select {kdys_field}, sum({je_field}) as je 
        from {table_name} where hash=:hash and type='合并' {condition} 
        group by {kdys_field} order by {kdys_field} ASC""")
    rows = db.execute(sql, {"hash": form.search_hash, "department": form.department}).fetchall()
    return [list(row) for row in rows]


def get_kdys_list_query(form: KdysListForm,
                        model_name: Type[MzmxModel | ZymxModel | MzmxHistoryModel | ZymxHistoryModel],
                        db: Session) -> Query:
    """
    根据 KdysListForm 对象中的参数，获取列表查询对象
    特殊需求：药品 & 耗材 不显示
    """
    # 从 hash 中提取版本号，如果取不到版本号则统一为旧版本
    version = form.search_hash.split("-")[-1]
    excluded_ids = EXCLUDED_IDS_NEW if version == '20250315' else EXCLUDED_IDS_OLD
    if form.type == "门诊":
        query = (db.query(model_name).order_by(asc("ID"))
                 .filter(model_name.cChItemnum.notin_(excluded_ids))
                 .filter_by(hash=form.search_hash, kdys=form.kdys, type="合并"))
    else:
        query = (db.query(model_name).order_by(asc("ID"))
                 .filter(model_name.cChItemnum.notin_(excluded_ids))
                 .filter_by(hash=form.search_hash, 开单医生=form.kdys, type="合并"))
    if form.department is not None:
        condition1 = model_name.cDeptName == form.department
        condition2 = model_name.cPFDeptName == form.department
        query = query.filter(or_(condition1, condition2))

    return query


def get_summary_query_params_by_kdys(form: KdysListForm, table_name: str) -> dict:
    """
    按开单医生维度获取小计数据，支持以下两个维度
    1. 门诊
    2. 住院
    """
    # 从 hash 中提取版本号，如果取不到版本号则统一为旧版本
    version = form.search_hash.split("-")[-1]
    excluded_ids = EXCLUDED_IDS_NEW if version == '20250315' else EXCLUDED_IDS_OLD
    kdys_field = "kdys" if form.type == "门诊" else "开单医生"
    add_condition1 = f"and {kdys_field}=:kdys" if form.kdys is not None else f"and {kdys_field} is null"
    add_condition2 = "and (cDeptName=:department or cPFDeptName=:department)" if form.department is not None else ""
    sql = text(f"""select count(1) as total, sum(jeDept) as je_kd, sum(jePFDept) as je_zx, sum(je) as je
            from {table_name} where hash=:hash and type='合并' {add_condition1} {add_condition2} 
            and cChItemnum not in ({','.join(map(str, excluded_ids))})""")
    return {"statement": sql,
            "params": {"hash": form.search_hash, "kdys": form.kdys, "department": form.department}}


def get_report_by_kf_items(table_name: str, form: ReportViewForm, db: Session) -> list:
    """
    按执行科室查看康复科收费项目报表
    """
    sql = text(f"""select cPFDeptName, count(1) as total, sum(jeDept) as jeDept, sum(jePFDept) as jeDept, sum(je) as je 
        from {table_name} where hash=:hash and type='合并' and isKfItem=1 group by cPFDeptName order by cPFDeptName ASC""")
    rows = db.execute(sql, {"hash": form.search_hash, "department": form.department}).fetchall()
    return [list(row) for row in rows]


def get_report_by_pay_items(table_name: str, form: ReportViewForm, db: Session) -> list:
    """
    按执行科室查看37分收费费项目报表
    """
    report = next((item for item in payment_item_report_config if item["id"] == form.payment_item_report_id), None)
    if report is None:
        return []
    id_string = f"'{"', '".join(report["items"].keys())}'"
    sql = text(f"""select cPFDeptName, count(1) as total, sum(jeDept) as jeDept, sum(jePFDept) as jeDept, sum(je) as je 
        from {table_name} where hash=:hash and type='合并' 
        and cPayItemnum in ({id_string}) 
        group by cPFDeptName order by cPFDeptName ASC""")
    rows = db.execute(sql, {"hash": form.search_hash, "department": form.department}).fetchall()
    return [list(row) for row in rows]


def get_kf_items_list(form: ReportViewForm,
                      model_name: Type[MzmxModel | ZymxModel | MzmxHistoryModel | ZymxHistoryModel],
                      db: Session) -> list:
    """
    按执行科室查看康复科收费项目明细
    """
    return (db.query(model_name).order_by(asc("ID"))
            .filter_by(hash=form.search_hash, type="合并", isKfItem=1).all())


def get_pay_items_list(form: ReportViewForm,
                       model_name: Type[MzmxModel | ZymxModel | MzmxHistoryModel | ZymxHistoryModel],
                       db: Session) -> list:
    """
    执行科室报表明细列表查询
    """
    report = next((item for item in payment_item_report_config if item["id"] == form.payment_item_report_id), None)
    if report is None:
        return []
    return (db.query(model_name).order_by(asc("ID"))
            .filter(model_name.cPayItemnum.in_([str(item_num) for item_num in report["items"].keys()]))
            .filter_by(hash=form.search_hash, type="合并").all())


def generate_signature(params: dict, secret_key: str) -> str:
    """生成签名"""
    param_string = "&".join(f"{k}={v}" for k, v in sorted(params.items()))
    signature_string = f"{param_string}&secret_key={secret_key}"
    signature = hashlib.md5(signature_string.encode()).hexdigest()
    return signature


def verify_signature(params: dict, signature: str) -> bool:
    """验证签名"""
    secret_key = os.getenv("API_SECRET_KEY")
    computed_signature = generate_signature(params, secret_key)
    return computed_signature == signature


class SignatureMiddleware(BaseHTTPMiddleware):
    """
    签名验证中间件
    TODO: 下挂子应用的方式开放API接口
    """

    async def dispatch(self, request: Request, call_next):

        # 仅 open 接口签名验证
        if request.scope["path"].startswith("/api/open"):
            # 从请求头或其他位置获取签名和时间戳
            signature = request.headers.get("Signature")
            timestamp = request.headers.get("Timestamp")

            # 验证时间戳是否在合理范围内（可选，用于防止重放攻击）
            if timestamp is None or abs(int(timestamp) - time.time()) > 30:
                return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content={"detail": "Invalid timestamp"})

            params = await request.json()
            params.update({"timestamp": timestamp})
            if not verify_signature(params, signature):
                return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content={"detail": "Invalid signature"})

        # 调用下一个中间件或视图函数
        response = await call_next(request)

        # 可以修改响应，例如添加 header
        # response.headers["X-Processed-By"] = "SignatureMiddleware"

        return response
