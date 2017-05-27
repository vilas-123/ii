import json
import time
import pymongo, traceback
from bson.json_util import dumps
from bson.objectid import ObjectId

class DBQuery(object):
    def __init__(self, ):
        self.debug = 1
        self.mongo_client = pymongo.MongoClient("localhost", 27017)
        self.mongo_db = self.mongo_client["tata_comm"]
        self.collection = "tata_people_profile"
        
    def insert(self, data):
        try:
            if "info" in data and data["info"] and "profile" in data["info"] and data["info"]["profile"] and "name" in data["info"]["profile"] and data["info"]["profile"]["name"]:
                count = self.checkPersonExistsByName(data)
                count = count["count"]
                if not count:
                    self.mongo_db[self.collection].insert(data)
                else:
                    print "data not inserted"
            else:
                print "data not inserted !!!"
        except Exception:
            print traceback.format_exc()
            
    def checkDuplicate(self, data):
        cur_id = data["_id"]["$oid"]
        flag_duplicate_doc = self.mongo_db[self.collection].find({"_id" : ObjectId(cur_id)}).count()
        if flag_duplicate_doc:
            return True
        return False
    
    def checkPersonExistsByName(self, data_dict):
        profile = {}
        count = 0
        name = ""
        company = ""
        try:
            if "name" in data_dict and data_dict["name"] and "company" in data_dict and data_dict["company"]:
                name = data_dict["name"].decode('utf-8')
                company = data_dict["company"].decode('utf-8')
                cursor = self.mongo_db[self.collection].find({
                                                                "name" : {'$regex': name,"$options":'i'},
                                                                "company" : {'$regex': company,"$options":'i'}
                                                            })
                count = cursor.count()
                print "search by name count :",count
                if count > 1:
                    print "*"*30
                    print "duplicate data in DB"
                    print "*"*30
                    for i in cursor:
                        profile = i
                        break
                elif count == 1:
                    for i in cursor:
                        profile = i
                        break
        except Exception:
            print traceback.format_exc()
        output = {
            "profile" : profile,
            "count" : count
        }
        return output
        
        
        if duplicate_flag:
            return True
        return False
    
    def checkPersonExistsByLinkedIn(self, linkedIn_handle):
        profile = {}
        count = 0
        try:
            print linkedIn_handle
            cursor = self.mongo_db[self.collection].find({"info.contact.linkedin" : linkedIn_handle})
            count = cursor.count()
            print "search by linkedin handle count :",count
            if count > 1:
                print "*"*30
                print "duplicate data in DB"
                print "*"*30
                for i in cursor:
                    profile = i
                    break
            elif count == 1:
                for i in cursor:
                    profile = i
                    break
        except Exception:
            print traceback.format_exc()
        output = {
            "profile" : profile,
            "count" : count
        }
        return output
    
    def delete(self, doc_id):
        self.mongo_db[self.collection].delete_one({"_id" : ObjectId(doc_id)})
    
    def update(self, data):
        cur_id = data["_id"]["$oid"]
        
        self.mongo_db[self.collection].update({"_id" : ObjectId(cur_id)}, {'$set':{"last_attempt_time" : data["last_attempt_time"],
                    "attempts" : data["attempts"]}}, upsert = False)
    
    def emptyCollectionCheck(self):
        cursor = self.mongo_db[self.collection].find().count()
        if cursor:
            return True
        return False
    
    def fetchData(self):
        cursor = self.mongo_db[self.collection].find()
        return cursor
    
if __name__ == '__main__':
    db_obj = DBQuery()
    # data = {"data" : {},
    #         "last_try_time" : time.time(),
    #         "sent_response" : "200 ok",
    #         "retry_count" : 0,
    #         } 
    data = {"entered_time" : time.time(), "notified" : 0}
    data["chat_text"] = raw_input("enter text")
    collection = raw_input("enter collection name")
    db_obj.insertChat(data)
    db_obj.deleteChat()
    condition = {"notified" : 0}
    db_obj.updateChat(condition)