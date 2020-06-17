#!/usr/bin/env python

"""
data loader example
"""

import numpy as np
import random
from io import StringIO
from pymongo import MongoClient
import gridfs


DB_ADDR = '192.168.0.8:27017'
DB_NAME = 'datalake'
FILENAMES = ['germeval2018.training.txt', 'germeval2018.test.txt', 'labeled_tweets.tsv']


def load_data(filenames):
    data = []

    db = MongoClient(DB_ADDR)
    fs = gridfs.GridFS(db[DB_NAME])
    
    for filename in filenames:
        print(filename)

        query = {'filename': {'$regex': filename+'$'}}  # matches filename at end of string
        grid_out = fs.find_one(query)
        f = StringIO(grid_out.read().decode())  # convert to proper file object and decode bytes to str

        for line in f:
            entry = line.split('\t')
            text = entry[0]
            label = entry[1]

            print(text)
            print(label)
            print('\n')

            post={}
            post['text'] = text  # clean_str(text)
            post['label']=int('OFFENSE' in label)
            
            data.append(post)

    data = np.asarray(data)

    return data


if __name__ == '__main__':

    print('* Loading data')

    data = load_data(FILENAMES)
    random.shuffle(data)

    print('data.shape:', data.shape)
    data_len = data.shape[0]
