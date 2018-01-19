import pymongo
from pymongo import MongoClient
import traceback
import json, time
import re
from sshtunnel import SSHTunnelForwarder

class MongoSource(object):

    def __init__(self):
        with open("../web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        # self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]

    def changeSourceName(self):
        collection = self.source_db[str(self.config["strategy_collection"])]
        collection.update({"source_name": "investor_release"}, { "$set" : { "source_name": "ir_old" } }, multi=True)


if __name__ == '__main__':
    obj = MongoSource()
    obj.changeSourceName()
