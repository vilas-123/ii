import re
import json
import time
import pymongo
import traceback
from bson.objectid import ObjectId
from common.get_proxy import GetProxyClass
from helper.cleaner import Cleaner

class DBQuery(object):
    def __init__(self):
        self.cln_obj = Cleaner()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.MONGO_DB = "tata_comm"
        self.proxy_dict = GetProxyClass().getProxy()
        if self.config["mongo_security_flag"]:
            self.mongo_client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = pymongo.MongoClient()
        self.mongo_db = self.mongo_client[self.MONGO_DB]
        self.collection = "tata_people_profile"
        self.collection_blank = "tata_people_profile_blank"
        self.twitter_collection = 'twitter_data'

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
                    self.mongo_db[self.collection].insert(data)
                    print "data inserted in Mongo DB for : ",name
                elif ("crawled_timestamp" not in result["profile"] or result["profile"].get("crawled_timestamp",int(time.time())) != data["crawled_timestamp"]) or ("news_crawled_timestamp" not in result["profile"] or result["profile"].get("news_crawled_timestamp",int(time.time())) != data["news_crawled_timestamp"]):
                    mongo_id = result["profile"]["_id"]
                    self.mongo_db[self.collection].update({"_id" : mongo_id},data)
                    print "updated profile details for : ", name
                else:
                    print "data not inserted due to duplicate data"
            else:
                print "data not inserted due to inconsistency!!!\n added in blank collection ..."
        except Exception:
            print traceback.format_exc()

    def getTwitterData(self, person_name, company_id):
        try:
            data = {
                    'company_id': company_id,
                    'person_name': person_name,
                    'last_tweet_time': '',
                    'most_retweeted': {},
                    'hashtags_most_used': {},
                    'top_ten_tweets': []
            }
            col = self.mongo_db[self.twitter_collection]
            res = col.find(
                    {'company_id': company_id, 'person_name': person_name},
                    {'tweet_data': 0})
            count = res.count()

            if count > 1:
                print "*"*30
                print "duplicate data in {}-->{}".format(self.mongo_db.name, col.name)
                print "*"*30

            if count == 0:
                print 'No data found in {}-->{}'.format(self.mongo_db.name, col.name)
            else:
                print 'Data found in {}-->{}'.format(self.mongo_db.name, col.name)
                data = res[0]
        except Exception:
            print 'ERROR in getTwitterData'
            print traceback.format_exc()

        return data

    def insertTwitterData(self, data):
        try:
            col = self.mongo_db[self.twitter_collection]
            if '_id' in data:
                print 'Updating doc with _id: {}'.format(str(data['_id']))
                tweet_data = data.pop('tweet_data')
                col.update(
                        {'_id': data['_id']},
                        {'$set': {
                            'last_tweet_time': data['last_tweet_time'],
                            'most_retweeted': data['most_retweeted'],
                            'hashtags_most_used': data['hashtags_most_used'],
                            'top_ten_tweets': data['top_ten_tweets']
                        }}
                    )
                col.update(
                        {'_id': data['_id']},
                        {'$push': {'tweet_data': {'$each': tweet_data}}}
                    )
            else:
                print 'Inserting data to {}-->{}'.format(self.mongo_db.name, col.name)
                col.insert(data)
        except Exception:
            print 'ERROR in insertTwitterData'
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
                                        "name" : {'$regex': '^' + re.escape(name) + '$',"$options":'i'},
                                        "company" : {'$regex': '^' + re.escape(company) + '$',"$options":'i'}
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
        company_fullname = self.cln_obj.synonymsMatch(company)
        company_shortname = self.cln_obj.synonymsMatch(company, True)
        try:
            if name and company:
                cursor = self.mongo_db[self.collection].find({"name": name,"company": company})
                count = cursor.count()
                if not count:
                    cursor = self.mongo_db[self.collection].find({"name": name,"company": {'$regex': company,"$options":'i'}})
                    count = cursor.count()
                if not count:
                    cursor = self.mongo_db[self.collection].find({"name": {'$regex': "^" + name + "$","$options":'i'},"company": {'$regex': "^" + company + "$","$options":'i'}})
                    count = cursor.count()
                if not count and company_fullname != company:
                    cursor = self.mongo_db[self.collection].find({"name": {'$regex': "^" + name + "$","$options":'i'},"company": {'$regex': "^" + company_fullname + "$","$options":'i'}})
                    count = cursor.count()
                if not count and company_shortname != company:
                    cursor = self.mongo_db[self.collection].find({"name": {'$regex': "^" + name + "$","$options":'i'},"company": {'$regex': "^" + company_shortname + "$","$options":'i'}})
                    count = cursor.count()
                profile = self.getProfile(profile, cursor, count)
        except Exception:
            print traceback.format_exc()
        output = {
            "profile": profile,
            "count": count
        }
        return output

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
