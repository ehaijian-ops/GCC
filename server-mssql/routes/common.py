#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import json
import os

from fastapi import APIRouter, HTTPException, Depends

from authentication import AuthChecker, get_current_employee_id
from schemas import ReportViewForm, payment_item_report_config

router = APIRouter()


@router.post("/release_lock", summary="释放锁", tags=["通用接口"], dependencies=[Depends(AuthChecker())])
def release_lock(form: ReportViewForm, employee_id: str = Depends(get_current_employee_id)):
    lockfile = "./runtime/lock.json"
    if not os.path.exists(lockfile):
        return {"msg": "锁不存在"}

    with open(lockfile, 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)

    if data["employee_id"] != employee_id or data["search_hash"] != form.search_hash:
        # 此处不报错，因为前端会多次尝试解锁
        # raise HTTPException(status_code=400, detail="你不是锁的持有者，无法解锁")
        return {"msg": "你不是锁的持有者，无法解锁"}

    os.remove(lockfile)
    return {"msg": "已解锁"}


@router.post("/release_lock_force", summary="强制释放锁", tags=["通用接口"], dependencies=[Depends(AuthChecker())])
def release_lock_force(employee_id: str = Depends(get_current_employee_id)):
    if employee_id != '6666':
        raise HTTPException(status_code=403, detail="您没有权限强制释放锁")

    lockfile = "./runtime/lock.json"
    if not os.path.exists(lockfile):
        return {"msg": "锁不存在"}

    os.remove(lockfile)
    return {"msg": "已解锁"}


@router.post("/get_lock_info", summary="获取当前锁信息", tags=["通用接口"], dependencies=[Depends(AuthChecker())])
def get_lock_info(employee_id: str = Depends(get_current_employee_id)):
    lockfile = "./runtime/lock.json"
    if not os.path.exists(lockfile):
        raise HTTPException(status_code=400, detail="当前无锁，系统空闲")

    with open(lockfile, 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)

    return {"data": data}


@router.post("/get_payment_item_report_config", summary="获取收费项目执行科室报表配置", tags=["通用接口"], dependencies=[Depends(AuthChecker())])
def get_payment_item_report_config():
    return {"items": payment_item_report_config}
