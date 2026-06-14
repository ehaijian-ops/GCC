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
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import asc, desc

from authentication import AuthChecker, get_current_employee_id
from models import ReportHistoryModel, MzmxHistoryModel, ZymxHistoryModel
from schemas import PayitemReportType, ReportViewForm, KdysListForm, ListForm as DetailListForm
from utils.helper import (get_last_day_of_month_by_year, get_user_permission_hash,
                          get_list_query, get_summary_query_params, get_report, combined_report,
                          vertical_sum, report_row_to_dict, get_report_by_kdys, report_row_to_dict_kdys,
                          get_kdys_list_query, get_summary_query_params_by_kdys,
                          get_report_by_kf_items, report_row_to_dict_kf_items, get_report_by_pay_items,
                          get_kf_items_list, get_pay_items_list, EXCLUDED_IDS_NEW, EXCLUDED_IDS_OLD)
from utils.mssql_client import get_db

router = APIRouter()


class CreateForm(BaseModel):
    """创建报表表单"""
    version: str
    year: int
    month: int
    begin_date: str
    end_date: str
    memo: str


class StoreForm(BaseModel):
    """临时的合并明细转持久化明细表单"""
    version: str
    year: int
    month: int
    search_hash: str


class ListForm(BaseModel):
    """列表查询表单"""
    year: int
    employee_id: Optional[str] = "6666"


class DeleteForm(BaseModel):
    """删除表单"""
    search_hash: str


def get_mzmx_store_sql(search_hash: str) -> str:
    columns = [
        "type", "jkdate", "ddate", "num", "cOptype", "cInClass", "cChItem", "cChItemnum", "CR", "cDeptNum",
        "cPFDeptNum", "cDeptName", "cPFDeptName", "je", "jeDept", "jePFDept", "Price", "cPayMent", "cPayMentnum",
        "cPayItem", "cPayItemnum", "cPayItemName", "cCasher", "cCasherNum", "cdeptnumbm", "cdeptnamebm", "state",
        "kdys", "合并科室", "hash", "isKfItem"
    ]
    columns_string = ', '.join(columns)
    sql = (f"INSERT INTO mzmx_history ({columns_string}) SELECT {columns_string} "
           f"FROM mzmx WHERE hash='{search_hash}' AND type='合并'")

    return sql


def get_zymx_store_sql(search_hash: str) -> str:
    columns = [
        "type", "jkdate", "ddate", "num", "cOptype", "cInClass", "cChItem", "cChItemnum", "CR", "cDeptNum",
        "cPFDeptNum", "cDeptName", "cPFDeptName", "je", "jeDept", "jePFDept", "Price", "cPayMent", "cPayMentnum",
        "cPayItem", "cPayItemnum", "cPayItemName", "cCasher", "cCasherNum", "state", "合并科室",
        "hash", "开单医生", "yzid", "isKfItem", "num2", "开单医生工号", "住院号", "手术医生编码", "手术医生名称"
    ]
    columns_string = ', '.join(columns)
    sql = (f"INSERT INTO zymx_history ({columns_string}) SELECT {columns_string} "
           f"FROM zymx WHERE hash='{search_hash}' AND type='合并'")

    return sql


@router.post("/get_permission_hash", summary="获取当前用户的权限HASH", tags=["历史报表"],
             dependencies=[Depends(AuthChecker())])
def get_permission_hash(employee_id: str = Depends(get_current_employee_id),
                        db: Session = Depends(get_db)):
    """
    用于校验当前用户是否有权限查看历史报表，因为历史报表生成的时候此用户的权限可能不一样
    """
    try:
        permission_hash = get_user_permission_hash(employee_id, db)
    finally:
        db.close()

    return {"permission_hash": permission_hash}


@router.post("/get_search_hash", summary="为按月创建报表并持久化储存生成搜索HASH", tags=["历史报表"],
             dependencies=[Depends(AuthChecker())])
