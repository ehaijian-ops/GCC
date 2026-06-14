#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/5/14 01:08

import time
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import asc, desc

from models import ReportHistoryModel
from utils.helper import (get_last_day_of_month_by_year)
from utils.mssql_client import get_db

router = APIRouter()


class ListForm(BaseModel):
    """列表查询表单"""
    year: int
    employee_id: Optional[str] = "6666"


@router.post("/list_history", summary="历史报表明细", tags=["开放接口"])
def list_history(form: ListForm, db: Session = Depends(get_db)):
    """表单需进行签名鉴权"""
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
