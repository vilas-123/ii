from gearman import GearmanClient
import pickle, json

class Multitasker():
    def __init__(self):
        with open("web/config.json","r") as configfile:
            self.config = json.load(configfile)
        self.gm_client= GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        
    
    def job_submitter(self, company_name, req):
        returnvalue = {}
        input_data_kable = dict(req_obj_kable =   pickle.dumps(req["req_obj_kable"]), company_name = company_name)
        ## IV BYPASS
        # input_data_iv = dict(req_obj_iv =   pickle.dumps(req["req_obj_iv"]), company_name = company_name)
        input_data_discover = dict(req_obj_discover =   pickle.dumps(req["req_obj_discover"]), company_name = company_name)
        list_of_jobs = [dict(task=str(self.config["kable_login"]), data=json.dumps(input_data_kable)),
                        dict(task=str(self.config["discover_login"]), data=json.dumps(input_data_discover))]
        ## IV BYPASS
                        # dict(task=str(self.config["iv_login"]), data=json.dumps(input_data_iv))]
    
        # list_of_jobs = [dict(task=str(self.config["iv_login"]), data=json.dumps(input_data_iv))]
        submitted_requests = self.gm_client.submit_multiple_jobs(list_of_jobs, wait_until_complete=True)
        completed_requests = self.gm_client.wait_until_jobs_completed(submitted_requests, poll_timeout=15.0)
        for completed_job_request in completed_requests:
            # print completed_job_request.gearman_job.task
            # print vars(completed_job_request)
            print type(completed_job_request.result)
            returnvalue[completed_job_request.gearman_job.task.split("_")[0]] = json.loads(completed_job_request.result)
        return returnvalue
    

if __name__ == '__main__':
    m = Multitasker()
    