def get_search_hash(form: CreateForm, employee_id: str = Depends(get_current_employee_id),
                    db: Session = Depends(get_db)):
    """
    支持多版本报表生成
    """
    # 检查锁
    lockfile = "./runtime/lock.json"
    if os.path.exists(lockfile):
        raise HTTPException(status_code=400, detail="其他用户正在生成报表，请稍后重试")

    # 写入 lockfile
    md5 = hashlib.md5()
    str_to_hash = f"{time.time()}-{form.begin_date}-{form.end_date}-{employee_id}-{random.random()}"
    md5.update(str_to_hash.encode("utf-8"))

    # 将版本带在 hash 后面, 列表数据的时候从 hash 中提取版本, 避免增加数据库字段，如果取不到版本号则统一为旧版本
    search_hash = f"{md5.hexdigest()}-{form.version}"
    with open(lockfile, 'w', encoding='utf-8') as json_file:
        json.dump({
            "employee_id": employee_id,
            "begin_date": form.begin_date,
            "end_date": form.end_date,
            "search_hash": search_hash,
            "created_at": int(time.time())
        }, json_file, ensure_ascii=False, indent=4)


    form.memo = f"{'新版' if form.version == '20250315' else '旧版'}数据: {form.begin_date} 至 {form.end_date} ({form.memo if form.memo else '无备注'})"

    try:
        # 获取权限HASH
        permission_hash = get_user_permission_hash(employee_id, db)

        # 查找初始报表记录，如果初始记录已生成报表，则创建新的报表版本
        model = db.query(ReportHistoryModel).with_for_update().filter(
            ReportHistoryModel.year == form.year,
            ReportHistoryModel.month == form.month,
            ReportHistoryModel.employee_id == employee_id,
            ReportHistoryModel.hash.is_(None)).first()
        if model is None:
            count = db.query(ReportHistoryModel).filter_by(
                year=form.year,
                month=form.month,
                employee_id=employee_id,
            ).count()
            if count >= 10:
                os.remove(lockfile)
                raise HTTPException(status_code=400, detail="历史报表数量最多创建 10 个，请删除后重试")

            new_model = ReportHistoryModel(
                year=form.year,
                month=form.month,
                employee_id=employee_id,
                begin_date=form.begin_date,
                end_date=form.end_date,
                memo=form.memo,
                hash=search_hash,
                permission_hash=permission_hash,
                create_at=int(time.time())
            )
            db.add(new_model)
        else:
            update_sql = text("""update tz_report_history set count_mz=0, count_zy=0,
                je_sum=0, je_kd=0, je_zx=0, je_mzkd=0, je_mzzx=0, je_zykd=0, je_zyzx=0,
                memo=:memo, hash=:hash, permission_hash=:permission_hash, create_at=:create_at
                where year=:year and month=:month and employee_id=:employee_id""")
            db.execute(update_sql, {
                "hash": search_hash, "permission_hash": permission_hash,
                "year": form.year, "month": form.month, "employee_id": employee_id,
                "memo": form.memo, "create_at": int(time.time())
            })
        db.commit()

        # TODO: 使用模型更新数据，有时无法正常执行，待处理
        # 重置统计字段并更新权限 hash
        # model.count_mz = 0
        # model.count_zy = 0
        # model.je_sum = 0
        # model.je_kd = 0
        # model.je_zx = 0
        # model.je_mzkd = 0
        # model.je_mzzx = 0
        # model.je_zykd = 0
        # model.je_zyzx = 0
        # model.hash = search_hash  # 唯一
        # model.permission_hash = permission_hash
        # db.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

    return {"search_hash": search_hash}


