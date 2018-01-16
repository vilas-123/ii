import pymongo
from pymongo import MongoClient
import traceback
import json, time


i = 0

def updateMongo(collection):
    # records = collection.find()
    # print "Connected", records
    print "processing :: ",collection
    mongo_collection = source_db[collection]
    try:
        for record in mongo_collection.find({}):
            company_data = record['company_data']
            new_dictionary = method_invoker[collection](company_data)
            # print new_dictionary
            mongo_collection.update_one({'_id':record['_id']},{'$set':new_dictionary},upsert=False)
    except Exception as e:
        print "Error",e
        traceback.print_exc()

def financial(company_data):
    new_dictionary = {}
    update_dict = {}
    if 'yearly' in company_data and company_data['yearly']:
        new_dictionary['yearly'] = changeKeys(company_data['yearly'])
    else:
        new_dictionary['yearly'] = {}
    if 'quarterly' in company_data and company_data['quarterly']:
        new_dictionary['quarterly'] = changeKeys(company_data['quarterly'])
    else:
        new_dictionary['quarterly'] = {}
    if 'source' in company_data and company_data['source']:
        new_dictionary['source_link'] = [company_data['source']]
        if 'kable' in company_data['source']:
            new_dictionary['source_name'] = ['kable']
        elif 'yahoo' in company_data['source']:
            new_dictionary['source_name'] = ['yahoo']
    else:
        new_dictionary['source_name'] = ['kable', 'yahoo']
        new_dictionary['source_link'] = ["https://technology.globaldata.com/Company/Summary/, https://in.finance.yahoo.com/quote/"]
    new_dictionary['company_name'] = company_data['company_name']
    new_dictionary['format'] = company_data['format']
    new_dictionary['currency'] = company_data['currency']
    new_dictionary['crawled_timestamp'] = str(time.time())
    update_dict["company_name"] = new_dictionary['company_name']
    update_dict["company_data"] = new_dictionary
    update_dict['crawled_timestamp'] = new_dictionary['crawled_timestamp']
    update_dict['source_name'] = ", ".join(new_dictionary['source_name'])
    print "New Dictionary :: ",new_dictionary
    return update_dict

def swot(company_data):
    update_dict = {}
    if 'swot' in company_data and company_data['swot']:
        company_data['swot'] = changeKeys(company_data['swot'])
    company_data["source_link"] = company_data["sources"]
    del company_data["sources"]
    update_dict["company_data"] = company_data
    update_dict['source_name'] = ""
    update_dict['crawled_timestamp'] = str(int(time.time()))
    return update_dict

def overview(company_data):
    update_dict ={}
    if 'overview' in company_data and company_data['overview']:
        company_data['overview'] = changeKeys(company_data['overview'])
    company_data["source_link"] = company_data["sources"]
    del company_data["sources"]
    update_dict["company_data"] = company_data
    update_dict['source_name'] = ""
    update_dict['crawled_timestamp'] = str(int(time.time()))
    return update_dict

def recDev(company_data):
    update_dict = {}
    timestamp = str(time.time()).split(".")[0]
    for key, value in company_data.items():
        new_val = []
        for i,val in enumerate(value):
            new_val.append(val + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(i))
        company_data[key] = new_val
    update_dict["company_data"] = company_data
    update_dict["crawled_timestamp"] = str(time.time()).split(".")[0]
    update_dict["source_name"] = ""
    return update_dict

def strategy(company_data):
    update_dict = {}
    timestamp = int(time.time())
    if isinstance(company_data,list):
        for i,data in enumerate(company_data):
             data['text'] = data["text"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(timestamp) + "_" + str(i)
        temp = company_data
        company_data = {}
        company_data["data"] = temp
        company_data["source_link"] = ["https://www.sec.gov/"]
    else:
        for i,data in enumerate(company_data["data"]):
             data['text'] = data["text"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(timestamp) + "_" + str(i)
        if 'source' in company_data and company_data['source']:
            company_data["source_link"] = [company_data["source"]]
            del company_data["source"]
        else:
            company_data["source_link"] = ["https://www.sec.gov/"]
    update_dict["company_data"] = company_data
    update_dict["crawled_timestamp"] = str(int(time.time()))
    update_dict["source_name"] = "SEC"
    return update_dict

def ict(company_data):
    updated_data = {}
    timestamp = int(time.time())
    new_key = "ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:{0}_kable".format(str(timestamp))
    if 'source' in company_data and company_data['source']:
        company_data['source_link'] = [company_data['source']]
        del company_data['source']
    updated_data["company_data"]= {}
    updated_data["company_data"][new_key] = company_data
    updated_data["crawled_timestamp"] = str(timestamp)
    updated_data["source_name"] = "kable"
    updated_data["collection_name"] = "tata_ict_collection"
    return updated_data

def changeKeys(dictionary):
        i = 0
        new_dict = {}
        if dictionary:
            timestamp = str(time.time()).split(".")[0]
            for key, value in dictionary.items():
                key = key + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + timestamp + "_" + str(i)
                new_dict[key] = value
                i = i + 1
        return new_dict

with open("./web/config.json") as filename:
    config = json.load(filename)
if config["mongo_security_flag"]:
    client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
else:
    client = MongoClient()
# client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
source_db = client["tata_company_data"]
# "tata_finance_collection":financial,
# "tata_ict_collection":ict,
# "tata_swot_collection":swot,
# "tata_recent_development_collection":recDev,
# "tata_overview_collection":overview,
# "tata_strategy_collection":strategy
method_invoker = {
    "tata_finance_collection":financial,
    "tata_ict_collection":ict,
    "tata_swot_collection":swot,
    "tata_recent_development_collection":recDev,
    "tata_overview_collection":overview,
    "tata_strategy_collection":strategy
}
for key in method_invoker:
    updateMongo(key)
