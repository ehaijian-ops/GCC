#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

driver = os.getenv("DB_DRIVER")
server = os.getenv("DB_SERVER")
port = os.getenv("DB_PORT")
name = os.getenv("DB_NAME")
user = os.getenv("DB_USER")
pwd = os.getenv("DB_PWD")
pool_size = int(os.getenv("DB_POOL_SIZE"))

connection_string = f"mssql+pyodbc://{server}/{name}?driver={driver.replace('+', ' ')}&Trusted_Connection=yes"
# engine = create_engine(connection_string)
engine = create_engine(connection_string, pool_size=pool_size, pool_recycle=3600)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