@router.post("/store", summary="持久化储存历史记录", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def store_history(form: StoreForm, employee_id: str = Depends(get_current_employee_id),
                  db: Session = Depends(get_db)):
    """将实时报表转存到持久化的历史报表明细中"""
    try:
        excluded_ids = EXCLUDED_IDS_NEW if form.version == '20250315' else EXCLUDED_IDS_OLD

        sql_mzmx = get_mzmx_store_sql(form.search_hash)
        db.execute(text(sql_mzmx))
        db.commit()

        sql_zymx = get_zymx_store_sql(form.search_hash)
        db.execute(text(sql_zymx))
        db.commit()

        # 特殊需求：药品 & 耗材 不显示
        sql = text(f"""select count(1) as total, sum(jeDept) as jeDept, sum(jePFDept) as jePFDept
            from mzmx_history where hash=:hash and type='合并' and cChItemnum not in ({','.join(map(str, excluded_ids))})""")
        summary_mzmx = db.execute(sql, {"hash": form.search_hash}).fetchone()
        
        sql = text(f"""select count(1) as total, sum(jeDept) as jeDept, sum(jePFDept) as jePFDept
            from zymx_history where hash=:hash and type='合并' and cChItemnum not in ({','.join(map(str, excluded_ids))})""")
        summary_zymx = db.execute(sql, {"hash": form.search_hash}).fetchone()
        
        # 如果查询无结果，设置默认值避免NoneType相加
        if summary_mzmx is None or None in summary_mzmx:
            count_mz = 0
            je_mzkd = 0
            je_mzzx = 0
        else:
            count_mz = summary_mzmx[0] or 0
            je_mzkd = summary_mzmx[1] or 0
            je_mzzx = summary_mzmx[2] or 0
            
        if summary_zymx is None or None in summary_zymx:
            count_zy = 0
            je_zykd = 0
            je_zyzx = 0
        else:
            count_zy = summary_zymx[0] or 0
            je_zykd = summary_zymx[1] or 0
            je_zyzx = summary_zymx[2] or 0

        je_kd = je_mzkd + je_zykd
        je_zx = je_mzzx + je_zyzx
        je_sum = je_kd + je_zx

        update_sql = text("""update tz_report_history set count_mz=:count_mz, count_zy=:count_zy,
            je_sum=:je_sum, je_kd=:je_kd, je_zx=:je_zx,
            je_mzkd=:je_mzkd, je_mzzx=:je_mzzx, je_zykd=:je_zykd, je_zyzx=:je_zyzx
            where year=:year and month=:month and employee_id=:employee_id and hash=:hash""")
        db.execute(update_sql, {
            "count_mz": count_mz, "count_zy": count_zy,
            "je_sum": je_sum, "je_kd": je_kd, "je_zx": je_zx,
            "je_mzkd": je_mzkd, "je_mzzx": je_mzzx, "je_zykd": je_zykd, "je_zyzx": je_zyzx,
            "year": form.year, "month": form.month, "employee_id": employee_id, "hash": form.search_hash
        })
        db.commit()

        # TODO：走模型无法更新
        # model = db.query(ReportHistoryModel).with_for_update().filter(
        #     ReportHistoryModel.year == form.year,
        #     ReportHistoryModel.month == form.month,
        #     ReportHistoryModel.employee_id == employee_id,
        #     ReportHistoryModel.hash == form.search_hash).first()
        # if model is None:
        #     raise HTTPException(status_code=400, detail="历史记录不存在")
        #
        # model.count_mz = 10000
        # model.je_sum = 999.8271
        #
        # print(model.__dict__)
        # db.commit()

        sql = text("delete from mzmx where hash=:hash")
        db.execute(sql, {"hash": form.search_hash})
        sql = text("delete from zymx where hash=:hash")
        db.execute(sql, {"hash": form.search_hash})
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

    return {"status": "OK"}


@router.post("/delete", summary="删除报表", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def delete_history(form: DeleteForm, employee_id: str = Depends(get_current_employee_id),
                   db: Session = Depends(get_db)):
    try:
        # 使用执行原生SQL语句方式，避免ORM更新或删除多行记录时的问题
        # 1. 获取记录数量，判断是否存在
        count_sql = text("SELECT COUNT(1) FROM tz_report_history WHERE hash = :hash AND employee_id = :employee_id")
        result = db.execute(count_sql, {"hash": form.search_hash, "employee_id": employee_id}).scalar()
        
        if result == 0:
            raise HTTPException(status_code=400, detail="历史记录不存在")
            
        # 2. 获取第一条记录的年月信息，用于检查是否需要将记录转为初始状态
        info_sql = text("SELECT TOP 1 year, month FROM tz_report_history WHERE hash = :hash AND employee_id = :employee_id")
        record = db.execute(info_sql, {"hash": form.search_hash, "employee_id": employee_id}).fetchone()
        year, month = record[0], record[1]
        
        # 3. 检查该年月是否只有这一个报表版本
        version_count_sql = text("""
            SELECT COUNT(1) FROM tz_report_history 
            WHERE year = :year AND month = :month AND employee_id = :employee_id
        """)
        version_count = db.execute(version_count_sql, {
            "year": year, "month": month, "employee_id": employee_id
        }).scalar()
        
        if version_count == 1:
            # 如果是唯一版本，重置统计字段并清空hash
            reset_sql = text("""
                UPDATE tz_report_history SET 
                count_mz = 0, count_zy = 0, je_sum = 0, je_kd = 0, je_zx = 0,
                je_mzkd = 0, je_mzzx = 0, je_zykd = 0, je_zyzx = 0,
                hash = NULL, permission_hash = NULL
                WHERE hash = :hash AND employee_id = :employee_id
            """)
            db.execute(reset_sql, {"hash": form.search_hash, "employee_id": employee_id})
        else:
            # 如果有多个版本，直接删除匹配的版本
            delete_sql = text("DELETE FROM tz_report_history WHERE hash = :hash AND employee_id = :employee_id")
            db.execute(delete_sql, {"hash": form.search_hash, "employee_id": employee_id})
        
        # 4. 删除关联的历史明细数据
        db.execute(text("DELETE FROM mzmx_history WHERE hash = :hash"), {"hash": form.search_hash})
        db.execute(text("DELETE FROM zymx_history WHERE hash = :hash"), {"hash": form.search_hash})
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

    return {"status": "OK"}


@router.post("/list", summary="历史明细", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def list_history(form: ListForm, employee_id: str = Depends(get_current_employee_id),
                 db: Session = Depends(get_db)):
    """获取指定年份的按月报表，不存在时直接创建列表"""
    year = form.year
    if year < 1000 or year > 9999:
        raise HTTPException(status_code=400, detail="只支持 1000~9999 之间的年份")

    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(f"select count(1) from tz_report_history where year={year} and employee_id='{employee_id}'")
        row = cursor.fetchone()
        total = list(row)[0]
        if total == 0:
            end_days = get_last_day_of_month_by_year(year)
            month = 0
            for end_date in end_days:
                month = month + 1
                new_model = ReportHistoryModel(
                    year=year,
                    month=month,
                    employee_id=employee_id,
                    begin_date="{:04d}-{:02d}-01".format(year, month),
                    end_date=end_date,
                    hash=None,  # None 表示此时尚未生成报表
                    permission_hash=None,  # 生成报表时候计算，用于后续提醒权限变更，报表过期，引导用户删除报表重新生成
                    create_at=int(time.time())
                )
                db.add(new_model)
            db.commit()

        query = (db.query(ReportHistoryModel)
                 .order_by(asc(ReportHistoryModel.month), desc(ReportHistoryModel.create_at))
                 .filter(ReportHistoryModel.year == year, ReportHistoryModel.employee_id == employee_id))
        items = query.all()

        items_dict = [item.__dict__ for item in items]

        # 分组：将副本列入 children 字段, 以提供前端树状展示
        final_items = []
        processed = {}
        for item in items_dict:
            year = item["year"]
            month = item["month"]
            key = (year, month)
            if key not in processed:
                new_entry = item.copy()
                new_entry["children"] = []
                final_items.append(new_entry)

                # 引用同一个变量，方便后面追加子项
                processed[key] = new_entry
            else:
                new_entry = item.copy()
                new_entry['is_sub'] = 1
                processed[key]['children'].append(new_entry)

        # 删除空 children 字段
        for entry in final_items:
            if not entry['children']:
                entry.pop('children')

        # 纵向求和：合计
        summary_row = {
            "id": 0,
            "year": "合计",
            "month": "-",
            "employee_id": None,
            "count_mz": 0,
            "count_zy": 0,
            "je_sum": 0,
            "je_kd": 0,
            "je_zx": 0,
            "je_mzkd": 0,
            "je_mzzx": 0,
            "je_zykd": 0,
            "je_zyzx": 0,
            "begin_date": None,
            "end_date": None,
            "memo": None,
            "hash": None,
            "permission_hash": None,
            "create_at": 0
        }

        # TODO: 可优化为从 final_items 直接取值
        # 由于同一个月支持多个报表版本，合计只统计最新的一个版本的数据
        exists_months = []
        for item in items_dict:
            item["children"] = summary_row
            if item["month"] in exists_months:
                continue
            exists_months.append(item["month"])
            summary_row["count_mz"] += item["count_mz"]
            summary_row["count_zy"] += item["count_zy"]
            summary_row["je_sum"] += item["je_sum"]
            summary_row["je_kd"] += item["je_kd"]
            summary_row["je_zx"] += item["je_zx"]
            summary_row["je_mzkd"] += item["je_mzkd"]
            summary_row["je_mzzx"] += item["je_mzzx"]
            summary_row["je_zykd"] += item["je_zykd"]
            summary_row["je_zyzx"] += item["je_zyzx"]

        # 将合计放在第一行
        final_items.insert(0, summary_row)
    finally:
        cursor.close()
        connection.close()
        db.close()

    return {"items": final_items}


@router.post("/list_for_iframe", summary="历史明细外部嵌入页面", tags=["历史报表"])
def list_history_for_iframe(form: ListForm, db: Session = Depends(get_db)):
    """内网其他系统嵌入历史报表数据，无安全校验"""
    year = form.year
    if year < 1000 or year > 9999:
        raise HTTPException(status_code=400, detail="只支持 1000~9999 之间的年份")

    employee_id = form.employee_id
    connection = db.connection().engine.raw_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(f"select count(1) from tz_report_history where year={year} and employee_id='{employee_id}'")
        row = cursor.fetchone()
        total = list(row)[0]
        if total == 0:
            end_days = get_last_day_of_month_by_year(year)
            month = 0
            for end_date in end_days:
                month = month + 1
                new_model = ReportHistoryModel(
                    year=year,
                    month=month,
                    employee_id=employee_id,
                    begin_date="{:04d}-{:02d}-01".format(year, month),
                    end_date=end_date,
                    hash=None,  # None 表示此时尚未生成报表
                    permission_hash=None,  # 生成报表时候计算，用于后续提醒权限变更，报表过期，引导用户删除报表重新生成
                    create_at=int(time.time())
                )
                db.add(new_model)
            db.commit()

        query = (db.query(ReportHistoryModel)
                 .order_by(asc(ReportHistoryModel.month), desc(ReportHistoryModel.create_at))
                 .filter(ReportHistoryModel.year == year, ReportHistoryModel.employee_id == employee_id))
        items = query.all()

        items_dict = [item.__dict__ for item in items]

        # 纵向求和：合计
        summary_row = {
            "id": 0,
            "year": "合计",
            "month": "-",
            "employee_id": None,
            "count_mz": 0,
            "count_zy": 0,
            "je_sum": 0,
            "je_kd": 0,
            "je_zx": 0,
            "je_mzkd": 0,
            "je_mzzx": 0,
            "je_zykd": 0,
            "je_zyzx": 0,
            "begin_date": None,
            "end_date": None,
            "memo": None,
            "hash": None,
            "permission_hash": None,
            "create_at": 0
        }

        # 由于同一个月支持多个报表版本，合计只统计最新的一个版本的数据
        exists_months = []
        for item in items_dict:
            if item["month"] in exists_months:
                continue
            exists_months.append(item["month"])
            summary_row["count_mz"] += item["count_mz"]
            summary_row["count_zy"] += item["count_zy"]
            summary_row["je_sum"] += item["je_sum"]
            summary_row["je_kd"] += item["je_kd"]
            summary_row["je_zx"] += item["je_zx"]
            summary_row["je_mzkd"] += item["je_mzkd"]
            summary_row["je_mzzx"] += item["je_mzzx"]
            summary_row["je_zykd"] += item["je_zykd"]
            summary_row["je_zyzx"] += item["je_zyzx"]

        # 将合计放在第一行
        items_dict.insert(0, summary_row)
    finally:
        cursor.close()
        connection.close()
        db.close()

    return {"items": items_dict}


@router.post("/merge_report", summary="全院绩效报表", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def merge_report(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    全院报表
    注意：横向求和在 sql 中实现
    """
    # 1. 获取门诊开单 & 执行报表数据
    data_mzkd = get_report('mzmx_history', 'cDeptName', 'jeDept', form.search_hash, db)
    data_mzzx = get_report('mzmx_history', 'cPFDeptName', 'jePFDept', form.search_hash, db)
    data_mz = combined_report(data_mzkd, data_mzzx)

    # 2. 获取住院开单 & 执行报表数据
    data_zykd = get_report('zymx_history', 'cDeptName', 'jeDept', form.search_hash, db)
    data_zyzx = get_report('zymx_history', 'cPFDeptName', 'jePFDept', form.search_hash, db)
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


@router.post("/menzhen_list", summary="门诊报表明细", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def menzhen_list(form: DetailListForm, db: Session = Depends(get_db)):
    export = form.export if form.export == 1 else 0
    page = form.page if form.page > 0 else 1
    size = form.size if form.size > 0 else 10
    offset = (page - 1) * size
    try:
        query = get_list_query(form, MzmxHistoryModel, db)
        items = query.offset(offset).limit(size).all() if export != 1 else query.all()
        has_next = True if len(items) == size else False
    finally:
        db.close()
    return {
        "items": items,
        "has_next": has_next,
    }


@router.post("/menzhen_summary", summary="门诊报表明细统计信息", tags=["历史报表"],
             dependencies=[Depends(AuthChecker())])
def menzhen_summary(form: DetailListForm, db: Session = Depends(get_db)):
    try:
        data = get_summary_query_params(form, "mzmx_history")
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


@router.post("/zhuyuan_list", summary="住院报表明细", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def zhuyuan_list(form: DetailListForm, db: Session = Depends(get_db)):
    export = form.export if form.export == 1 else 0
    page = form.page if form.page > 0 else 1
    size = form.size if form.size > 0 else 10
    offset = (page - 1) * size
    try:
        query = get_list_query(form, ZymxHistoryModel, db)
        items = query.offset(offset).limit(size).all() if export != 1 else query.all()
        has_next = True if len(items) == size else False
    finally:
        db.close()
    return {
        "items": items,
        "has_next": has_next,
    }


@router.post("/zhuyuan_summary", summary="住院报表明细统计信息", tags=["历史报表"],
             dependencies=[Depends(AuthChecker())])
def zhuyuan_summary(form: DetailListForm, db: Session = Depends(get_db)):
    try:
        data = get_summary_query_params(form, "zymx_history")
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


@router.post("/kdys_report", summary="开单医生报表", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def kdys_report(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    按开单医生查看开单和执行分成报表
    """
    # 1. 获取门诊开单 & 执行报表数据
    data_mzkd = get_report_by_kdys('mzmx_history', 'cDeptName', 'jeDept', 'kdys', form, db)
    data_mzzx = get_report_by_kdys('mzmx_history', 'cPFDeptName', 'jePFDept', 'kdys', form, db)

    # 2. 获取住院开单 & 执行报表数据
    data_zykd = get_report_by_kdys('zymx_history', 'cDeptName', 'jeDept', '开单医生', form, db)
    data_zyzx = get_report_by_kdys('zymx_history', 'cPFDeptName', 'jePFDept', '开单医生', form, db)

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


@router.post("/kdys_list", summary="开单医生明细", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def kdys_list(form: KdysListForm, db: Session = Depends(get_db)):
    """
    按开单医生查看明细记录
    """
    export = form.export if form.export == 1 else 0
    page = form.page if form.page > 0 else 1
    size = form.size if form.size > 0 else 10
    offset = (page - 1) * size
    try:
        query = get_kdys_list_query(form, MzmxHistoryModel, db) \
            if form.type == '门诊' else get_kdys_list_query(form, ZymxHistoryModel, db)
        items = query.offset(offset).limit(size).all() if export != 1 else query.all()
        has_next = True if len(items) == size else False
    finally:
        db.close()
    return {
        "items": items,
        "has_next": has_next,
    }


@router.post("/kdys_summary", summary="报表明细统计信息", tags=["历史报表"], dependencies=[Depends(AuthChecker())])
def kdys_summary(form: KdysListForm, db: Session = Depends(get_db)):
    try:
        table_name = 'mzmx_history' if form.type == '门诊' else 'zymx_history'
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


@router.post("/kangfu_report", summary="康复科收费项目执行报表", tags=["历史报表"],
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


@router.post("/payitem_report", summary="通用37分收费项目执行报表", tags=["历史报表"],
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
    model_name = MzmxHistoryModel if form.report_type == PayitemReportType.menzhen else ZymxHistoryModel
    items = get_kf_items_list(form, model_name, db)
    return {"items": items}


@router.post("/export_payitem_list", summary="通用37分收费项目执行报表 - 导出明细", tags=["历史报表"],
             dependencies=[Depends(AuthChecker())])
def export_payitem_list(form: ReportViewForm, db: Session = Depends(get_db)):
    """
    按执行科室查看无痛肠胃镜37分收费费项目报表
    """
    model_name = MzmxHistoryModel if form.report_type == PayitemReportType.menzhen else ZymxHistoryModel
    items = get_pay_items_list(form, model_name, db)
    return {"items": items}
