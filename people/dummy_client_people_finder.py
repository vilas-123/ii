import json,gearman

class DummyPerson(object):
    def __init__(self):
        with open("../web/config.json") as filename:
            self.config = json.load(filename)
        with open("../common/worker_name.config") as filename:
            self.worker_config = json.load(filename)
        with open("sample_people_info.json") as filename:
            self.mark_sunday = json.load(filename)
        
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        
    def run(self):
        data_to_send = json.dumps({
            # "linkedIn_handle" : "https://www.linkedin.com/in/marksunday/"
            "linkedIn_handle" : "https://www.linkedin.com/in/sachinbansal/"
            })
        result = self.gm_client.submit_job(str(self.worker_config['person']), data_to_send)
        print result.result
        result = json.loads(result.result)
        print result
        
        
if __name__ == '__main__':
    DummyPerson().run()