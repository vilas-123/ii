import re
import time
import json
from pymongo import MongoClient, ASCENDING
from gearman import GearmanWorker, GearmanClient
from common.network_IO_requests import Helper

class DiscoverRawData(Helper):

    def __init__(self):
        super(DiscoverRawData, self).__init__()
        with open("web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("save_raw_data_discover",self.save_data)
        self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.discover_collection = self.mongo_client["tata_crawlers_data"]["discover"]
        self.check_index()

    def check_index(self):
        index_name = "discover_id_1"
        if "discover" in self.mongo_client["tata_crawlers_data"].collection_names():
            index_info = self.discover_collection.index_information()
            if index_name not in index_info.keys():
                self.discover_collection.create_index([("discover_id", ASCENDING)], name=index_name, unique=True)
                print "created index: ", index_name
        else:
            self.discover_collection.create_index([("discover_id", ASCENDING)], name=index_name, unique=True)
            print "created index: ", index_name

    def save_data(self, gjob, gdata):
        print "Call received..!!"
        try:
            data = json.loads(gdata.data)
            main_data = data["raw_data"]
            link = data["link"]
            discover_id = link.split("/")[-1]
            discover_id = str(discover_id) if discover_id.isdigit() else ""
            document = {
                "company_name":main_data.get("name","").strip().lower(),
                "full_name":main_data.get("fullName","").strip().lower(),
                "discover_id": discover_id,
                "source_link": link,
                "raw_data": {"main_data":main_data},
                "crawled_timestamp": int(time.time())
                }
            print "Company: ", document["company_name"]
            print "Link: ", document["source_link"]
            for heading, link_dict in main_data.get("_links",{}).items():
                if heading not in ["self","orgChartDetailedPersonList","employees"] and link_dict.get("href","") and re.search(discover_id,link_dict.get("href","")):
                    time.sleep(2)
                    _, status_code, sub_data = self.requestHandler("discover", link_dict["href"], type_json=True, session_obj_needed=True)
                    if status_code == 200:
                        document["raw_data"][heading] = sub_data
                        print "\tData Found: ",heading
                    else:
                        print "\t\t Session Expired.. ", heading, link_dict["href"]
            self.discover_collection.insert(document)
            print "\t inserted..!!"
        except Exception as e:
            print "\tError: ", e
        print "------"*10
        return json.dumps({})

if __name__ == '__main__':
    obj = DiscoverRawData()
    print "Waiting for call.."
    obj.gm_worker.work()
