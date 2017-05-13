import json
import gearman
import traceback
from socketIO_client import SocketIO
import os

class ICTClient(object):
    
    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        #socketIO = SocketIO('localhost', 8054, transports=['websocket'])
    
    def emitData(self,  data):
        print data
    
    def run(self):
        company_name = "Union Bank of India" #raw_input("Enter company name : ")
        page_number = "1" #raw_input("Enter page number : ")
        company_id = "102952"#raw_input("Enter company Id : ")
        data = json.dumps({'company_name': company_name, "page_number" : page_number , "company_id" : company_id })
        try:
            completed_job_request = self.gm_client.submit_job("tata_ict", data)
            data = json.loads(completed_job_request.result)
            #print json.dumps(data['results'], indent = 4)
            self.emitData(data['results'])
        except Exception as e:
            print "\n Error in gettting data : ", traceback.format_exc()
            
    def emitData(self,  data):
        print json.dumps(data, indent = 4)
        if os.path.isfile('./data/dataToVisualize.json'):
            with open("./data/dataToVisualize.json", "r") as dj:
                data_Visualize_dict = json.load(dj)
                dataToVisualize = json.dumps(data_Visualize_dict, indent = 4)
                # socketIO = SocketIO('localhost', 8054, transports=['websocket'])
                # socketIO.emit('tata_ict', {'data': data})
        else:
            print "error emmiting"


if __name__ == '__main__':
   ICTClient().run()
