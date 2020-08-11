import json
import traceback
from python3_gearman import GearmanWorker

class ConfigReader(object):
    def __init__(self):
        self.config_function_mapper = {
            "web_config":self.readWebConfig,
            "asmiv3_call_structure_config" : self.readASMIv3CallConfig
        }
        self.gearman_worker = GearmanWorker(["localhost:4730"])
        self.gearman_worker.register_task("config_reader",self.interface)
        print ("LOADED")

    def readWebConfig(self):
        web_config = {}
        try:
            with open("./db/local_storage/inputs/config.json") as filename:
                web_config = json.load(filename)
        except Exception:
            print (traceback.format_exc())
        return web_config

    def readASMIv3CallConfig(self):
        asmiv3_call_struct_config = {}
        try:
            with open("./asmi_v3/config/asmiv3_call_structure_config.json") as filename:
                asmiv3_call_struct_config = json.load(filename)
        except Exception:
            print (traceback.format_exc())
        return asmiv3_call_struct_config

    def interface(self, _, g_d):
        print ("RECEIVED ...")
        instant = json.loads(g_d.data)
        config_file = self.config_function_mapper[instant["config_name"]]()
        print ("DONE WITH THE JOB")
        return json.dumps(config_file)

if __name__ == '__main__':
    ConfigReader().gearman_worker.work()
