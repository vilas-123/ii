import json
from python3_gearman import GearmanWorker

class ConfigReader(object):
    def __init__(self):
        with open("./db/local_storage/inputs/config.json") as filename:
            self.web_config = json.load(filename)
        self.config_function_mapper = {
            "web_config":self.readWebConfig
        }
        self.gearman_worker = GearmanWorker(["localhost:4730"])
        self.gearman_worker.register_task("config_reader",self.interface)
        print ("LOADED")

    def readWebConfig(self):
        return self.web_config

    def interface(self, _, g_d):
        print ("RECEIVED ...")
        instant = json.loads(g_d.data)
        config_file = self.config_function_mapper[instant["config_name"]]()
        print ("DONE WITH THE JOB")
        return json.dumps(config_file)

if __name__ == '__main__':
    ConfigReader().gearman_worker.work()
