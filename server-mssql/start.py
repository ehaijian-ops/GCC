#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import os

import uvicorn
from dotenv import load_dotenv

load_dotenv()

RELOAD = False if os.getenv("RUNTIME_MODE") == "PROD" else True
DEPLOY_PORT = int(str(os.getenv("DEPLOY_PORT")))
WORKERS = int(str(os.getenv("WORKERS")))

if __name__ == "__main__":
    if not RELOAD:
        uvicorn.run("main:app", host="0.0.0.0", port=DEPLOY_PORT, workers=WORKERS)
    else:
        uvicorn.run("main:app", host="0.0.0.0", port=DEPLOY_PORT, reload=True)
