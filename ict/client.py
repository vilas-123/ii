import json
import gearman

class ICTClient(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])

    def run(self):
        company_name = raw_input("Enter company name : ")
        page_number = raw_input("Enter page number : ")
        data = json.dumps({'company_name': company_name, "page_number" : page_number})
        completed_job_request = self.gm_client.submit_job("tata_ict", data)
        data = json.loads(completed_job_request.result)
        print json.dumps(data['results'], indent = 4)


if __name__ == '__main__':
   ICTClient().run()
