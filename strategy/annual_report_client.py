import os
import json
import gearman

class FeedbackUpdateClient(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])

    def run(self):
        data = {
                    "company_name" : "chicos fas inc"
                }
        completed_job_request = self.gm_client.submit_job("feedback_new", json.dumps(data))
        print raw_input("-----------")

if __name__ == '__main__':
   FeedbackUpdateClient().run()
