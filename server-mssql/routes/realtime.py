#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import hashlib
import json
import os
import random
import time

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from authentication import AuthChecker, get_current_employee_id
from models import MzmxModel, ZymxModel
from schemas import PayitemReportType, KdysListForm, ReportForm, DeleteListForm, ReportViewForm
from utils.helper import (get_report, combined_report, vertical_sum, report_row_to_dict, get_report_by_kdys,
                          report_row_to_dict_kdys, get_kdys_list_query, get_summary_query_params_by_kdys,
                          get_report_by_kf_items, report_row_to_dict_kf_items, get_report_by_pay_items,
                          get_kf_items_list, get_pay_items_list)
from utils.mssql_client import get_db

router = APIRouter()


@router.post("/get_search_hash", summary="生成搜索HASH", tags=["实时报表"], dependencies=[Depends(AuthChecker())])
def get_search_hash(form: ReportForm, employee_id: str = Depends(get_current_employee_id)):
    lockfile = "./runtime/lock.json"
    if os.path.exists(lockfile):
        raise HTTPException(status_code=400, detail="其他用户正在生成报表，请稍后重试")

    formdata = form.model_dump()
    str_to_hash = f"{time.time()}-{formdata["begin_date"]}-{formdata["end_date"]}-{employee_id}-{random.random()}"
    md5 = hashlib.md5()
    md5.update(str_to_hash.encode("utf-8"))

    # 将版本带在 hash 后面, 列表数据的时候从 hash 中提取版本, 避免增加数据库字段，如果取不到版本号则统一为旧版本
    search_hash = f"{md5.hexdigest()}-{formdata["version"]}"

    with open(lockfile, 'w', encoding='utf-8') as json_file:
        json.dump({
            "employee_id": employee_id,
            "version": formdata["version"],
            "begin_date": formdata["begin_date"],
            "end_date": formdata["end_date"],
            "search_hash": search_hash,
            "created_at": int(time.time())
        }, json_file, ensure_ascii=False, indent=4)

    return {"search_hash": search_hash}


@router.post("/delete_by_search_hash", summary="根据HASH删除明细", tags=["实时报表"],
             dependencies=[Depends(AuthChecker())])
def del_by_search_hash(form: DeleteListForm, db: Session = Depends(get_db)):
    if form.type in ["mzmx", "zymx"]:
        db.execute(text(f"delete from {form.type} where hash='{form.search_hash}'"))
    elif form.type == "all":
        db.execute(text(f"delete from mzmx where hash='{form.search_hash}'"))
        db.execute(text(f"delete from zymx where hash='{form.search_hash}'"))
    db.commit()
    db.close()
    return {"status": "OK"}


