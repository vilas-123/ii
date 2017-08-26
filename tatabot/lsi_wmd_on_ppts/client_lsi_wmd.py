import gearman
import json

class Client(object):
    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        
    def check_request_status(self, job_request):
        if job_request.complete:
            print "Job %s finished!  Result: %s - %s" % (job_request.job.unique, job_request.state, job_request.result)
            print
            print "~" * 20
            print job_request.result
            print "~" * 20
        elif job_request.timed_out:
            print "Job %s timed out!" % job_request.unique
        elif job_request.state == JOB_UNKNOWN:
            print "Job %s connection failed!" % job_request.unique

    def run(self, query = "", company=""):
        req = {"query": query, "company": company}
        completed_job_request = self.gm_client.submit_job("lsi_wmd_worker_sharepoint", json.dumps(req))
        self.check_request_status(completed_job_request)

if __name__ == '__main__':
    while True:
        query = raw_input("Chat with me: ")
        company = raw_input("company: ")
        Client().run(query, company)