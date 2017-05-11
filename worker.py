import gearman
import json
import requests

class Runner(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["chat_worker"]),self.run)
    
    def run(self, gearman_job, job):
        print "in chat_worker run"
        print job.data
        return ""
if __name__ == '__main__':
    run_obj = Runner()
    run_obj.gm_worker.work()