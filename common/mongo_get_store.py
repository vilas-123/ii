from common.network_IO_requests import Helper as IO_requests
from pymongo import MongoClient, DESCENDING, ASCENDING
from pymongo.errors import DuplicateKeyError
# from sshtunnel import SSHTunnelForwarder
from copy import deepcopy
import traceback
import json
import time
import re


class MongoGetStore(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        self.mongo_db_ascending = ASCENDING
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]
        self.assist_db = self.client[str(self.config["mongo_assist_data_dump_db"])]
        self.sfdc_db = self.client["tata_sfdc_data"]
        self.crawler_raw_db = self.client["tata_crawlers_data"]
        self.version_db = self.client["version_data_db"]
        self.newsletter_mapper = {
                'add_edit_news': self.editActionNewsletter,
                'selected_news': self.selectActionNewsletter,
                'removed_news': self.removeActionNewsletter,
                'newsletter_sent_status': self.newsletterSentStatus,
                'newsletter_status' : self.newsletterStatus,
                'set_new_crawl_news' : self.newsletterNewNews
        }
        self.current_milli_time = lambda: int(round(time.time() * 1000))
        self.io_requests = IO_requests()

    def getCountryCityRegion(self,search_key,country_code=''):
        if country_code : search_key=search_key+'.'+country_code
        try:
            source_collection = self.source_db["country_city_region"]
            records = source_collection.find_one({"id":"1"},{"_id":0,search_key:1})
        except:
            print "\t\t Exception in getCompanyData: ", traceback.format_exc()
            records={}
        return records

    def getCompanyData(self, req_obj):
        result = []
        company_id = req_obj["company_id"]
        collection_name = req_obj["collection_name"]
        try:
            source_collection = self.source_db[str(collection_name)]
            records = source_collection.find({"company_id": company_id})
            for record  in records:
                # print "Data retreived for! ", collection_name , "from mongo.",
                del record["_id"]
                result.append(record)
        except:
            print "\t\t Exception in getCompanyData: ", traceback.format_exc()
        return result

    def getSpendViewDocument(self,account_name):
       try:
           source_collection = self.sfdc_db["PivotalSpendview"]
           spend_data = source_collection.find_one({"sfdc_names":account_name},{"_id":0})
       except:
           print "\t\t Exception in getSpendViewDocument: ", traceback.format_exc()
           spend_data={}
       return spend_data


    def getKableExcelData(self,account_name):
       try:
           source_collection = self.source_db["kable_excel_collection"]
           spend_data = source_collection.find_one({"Account Name":account_name},{"_id":0})
       except:
           print "\t\t Exception in getKableExcelData: ", traceback.format_exc()
           spend_data={}
       return spend_data

    def getKableRawData(self,kable_id):
        raw_data = {}
        try:
           source_collection = self.crawler_raw_db["kable_ict"]
           raw_data = source_collection.find_one({"kable_id":kable_id},{"_id":0})
        except:
           print "\t\t Exception in getKableRawData: ", traceback.format_exc()
           raw_data={}
        return raw_data

    def setCalendarCredentials(self, email_id, response_json):
        try:
            source_collection = self.source_db["tata_calendar_credentials"]
            # try:
            #     existing_data = source_collection.find_one({"email" : email_id})
            #     if existing_data:
            #         del existing_data["_id"]
            #         existing_data.update(response_json)
            #         response_json = existing_data
            # except Exception:
            #     print "Collection not defined",traceback.format_exc()
            source_collection.update({"email" : email_id}, response_json, upsert = True)
        except Exception as e:
            print "\n Error in updateCookies :", traceback.format_exc()

    def duplexCalendarDomainDB(self,plea):
        response = {}
        perform_task = plea["perform_task"]
        collection_name = plea["collection_name"]
        company_domian = plea["company_domian"]
        company_details = plea.get("company_details",{})
        domain_search = {"company_domian" : company_domian}
        source_collection = self.source_db[str(collection_name)]
        try:
            if perform_task in ["STORE"]:
                source_collection.update(domain_search, company_details, upsert = True)
            elif perform_task in ["READ"]:
                response = source_collection.find_one(domain_search)
        except Exception:
            print "Exception in Duplex Company Domain", traceback.format_exc()
        return response

    def duplexCalendarDB(self,plea):
        response = {}
        user_calendar = plea["user_calendar"]
        collection_name = plea["collection_name"]
        perform_task = plea["perform_task"]
        user_email = plea["user_email"]
        source_collection = self.source_db[collection_name]
        try:
            if perform_task in ["READ"]:
                response = source_collection.find_one({"user_email" : user_email})
            elif perform_task in ["ALL_DATA"]:
                response = []
                for_all_db_users = source_collection.find({ "entry_time": { '$gt': float(time.time())-172800 } })
                for each_user in for_all_db_users:
                    del each_user["_id"]
                    response.append(each_user)
            elif perform_task in ["STORE"]:
                user_calendar["entry_time"] = time.time()
                source_collection.update({"user_email" : user_email}, user_calendar, upsert = True)
            print "Performed "+ perform_task + " task successfully."
        except Exception as e:
            print "Exception In Duplex Calender DataBase"
        return response

    def getCalendarCredentials(self,plea):
        collection_name = plea["collection_name"]
        source_collection = self.source_db[collection_name]
        response = []
        try:
            all_credentials = source_collection.find({})
            for each in all_credentials:
                del each["_id"]
                response.append(each)
        except Exception as e:
            print "Exception In getCalendarCredentials",traceback.format_exc()
        return response

    def getAssist(self, req_obj):
        result = req_obj["result_type"]
        duns_id = req_obj["duns_id"]
        collection_name = req_obj["collection_name"]
        company_name = ""
        company_search = False
        if "company_name" in req_obj:
            company_name = req_obj["company_name"]
            company_search = True
        try:
            source_collection = self.assist_db[str(collection_name)]
            if company_search:
                if company_name:
                    records = source_collection.find({"name": {"$regex": "^"+company_name, "$options": "i"}})
                    for record  in records:
                        del record["_id"]
                        result.append(record)
            else:
                records = source_collection.find({"duns": duns_id})
                for record  in records:
                    del record["_id"]
                    result = record
        except:
            print "\t\t Exception in getCompanyData: ", traceback.format_exc()
        return result

    def getAvailabilityStatus(self,srcs_col_dict):
        srcs_col_list = srcs_col_dict["sources"]
        company_id = srcs_col_dict["company_id"]
        all_source_data = False
        if len(filter(lambda collection_name: list(self.source_db[str(collection_name)].find({"company_id": company_id})) ,srcs_col_list)) ==  len(srcs_col_list):
            all_source_data = True
        return all_source_data

    def getAllPeopleData(self, req_obj):
        result = []
        company_id = req_obj["company_id"]
        collection_name = req_obj["collection_name"]
        try:
            source_collection = self.source_db[str(collection_name)]
            records = source_collection.find({"company_id" : company_id})
            print "Data retreived for! ", collection_name , "from mongo."
            for record  in records:
                del record["_id"]
                result.append(record)
        except:
            print "\t\t Exception in getCompanyData: ", traceback.format_exc()
        return result

    def getCompanyDataWithSource(self, req_obj):
        result = []
        company_id = req_obj["company_id"]
        collection_name = req_obj["collection_name"]
        source_name = req_obj.get("source", "")
        # if company_id == 0:
        #     company_id = 123
        try:
            source_collection = self.source_db[str(collection_name)]
            records = source_collection.find({"company_id" : company_id, "source_name" : source_name})
            for record  in records:
                print "Data retreived for! ", collection_name , "from mongo."
                del record["_id"]
                result.append(record)
                break
        except:
            print "\t\t Exception in getCompanyData: ", traceback.format_exc()
        return result

    def storeFinanceData(self, data, collection_name):
        source_collection = self.source_db[str(collection_name)]
        try:
            if collection_name in ["tata_crawler_failed_status"]:
                source_collection.insert_one(data)
                print ":==>> Saved in Mongo's Blank Collection!"
            else:
                source_collection.update({"company_id" : data["company_id"], "source_name" : data["source_name"]}, data, upsert = True)
                print ":==>> Saved in Mongo!!!"

        except:
            print "\t\t Exception in storeFinanceData: ", traceback.format_exc()

    def getFinanceData(self, company_id, collection_name):
        result = []
        try:
            source_collection = self.source_db[str(collection_name)]
            records = source_collection.find({"company_id": company_id})
            for record  in records:
                print "Data retreived for! ", collection_name , "from mongo."
                del record["_id"]
                result.append(record)
        except Exception:
            print "\t\t Exception in getFinanceData: ", traceback.format_exc()
        return result

    def storeCompanyDataWithSource(self, resp_obj):
        company_id = resp_obj.get("company_id","")
        collection_name = resp_obj.get("collection_name","")
        source_name = resp_obj.get("source_name", "")
        source_collection = ""
        if collection_name:
            source_collection = self.source_db[str(collection_name)]
        # if company_id == 0:
        #     company_id = 123
        try:
            if source_name and company_id and source_collection:
                if "worker_data" in resp_obj:
                    del resp_obj["worker_data"]
                if not source_collection.find({"company_id" : company_id, "source_name" : source_name}).count():
                    source_collection.insert_one(resp_obj)
                    print resp_obj["company_id"], ":==>> data inserted in mongo!"
                else:
                    source_collection.update({"company_id" : company_id, "source_name" : source_name}, resp_obj, upsert = True)
                    print "Data not inserted, But updated in DB: ", collection_name
        except Exception:
            print "\t\t Exception in storeCompanyData: ", traceback.format_exc()

    def storeCompanyData(self, resp_obj):
        company_id = resp_obj["company_id"]
        collection_name = resp_obj["collection_name"]
        source_collection = self.source_db[str(collection_name)]
        query_dict = {"source_name": resp_obj["source_name"], "company_id": resp_obj["company_id"]}

        try:
            # if not source_collection.find({"company_name": company_name}).count():
            # source_collection.insert_one(resp_obj)
            source_collection.update(query_dict, resp_obj, upsert = True)
            print resp_obj["company_id"], ":==>> data inserted in mongo!"
            # else: print "Data is already avaliable for: ", collection_name
        except:
            print "\t\t Exception in storeCompanyData: ", traceback.format_exc()

    def storeVersionData(self, resp_obj):
        company_id = resp_obj["company_id"]
        collection_name = resp_obj["collection_name"]
        source_collection = self.version_db[str(collection_name)]
        try:
            source_collection.insert_one(resp_obj)
        except:
            print "\t\t Exception in storeCompanyData: ", traceback.format_exc()

    def getAgent3Data(self, company_id, collection_name):
        output = []
        try:
            doc = self.source_db[collection_name].find_one({"id": company_id})
            output = doc
        except Exception:
            print "ERROR in getAgent3TopicScores",traceback.format_exc()
        return output

    def saveAgent3Data(self, company_id, comp_name, collection_name, data):

        source_collection = self.source_db[collection_name]
        try:
            doc = {"id" : company_id, "name":comp_name, "topic_data" : data, "crawled_time" : int(time.time())}
            if not source_collection.find({"id": company_id}).count():
                source_collection.insert_one(doc)
                print "data inserted in mongo"
            else:
                source_collection.update({"id": company_id}, doc)
                print "data already present, so updated in mongo"

        except Exception:
            print "ERROR in saveAgent3TopicScores", traceback.format_exc()

    def getFinData(self, company_id):
        all_data = {}
        try:
            for source in ["yahoo_finance_data", "kable_finance_data"]:
                source_collection = self.source_db[source]
                docs = source_collection.find({"company_id": company_id})
                all_data[source] = {}
                for doc in docs:
                    del doc["_id"]
                    all_data[source] = doc
        except Exception as e:
            print "Exception in getFinData", e

        return all_data

    # def getCompanyDataServer(self, req_obj):
    #     # ------ server's mongo -----
    #     MONGO_HOST = self.config["serverip"]
    #     MONGO_DB = self.config["mongo_data_dump_db"]
    #     MONGO_USER = "azureuser"
    #     MONGO_PASS = "lightapp@2015#"
    #
    #     server = SSHTunnelForwarder(
    #         MONGO_HOST,
    #         ssh_username=MONGO_USER,
    #         ssh_password=MONGO_PASS,
    #         remote_bind_address=('127.0.0.1', 27017)
    #     )
    #     # ------ server's mongo -----
    #
    #
    #     result = {}
    #     company_id = req_obj["company_id"]
    #     collection_name = req_obj["collection_name"]
    #     print "starting remote server overview..."
    #     server.start()
    #     print "started remote server overview..."
    #     try:
    #         url = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:"+str(server.local_bind_port)+"/?authSource=users_db"
    #         # client = pymongo.MongoClient('127.0.0.1', server.local_bind_port) # server.local_bind_port is assigned local port
    #         if self.config["mongo_security_flag"]:
    #             client = MongoClient(url) # server.local_bind_port is assigned local port
    #         else:
    #             client = MongoClient()
    #
    #         source_db = client[MONGO_DB]
    #         source_collection = source_db[str(collection_name)]
    #         records = source_collection.find({"company_id": company_id})
    #         for record  in records:
    #             print "Data retreived for! ", collection_name , "from mongo."
    #             del record["_id"]
    #             result = record["company_data"]
    #             break
    #     except:
    #         print "\t\t Exception in getCompanyData: ", traceback.format_exc()
    #     print "stopping remote server overview..."
    #     server.stop()
    #     print "stopp remote server overview..."
    #     return result

    def getPeopleData(self, req_obj):
        result = {}
        collection_name = req_obj["collection_name"]
        try:
            source_collection = self.source_db[str(collection_name)]
            records = source_collection.find()
            for record  in records:
                print "Data retreived for! ", collection_name , "from mongo."
                if record["people_name"] not in result:
                    result[record["people_name"]] = record["people_name"]
        except:
            print "\t\t Exception in getPeopleData: ", traceback.format_exc()
        return result

    def storePeopleData(self, resp_obj):
        source_collection = self.source_db[str(resp_obj["collection_name"])]
        try:
            for people_name in resp_obj["people_list"]:
                if not source_collection.find({"people_name": people_name}).count():
                    source_collection.insert_one({ "people_name" : people_name})
        except:
            print "\t\t Exception in storePeopleData: ", traceback.format_exc()

    def storeCompanyList(self, company_name, company_list, json_data):
        print "in mongo_get_store.storeCompanyList"
        timestamp = str(int(time.time()))
        source_list = json_data.get("search_resources",{}).keys()
        # print "company_list",company_list, company_name
        collection = self.source_db[str(self.config["company_search_list_collection"])]
        try:
            if not collection.find({"company_name": company_name}).count():
                collection.insert_one({ "company_name" : company_name, "company_data_list" : company_list, "timestamp":timestamp, "source_list": source_list})
            else: print "Search Data is already avaliable for: ", company_name
        except:
            print "\t\t Exception in storeComapnyList: ", traceback.format_exc()

    def getCompanyList(self, company_name):
        search_list = []
        collection = self.source_db[str(self.config["company_search_list_collection"])]
        try:
            records = collection.find({"company_name": company_name})
            for record in records:
                search_list = record["company_data_list"]
                print "Data retreived for ", company_name , "from mongo."
                break
        except:
            print "\t\t Exception in getCompanyList: ", traceback.format_exc()
        return search_list

    def getSortedResults(self,search_results, sfdc_dict, need_score=False):
        sorted_results = []
        try:
            ordered_search_terms = sfdc_dict["search_names"]
            for search_term in ordered_search_terms:
                filtered_search_res = filter(lambda x:x["search_term"] == search_term, search_results)
                for each_comp_dict in filtered_search_res:
                    score = len(each_comp_dict.get("site_link",{}))
                    if "ticker" in each_comp_dict and each_comp_dict["ticker"].strip():
                        score += 1
                    if "city" in each_comp_dict and each_comp_dict["city"].strip():
                        score += 0.1
                    if "country" in each_comp_dict and each_comp_dict["country"].strip():
                        score += 0.1
                    each_comp_dict.update({"sorting_score":round(score,1)})
                sorted_results.extend(sorted(filtered_search_res, key=lambda x: (-x['sorting_score'],x["company_name"])))
            if not need_score:
                map(lambda comp_dict: comp_dict.pop('sorting_score') if 'sorting_score' in comp_dict else "", sorted_results)
            if len(search_results) == len(sorted_results):
                print "Function: getSortedResults ==> Search results sorted successfully."
            else:
                print "Function: getSortedResults ==> Something wrong in search results sorting."
        except Exception as e:
            print "Error in getSortedResults: ", traceback.format_exc(),e
        return sorted_results

    def getDistinctResults(self, comp_results, company_name):
        #removing duplicate and filtering results that doesn't match with search term
        try:
            company_name = company_name.strip().lower()
            cleaned_company_name = re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', company_name))
            comp_results = {comp_dict['id']:comp_dict for comp_dict in comp_results}.values()
            # company_name_list = [i.strip().lower() for i in company_name_list]
            # regex_escaped_comp_list = [re.escape(i) for i in company_name_list]
            # pattern = r'\b'+r"\b|\b".join(regex_escaped_comp_list)+r'\b'
            pattern = r'\b' + re.escape(company_name) + r'\b'
            cleaned_pattern = r'\b' + re.escape(cleaned_company_name) + r'\b'
            # comp_results = [res for res in comp_results if re.search(pattern,res["company_name"], re.IGNORECASE) or res["company_name"].strip().lower() in company_name_list]
            comp_results = [res for res in comp_results if re.search(pattern,res["company_name"], re.IGNORECASE) or re.search(cleaned_pattern,re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', res["company_name"])), re.IGNORECASE)]
        except Exception:
            print "Error in getDistinctResults:\n", traceback.format_exc()
        return comp_results

    def getCompanyDict(self, company_id):
        # to get company dict by company id from tata_company_search collection
        company_dict = {}
        try:
            collection = self.source_db[str(self.config["company_search_list_collection"])]
            search_results = filter(None,collection.find({},{"company_data_list":{"$elemMatch":{"id":company_id}},"_id":0}))
            search_results = map(lambda x:x['company_data_list'][0],search_results)
            search_length_dict = {len(str(comp_dict)):comp_dict for comp_dict in search_results}
            if search_length_dict:
                company_dict = search_length_dict[max(search_length_dict.keys())]
        except Exception as e:
            print "Error in getCompanyDict:\n", traceback.format_exc(),e
        return company_dict

    def save_company_dict(self,company_data):
        try:
            ## need to  change collection
            company_dict = deepcopy(company_data)
            index_name = "sfdc_account_id"
            collection_name = "tata_company_search_sfdc"
            collection = self.source_db[collection_name]
            if collection_name in self.source_db.collection_names():
                index_info = collection.index_information()
                if index_name not in index_info.keys():
                    collection.create_index([("SFAccounts_Id", ASCENDING)], name=index_name, unique=True)
                    print "created index: ", index_name
            else:
                collection.create_index([("SFAccounts_Id", ASCENDING)], name=index_name, unique=True)
                print "created index: ", index_name
            timestamp = int(time.time())
            company_dict.update({"timestamp": timestamp})
            collection.insert_one(company_dict)
            print "Saved company dict: ", company_dict["company_name"]
        except Exception as e:
            print "Error in save_company_dict:\n", traceback.format_exc(), e
        if "_id" in company_dict: del company_dict["_id"]
        if "timestamp" in company_dict: del company_dict["timestamp"]

    def get_company_dict(self, sfdc_id, sfdc_name=""):
        company_dict = {}
        try:
            collection = self.source_db["tata_company_search_sfdc"]
            matched_dict = collection.find_one({"SFAccounts_Id":sfdc_id},{"_id":0})
            same_name_dict = collection.find_one({"SFAccounts_Name":sfdc_name},{"_id":0}) if sfdc_name else {}
            # if matched_dict and matched_dict.get("timestamp") #some condition related to timestamp
            if matched_dict:
                company_dict = matched_dict
            elif sfdc_name and same_name_dict:
                same_name_dict["SFAccounts_Name"] = sfdc_name
                same_name_dict["SFAccounts_Id"] = sfdc_id
                print "\tFount company_dict by same name logic"
                self.save_company_dict(same_name_dict)
                company_dict = same_name_dict

            if "timestamp" in company_dict: del company_dict["timestamp"]
        except Exception as e:
            print "Error in get_company_dict:\n", traceback.format_exc(), e
        return company_dict

    def get_company_search_list(self, sfdc_name):
        search_list = []
        collection = self.source_db[str(self.config["company_search_list_collection"])]
        try:
            sfdc_name = sfdc_name.strip().lower()
            doc = collection.find_one({"account_name": sfdc_name})
            if doc:
                search_list = doc["search_results"]
                print "Search results retreived for ", sfdc_name, "from mongo."
        except Exception as e:
            print "Error in get_company_search_list:\n", traceback.format_exc(), e
        return search_list

    def save_company_search_results(self, sfdc_name, search_results, json_data):
        print "in save_company_search_results"
        timestamp = str(int(time.time()))
        source_list = json_data.get("search_resources",{}).keys()
        collection = self.source_db[str(self.config["company_search_list_collection"])]
        try:
            sfdc_name = sfdc_name.strip().lower()
            if not collection.find({"account_name": sfdc_name},{"_id":0}).count():
                collection.insert_one({
                    "account_name": sfdc_name,
                    "search_results": search_results,
                    "timestamp":timestamp,
                    "source_list": source_list
                    })
            else:
                print "Search Data is already avaliable for: ", sfdc_name
        except Exception as e:
            print "Exception in save_crawlers_search:\n", traceback.format_exc(), e

    def save_crawlers_search(self, crawler_name, sfdc_name, company_search_results):
        try:
            sfdc_name = sfdc_name.strip().lower()
            search_results = deepcopy(company_search_results)
            index_name = "crawler_search_index"
            collection_name = "tata_crawlers_search"
            collection = self.source_db[collection_name]
            if collection_name in self.source_db.collection_names():
                index_info = collection.index_information()
                if index_name not in index_info.keys():
                    collection.create_index([("account_name", ASCENDING), ("crawler_name", ASCENDING), ("company_name", ASCENDING)], name=index_name, unique=True)
                    print "created index: ", index_name
            else:
                collection.create_index([("account_name", ASCENDING), ("crawler_name", ASCENDING), ("company_name", ASCENDING)], name=index_name, unique=True)
                print "created index: ", index_name
            for company in search_results:
                extra_info = {
                    "crawler_name": crawler_name,
                    "account_name": sfdc_name,
                    "timestamp": int(time.time())
                    }
                company.update(extra_info)
                try:
                    collection.insert(company)
                except Exception as e:
                    print "Already saved..!!", company["company_name"], extra_info
            print "Search results saved successfully..!!"
        except Exception as e:
            print "Error in save_crawlers_search:\n", traceback.format_exc(), e

    def save_landing_page_data(self, data, page_name):
        try:
            data_to_save = deepcopy(data)
            data_to_save["page_name"] = page_name
            index_name = "email_id_page_name_index"
            collection_name = "landing_page_data"
            collection = self.source_db[collection_name]
            if collection_name in self.source_db.collection_names():
                index_info = collection.index_information()
                if index_name not in index_info.keys():
                    collection.create_index([("email_id", ASCENDING), ("page_name", ASCENDING)], name=index_name, unique=True)
                    print "created index: ", index_name
            else:
                collection.create_index([("email_id", ASCENDING), ("page_name", ASCENDING)], name=index_name, unique=True)
                print "created index: ", index_name
            data_to_save["timestamp"] = int(time.time())
            collection.insert(data_to_save)
            print "landing page data saved successfully..!!"
        except Exception as e:
            print "Error in save_landing_page_data:\n", traceback.format_exc(), e

    def get_landing_page_data(self, email_id, page_name="opportunity_page"):
        data = {}
        try:
            collection_name = "landing_page_data"
            collection = self.source_db[collection_name]
            mongo_doc = collection.find_one({"email_id":email_id, "page_name": page_name},{"_id":0})
            if mongo_doc:
                data = dict(filter(lambda x:x[0] in ["companies", "user_statistics", "email_id"], mongo_doc.items()))
            if page_name == "propensity_page":
                access_requests = self.get_access_requests({"user_type":"normal","email_id": email_id}).get("granted", [])
                access_requests = map(lambda x:dict(filter(lambda y:y[0] in ["account_id","account_name", "resolved_by"], x.items())), access_requests)
                valid_accounts = access_requests + data.get("companies",[])
                if valid_accounts:
                    data["companies"] = valid_accounts
        except Exception as e:
            print "Error in get_landing_page_data:\n", traceback.format_exc(), e
        return data

    def handle_account_access(self, json_data, search_results):
        try:
            page_name = json_data["page"] if json_data.get("page","") else "opportunity_page"
            if json_data.get("user_type","") != "analyst":
                user_specific_stats = self.get_landing_page_data(json_data["email_id"], page_name)
                user_account_ids = map(lambda x:x["account_id"], user_specific_stats.get("companies",[]))
                account_access_data = self.get_access_requests(json_data)
                requested_account_ids = map(lambda x:x["account_id"], account_access_data.get("requested",[]))
                denied_account_ids = map(lambda x:x["account_id"], account_access_data.get("denied",[]))
                for each in search_results:
                    if each["account_id"] not in user_account_ids: each.update({"account_access": False})
                    if each["account_id"] in requested_account_ids: each.update({"request_sent": True})
                    if each["account_id"] in denied_account_ids: each.update({"request_denied": True})
        except Exception as e:
            print "Error in handle_account_access:\n", traceback.format_exc(), e
        return search_results

    def get_access_requests(self, json_data):
        requests_data = {}
        try:
            mongo_pipeline = [
                {"$project":{"_id":0}},
                {"$lookup": {
                    "from": "SFAccounts",
                    "localField": "account_id",
                    "foreignField": "Id",
                    "as": "account_data"
                    },
                },
                {"$unwind": {"path": "$account_data","preserveNullAndEmptyArrays": False}},
                {"$addFields":{"account_name":"$account_data.Name"}},
                {"$project":{"account_data":0}},
                {"$group":{"_id":"$access","accounts":{"$push":"$$ROOT"}}}]
            if json_data["user_type"] != "analyst":
                mongo_pipeline.insert(0,{"$match":{"email_id": json_data["email_id"]}})
            mongo_docs = list(self.sfdc_db["account_access"].aggregate(mongo_pipeline, allowDiskUse=True))
            requests_data = {i["_id"]:i["accounts"] for i in mongo_docs}
        except Exception as e:
            print "Error in get_access_requests:\n", traceback.format_exc(),e
        return requests_data

    def check_followed_accounts(self, json_data, search_results, add_followed_accounts=False):
        try:
            mongo_doc = self.sfdc_db["account_followers"].find_one({"email_id": json_data["email_id"]})
            followed_accounts = mongo_doc.get("followed_accounts",[]) if mongo_doc else []
            followed_accounts = sorted(followed_accounts, key=lambda x:x["followed_time"], reverse=True)
            followed_accounts = map(lambda acc: dict(filter(lambda x:x[0] in ["account_id","account_name"], acc.items()), following=True),followed_accounts)
            followed_accounts_ids = list(set(map(lambda x:x["account_id"], followed_accounts)))

            if add_followed_accounts:
                search_results = filter(lambda x: x["account_id"] not in followed_accounts_ids, search_results)
                search_results = followed_accounts + search_results
            else:
                for each in search_results:
                    if each["account_id"] in followed_accounts_ids:
                        each.update({"following":True})
        except Exception as e:
            print "Error in check_followed_accounts\n", traceback.format_exc(), e
        return search_results

    def get_discover_raw_data(self, discover_id):
        doc = {}
        try:
            if discover_id:
                doc = self.crawler_raw_db["discover"].find_one({"discover_id":discover_id},{"_id":0})
        except Exception as e:
            print "Exception in get_discover_raw_data:\n", traceback.format_exc(), e
        return doc

    def readRecentBlacklist(self,company_id,url_list):
        source_collection = self.source_db["tata_recent_development_blacklist"]
        resp =[]
        try:
            resp = list(source_collection.aggregate(
                [
                  { "$match" : { "company_id" : company_id }} ,
                  { "$project": { "permitted_urls": { "$setDifference": [url_list,"$blacklisted_urls"] }, "_id": 0 } }
                ]
             ))
            resp = resp[0]["permitted_urls"] if resp else url_list
        except Exception as e:
            print "READ RECENT BLACKLIST : ",traceback.format_exc()
        return resp

    def setRecentBlacklist(self,company_id,company_name,blacklisted_news):
        blacklisted_urls = map(lambda d: d["link"],blacklisted_news)
        source_collection = self.source_db["tata_recent_development_blacklist"]
        try:
            source_collection.update(
                       {"company_id" : company_id},
                       {"$setOnInsert":{"company_name":company_name},
                        "$addToSet": { "blacklisted_urls": { "$each": blacklisted_urls },
                        "blacklisted_news" : { "$each": blacklisted_news } } },
                       True
                     )
        except Exception:
            print "SET RECENT BLACKLIST : ",traceback.format_exc()

    def storeRecentDev(self, mongo_data):
        collection_name = mongo_data["collection_name"]
        source_collection = self.source_db[str(collection_name)]
        search_by = {"company_id": mongo_data["company_id"]}
        try:
            source_collection.update(search_by, mongo_data, upsert = True)
            print mongo_data["company_id"], ":==>> data inserted in mongo!"
        except:
            print "\t\t Exception in storeCompanyData: ", traceback.format_exc()

    def getcompanyDict(self,company_ids):
        raw_rslts = list(self.source_db["tata_company_search"].aggregate([{ '$unwind': "$company_data_list" },{'$match':{'company_data_list.id':{'$in': company_ids}}}]))
        grp_rslts = {}
        for raw_dict in raw_rslts:
            if "company_data_list" in raw_dict and "id" in raw_dict["company_data_list"]:
                if raw_dict["company_data_list"]["id"] not in grp_rslts: grp_rslts[raw_dict["company_data_list"]["id"]] =[]
                raw_dict["company_data_list"]["sorted"] = raw_dict["sorted"] if "sorted" in raw_dict else False
                if "_id" in raw_dict["company_data_list"]: del raw_dict["company_data_list"]["_id"]
                grp_rslts[raw_dict["company_data_list"]["id"]].append(raw_dict["company_data_list"])  #company_data_list is dictonary
        grp_rslts = dict(map(lambda (k,v):(k,self.selector(v)),grp_rslts.items()))
        return grp_rslts

    def selector(self,v):
        rslts = {}
        s_rslts = sorted(v,key=lambda sv:"sorted" in sv and isinstance(sv["sorted"],bool),reverse = True)
        if s_rslts: rslts = s_rslts[0]
        return rslts


    def getNewsletterEntry(self,event_data):
        try:
            resp = list(self.source_db["tata_newsletter_panel"].aggregate([
                        {"$match" : { "newsletter_id" : event_data["newsletter_id"]}},
                        { "$project": {
                            "_id" : 0,
                            "recipient_id" : 1,
                            "newsletter_id" :1,
                            "frequency":1,
                            "company_id":1,
                            "utc_time":1,
                            "date":1,
                            "day":1
                            }
                        }]))

            if resp :
                resp = resp[0]
            else: resp = {}
        except Exception:
            print "\t\t Exception in getNewsletterEntry : ", traceback.format_exc()
        return resp


    def storeNewsletterPanel(self,mongo_data,news_letter_status):
        source_collection = self.source_db["tata_newsletter_panel"]
        try:
            # resp = list(source_collection.aggregate([
            #             {"$match" : { "newsletter_id" : mongo_data["newsletter_id"]}},
            #             { "$project": {
            #                 "news_exists":
            #                     {"$setIntersection": [
            #                             { "$map":
            #                                 {
            #                                    "input": "$company_news",
            #                                    "as": "cnews",
            #                                    "in":  "$$cnews.news_id"
            #                                 }
            #                             },
            #                             map(lambda d: d["news_id"],mongo_data["company_news"])
            #                         ]
            #                     },
            #                 "_id":0,
            #                 "sent_news": 1,
            #                 "last_notified_time":1,
            #                 "status":1,
            #                 "deleted_news":1,
            #                 "new_crawl_news":1
            #                 }
            #
            #             }])
            #         )
            resp = list(source_collection.aggregate([
                        {"$match" : { "newsletter_id" : mongo_data["newsletter_id"]}},
                        { "$project":
                            {
                                "news_exists_raw": {
                                       "$concatArrays": [
                                            {
                                                "$map":
                                                    {
                                                       "input": "$company_news",
                                                       "as": "cnews",
                                                       "in":  {"$toLower":"$$cnews.headline"}
                                                    }
                                            },
                                            {
                                                "$map":
                                                    {
                                                       "input": "$company_news",
                                                       "as": "cnews",
                                                       "in":  "$$cnews.news_id"
                                                    }
                                            },
                                            {
                                                "$map":
                                                    {
                                                       "input": "$company_news",
                                                       "as": "cnews",
                                                       "in":  "$$cnews.link"
                                                    }
                                            }
                                        ]
                                },
                                "sent_news": 1,
                                "last_notified_time":1,
                                "status":1,
                                "deleted_news":1,
                                "new_crawl_news":1
                            }
                        },
                        { "$project" :
                            {
                                "company_news": {
                                    "$filter" : {
                                        "input": mongo_data["company_news"],
                                        "as": "new_news",
                                        "cond": {
                                            "$and": [
                                                {"$not": [{ "$setIsSubset" : [["$$new_news.news_id"], "$news_exists_raw"]}]},
                                                {"$not": [{"$setIsSubset": [[{"$toLower":"$$new_news.headline"}],"$news_exists_raw"]}]},
                                                {"$not": [{"$setIsSubset": [[{"$toLower":"$$new_news.link"}],"$news_exists_raw"]}]}
                                            ],
                                        }
                                    }
                                },
                                "_id":0,
                                "sent_news": 1,
                                "last_notified_time":1,
                                "status":1,
                                "deleted_news":1,
                                "new_crawl_news":1
                            }
                        }
                        ])
                    )

            if resp :
                print "before crawled_news : ", len(mongo_data["company_news"])
                mongo_data["sent_news"] = resp[0]["sent_news"]
                if resp[0]["company_news"] : mongo_data["company_news"] = resp[0]["company_news"]
                else :mongo_data["company_news"] = []
                print "after crawled_news : ", len(mongo_data["company_news"])
                mongo_data["new_crawl_news"] = map(lambda x: x["news_id"],mongo_data["company_news"])
                news_letter_status["fresh_news_count"] = len(mongo_data["company_news"])

                if resp[0].get("last_notified_time"):     #new key added and it was not in old mongo data
                    news_letter_status["last_notified_time"] = resp[0]["last_notified_time"]

                if resp[0].get("status"):
                    mongo_data["status"] = resp[0]["status"]

                if resp[0].get("deleted_news"):
                    mongo_data["deleted_news"] = resp[0]["deleted_news"]

                # if resp[0].get("new_crawl_news"):
                #     mongo_data["new_crawl_news"].append(resp[0]["new_crawl_news"])

                source_collection.update(
                    {"newsletter_id" : mongo_data["newsletter_id"]},
                    {
                      '$pull': {
                        'company_news': {
                            'company_id': {
                                '$nin': mongo_data["company_id"]}}
                        }
                    },
                    True
                )
            else:
                news_letter_status["fresh_news_count"] = len(mongo_data["company_news"])

            source_collection.update(
                {"newsletter_id" : mongo_data["newsletter_id"]},
                {"$push": { "company_news": { "$each": mongo_data["company_news"] } },
                  '$set': {
                        "selected_news":  [],
                        "recipient_id" : mongo_data["recipient_id"],
                        "sent_news" : mongo_data["sent_news"],
                        "utc_time" : mongo_data["utc_time"],
                        "day" : mongo_data["day"],
                        "date" : mongo_data["date"],
                        "frequency" : mongo_data["frequency"],
                        "company_id" : mongo_data["company_id"],
                        "company_name" :mongo_data["company_name"],
                        "crawled_timestamp" : mongo_data["crawled_timestamp"],
                        "deleted_news" : mongo_data["deleted_news"],
                        "status" : mongo_data["status"],
                        "new_crawl_news" : mongo_data["new_crawl_news"]
                    }
                },
                True
            )
            print "STORED NEWSLETTER FOR :", mongo_data["newsletter_id"]
        except Exception:
            print "\t\t Exception in storeNewsletterPanel : ", traceback.format_exc()

    def getNewsletterPanel(self,search_by):
        mongo_data = {"recipient_id":[],"company_news":[]}
        if "operation" in search_by and search_by["operation"] in ["preview_newsletter"]:
            try:
                resp = list(self.source_db["tata_newsletter_panel"].aggregate([
                            {"$match" : { "newsletter_id" : search_by["newsletter_id"]}},
                            {"$project" : { "company_news": { "$filter" : {
                                                "input": "$company_news",
                                                "as": "cnews",
                                                "cond": {
                                                    "$and": [{ "$setIsSubset" : [["$$cnews.news_id"], "$selected_news"]},
                                                        {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$sent_news"]}]},
                                                        {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$deleted_news"]}]}]
                                                }}
                                            }
                                            ,"_id" : 0,"recipient_id" : 1,"crawled_timestamp":1}
                            }
                            ]))

                if resp : mongo_data.update(resp[0])

            except Exception:
                print "\t\t Exception in getNewsletterPanel part 1: ", traceback.format_exc()

        elif "operation" in search_by and search_by["operation"] in ["preview_last_newsletter"]:
            mongo_data = {"last_sent_newsletter" : {"recipient_id":[],"newsletter":[]}}
            try:
                resp = list(self.source_db["tata_newsletter_panel"].aggregate([
                            {"$match" : { "newsletter_id" : search_by["newsletter_id"]}},
                            {"$project" : { "last_sent_newsletter": { "$filter" : {
                                                "input": "$notified_newsletter_log",
                                                "as": "nnl",
                                                "cond":{ "$setIsSubset" : [["$$nnl.notified_time"], ["$last_notified_time"]]},
                                            }
                                            }
                                            ,"_id" : 0}
                            }
                            ]))

                if resp and resp[0]["last_sent_newsletter"]:
                    mongo_data = {"last_sent_newsletter" : resp[0]["last_sent_newsletter"][0]}
            except Exception:
                print "\t\t Exception in getNewsletterPanel part 1: ", traceback.format_exc()


        # elif "category" in search_by and search_by["category"]:
        #     try:
        #         resp = list(source_collection.aggregate([
        #                     {"$match" : { "newsletter_id" : search_by["newsletter_id"]}},
        #                     {"$project" : { "company_news": { "$filter" : {
        #                                     "input": "$company_news",
        #                                     "as": "cnews",
        #                                     "cond": { "$and": [
        #                                                 { "$eq": ["$$cnews.category", search_by["category"]]},
        #                                                 {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$sent_news"]}]},
        #                                                 {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$deleted_news"]}]}
        #                                                 ]}}
        #                                     }
        #                                     ,"_id" : 0,"recipient_id" : 1}
        #                     }
        #                     ]))
        #
        #         if resp : mongo_data.update(resp[0])
        #
        #     except Exception:
        #         print "\t\t Exception in getNewsletterPanel part 2: ", traceback.format_exc()

        else:
            try:
                 resp = list(self.source_db["tata_newsletter_panel"].aggregate([
                            {"$match" : { "newsletter_id" : search_by["newsletter_id"]}},
                            {"$project" : { "company_news": { "$filter" : {
                                                "input": "$company_news",
                                                "as": "cnews",
                                                "cond":{
                                                    "$and": [
                                                        {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$sent_news"]}]},
                                                        {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$deleted_news"]}]}]
                                                }
                                            }
                                            }
                                            ,"_id" : 0,"recipient_id" : 1,"crawled_timestamp":1,"new_crawl_news" :1}
                            }
                            ]))
                 if resp : mongo_data.update(resp[0])
            except:
                print "\t\t Exception in getNewsletterPanel part 3 :", traceback.format_exc()
        return mongo_data

    def notifyNewsletter(self,event_data):
        notify_newsletter = []
        try:
            notify_newsletter = list(self.source_db["tata_newsletter_panel"].aggregate([
                            {'$match':{'$and':[
                                { 'utc_time': { '$gt':event_data["b_time"],"$lte":event_data["p_time"] }},
                                {
                                    '$or':[
                                        {'$and' : [
                                            {'frequency':{'$eq': "onetime"}},
                                            {'notified':{'$eq': "no"}}
                                         ]},
                                        {'$and' : [
                                            {'frequency':{'$eq': "daily"}}
                                         ]},
                                        {'$and' : [
                                            {'frequency':{'$eq': "weekly"}},
                                            {'day':{'$eq': event_data["day_str"]}}
                                         ]},
                                        {'$and' : [
                                            {'frequency':{'$eq': "monthly"}},
                                            {'date':{'$eq': event_data["only_date"]}}
                                         ]}
                                    ]
                                },
                                {'status':{'$eq': "active"}}
                                ]}},
                            {"$project" :
                                    { "company_news": {
                                           "$filter" : {
                                               "input": "$company_news",
                                               "as": "cnews",
                                               "cond": {
                                                    "$and": [
                                                        { "$setIsSubset" : [["$$cnews.news_id"], {
                                                           "$switch": {
                                                              "branches": [
                                                                 { "case": { "$and": [{ "$gt": [ { "$size": "$selected_news" }, 0 ] }, not event_data["notify_analyst"]] }, "then": "$selected_news" },
                                                                 { "case": { "$and": [not event_data["notify_analyst"]] }, "then": ["$$cnews.news_id"] },
                                                                 { "case": { "$and": [event_data["notify_analyst"]] }, "then": ["$$cnews.news_id"] }
                                                              ],
                                                              "default": []
                                                           }}]
                                                         },
                                                        {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$sent_news"]}]},
                                                        {"$not": [{"$setIsSubset": [["$$cnews.news_id"],"$deleted_news"]}]}
                                                    ]
                                               }
                                           }
                                        }
                                        ,"_id" : 0,
                                        "recipient_id" : 1,
                                        "newsletter_id" :1,
                                        "selected_news":1,
                                        "frequency":1,
                                        "company_id":1,
                                        "utc_time":1,
                                        "date":1,
                                        "day":1
                                    }
                                }
                            ]))
        except Exception:
            print traceback.format_exc()
        return notify_newsletter

    def recrawlNewsletter(self,event_data):
        update_newsletters = {}
        try:
            update_newsletters = list(self.source_db["tata_newsletter_panel"].aggregate([
                {'$match':{'$and':[
                            {
                                '$or':[
                                    {'$and' : [
                                        {'frequency':{'$eq': "daily"}}
                                     ]},
                                    {'$and' : [
                                        {'frequency':{'$eq': "weekly"}},
                                        {'day':{'$eq': event_data["day_str"]}}
                                     ]},
                                    {'$and' : [
                                        {'frequency':{'$eq': "monthly"}},
                                        {'date':{'$eq': event_data["only_date"]}}
                                     ]}
                                ]
                            },
                            {'status':{'$eq': "active"}}
                            ]}},
                {"$project" : {
                    "_id" : 0,
                    "newsletter_id" :1,
                    "recipient_id" : 1,
                    "company_id":1,
                    "frequency":1,
                    "utc_time":1,
                    "date":1,
                    "day":1}
                }
            ]))
        except Exception:
            print traceback.format_exc()
        return update_newsletters

    def editActionNewsletter(self, event_data):
        try:
            newsletter_id = event_data['newsletter_id']
            company_news = event_data['company_news']
            news_ids = event_data['news_ids']
            existing_newsids = self.source_db["tata_newsletter_panel"].find({'newsletter_id': newsletter_id}).distinct('company_news.news_id')
            to_replace_news = filter(lambda ids: ids in existing_newsids,news_ids)
            if to_replace_news:
                self.source_db["tata_newsletter_panel"].update(
                        {'newsletter_id': newsletter_id},
                        {'$pull': {'company_news': {'news_id': {'$in': to_replace_news}}}}
                )
            self.source_db["tata_newsletter_panel"].update(
                    {'newsletter_id': newsletter_id},
                    # {'$pushAll': {'company_news': company_news}}
                    { "$push": { "company_news": { "$each": company_news } }}
            )
        except Exception:
            print traceback.format_exc()

    def selectActionNewsletter(self, event_data):
        newsletter_id = event_data['newsletter_id']
        news_ids = event_data['news_ids']
        self.source_db["tata_newsletter_panel"].update(
                {'newsletter_id': newsletter_id},
                # {'$addToSet': {'selected_news': {'$each': news_ids}}}
                {'$set': {'selected_news':  news_ids}}
        )

    def newsletterActionDB(self,company_new):
        try:
            if "basic" in company_new and company_new["basic"]:
                self.client["tata_action"]["tata_newsletter_panel_action"].update(
                    {
                        "news_id" : company_new["news_id"],
                        "newsletter_id" : company_new["newsletter_id"],
                        "basic" : True
                    },
                    {"$setOnInsert":{
                        "company_news":company_new["company_news"],
                        'action': company_new["action"],
                        "timestamp":company_new["timestamp"]
                        }
                    # "$addToSet": { "modified": company_new["timestamp"] }
                    },
                    True
                )
            else:
                self.client["tata_action"]["tata_newsletter_panel_action"].insert_one(company_new)
        except Exception:
            print traceback.format_exc()

    def newsletterMoveNews(self,event_data):
        company_new = {}
        action_db = {
            "newsletter_id" : event_data["newsletter_id"],
            "timestamp" : self.current_milli_time(),
            'news_id': event_data['news_id'],
            'action': event_data["operation"]
        }
        try:
            company_new = list(self.source_db["tata_newsletter_panel"].aggregate([
                {'$match':{'newsletter_id': event_data['newsletter_id']}},
                {'$project': {
                    'previous': {'$filter': {
                        'input': '$company_news',
                        'as': 'company_new',
                        'cond': {'$eq': ['$$company_new.news_id', event_data['news_id']]}
                    }},
                    '_id': 0
                }}
              ]))[0]['previous'][0]
            if company_new:
                action_db["basic"] = True
                action_db["company_news"] = company_new
                self.newsletterActionDB(action_db)
                action_db["company_news"].update({"category":event_data['new_category']})
                action_db["basic"] = False
                self.newsletterActionDB(action_db)
                del action_db
        except Exception:
            print traceback.format_exc()
        try:
            self.source_db["tata_newsletter_panel"].update(
                       {'newsletter_id': event_data['newsletter_id'] ,
                         "company_news.news_id" : event_data['news_id']},
                       {'$set': {
                           "company_news.$.category" : event_data['new_category']
                        }}
               )
        except Exception:
            print traceback.format_exc()

    def readNewNewsletter(self,search_by):
        news = {}
        try:
            resp = list(self.source_db["tata_newsletter_panel"].aggregate([
                            {"$match" : { "newsletter_id" : search_by["newsletter_id"]}},
                            {"$project" : { "company_news": { "$filter" : {
                                                "input": "$company_news",
                                                "as": "cnews",
                                                "cond":{
                                                    "$setIsSubset": [
                                                        ["$$cnews.news_id"],
                                                        [search_by["news_id"]]
                                                    ]
                                                }
                                            }
                                        }
                                        ,"_id" : 0}
                            }
                            ]))
            if resp and resp[0]["company_news"]:
                news = resp[0]["company_news"]
        except Exception:
            print traceback.format_exc()
        return news

    def newsletterStatus(self, event_data):
        newsletter_id = event_data['newsletter_id']
        self.source_db["tata_newsletter_panel"].update(
                {'newsletter_id': newsletter_id},
                {'$set': {'status':  event_data["newsletter_status"]}}

        )

    def newsletterNewNews(self, event_data):
        newsletter_id = event_data['newsletter_id']
        self.source_db["tata_newsletter_panel"].update(
                {'newsletter_id': newsletter_id},
                {'$set': {'new_crawl_news':  event_data["new_crawl_news"]}}

        )

    def removeActionNewsletter(self, event_data):
        newsletter_id = event_data['newsletter_id']
        news_ids = event_data['news_ids']
        self.source_db["tata_newsletter_panel"].update(
                {'newsletter_id': newsletter_id},
                # {'$pull': {'selected_news': {'$in': news_ids}}}
                { "$push": { "deleted_news": { "$each": news_ids }}}
        )

    def sendNewsletter(self, event_data):
        newsletter_id = event_data['newsletter_id']
        event_data.pop('newsletter_id')
        self.source_db['tata_newsletter_panel'].update(
                {'newsletter_id': newsletter_id},
                {'$set': event_data}
        )

    def newsletterSentStatus(self,event_data):
        try:
            set_by = {
                        "notified":"yes" ,
                        "selected_news" :[],
                        "new_crawl_news" : []
            }
            if event_data["company_news"]:
                set_by["last_notified_time"] = event_data['last_notified_time']

            self.source_db["tata_newsletter_panel"].update(
                {'newsletter_id': event_data['newsletter_id']},
                {
                    "$push":{
                        "notified_newsletter_log":{
                            "notified_time" : event_data['last_notified_time'],
                            "newsletter" : event_data["company_news"],
                            "recipient_id" : event_data["recipient_id"],
                            "company_id" : event_data["company_id"],
                            "selected_news" : True if event_data["selected_news"] else False
                            }
                        },

                    '$addToSet': {
                        'sent_news': {'$each': event_data['recent_sent_news']}
                        },

                    '$set': set_by
                }
            )
        except Exception:
            print traceback.format_exc()

    def newsletterPanelActions(self,event_data):
        try:
            self.newsletter_mapper[event_data['operation']](event_data)
        except Exception:
            print traceback.format_exc()

    def FinanceExcelUpdate(self,req):
        try:
            self.source_db['tata_heatmap_excel_collection'].update({
                        "customer_names" : req["customer_names"]},
                        {"$set":{"company_revenue":req["revenue_dict"]}},
                        upsert = False)
        except Exception:
            print traceback.format_exc()

    def getSetAnnualReport(self,event_data):
        response = {}
        try:
            if event_data["operation"] in ["read"]:
                response = self.source_db["annual_report_links"].find_one({"company_id": event_data["company_id"]},{"_id":0})
                if not response: response = {}
                if "_id" in response : del response["_id"]

            elif event_data["operation"] in ["write"]:
                del event_data["operation"]
                self.source_db["annual_report_links"].update({"company_id": event_data["company_id"]}, event_data, upsert = True)

            elif event_data["operation"] in ["delete"]:
                self.source_db["annual_report_links"].remove({"company_id": event_data["company_id"]})

            elif event_data["operation"] in ["analyst_read"]:
                response = self.source_db["analyst_annual_report_source"].find_one({"company_id": event_data["company_id"]},{"_id":0})
                if not response: response = {}
                if "_id" in response : del response["_id"]

            elif event_data["operation"] in ["analyst_delete"]:
                self.source_db["analyst_annual_report_source"].remove({"company_id": event_data["company_id"]})

        except Exception:
            print traceback.format_exc()
        return response

    def getSecPdfLink(self,event_data):
        try:
            cursor = self.source_db["sec_data"].find(event_data).sort(
                    [
                        ("year", DESCENDING),
                        ("quarter", DESCENDING)
                    ]
                )
        except Exception:
            cursor = ""
        return cursor

    def updateTimestamp(self,resp_obj):
        company_id = resp_obj["company_id"]
        collection_name = resp_obj["collection_name"]
        source_collection = self.source_db[str(collection_name)]
        query_dict = {"source_name": resp_obj["source_name"], "company_id": resp_obj["company_id"]}
        try:
            source_collection.update_one(query_dict,{'$set':{"crawled_timestamp":resp_obj["crawled_timestamp"]}},upsert=False)
            print resp_obj["company_id"], ":==>> Timestamp Updated"
        except:
            print "\t\t Exception in updateTimestamp: ", traceback.format_exc()

    def getCountryCityRegion(self,search_key,country_code=''):
       if country_code : search_key=search_key+'.'+country_code
       try:
           source_collection = self.source_db["country_city_region"]
           records = source_collection.find_one({"id":"1"},{"_id":0,search_key:1})
       except:
           print "\t\t Exception in getCompanyData: ", traceback.format_exc()
           records={}
       return records

    def sfdc_rule_validation(self, company_id_list):
        valid_ids = []
        try:
            sfaccounts_collection = self.sfdc_db["SFAccounts"]
            invalid_companies = []
            valid_segments = ["Enterprise","Service Provider","MES","Next - Gen","GVS","Enterprise;SMB","GMS","Enterprise;Internal","Enterprise;MES","Next - Gen;MES","Mobile"]
            sfdc_info = list(sfaccounts_collection.find({
                "Id":{"$in":company_id_list}},
                {"Total_TCV_Closed__c":1,"Id":1,"Name":1,"Count_Opportunity__c":1, "Segment__c":1}
                ))
            for company in sfdc_info:
                if (company["Segment__c"] in valid_segments) and ((company["Total_TCV_Closed__c"] > 0) or company["Count_Opportunity__c"] > 3):
                    valid_ids.append(company["Id"])
                else:
                    invalid_companies.append(company)
            

            if not valid_ids and invalid_companies:
                invalid_companies = sorted(invalid_companies, key=lambda x:(x["Count_Opportunity__c"],x["Total_TCV_Closed__c"]), reverse=True)
                valid_ids.append(invalid_companies[0]["Id"])
                invalid_companies = invalid_companies[1:]
                print "\tadded out of rule company"
            
            if invalid_companies:
                research_account_ids = self.get_research_accounts()
                for i in deepcopy(invalid_companies):
                    if i["Id"] in research_account_ids:
                        valid_ids.append(i["Id"])
                        invalid_companies.remove(i)

            for i in invalid_companies:
                print "\tRemoved: ", i["Id"], i["Name"]
        except Exception as e:
            print "Error in sfdc_rule_validation:\n", traceback.format_exc(), e
        return valid_ids

    def get_research_accounts(self):
        research_account_ids = []
        try:
            api_url = "https://tataresearchstag.lightinfosys.com/asmi/get_research_account_ids"
            response = json.loads(self.io_requests.requestHandlerGET("tata_reserach", api_url)[-1])
            if response and response["status"] == 200:
                research_account_ids = response["data"]
        except Exception as e:
            print "Error in get_research_accounts:\n", traceback.format_exc(), e
        return research_account_ids

    def UpdateCompanyDictSFDC(self,sfdc_id,response_json):
        try:
            source_collection = self.source_db["tata_company_search_sfdc"]
            source_collection.update({"SFAccounts_Id":sfdc_id},response_json,upsert=True)
        except:
            print "\t\t Exception in CheckSFDCDb: ",traceback.format_exc()

    def removeRecord(self,request_json):
        result = False
        SFAccounts_Id = request_json["SFAccounts_Id"]
        collection_name = request_json["collection_name"]
        db_name = request_json["db_name"]
        try:
            source_collection = self.client[str(db_name)][str(collection_name)]
            source_collection.remove({"SFAccounts_Id": SFAccounts_Id})
            source_collection.find_one({"SFAccounts_Id": SFAccounts_Id},{"_id":0})
        except:
            print "\t\t Exception in removeRecord: ", traceback.format_exc()
        return result
