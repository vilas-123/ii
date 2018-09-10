import json
import datetime
import traceback
from gearman import GearmanWorker, GearmanClient
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
from common.get_proxy import GetProxyClass
from common.network_IO_requests import Helper


class GetBloomberg(Helper):
    def __init__(self):
        super(GetBloomberg, self).__init__()
        self.source_name = "bloomberg"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_people_bloomberg",self.keyPeopleExecutives)
        self.current_time = int(time.time())
        self.headers = {
            "Accept" :	"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Encoding" : "gzip, deflate, br",
            "Accept-Language" : "en-GB,en;q=0.5",
            "Connection" : "keep-alive",
            "Host" : "www.bloomberg.com",
            "Upgrade-Insecure-Requests" : "1",
            "User-Agent" : "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:61.0) Gecko/20100101 Firefox/61.0"
        }
    
    def replaceIdByPersonId(self, flatten_data):
        try:
            for emp in flatten_data:
                emp["web_id"] = emp.get("id", None)

        except Exception:
            print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
        return flatten_data

    def formatData(self, blommberg_res, company_name,source_link):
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
                "fullName": each["name"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(self.current_time) + "_" + self.source_name + "_" + str(counter),
                "cxo" : True,
                "children": [],
                "no_of_children" : 0,
                "geography": "",
                "source_link" : source_link
            }
            output.append(temp)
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

    def getBloombergData(self, ticker, country_code):
        key_people_executives = []
        ticker = ticker.strip()
        bloomberg_link = "https://www.bloomberg.com/markets/api/management/executives/" + ticker + "%3A" + country_code + "?locale=en"
        try:
            _, status_code, response_json = self.requestHandler("bloomberg", bloomberg_link, type_json=True,headers = self.headers)
            
            if status_code == 200 :
                if response_json and 'executives' in response_json and response_json['executives']:
                    people = response_json['executives']
                    for value in people:
                        people_dict = {'name':'','title':'','link':''}
                        if 'name' in value and value['name']:
                            people_dict['name'] = value['name'] #+ "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
                        if 'title' in value and value['title']:
                            people_dict['title'] = value['title']
                        if 'slug' in value and value['slug']:
                            people_dict["link"] = value['slug']
                        if value['slug']:
                            key_people_executives.append(people_dict)
        except Exception as e:
            print "ERROR in getBloombergData\n", traceback.format_exc()
        return (key_people_executives, bloomberg_link)

    def keyPeopleExecutives(self, gearman_job, job):
        print "call received ..."
        data_dict = json.loads(job.data)
        data_dict["source_name"] = self.source_name
        company_name = data_dict["company_name"]
        ticker = data_dict["ticker"]
        country_code = data_dict["stripped_country"]
        output = {
            "company_id": data_dict["company_id"],
            "source_name" : self.source_name,
            "company_name" : company_name,
            "source_link" : [],
            "company_data" : [],
            "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
        }
        print "company_name ::",company_name
        try:
            key_people_executives = []
            company_data = []
            try:
                with ThreadPoolExecutor(20) as pool:
                    futures = [pool.submit(self.getBloombergData, tick, country_code) for tick in ticker.split(",")]
                    key_people_executives = [r.result() for r in as_completed(futures)]
            except Exception:
                key_people_executives = []
                print traceback.format_exc()
            if key_people_executives:
                key_people_executives = filter(lambda k: k and k[0],key_people_executives)
                key_people_executives.sort( key = lambda a: len(a[0]),reverse = True)
                for each in key_people_executives:
                    if each[0] and each[1]:
                        company_data = self.formatData(each[0], company_name,each[1])
                        output["source_link"] = [each[1]]
                        break
            output["company_data"] = company_data
            print "Count ::",len(output["company_data"])
        except Exception:
            print "ERROR in keyPeopleExecutives\n", traceback.format_exc()
        data_dict["data"] = output
        print "call sent to people_accumulator ...\n"
        
        self.gm_client.submit_job("tata_people_accumulator", json.dumps(data_dict), background = True)
        return ""

if __name__ == '__main__':
    obj = GetBloomberg()
    print "waiting for call..."
    obj.gm_worker.work()
