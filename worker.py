import gearman
import json
import requests

class Runner(object):
    def __init__(self):
        with open("common/config.json") as filename:
            self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)
        self.req_obj_cable = self.login_cable()

    def run(self, gearman_job, job):
        print "in chat_worker run"
        print job.data
    
    def login_cable(self):
        headers = {"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Connection":"keep-alive",
                "Content-Type":	"application/x-www-form-urlencoded",
                "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:53.0) Gecko/20100101 Firefox/53.0"
            }
        auth = {
            "pwd":"evs@1234",
            "rme":"true",
            "uid":"Smriti.singh@tatacommunications.com"
            }
    
        req_obj = requests.Session()
        req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth, headers = headers)
        return req_obj        
    
    
if __name__ == '__main__':
    run_obj = Runner()
    run_obj.gm_worker.work()