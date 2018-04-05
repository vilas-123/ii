import json
import gearman
import redis
import traceback
import pickle
from common.platform_redis import PlatfromCacheDb

class BotFeedback(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.cache_db = PlatfromCacheDb()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["bot_feedback_data_gearman"]), self.botFeedback)
        self.caller = {
            "overview" : self.getIdOverview,
            "swot" : self.getIdSWOT,
            "geographic" : self.getIdGeography,
            "ict": self.getIdStrategyRecentICTPeople,
            "strategy": self.getIdStrategyRecentICTPeople,
            "recent_development": self.getIdStrategyRecentICTPeople,
            "finance": self.getIdFinance,
            "people": self.getIdStrategyRecentICTPeople

        }


    def sharePointFeedback(self,data_object):
        if (not ("company_name" in data_object and data_object["company_name"])) and "hyper_link" in data_object and data_object["hyper_link"]:
            data_object["company_name"] =  data_object["hyper_link"]
        self.gm_client.submit_job("sharepoint_feedback", json.dumps(data_object), background= True)
        return json.dumps({})

    def botFeedback(self, gjob, gdata):
        data_object = json.loads(gdata.data)
        if "source_name" in data_object and data_object["source_name"] in ["sharepoint"]:
            self.sharePointFeedback(data_object)
        else:
            self.tabsFeedback(data_object)
        return json.dumps({})


    def tabsFeedback(self, data_object):
        try:
            tab_name = data_object["tab_name"]
            key_name = data_object["key_name"]
            company_id = data_object["company_id"]
            feedback_text = data_object["feedback_text"]
            key_points = data_object["key_points"]
            source = data_object["source"]
            operation = data_object["operation_value"]
            user_id = data_object["user_id"]
            company_id = data_object["company_id"]
            replica = data_object["replica_json"]
            prototype_dict = {
                "company_id" : company_id,
                "data": {},
                "channel" : "bot",
                "feedback_text": feedback_text,
                "user_id": user_id,
                "sentiment": operation,
                "tab_name": tab_name,
                "source": source,
                "key_points": key_points
            }
            if tab_name in self.caller:
                prototype_dict = self.caller[tab_name](replica, prototype_dict, key_name)
            if tab_name in ["recent_development"]:
                prototype_dict["id"] = key_name

            print "before", json.dumps(prototype_dict , indent = 4)

            # if prototype_dict["data"]:
            #     for inner_k in prototype_dict["data"]:
            #         if int(operation):
            #             if "upvote" in prototype_dict["data"][inner_k]:
            #                 prototype_dict["data"][inner_k]["upvote"]  += 1
            #         else:
            #             if "downvote" in prototype_dict["data"][inner_k]:
            #                 prototype_dict["data"][inner_k]["downvote"]  += 1

            print "after",json.dumps(prototype_dict , indent = 4)
        except Exception as e:
            print "Exception in bot feedback", traceback.format_exc()

        self.gm_client.submit_job("feedback_new", json.dumps(prototype_dict), background= True)
        self.callWorker(data_object)
        return json.dumps({})

    def callWorker(self, data_object):
        try:
            socket_id = data_object.get("socket_id","")
            tab_name = data_object.get("tab_name","")
            comp_data = []
            login_obj = {}
            timestamp = 0
            bot_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
            platform_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=9)
            if socket_id and tab_name and tab_name in self.worker_name_config and int(data_object.get('operation_value',1)) == -1:
                if socket_id in bot_redis_obj.keys():
                    redis_data = json.loads(bot_redis_obj.get(socket_id))
                    comp_data = redis_data.get('company_dict',[])
                    timestamp = redis_data.get('query_details',{}).get('timestamp',0)
                if "LOGIN_REQ_OBJECTS" in platform_redis_obj.keys():
                    login_obj = json.loads(platform_redis_obj.get("LOGIN_REQ_OBJECTS"))
                req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
                req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
                req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
                req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))
                data_to_send = {
                    "company_data" : comp_data,
                    "req_obj_kable" : pickle.dumps(req_obj_kable), "req_obj_iv" : pickle.dumps(req_obj_iv),
                    "req_obj_discover" : pickle.dumps(req_obj_discover),
                    "req_obj_agent3" : pickle.dumps(req_obj_agent3),
                    "socket_id" : socket_id,
                    "channel":"SFB",
                    "classifier":tab_name,
                    "query":"downvote_feedback_call",
                    "timestamp": timestamp,
                    "ppt_flag": True
                }
                print "calling " + tab_name +" worker..."
                worker_name = str(self.worker_name_config[tab_name])
                # if tab_name in ["geographic", "recent_development", "overview", "swot"]:
                #     worker_name = "tata_source_caller"
                self.cache_db.deleteTabData(data_object.get("company_id",""), tab_name)
                self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background = True)
        except Exception, e:
            print "Error in callWorker:\n", traceback.format_exc()

    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value

    def getIdOverview(self, replica, prototype_dict, key):

        mapper_dct = {}
        if "overview" in replica and isinstance(replica["overview"], dict):
            if key in replica["overview"] and isinstance(replica["overview"][key], dict):
                prototype_dict["data"][key] = replica["overview"][key]

        return prototype_dict


    def getIdSWOT(self, replica, prototype_dict, key):

        if key in replica and isinstance(replica[key], dict):
            prototype_dict["data"][key] = replica[key]
        elif "swot" in replica and isinstance(replica["swot"], dict):
            if key in replica["swot"] and isinstance(replica["swot"][key], dict):
                prototype_dict["data"][key] = replica["swot"][key]

        return prototype_dict

    def getIdGeography(self, replica, prototype_dict, key):

        for continent, countries in replica.items():
            if key in countries and isinstance(countries[key], dict):
                prototype_dict["data"][key] = countries[key]
                break

        return prototype_dict

    def getIdFinance(self, replica, prototype_dict, key):
        if "company_data" in replica:
            replica = replica["company_data"]
        period = ""
        fin_key = ""
        splitted_key = key.split("_")
        if len(splitted_key)>1:
            period = splitted_key[0]
            fin_key = splitted_key[1]

        if period in replica and isinstance(replica[period], dict):
            if fin_key in replica[period] and isinstance(replica[period][fin_key], dict):
                prototype_dict["data"][fin_key] = replica[period][fin_key]

        return prototype_dict


    def getIdStrategyRecentICTPeople(self, replica, prototype_dict, key):

        if key in replica and isinstance(replica[key], dict):
            prototype_dict["data"][key] = replica[key]

        return prototype_dict


if __name__ == '__main__':
    BotFeedback().gm_worker.work()
