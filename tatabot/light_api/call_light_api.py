from datetime import datetime
import re
import gearman
import json
import traceback
from unidecode import unidecode
import requests
import urllib2
import traceback
import gearman

class CallLightAPI():
    def __init__(self):
        with open("tatabot/config.json") as filename:
            self.config = json.load(filename)
        with open("tatabot/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["call_light_api"]), self.callResponser)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker_name = str(self.worker_names["decider"])
        
    def callLight(self, query):
        print "sending request to light api.."
        api_query = urllib2.quote(query)
        url_query =  "http://lightstaging.cloudapp.net/webquery/apiNew?query="+api_query+"&API_KEY=rokid"
        print url_query
        input_time = int(datetime.now().strftime("%s"))
        count_thres = 0
        answer = ""
        while not answer and count_thres < 2:
            count_thres += 1
            result = requests.get(url_query)
            answer = ""
            try:
                if result:
                    jsonResponse = json.loads(result._content)
                    if jsonResponse["result"]:
                        if "answer" in jsonResponse["result"][0]:
                            answer = jsonResponse["result"][0]["answer"]
                        elif "snippet" in jsonResponse["result"][0]:
                            answer = jsonResponse["result"][0]["snippet"]
            except Exception, e:
                print "Exception Occurred",e
                print traceback.format_exc()
        output_time = int(datetime.now().strftime("%s"))
        print "Time Taken : ", output_time - input_time
        return answer
    
    def callResponser(self,gjob,gdata):
        print "call received"
        data_dict = json.loads(gdata.data)
        query = data_dict.get("query","")
        data_dict["light_to_ui"] = False
        data_dict["channel"] = "light"
        try :
            response_text = self.callLight(query) if query else ""
            data_dict["response_text"] =  response_text if response_text else "I'm sorry, but you have me stumped there. I don't seem to have any information on your input."
        except Exception as e :
            data_dict["response_text"] = "I'm sorry, but you have me stumped there. I don't seem to have any information on your input."
        print json.dumps(data_dict, indent=4)
        self.gm_client.submit_job(self.gm_worker_name, json.dumps(data_dict), background= True)
        print "Data sent to decider worker"
        print "-----"*15
        return json.dumps({})

if __name__ == '__main__':
    print "Waiting for call..."
    CallLightAPI().gm_worker.work()
