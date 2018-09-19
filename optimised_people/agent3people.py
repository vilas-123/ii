import json
import gearman, datetime
import traceback, time
from common.agent3_script import Agent3Functions
from common.network_IO_requests import Helper

class KeyPeopleAgent3(Helper):
    def __init__(self):
        super(KeyPeopleAgent3,self).__init__()
        self.source_name = "agent3"
        self.agent3_obj = Agent3Functions()
        # with open("./web/config.json") as filename:self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_people_agent3",self.start)
    
    def hitPeopleApi(self, agent3id):
        # "https://tata.agent3.net/api/executives/Y_byEKHHW0CNWs-c3BIPcQ"
        people_data = []
        try:
            url = "https://tata.agent3.net/api/executives?accounts=" + agent3id + "&limit=200"
            _,status_code,people_data = self.requestHandler("agent3",url,30,self.agent3_obj.headers,True,True)     
            #res = session.get(url, headers=self.agent3_obj.headers, proxies = self.proxy_dict, timeout = 10)
            #people_data = res.json()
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
        gearman_data["source_name"] =  self.source_name
        output = {
            "company_id": gearman_data.get("company_id", ""),
            "source_name" : self.source_name,
            "company_name" : gearman_data["company_name"],
            "source_link" : [],
            "company_data" : [],
            "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s"))
        }
    
        try:
            session = self.sourceSessionObject("agent3")
            stripped_comp_name = gearman_data["stripped_name"]
            company_name = gearman_data["company_name"]
            company_id = gearman_data["company_id"]
            print "company_name : ",company_name
            if stripped_comp_name:
                match_output = self.agent3_obj.getMatchedId(company_name,stripped_comp_name, session) #funtion to match company and return agent3Id
                agent3_comp_id = match_output.get("matched_id","")
                agent3_comp_name = match_output.get("agent3_comp_name","")
                if agent3_comp_name and agent3_comp_id:
                    print "company match found on agent 3 : ", agent3_comp_name
                else:
                    print "company match not found on agent 3"

            if agent3_comp_id:
                company_data = self.agent3_obj.getPeopleList(agent3_comp_id)
                print "extracting people details"
            if company_data:
                for i in company_data:
                    if "_id" in i: del i["_id"]
                company_data = self.formatData(company_data, company_name)
            output["company_data"] = company_data
            print "Count ::",len(output["company_data"])
        except Exception:
            print "ERROR in start() : \n",traceback.format_exc()
        gearman_data["data"] = output
        print "call sent to people_accumulator ...\n"
        self.gm_client.submit_job("tata_people_accumulator", json.dumps(gearman_data), background = True)
        return json.dumps({})


if __name__ == '__main__':
    obj = KeyPeopleAgent3()
    print "waiting for call..."
    obj.gm_worker.work()
