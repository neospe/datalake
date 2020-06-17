#!/usr/bin/env python

"""
find all sacred experiments and related objects
matching a certain SEARCH_KEY=SEARCH_VALUE
and copy from DB_SOURCE to DB_DEST

db structure: https://sacred.readthedocs.io/en/stable/observers.html#database-entry
    - The MongoObserver creates three collections to store information. The first, runs (that name can be changed), is the main collection that contains one entry for each run. The other two (fs.files, fs.chunks) are used to store associated files in the database
    - alles file-objekte befinden sich in fs.files, diese wiederum referenzieren zu chunk-objekten in fs.chunks

    experiment -> Collections/runs
    experiment['sources'] -> [['filename.py', ObjectId('XXX')]] -> gridfs
    experiment['artifacts'] -> [{'name': 'filename.h5', 'file_id': ObjectId('XXX')}] -> gridfs
    experiment['info'] -> {'metrics': [{'name': 'val_loss', 'id': 'XXX'}, ...]} -> Collections/metrics

"""

from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from bson.objectid import ObjectId
import gridfs


DB_SOURCE = '192.168.0.8:27017'  # mongodb @ workstation
DB_DEST = '127.0.0.1:27017'  # mongodb @ local
DB_NAME = 'sacred'

# search by omniboard tag
SEARCH_KEY = 'omniboard.tags'
SEARCH_VALUE = 'FINAL'

# search by experiment name
#SEARCH_KEY = 'experiment.name'
#SEARCH_VALUE = 'small-sweep'


if __name__ == '__main__':

    db_source = MongoClient(DB_SOURCE)
    db_dest = MongoClient(DB_DEST)
    fs_source = gridfs.GridFS(db_source[DB_NAME])
    fs_dest = gridfs.GridFS(db_dest[DB_NAME])

    query = {SEARCH_KEY: {"$regex": rf"{SEARCH_VALUE}"}}
    cursor = db_source[DB_NAME].runs.find(query)

    for experiment in cursor:

        # copy experiment object
        try:
            db_dest[DB_NAME].runs.insert_one(experiment)
        except DuplicateKeyError:
            print('WARNING: duplicate key', experiment['_id'], '- skipping ..')
            continue

        # copy referenced objects
        for source in experiment['experiment']['sources']:
            file = fs_source.get(source[1])
            try:
                fs_dest.put(file, _id=file._id, filename=file.filename)
            except gridfs.errors.FileExists:
                continue
        
        for artifact in experiment['artifacts']:
            file = fs_source.get(artifact['file_id'])
            try:
                fs_dest.put(file, _id=file._id, filename=file.filename)
            except gridfs.errors.FileExists:
                continue

        for metric in experiment['info']['metrics']:
            metric_obj = db_source[DB_NAME]['metrics'].find_one(ObjectId(metric['id']))
            try:
                db_dest[DB_NAME]['metrics'].insert_one(metric_obj)
            except DuplicateKeyError:
                continue
