#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import os

from dotenv import load_dotenv
load_dotenv()

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import auth, menzhen, zhuyuan, common, realtime, history, open
from utils.helper import SignatureMiddleware, clear_lock
RUNTIME_MODE = os.getenv("RUNTIME_MODE")

openapi_url = None if RUNTIME_MODE == "PROD" else "/openapi.json"
docs_url = None if RUNTIME_MODE == "PROD" else "/docs"
redoc_url = None if RUNTIME_MODE == "PROD" else "/redoc"

app = FastAPI(openapi_url=openapi_url, docs_url=docs_url, redoc_url=redoc_url)
app.include_router(auth.router, prefix="/api/auth")
app.include_router(common.router, prefix="/api/common")
app.include_router(menzhen.router, prefix="/api/menzhen")
app.include_router(zhuyuan.router, prefix="/api/zhuyuan")
app.include_router(realtime.router, prefix="/api/realtime")
app.include_router(history.router, prefix="/api/history")
app.include_router(open.router, prefix="/api/open")

# https://github.com/tiangolo/fastapi/discussions/10968
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(SignatureMiddleware)

# 创建运行时目录
runtime_path = "./runtime"
if not os.path.exists(runtime_path):
    os.mkdir(runtime_path)

scheduler = BackgroundScheduler()
scheduler.start()


@app.on_event("startup")
def startup_event():
    scheduler.add_job(clear_lock, IntervalTrigger(minutes=1))


@app.on_event("shutdown")
def shutdown_event():
    scheduler.shutdown()
