import json
import traceback
from gearman import GearmanWorker, GearmanClient
from socketIO_client import SocketIO
from random import randint
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class AlexaResponsePage(object):
    def __init__(self):
        self.prefix="ASMI"
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("alexa_response_page", self.main)

    def storeInRedis(self,data):
        flag = False
        try:
            key = data['asmi_connectingCode']
            data_to_redis = { "key" : key,"operation" : "storeAlexaData","data": data,"module_name": 'Alexa Connecting Code'}
            redis_data = json.loads(self.gm_client.submit_job('redis_writer', json.dumps(data_to_redis),background = False).result)
            if redis_data:
                print "OTP SAVED IN REDIS",key
                flag = True
            else:
                print ("FAILED TO SAVE OTP IN REDIS",key)
        except Exception as e:
            print (e)
        return flag

    def redis_interface(self,code):
        redis_data = {}
        try:        
            redis_data = json.loads(self.gm_client.submit_job('redis_reader',json.dumps({"operation":"getTabData","redis_key":code}),background = False).result)
        except Exception as e:
            print (e)
        return redis_data
    
    def main(self, gjob, gdata):
        print "*"*10," CALL RECIVED ","*"*10
        data_dict = json.loads(gdata.data)
        try:
            code=""
            while True:
                code = str(randint(1000, 9999))
                redis_check = self.redis_interface(self.prefix+code)
                if not redis_check :break
                else: code=""
                    
            if code:
                data_to_store = {
                    "asmi_connectingCode":self.prefix+code,
                    "asmi_userEmail":data_dict.get("email",""),
                    "asmi_socketID":data_dict.get("socket_id",""),
                    "asmi_username":data_dict.get("username",""),
                    "asmi_userId":data_dict.get("username","")
                }
                succ = self.storeInRedis(data_to_store)
                if succ :
                    socketIO.emit('alexa_otp_response',{"otp":code,"socket_id":data_dict.get("socket_id","")})
                    print "OTP GENRATED AND SENT TO ALEXA RESPONSE PAGE"
        except Exception as e:
            print "Error in alexa_connecting_code:\n", traceback.format_exc(), e
        print "*"*10,"CALL COMPLETED..","*"*10
        print ""
        return json.dumps(response_dict)

if __name__ == '__main__':
    obj = AlexaResponsePage()
    print "Waiting for call..."
    obj.gm_worker.work()

