import sys
import json
import redis
from tqdm import tqdm
from pymongo import MongoClient

class DeleteData():

    def __init__(self):
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.tata_company_db = mongo_conn["tata_company_data"]
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.comp_res_db = mongo_conn["tata_compname_resolution"]

    def main(self, account_id, delete_company_dict=True):
        print "deleting account_id", account_id
        company_dict = self.tata_company_db["tata_company_search_sfdc"].find_one({"SFAccounts_Id":account_id})
        if company_dict and company_dict.get("id",""):
            if delete_company_dict: self.tata_company_db["tata_company_search_sfdc"].delete_one({"SFAccounts_Id":account_id})
            company_id = company_dict["id"]
            searched_name = self.comp_res_db["tata_sfdc_companies"].find_one({"SFAccounts_Id":account_id})["company_name"]
            print "Company ID: ", company_id
            print "Deleting from Mongo.."
            collection_names = ["tata_overview_collection","tata_ict_collection","tata_finance_collection","tata_recent_development_collection","tata_geographic_collection","swot_collection","strategy_collection"]
            for coll_name in collection_names:
                print "\t",coll_name,"==>", self.tata_company_db[coll_name].delete_many({"company_id":company_id}).deleted_count
            print "\ticp_fitment ==>", self.sfdc_db["icp_fitment"].delete_many({"sfdc_id": account_id}).deleted_count

            redis_dbs = [1,3,5]
            print "Deleting from Redis.."
            for db_num in redis_dbs:
                pool = redis.ConnectionPool(host='localhost', port=6379, db=db_num)
                redis_obj = redis.Redis(connection_pool=pool)
                for key in redis_obj.scan_iter("*{}*".format(account_id)):
                    print "\t", key, redis_obj.delete(key)
                for key in redis_obj.scan_iter("*{}*".format(company_id)):
                    print "\t", key, redis_obj.delete(key)
                for key in redis_obj.scan_iter("*{}*".format(searched_name)):
                    print "\t", key, redis_obj.delete(key)

if __name__ == '__main__':
    obj = DeleteData()
    # with open("/mountdisk/scp_data/missing_kable_ids.json") as f:
    #     wrong_mapped_accounts = json.load(f)
    # wrong_mapped_accounts = [{"sfdc_account_id":"0012000000LKKJPAA5"}]
    # for each in tqdm(wrong_mapped_accounts):
    #     obj.main(each["sfdc_account_id"])
    if len(sys.argv) == 2:
        account_id = sys.argv[1]
        obj.main(account_id)
    elif len(sys.argv) == 3:
        account_id = sys.argv[1]
        delete_company_dict = bool(int(sys.argv[2]))
        obj.main(account_id, delete_company_dict)
    else:
        print "Please Specify SFDC ID !!"
