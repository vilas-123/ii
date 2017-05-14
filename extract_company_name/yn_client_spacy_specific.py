import json
import gearman

class SpacyClient(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])

    def run(self):
        query_list = [
                "do you have information on tata"
            ]

        for query in query_list:
            print query
            data = json.dumps({'sentence': query})
            completed_job_request = self.gm_client.submit_job("yn_worker", data)
            data = json.loads(completed_job_request.result)
            print json.dumps(data["focus_word"], indent = 4)
            print raw_input("-----------")

if __name__ == '__main__':
   SpacyClient().run()
