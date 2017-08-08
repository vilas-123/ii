import redis
import gearman
import json
import traceback
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8077, transports=['websocket'])

class Decider():
    def __init__(self):
        with open("./config.json") as filename:
            self.config = json.load(filename)
        with open("./worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=2)
        self.ttl = 100000
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["decider"]), self.decider)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.emit_on = "response_decider"
        self.total_sources = 2
        self.suggestion = False
    
    def getRedisData(self,key_in_redis):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis):
            redis_data = json.loads(self.redis_obj.get(key_in_redis))
        return redis_data
    
    def deleteRedisData(self,key_in_redis):
        self.redis_obj.delete(key_in_redis)
        
    
    def storeRedisData(self,redis_key,data_source,data_to_store):
        redis_data = self.getRedisData(redis_key)
        redis_data[data_source] = data_to_store
        self.redis_obj.setex(redis_key, self.ttl, json.dumps(redis_data))
        return redis_data

    def emitToUI(self, response_text, sessionId, suggestion, attributes, data_json):
        data_to_send = {"response_text": response_text, "sessionId": sessionId, "suggestions": suggestion, "attributes": attributes, "data_json": data_json}
        socketIO.emit(self.emit_on, data_to_send)

    def emitResponse(self,data_to_send):
        socketIO.emit(self.emit_on, data_to_send)
    
    def addResponses(self,data_dict):
        pass
        
   
    def bot_response(self,data_dict):
        pass
    
    def light_response(self,data_dict):
        pass
    
    def make_ui_call(self,redis_data,channel):
        data_to_send = self.addResponses(redis_data[channel])
        self.emitResponse(data_to_send)
        return  redis_data

    def decider(self, gjob,gdata):
        print "call received"
        data_dict = json.loads(gdata.data)
        
        print "******"*10
        print json.dumps(data_dict, indent=4)
        print "******"*10
        try:
            sessionId = data_dict.get("sessionId", "")
            channel = data_dict.get("channel","")
            person_name = data_dict.get("person_name","")
            company_name = data_dict.get("company_name","")
            suggestion  = data_dict.get("suggestions",False)
            channel_response = data_dict.get("response_text","")
            unique_id = data_dict.get("query_id","failed")
            attributes = data_dict.get("attributes", {})
            data_json = data_dict.get("data_json", "")
            send_to_ui = data_dict.get("send_to_ui", False)
            response_text = ""
            send_answer_flag = False
            append_light_resp = "<b>I have found the following from the external source.</b> <br><br>"
            meanwhile_resp = "<b>Here you go. Meanwhile I've got following information from external sources</b><br><br>"

            if send_to_ui:
                response_text = channel_response
                self.emitToUI(response_text, sessionId, suggestion, attributes, data_json)

            if suggestion:
                response_text = channel_response
                self.emitToUI(response_text, sessionId, suggestion, attributes, data_json)
                data_dict["response_text"] = ""
                
            redis_data = self.storeRedisData(unique_id, channel, data_dict)
            if "data_to_ui" not in redis_data : redis_data["data_to_ui"] = False

            if not redis_data["data_to_ui"] and not suggestion: 
                if channel in ["SFB"] and channel_response:
                    response_text = channel_response
                    send_answer_flag = True
                elif channel in ["SFB"] and not channel_response:
                    if "light" in redis_data and redis_data["light"]["response_text"]:
                        response_text = redis_data["light"]["response_text"]
                        send_answer_flag = True
                        if "SFB" in redis_data and redis_data["SFB"].get("suggestions", False):
                            response_text = meanwhile_resp + response_text
                        else:
                            response_text = append_light_resp + response_text
                    elif "random_bot" in redis_data and redis_data["random_bot"]["response_text"]:
                        response_text = redis_data["random_bot"]["response_text"]
                        send_answer_flag = True

                elif channel in ["light"] and channel_response:
                    if "SFB" in redis_data and redis_data["SFB"]["response_text"]:
                        response_text = redis_data["SFB"]["response_text"]
                        send_answer_flag = True
                    elif "SFB" in redis_data and not redis_data["SFB"]["response_text"]:
                        if "SFB" in redis_data and redis_data["SFB"].get("suggestions", False):
                            response_text = meanwhile_resp + channel_response
                        else:
                            response_text = append_light_resp + channel_response
                        send_answer_flag = True
            
            if send_answer_flag:
                redis_data["data_to_ui"] = True
                self.emitToUI(response_text, sessionId, suggestion, attributes, data_json)
            
            if "SFB" in redis_data and redis_data["SFB"].get("suggestions", False):
                redis_data["data_to_ui"] = False
        except Exception, e:
            print "Error in Decider Worker:\n", traceback.format_exc()
        finally:
            self.redis_obj.setex(unique_id, self.ttl, json.dumps(redis_data))
        return json.dumps({})        
        
if __name__ == '__main__':
    print "waiting for call.."
    Decider().gm_worker.work()        
        
        
        
    
    
    
    
    