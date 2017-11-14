import subprocess
import requests
import json
import os
    
class TelegramAlarm():
    def __init__(self):
        self.clusters = ["normal","minor","major","critical"]
    
    def getGearmanlogs(self):
        log_file = os.popen("gearadmin --status |column -t")
        log_dict = dict(filter(None,map(lambda line : self.lineToDictionary(line) , log_file)))
        print json.dumps(log_dict,indent = 3)
        return log_dict
        
    def lineToDictionary(self,line):
        return_tuple = ()
        splitted_line = line.split()
        if splitted_line and len(splitted_line)==4:
            to_be_key = splitted_line[0]
            to_be_value = {"pending" : splitted_line[1],"processing" : splitted_line[1],"instances" : splitted_line[3]}
            return_tuple = (to_be_key,to_be_value)
        return return_tuple
    
    def decideCluster(gm_log_dict):
        pass
        
    def monitorGearmanJobs(self):
        gm_log_dict = self.getGearmanlogs()
        cluster_jobs = dict(map(lambda (key,value): self.decideCluster(key,value),gm_log_dict.items()))
        
    def telegramAlert(self,error_dict):
        try:
            url = 'http://lightapp.cloudapp.net/smsinterface/hadoopClosecallTest'
            error_log = '<b>TATA COMMUNICATIONS </b><br>On : <b>' + error_dict["worker_name"]+'</b> <br>Error : ' + error_dict["error_desc"]
            log_to_telegram = {"msg" : str(error_log)}
            telegram_resp = requests.post(url, data = log_to_telegram)
            print "SENT ERROR LOG ON TELEGRAM"
        except Exception as e:
            print "SERIOUS ISSUE ..... PLZ CHECK TELEGRAM ALERT FLOW :: ",e
            
if __name__ == '__main__':
    error_dict = {"worker_name" : "Demo Worker", "error_desc": "Checking Flow" }
    TelegramAlarm().telegramAlert(error_dict)
