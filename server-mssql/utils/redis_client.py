#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import os

import redis

redis_client = redis.Redis(
    os.getenv("REDIS_SERVER"), os.getenv("REDIS_PORT"), os.getenv("REDIS_DB"),
    password=os.getenv("REDIS_PWD"),
    decode_responses=True)
redis_client.ping()
