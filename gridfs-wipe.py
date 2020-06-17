#!/usr/bin/env python

"""
deletes all files from a gridfs instance
"""

from tqdm import tqdm
from pymongo import MongoClient
import gridfs


DB_ADDR = '192.168.0.8:27017'
DB_NAME = 'datalake'


if __name__ == '__main__':

  db = MongoClient(DB_ADDR)
  fs = gridfs.GridFS(db[DB_NAME])

  for i in tqdm(fs.find()): # or fs.list()
      fs.delete(i._id)
