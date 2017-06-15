import json,gearman
import pickle

class DummyPerson(object):
    def __init__(self):
        with open("../web/config.json") as filename:
            self.config = json.load(filename)
        with open("../common/worker_name.config") as filename:
            self.worker_config = json.load(filename)
        # with open("sample_people_info.json") as filename:
        #     self.mark_sunday = json.load(filename)
        
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        
    def run(self):
        data_to_send = json.dumps({
            "name" : "dieter zetsche",
            "company" : "daimler",
            "linkedIn_handle" : ""
            # "linkedIn_handle" : "sachinbansal"
            })
        res = self.gm_client.submit_job(str(self.worker_config['person_2']), data_to_send)
        if res and res.complete:
            print "inside -----------------------"
            res = json.loads(res.result)
            print json.dumps(res, indent = 4)
            print "-----"
            # res = json.dumps(res, ensure_ascii=False).encode('utf8')
            
            print "-----"
            with open('profile.json', 'w') as f:
                json.dump(res, f, indent = 2)
        # print res.result
        # resul = json.loads(res.result)
        # print resul
        
        
if __name__ == '__main__':
    DummyPerson().run()