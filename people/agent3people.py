import json, pickle
import gearman, datetime
import traceback, time
from common.agent3_script import Agent3Functions
from common.get_proxy import GetProxyClass

class KeyPeopleAgent3(object):
    def __init__(self):
        self.source_name = "agent3"
        self.agent3_obj = Agent3Functions()
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["people_agent3"]),self.start)

    def hitPeopleApi(self, session, agent3id):
        # "https://tata.agent3.net/api/executives/Y_byEKHHW0CNWs-c3BIPcQ"
        people_data = []
        try:
            url = "https://tata.agent3.net/api/executives?accounts=" + agent3id + "&limit=200"
            res = session.get(url, headers=self.agent3_obj.headers, proxies = self.proxy_dict, timeout = 10)
            people_data = res.json()
            people_data = people_data.get("results", [])
        except Exception:
            print "\nError in hitPeopleApi\n",traceback.format_exc()
        return people_data


    def replaceIdBysId(self, flatten_data):
        try:
            for emp in flatten_data:
                curr_id = emp.get("id", None)
                emp.update({"web_id" : curr_id})
        except Exception:
            print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
        return flatten_data

    def addRootCompany(self, data, company_name):
        company_root = {
            # "id": 1,
            "reportsToId" : None,
            "title" : "",
            "email" : "",
            "contact" : "",
            "image_url" : "images/company1.jpg",
            "address" : "",
            "department" : "",
            "fullName" : company_name,
            "children" : [],
            "geography" : "",
            "linkedInUrl":"",
            "twitterHandle":"",
            "city":"",
            "country":"",
            "country_code":"",
            "cxo":False,
            "root":True,
            "source":self.source_name
            }
        data.insert(0,company_root)
        return data

    def formatData(self, employee_list, company_name):
        output = []
        counter = 0
        for each in employee_list:
            counter += 1
            temp = {
                "city": "",
                "reportsToId": None,
                "title": each["jobTitle"],
                "country": "",
                "id": 0,
                "web_id" : each["id"],
                "twitterHandle": "",
                "email": "",
                "linkedInUrl": "",
                "contact": "",
                "image_url": "images/icon-person1.png",
                "country_code": "",
                "address": "",
                "department": "People",
                "fullName": each["firstName"] + " " + each["lastName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter),
                "cxo" : False,
                "children": [],
                "no_of_children" : 0,
                "geography": ""
            }
            output.append(temp)
        for item in output:
            # cxo_list = ["ceo","cfo", "cto", "coo", "cro", "cio", "cmo", "chief", "chairman"]
            # if any(i in item["title"].lower() for i in cxo_list) :
            item["cxo"] = False

        if output:
            # output = self.replaceIdByPersonId(output)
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

    def start(self, gearman_job, gearman_data):
        print "call received"
        gearman_data = json.loads(gearman_data.data)
        company_data = []
        stripped_comp_name = ""
        company_id = ""
        company_name = ""
        agent3_comp_id = ""
        agent3_comp_name = ""

        try:
            company_dict = gearman_data.get("company_dict", [])
            session = pickle.loads(gearman_data["session"])
            if company_dict:
                stripped_comp_name = company_dict[0].get("stripped_name", "")
                company_name = company_dict[0].get("company_name", "")
                company_id = company_dict[0].get("id", "")


            ppt_found_flag = gearman_data.get("ppt_found", False)
            ppt_flag = gearman_data.get("ppt_flag", False)

            crawl_flag = True
            socket_id = gearman_data["socket_id"]
            channel = gearman_data.get("channel","")
            output = {
                "company_id": company_dict[0]["id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [],
                "company_data" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "worker_data" : gearman_data.get("worker_data", {})
            }


            db_data = []
            if "db_data" in gearman_data and self.source_name in gearman_data["db_data"]:
                db_data = gearman_data["db_data"][self.source_name]
            if db_data:
                output = db_data
                print "Got data from : ", self.config["people_collection"]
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
                # self.agent3_obj.updateAllPeople(session) #updateMongoCollection for all the employees available on Agent3
                if stripped_comp_name:
                    match_output = self.agent3_obj.getMatchedId(company_name,stripped_comp_name, session) #funtion to match company and return agent3Id
                    agent3_comp_id = match_output.get("matched_id","")
                    agent3_comp_name = match_output["agent3_comp_name"]
                    if agent3_comp_name and agent3_comp_id:
                        print "company match found on agent 3 : ", agent3_comp_name
                    else:
                        print "company match not found on agent 3"

                if agent3_comp_id:
                    company_data = self.agent3_obj.getPeopleList(agent3_comp_id)
                if company_data:
                    for i in company_data:
                        if "_id" in i:
                            del i["_id"]
                    company_data = self.formatData(company_data, company_name)
                    # company_data = self.replaceIdByPersonId(company_data)
                    # company_data = self.addRootCompany(company_data, company_name)
                    output["company_data"] = company_data
                    output["crawled_timestamp"] = int(datetime.datetime.utcnow().strftime("%s"))
            output["collection_name"] = self.config["people_collection"]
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
            print "ERROR in start() : \n",traceback.format_exc()
            output = {
                'source_link': [],
                'source_name': self.source_name,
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

        return json.dumps({})


if __name__ == '__main__':
    obj = KeyPeopleAgent3()
    print "waiting for call..."
    obj.gm_worker.work()
