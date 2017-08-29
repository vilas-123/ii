import json
import gearman

class BotFeedback(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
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
    
    def botFeedback(self, gjob, gdata):
        
        try:
            data_object = json.loads(gdata.data)
            
            tab_name = data_object["tab_name"]
            key_name = data_object["key_name"]
            company_id = data_object["company_id"]
            feedback_text = data_object["feedback_text"]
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
                "tab_name": tab_name
            }
    
            if tab_name in self.caller:
                prototype_dict = self.caller[tab_name](replica, prototype_dict, key_name)

            print "before", json.dumps(prototype_dict , indent = 4)
            
            if prototype_dict["data"]:
                for inner_k in prototype_dict["data"]:
                    if int(operation):
                        if "upvote" in prototype_dict["data"][inner_k]:
                            prototype_dict["data"][inner_k]["upvote"]  += 1
                    else:
                        if "downvote" in prototype_dict["data"][inner_k]:
                            prototype_dict["data"][inner_k]["downvote"]  += 1
                    
            print "after",json.dumps(prototype_dict , indent = 4)
        except Exception as e:
            print "Exception in bot feedback", e

        self.gm_client.submit_job("feedback_new", json.dumps(prototype_dict), background= True)
        return json.dumps({})
    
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