@router.post("/merge_report", summary="全院绩效报表", tags=["实时报表"], dependencies=[Depends(AuthChecker())])
def merge_report(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    全院报表
    注意：横向求和在 sql 中实现
    """
    # 1. 获取门诊开单 & 执行报表数据
    data_mzkd = get_report('mzmx', 'cDeptName', 'jeDept', form.search_hash, db)
    data_mzzx = get_report('mzmx', 'cPFDeptName', 'jePFDept', form.search_hash, db)
    data_mz = combined_report(data_mzkd, data_mzzx)

    # 2. 获取住院开单 & 执行报表数据
    data_zykd = get_report('zymx', 'cDeptName', 'jeDept', form.search_hash, db)
    data_zyzx = get_report('zymx', 'cPFDeptName', 'jePFDept', form.search_hash, db)
    data_zy = combined_report(data_zykd, data_zyzx)

    db.close()

    # 3. 根据 op_type(开单/执行) 合并报表并纵向求和，用于前端展示开单和执行的分成小计
    data_kd = combined_report(data_mzkd, data_zykd)
    data_zx = combined_report(data_mzzx, data_zyzx)
    if not data_kd or not data_zx:
        return {"items": []}
    report_kd = vertical_sum(data_kd)
    report_zx = vertical_sum(data_zx)
    items_kd = [report_row_to_dict(list(row)) for row in report_kd]
    items_zx = [report_row_to_dict(list(row)) for row in report_zx]

    # 4. 合并全院报表数据 (门诊 + 住院) 并纵向求和
    data_combined = combined_report(data_mz, data_zy)
    if not data_combined:
        return {"items": []}

    # 按合计金额降序排序
    sorted_data_desc = sorted(data_combined, key=lambda x: x[17], reverse=True)

    report_combined = vertical_sum(sorted_data_desc)
    items = [report_row_to_dict(list(row)) for row in report_combined]

    # 5. 将开单 & 执行的合计字段加入最终报表中，用于前端呈现开单分成和执行分成
    items_dict = {item['科室']: item for item in items}
    for item in items_kd:
        dept_name = item['科室']
        if dept_name in items_dict:
            items_dict[dept_name]['开单分成'] = item['合计']
    for item in items_zx:
        dept_name = item['科室']
        if dept_name in items_dict:
            items_dict[dept_name]['执行分成'] = item['合计']

    # 6. 将最后一行移动到最前面
    items.insert(0, items.pop())

    return {"items": items}


@router.post("/kdys_report", summary="开单医生报表", tags=["实时报表"], dependencies=[Depends(AuthChecker())])
def kdys_report(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    按开单医生查看开单和执行分成报表
    """
    # 1. 获取门诊开单 & 执行报表数据
    data_mzkd = get_report_by_kdys('mzmx', 'cDeptName', 'jeDept', 'kdys', form, db)
    data_mzzx = get_report_by_kdys('mzmx', 'cPFDeptName', 'jePFDept', 'kdys', form, db)

    # 2. 获取住院开单 & 执行报表数据
    data_zykd = get_report_by_kdys('zymx', 'cDeptName', 'jeDept', '开单医生', form, db)
    data_zyzx = get_report_by_kdys('zymx', 'cPFDeptName', 'jePFDept', '开单医生', form, db)

    db.close()

    # 3. 根据 op_type(开单/执行) 合并报表并纵向求和，用于前端展示开单和执行的分成小计
    data_kd = combined_report(data_mzkd, data_zykd)
    data_zx = combined_report(data_mzzx, data_zyzx)

    # 4. 根据开单医生将开单和执行合并成一条记录

    # 创建一个集合，用于存储所有开单医生的名字
    names = set(name for name, _ in data_kd + data_zx)
    if not names:
        return {"items": []}
    rows = []
    for name in names:
        # 查找 data_kd 中对应名字的开单，如果找不到则设为0
        je_kd = next((jeDept for kdys, jeDept in data_kd if kdys == name), 0)
        # 查找 data_zx 中对应名字的开单，如果找不到则设为0
        je_zx = next((jePFDept for kdys, jePFDept in data_zx if kdys == name), 0)
        # 计算总金额并添加到 rows 列表中
        je_sum = je_kd + je_zx
        rows.append([name, je_kd, je_zx, je_sum])

    # 按合计金额降序排序并纵向求和
    sorted_data_desc = sorted(rows, key=lambda x: x[3], reverse=True)
    report_combined = vertical_sum(sorted_data_desc)
    items = [report_row_to_dict_kdys(list(row)) for row in report_combined]

    # 将最后一行合计移动到最前面
    items.insert(0, items.pop())

    return {"items": items}


@router.post("/kdys_list", summary="开单医生明细", tags=["实时报表"], dependencies=[Depends(AuthChecker())])
def kdys_list(form: KdysListForm, db: Session = Depends(get_db)):
    """
    按开单医生查看明细记录
    """
    export = form.export if form.export == 1 else 0
    page = form.page if form.page > 0 else 1
    size = form.size if form.size > 0 else 10
    offset = (page - 1) * size
    try:
        query = get_kdys_list_query(form, MzmxModel, db) \
            if form.type == '门诊' else get_kdys_list_query(form, ZymxModel, db)
        items = query.offset(offset).limit(size).all() if export != 1 else query.all()
        has_next = True if len(items) == size else False
    finally:
        db.close()
    return {
        "items": items,
        "has_next": has_next,
    }


@router.post("/kdys_summary", summary="报表明细统计信息", tags=["门诊绩效"], dependencies=[Depends(AuthChecker())])
def kdys_summary(form: KdysListForm, db: Session = Depends(get_db)):
    try:
        table_name = 'mzmx' if form.type == '门诊' else 'zymx'
        data = get_summary_query_params_by_kdys(form, table_name)
        row = db.execute(data["statement"], data["params"]).fetchone()
        if row is None:
            row = [0, 0, 0, 0]
        return {
            "total_count": row[0],
            "jeDept": row[1],
            "jePFDept": row[2],
            "je": row[3]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.post("/kangfu_report", summary="康复科收费项目执行报表", tags=["实时报表"],
             dependencies=[Depends(AuthChecker())])
def kangfu_report(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    按执行科室查看康复科收费项目报表
    注意：由于康复科项目较多，做了特殊处理，直接查询 isKfItem=1 的记录
    """
    data_combined = []
    if form.report_type == PayitemReportType.all:
        data_mz = get_report_by_kf_items('mzmx_history', form, db)
        data_zy = get_report_by_kf_items('zymx_history', form, db)
        data_combined = combined_report(data_mz, data_zy)
    elif form.report_type == PayitemReportType.menzhen:
        data_combined = get_report_by_kf_items('mzmx_history', form, db)
    elif form.report_type == PayitemReportType.zhuyuan:
        data_combined = get_report_by_kf_items('zymx_history', form, db)
    db.close()

    if not data_combined:
        return {"items": []}

    # 按合计金额降序排序并纵向求和
    sorted_data_desc = sorted(data_combined, key=lambda x: x[4], reverse=True)
    report_combined = vertical_sum(sorted_data_desc)
    items = [report_row_to_dict_kf_items(list(row)) for row in report_combined]

    # 将最后一行合计移动到最前面
    items.insert(0, items.pop())

    return {"items": items}


@router.post("/payitem_report", summary="通用37分收费项目执行报表", tags=["实时报表"],
             dependencies=[Depends(AuthChecker())])
def payitem_report(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    按执行科室查看37分收费费项目报表
    """
    data_combined = []
    if form.report_type == PayitemReportType.all:
        data_mz = get_report_by_pay_items('mzmx_history', form, db)
        data_zy = get_report_by_pay_items('zymx_history', form, db)
        data_combined = combined_report(data_mz, data_zy)
    elif form.report_type == PayitemReportType.menzhen:
        data_combined = get_report_by_pay_items('mzmx_history', form, db)
    elif form.report_type == PayitemReportType.zhuyuan:
        data_combined = get_report_by_pay_items('zymx_history', form, db)
    db.close()

    if not data_combined:
        return {"items": []}

    # 按合计金额降序排序并纵向求和
    sorted_data_desc = sorted(data_combined, key=lambda x: x[4], reverse=True)
    report_combined = vertical_sum(sorted_data_desc)
    items = [report_row_to_dict_kf_items(list(row)) for row in report_combined]

    # 将最后一行合计移动到最前面
    items.insert(0, items.pop())

    return {"items": items}


@router.post("/export_kangfu_list", summary="康复科37分收费项目执行报表 - 导出明细", tags=["历史报表"],
             dependencies=[Depends(AuthChecker())])
def export_kangfu_list(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    康复科37分收费项目执行报表明细
    """
    model_name = MzmxModel if form.report_type == PayitemReportType.menzhen else ZymxModel
    items = get_kf_items_list(form, model_name, db)
    return {"items": items}


@router.post("/export_payitem_list", summary="通用37分收费项目执行报表 - 导出明细", tags=["实时报表"],
             dependencies=[Depends(AuthChecker())])
def export_payitem_list(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    按执行科室查看无痛肠胃镜37分收费费项目报表
    """
    model_name = MzmxModel if form.report_type == PayitemReportType.menzhen else ZymxModel
    items = get_pay_items_list(form, model_name, db)
    return {"items": items}
