import json
import gearman

class SpacyClient(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])

    def run(self):

        query_list = [
                        "what is the status of oracle",
                        "what are the ict spendings of tata motors"

                    ]

        for query in query_list:
            print query
            data = json.dumps({'sentence': query})
            completed_job_request = self.gm_client.submit_job("wh_worker", data)
            data = json.loads(completed_job_request.result)
            print json.dumps(data["focus_word"], indent = 4)

if __name__ == '__main__':
   SpacyClient().run()
