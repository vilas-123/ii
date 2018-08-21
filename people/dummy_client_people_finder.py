import json,gearman

class DummyPerson(object):
    def __init__(self):
        with open("../web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])

    def run(self):
        data_to_send = json.dumps({
            "name" : "dieter zetsche",
            "company" : "daimler",
            "linkedIn_handle" : ""
            })
        res = self.gm_client.submit_job('tata_person_active', data_to_send)
        if res and res.complete:
            print "inside -----------------------"
            res = json.loads(res.result)
            print json.dumps(res, indent = 4)
            print "-----"

            print "-----"
            with open('profile.json', 'w') as f:
                json.dump(res, f, indent = 2)


if __name__ == '__main__':
    DummyPerson().run()
