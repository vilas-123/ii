import json
import time
import requests
import pymongo, traceback
from bson.json_util import dumps
from bson.objectid import ObjectId
from sshtunnel import SSHTunnelForwarder
from common.get_proxy import GetProxyClass

class DBQuery(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        # ------ server's mongo -----
        MONGO_HOST = self.config["serverip"]
        self.MONGO_DB = "tata_comm"
        MONGO_USER = "azureuser"
        MONGO_PASS = "lightapp@2015#"
        self.proxy_dict = GetProxyClass().getProxy()
        self.server = SSHTunnelForwarder(
            MONGO_HOST,
            ssh_username=MONGO_USER,
            ssh_password=MONGO_PASS,
            remote_bind_address=('127.0.0.1', 27017)
        )
        # ------ server's mongo -----
        self.aws_server_ip = self.config["person_linkedin_ip"]
        self.server_flag = self.serverMongoCheck()
        self.debug = 1
        # self.mongo_client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        if self.config["mongo_security_flag"]:
            self.mongo_client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = pymongo.MongoClient()
        self.mongo_db = self.mongo_client[self.MONGO_DB]
        self.collection = "tata_people_profile"
        self.collection_blank = "tata_people_profile_blank"

    def serverMongoCheck(self):
        server_db = False
        # try:
        #     curr_ip = requests.get('http://ip.42.pl/raw', proxies = self.proxy_dict)
        #     curr_ip = curr_ip.text
        #     if curr_ip == self.aws_server_ip:
        #         server_db = True
        # except Exception:
        #     print traceback.format_exc()
        return server_db

    def insertBlankProfile(self, data):
        try:
            profile = {}
            name = data["name"]
            company = data["company"]
            data["info"] = {}
            cursor = self.mongo_db[self.collection_blank].find({
                                                            "name" : {'$regex': name,"$options":'i'},
                                                            "company" : {'$regex': company,"$options":'i'}
                                                        })
            profile = self.getProfile(profile, cursor, cursor.count())
            if not cursor.count():
                self.mongo_db[self.collection_blank].insert(data)
            elif profile and "crawled_timestamp" not in profile or profile.get("crawled_timestamp",int(time.time())) != data["crawled_timestamp"]:
                mongo_id = profile["_id"]
                self.mongo_db[self.collection_blank].update({"_id" : mongo_id},data)
        except Exception:
            print "ERROR in insertBlankProfile",traceback.format_exc()

    def insert(self, data):
        try:
            if "info" in data and data["info"] and "profile" in data["info"] and data["info"]["profile"] and "name" in data["info"]["profile"] and data["info"]["profile"]["name"]:
                name = data["name"]
                company = data["company"]
                result = self.checkPersonExistsByName(name, company)
                count = result["count"]

                if not count:
                    if self.server_flag:
                        print "starting remote server ..."
                        self.server.start()
                        url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                        print "started remote server ..."
                        # client = pymongo.MongoClient('127.0.0.1', self.server.local_bind_port) # server.local_bind_port is assigned local port
                        url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                        # client = pymongo.MongoClient(url) # server.local_bind_port is assigned local port
                        if self.config["mongo_security_flag"]:
                            client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
                        else:
                            client = pymongo.MongoClient()
                        server_db = client[self.MONGO_DB]
                        server_db[self.collection].insert(data)
                        print "stopping remote server ..."
                        self.server.stop()
                        print "stopped remote server ..."
                    else:
                        self.mongo_db[self.collection].insert(data)
                    print "data inserted in Mongo DB for : ",name
                elif ("crawled_timestamp" not in result["profile"] or result["profile"].get("crawled_timestamp",int(time.time())) != data["crawled_timestamp"]) or ("news_crawled_timestamp" not in result["profile"] or result["profile"].get("news_crawled_timestamp",int(time.time())) != data["news_crawled_timestamp"]):
                    mongo_id = result["profile"]["_id"]
                    if self.server_flag:
                        print "starting remote server ..."
                        self.server.start()
                        url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                        print "started remote server ..."
                        url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                        # client = pymongo.MongoClient(url) # server.local_bind_port is assigned local port
                        if self.config["mongo_security_flag"]:
                            client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
                        else:
                            client = pymongo.MongoClient()
                        # client = pymongo.MongoClient('127.0.0.1', self.server.local_bind_port) # server.local_bind_port is assigned local port
                        server_db = client[self.MONGO_DB]
                        server_db[self.collection].update({"_id" : mongo_id},data)
                        print "stopping remote server ..."
                        self.server.stop()
                        print "stopped remote server ..."
                    else:
                        self.mongo_db[self.collection].update({"_id" : mongo_id},data)
                    print "updated profile details for : ", name
                else:
                    print "data not inserted due to duplicate data"
            else:
                print "data not inserted due to inconsistency!!!\n added in blank collection ..."
        except Exception:
            print traceback.format_exc()

    def checkDuplicate(self, data):
        cur_id = data["_id"]["$oid"]
        flag_duplicate_doc = self.mongo_db[self.collection].find({"_id" : ObjectId(cur_id)}).count()
        if flag_duplicate_doc:
            return True
        return False

    def getProfile(self, profile, cursor, count):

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
        return profile

    def checkInBlankCollection(self, name, company):
        profile = {}
        # flag = False
        cursor = self.mongo_db[self.collection_blank].find({
                                        "name" : {'$regex': name,"$options":'i'},
                                        "company" : {'$regex': company,"$options":'i'}
                                    })
        count = cursor.count()
        if count:
            # flag = True
            profile = self.getProfile(profile, cursor, count)
        print "Blank DB count : ",count
        return profile

    def checkPersonExistsByName(self, name, company):
        profile = {}
        count = 0
        try:
            if name and company:
                if self.server_flag:
                    print "starting remote server ..."
                    self.server.start()
                    url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                    print "started remote server ..."
                    url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                    # client = pymongo.MongoClient('127.0.0.1', self.server.local_bind_port) # server.local_bind_port is assigned local port
                    if self.config["mongo_security_flag"]:
                        client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
                    else:
                        client = pymongo.MongoClient()
                    # client = pymongo.MongoClient(url) # server.local_bind_port is assigned local port
                    print self.MONGO_DB
                    server_db = client[self.MONGO_DB]
                    cursor = server_db[self.collection].find({
                                                                "name" : {'$regex': name,"$options":'i'},
                                                                "company" : {'$regex': company,"$options":'i'}
                                                            })
                    count = cursor.count()
                    if not count:
                        cursor = self.mongo_db[self.collection].find({
                                                                "name" : name,
                                                                "company" : {'$regex': company,"$options":'i'}
                                                            })
                        count = cursor.count()
                    profile = self.getProfile(profile, cursor, count)

                    print "stopping remote server ..."
                    self.server.stop()
                    print "stopp remote server ..."
                else:
                    cursor = self.mongo_db[self.collection].find({
                                                                "name" : {'$regex': name,"$options":'i'},
                                                                "company" : {'$regex': company,"$options":'i'}
                                                            })
                    count = cursor.count()
                    if not count:
                        cursor = self.mongo_db[self.collection].find({
                                                                "name" : name,
                                                                "company" : {'$regex': company,"$options":'i'}
                                                            })
                        count = cursor.count()
                    if not count:
                        cursor = self.mongo_db[self.collection].find({
                                                                "name" : name,
                                                                "company" : company
                                                            })
                        count = cursor.count()

                    profile = self.getProfile(profile, cursor, count)
        except Exception:
            print traceback.format_exc()
        output = {
            "profile" : profile,
            "count" : count
        }
        return output


    def checkPersonExistsByLinkedIn(self, linkedIn_handle):
        profile = {}
        count = 0
        try:
            print linkedIn_handle
            if self.server_flag:
                    print "starting remote server ..."
                    self.server.start()
                    url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                    print "started remote server ..."
                    url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(self.server.local_bind_port)+"/?authSource=users_db"
                    # client = pymongo.MongoClient('127.0.0.1', self.server.local_bind_port) # server.local_bind_port is assigned local port
                    # client = pymongo.MongoClient(url) # server.local_bind_port is assigned local port
                    if self.config["mongo_security_flag"]:
                        client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
                    else:
                        client = pymongo.MongoClient()
                    server_db = client[self.MONGO_DB]
                    cursor = server_db[self.collection].find({"info.contact.linkedin" : linkedIn_handle})
                    print "stopping remote server ..."
                    self.server.stop()
                    print "stopp remote server ..."
            else:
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
