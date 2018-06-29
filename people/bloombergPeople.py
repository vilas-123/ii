import requests, json
import time
from gearman import GearmanWorker, GearmanClient
from datetime import datetime
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from people.bloomberg import Bloomberg
import traceback
import time,datetime

class GetBloomberg(object):
    def __init__(self):
        self.source_name = "bloomberg"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.proxy_dict = GetProxyClass().getProxy()
        self.bloomberg_people_info = Bloomberg()
        self.mongo_obj = MongoGetStore()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["people_bloomberg"]),self.keyPeopleExecutives)

    def replaceIdByPersonId(self, flatten_data):
        try:
            for emp in flatten_data:
                curr_id = emp.get("id", None)
                emp.update({"web_id" : curr_id})
        except Exception:
            print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
        return flatten_data

    def formatData(self, blommberg_res, company_name):
        output = []
        counter = 0
        for each in blommberg_res:
            counter += 1
            temp = {
                "city": "",
                "reportsToId": None,
                "title": each["title"],
                "country": "",
                "id": 0,
                "twitterHandle": "",
                "email": "",
                "linkedInUrl": "",
                "contact": "",
                "image_url": "images/icon-person1.png",
                "country_code": "",
                "address": "",
                "department": "People",
                "fullName": each["name"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter),
                "cxo" : False,
                "children": [],
                "no_of_children" : 0,
                "geography": ""
            }
            output.append(temp)
        for item in output:
            # cxo_list = ["ceo","cfo", "cto", "coo", "cro", "cio", "cmo", "chief", "chairman"]
            # if any(i in item["title"].lower() for i in cxo_list) :
            item["cxo"] = True

        if output:
            output = self.replaceIdByPersonId(output)
            root_dict = {
                            "city": "",
                            "reportsToId": None,
                            "title": "",
                            "country": "",
                            # "id": 1,
                            "twitterHandle": "",
                            "email": "",
                            "linkedInUrl": "",
                            "contact": "",
                            "image_url": "images/company1.jpg",
                            "country_code": "",
                            "address": "",
                            "department": "",
                            "fullName": company_name,
                            "root": True,
                            "source": self.source_name,
                            "cxo" : False,
                            "children": [],
                            "geography": ""
                        }
            output.insert(0, root_dict)
        return output

    # def keyPeopleExecutives(self,ticker, country_code, company_name):
    def keyPeopleExecutives(self, gearman_job, job):
        print "call received in key people executives"
        gearman_data = json.loads(job.data)
        ppt_found_flag = gearman_data.get("ppt_found", False)
        ppt_flag = gearman_data.get("ppt_flag", False)
        try:
            crawl_flag = True
            print "data received : \n", json.dumps(gearman_data, indent = 4)
            socket_id = gearman_data["socket_id"]
            channel = gearman_data.get("channel","")
            company_dict = gearman_data["company_dict"]
            company_name = company_dict[0]["company_name"]
            ticker = company_dict[0]["ticker"]
            country_code = company_dict[0]["stripped_country"]
            bloomberg_link = "https://www.bloomberg.com"
            output = {
                "company_id": company_dict[0]["id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [
                    bloomberg_link
                ],
                "company_data" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "worker_data" : gearman_data.get("worker_data", {})

            }
            db_data = []
            if "db_data" in gearman_data and self.source_name in gearman_data["db_data"]:
                db_data = gearman_data["db_data"][self.source_name]
            if db_data:
                output = db_data
                print "Got data from ", self.config["people_collection"]
                last_crawl_time = output["crawled_timestamp"]
                # last_crawl_time = 1501686234 #epoch time of 2nd August, 2017
                time_now = int(time.time())
                time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                time_diff = time_diff.days
                if time_diff <= 15:
                    crawl_flag = False
                    print " not going to crawl...\n"
            if crawl_flag:
                print "getting data.."
                rsp_json = {}
                key_people_executives = []
                company_data = []
                for each_ticker in ticker.split(","):
                    each_ticker = each_ticker.strip()
                    print "Getting results for ticker: ", each_ticker
                    bloomberg_link = "https://www.bloomberg.com/markets/api/management/executives/" + each_ticker + "%3A" + country_code + "?locale=en"
                    print bloomberg_link
                    response = requests.get( bloomberg_link, proxies = self.proxy_dict)
                    if response.status_code == 200 and "json" in dir(response):
                        rsp_json = response.json()
                        if "executives" in rsp_json:
                            break
                try:
                    if rsp_json and 'executives' in rsp_json and rsp_json['executives']:
                        people = rsp_json['executives']
                        counter = 0
                        for value in people:
                            people_dict = {'name':'','title':'','link':''}
                            if 'name' in value and value['name']:
                                people_dict['name'] = value['name'] #+ "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
                            if 'title' in value and value['title']:
                                people_dict['title'] = value['title']
                            if 'slug' in value and value['slug']:
                                person_link = value['slug']
                                people_dict["link"] = person_link
                            if person_link:
                                key_people_executives.append(people_dict)
                        company_data = self.formatData(key_people_executives, company_name)
                except Exception:
                    print "ERROR in crawl\n",traceback.format_exc()
                output["company_data"] = company_data
                output["crawled_timestamp"] = int(datetime.datetime.utcnow().strftime("%s"))
                output["source_link"] = ["https://www.bloomberg.com"]
            output["collection_name"] = self.config["people_collection"]
            print json.dumps(output, indent=4)
            # self.mongo_obj.storeCompanyDataWithSource(output)
            if "_id" in output:
                del output["_id"]
            data_to_send = {
                "socket_id": socket_id,
                "timestamp": gearman_data["timestamp"],
                "data": output,
                "total_calls": gearman_data["total_calls"],
                "channel" : channel,
                "ppt_found" : ppt_found_flag,
                "ppt_flag": ppt_flag,
                "fresh_data" : crawl_flag,
                "company_dict" : company_dict,
                "query_details": gearman_data.get("query_details",{})
            }
        except Exception:
            print "ERROR in keyPeopleExecutives\n", traceback.format_exc()
            output = {
                'source_link': [],
                'source_name': 'bloomberg',
                'company_data': [],
                'crawled_timestamp': int(datetime.datetime.utcnow().strftime("%s"))
            }
            total_calls = gearman_data.get("total_calls", "")
            socket_id = gearman_data.get("socket_id", "")
            time_stamp = gearman_data.get("timestamp", "")
            channel = gearman_data.get("channel","")
            data_to_send = {
                "socket_id": socket_id,
                "timestamp": time_stamp,
                "data": output,
                "total_calls": total_calls,
                "channel" : channel,
                "ppt_found" : ppt_found_flag,
                "ppt_flag": ppt_flag,
                "fresh_data" : crawl_flag,
                "company_dict" : company_dict,
                "query_details": gearman_data.get("query_details",{})
            }

        data_to_send['query'] = gearman_data.get("query","")
        if "company_coverage" in gearman_data:
            data_to_send['company_coverage'] = gearman_data.get('company_coverage',False)
            data_to_send['source_file_name'] = gearman_data.get("source_file_name","")
        print "call sent to people_accumulator ...\n"
        self.gm_client.submit_job(str(self.worker_names["people_accumulator"]), json.dumps(data_to_send), background = True)
        return json.dumps({})


if __name__ == '__main__':
    obj = GetBloomberg()
    print "waiting for call..."
    obj.gm_worker.work()
    # data = obj.keyPeopleExecutives('hon', 'US', 'honeywell')
    # print json.dumps(data, indent = 4)
