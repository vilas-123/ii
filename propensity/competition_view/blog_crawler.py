import time
import uuid
import hashlib
import requests
import traceback
from base64 import b64encode
from bs4 import BeautifulSoup
from pymongo import MongoClient
from common.get_proxy import GetProxyClass

class ParaExtractor(object):
    def __init__(self):
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.blogs_collection = self.sfdc_db["competition_blogs"]
        self.proxy_dict = GetProxyClass().getProxy()

    def extractDataFromLinks(self,link):
        para_list = []
        try:
            para_list = list(self.blogs_collection.aggregate([
                {"$match":{"link":link}},
                {"$unwind":"$para_list"},
                {"$lookup":{
                    "from": "competition_blogs_classification",
                    "localField": "para_list.id",
                    "foreignField": "para_id",
                    "as": "classify_doc"
                    }},
                {"$addFields":{"classify_doc":{"$ifNull":[{"$arrayElemAt":["$classify_doc",0]},{}]}}},
                {"$project":{
                    "_id":0,
                    "text":"$para_list.text",
                    "id":"$para_list.id",
                    "corrected_by":"$classify_doc.corrected_by",
                    "classification_results":"$classify_doc.classification_results"
                    }}
                ]))
            deleted_para_ids = self.sfdc_db["competition_blogs_corrections"].distinct("para_id",{"delete_para":True})
            para_list = list(filter(lambda x: x["id"] not in deleted_para_ids, para_list))
            if not para_list:
                data_to_save = {
                    "link":link,
                    "para_list":para_list,
                    "timestamp": int(time.time() * 1000)
                    }
                try:
                    response = requests.get(link, proxies=self.proxy_dict, timeout=10, verify=False)
                    if response.status_code == 200:
                        new_soup = BeautifulSoup(response.text, "lxml")
                        para_list = list(filter(None,[unicode(each.text.strip().encode('ascii','ignore'),"utf-8") if each.text else None for each in new_soup.findAll('p')]))
                        para_list = filter(lambda x:len(x.split()) > 10, para_list)
                except requests.exceptions.ConnectionError as e:
                    print "Error in GETRequests",e
                para_list = self.generate_id(para_list, link)
                data_to_save["para_list"] = para_list
                self.blogs_collection.update({"link":link}, data_to_save, upsert=True)
        except Exception as e:
            print "Error in extractDataFromLinks:", traceback.format_exc, e
        return para_list

    def generate_id(self, para_list, blog_link):
        modified_para_list = []
        prefix = str(uuid.UUID(bytes=hashlib.md5(blog_link).digest()))
        for index, para_text in enumerate(para_list):
            para_dict = {
                "id":prefix + "_" + str(index),
                "text": para_text
                }
            modified_para_list.append(para_dict)
        return modified_para_list
