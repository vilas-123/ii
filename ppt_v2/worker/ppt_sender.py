import json
import gearman
import traceback
import os
import time
from datetime import datetime
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class PptSender(object):
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("tatabot/worker_name.config","r") as config_file: self.tatabot_worker_name_config = json.load(config_file)
        self.ppt_tab_mapping= {'Overview':'overview',
                                'ICT Expense':'ict',
                                'News':'recent_development',
                                'Total Revenue':'finance',
                                'SWOT Analysis':'swot',
                                'Strategy':'strategy',
                                'Sharepoint Assets':'sharepoint',
                                'Geographical Presence':'geographic'}

        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_ppt_sender",self.main)
    
    def senderInterface(self,group_socket_id,button_enable_call,ppt_path,filePath,company_id):
        try:
            result = {}
            reverse_ppt_tab_mapping = {v:k for k,v in self.ppt_tab_mapping.items()}
            for each_socket_id,socket_data in group_socket_id.items():
                result['last_generated'] = {}
                result['company_id'] = company_id
                result["sId"] = each_socket_id
                tabs_present = socket_data.get('tabs_present_in_ppt',[])
                tabs_present = [reverse_ppt_tab_mapping[tab] for tab in tabs_present]
                timestamp = socket_data.get("timestamp","")
                data_changed = socket_data.get("data_changed", False)
                result['data_changed'] = data_changed
                if timestamp and ppt_path:
                    date_str = datetime.strftime(datetime.fromtimestamp(int(socket_data.get("timestamp"))),"%d %b, %Y at %I:%M %p")
                    if result['data_changed']: 
                        result['response'] = "A previous report was generated on " + date_str +". What would you like to do?"
                    else: 
                        result['response'] = "Click the button below to download the file."
                else:
                    result['response'] = "No Generated Reports Found. Would you like to generate a report?"

                if button_enable_call:
                    if ppt_path:
                        result['last_generated'] = dict(path ="http://" + self.config["serverip"] + ":7054" +ppt_path.replace('./web','') if ppt_path else '',tabs_present = tabs_present)
                    socketIO.emit("tata_ppt",result)
                    print (":::-----EMMITING TO SOCKET_ID------::::", each_socket_id)
                else:
                    if os.path.exists(ppt_path):
                        result['path'] = "http://" + self.config["serverip"] + ":7054" +ppt_path.replace('./web','') if ppt_path else ''
                        path_to_send = filePath if filePath else ppt_path
                        if path_to_send.startswith("http://"):filePath = filePath.replace('http://localhost:7054','./web')
                        result['last_generated'] = dict(path ="http://" + self.config["serverip"] + ":7054" +path_to_send.replace('./web','') if ppt_path else '',tabs_present = tabs_present)
                    socketIO.emit("tata_ppt",result)
                    socketIO.emit("tata_ppt_path",result)
                    print (":::-----EMMITING TO SOCKET_ID------::::", each_socket_id)
                print(result)
        except Exception as e:
            print "Error in PPT Sender Interface",traceback.format_exc(e)
        return ""
    
    def main(self, gjob, gdata):
        try:
            print "Call Recieved------->"
            data_dict = json.loads(gdata.data)
            socket_id = data_dict.get("socket_id",'')
            group_socket_id = data_dict.get("group_socket_id",{socket_id:data_dict})
            company_id = data_dict['company_data'][0]["id"]
            company_name = data_dict['company_data'][0]["company_name"]
            ppt_path = data_dict.get("link",'')
            filePath = data_dict.get("filePath","")
            button_enable_call = data_dict.get("button_enable",False)
            self.senderInterface(group_socket_id,button_enable_call,ppt_path,filePath,company_id)
            # if button_enable_call:
            #     self.senderInterface(group_socket_id,button_enable_call,ppt_path,filePath)
            # else:
            #     redis_socket_info = self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "getKeyRedisData", "company_id" : company_id+'_ppt_calls'}))
            #     redis_socket_info = json.loads(redis_socket_info.result).get('result',{})
            #     for key,value in group_socket_id.items():redis_socket_info.update({key:value})
            #self.senderInterface(group_socket_id,button_enable_call,ppt_path,filePath,company_id)
            print (":::-----DONE------::::")
            # self.gm_client.submit_job("tata_ppt_redis", json.dumps({"worker_function" : "deleteRedisData", "company_id" : company_id+"_ppt_calls"}))
        except Exception as e:
          print traceback.format_exc(),e
        return json.dumps({})

if __name__ == '__main__':
    print ("Waiting for request...")
    PptSender().gm_worker.work()
