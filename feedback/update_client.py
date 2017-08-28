import os
import json
import gearman


class FeedbackUpdateClient(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])

    def run(self):
        data = json.dumps(
                {
            "socket_id": "/#S1tyzFMerwfPbTR2AAAB",
            "data": {
                        "company_name":"citrix systems",
                        "financial_revenue":{
                        "yearly_Income After Tax":{
                        "downvote":"55",
                        "source_link":"https://technology.globaldata.com/Company/Summary/oracle_corporation#Finance",
                        "source_name":"kable",
                        "upvote":"555",
                        "id" : "timestamp_100",
                        "tab_name" : "finance"
                    }
                    },
                    "feedback_text":"iksg dfjgsdf gdfgf"
                    },
            "channel": "ui"
            }
            )
        completed_job_request = self.gm_client.submit_job("feedback_new", data)
        print raw_input("-----------")



if __name__ == '__main__':
   FeedbackUpdateClient().run()
