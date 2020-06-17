#!/usr/bin/env python

"""
recursively find all files in DATA_DIR
matching INCLUDE_PATTERNS, not matching EXCLUDE_PATTERNS
and incrementally copy files to gridfs at DB_ADDR

TODO: only adds new files -> check if files have changed and add as new version
"""

from glob import glob
from tqdm import tqdm
from pymongo import MongoClient
import gridfs


DATA_DIR = 'data'
DB_ADDR = '192.168.0.8:27017'
DB_NAME = 'datalake'

INCLUDE_PATTERNS = ['*.txt', '*.csv', '*.tsv', '*.xml', '*.xlsx', '*.xls', '*.json', '*.jsonl']
EXCLUDE_PATTERNS = ['tmp', 'test', 'pre', 'embeddings']


if __name__ == '__main__':

    db = MongoClient(DB_ADDR)
    fs = gridfs.GridFS(db[DB_NAME])

    paths = []
    for pattern in INCLUDE_PATTERNS:
    paths.extend(glob(DATA_DIR+'/**/'+pattern, recursive=True))

    for path in tqdm(paths):
        
        # TODO: fs.find_one: regex w/ filename instead of full path
        if not fs.find_one({'filename': path}) and not any(p in path for p in EXCLUDE_PATTERNS):
            with open(path, 'rb') as f:
                fs.put(f, filename=path)
