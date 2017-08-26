from gearman import GearmanWorker
import random
import json
import gearman
from pymongo import MongoClient
from pprint import pprint

class RandomMessage(object):
    #code
    def __init__(self, ):
        self.worker = GearmanWorker(["localhost:4730"])
        self.config = json.load(open('../config.json','r'))
        self.worker.register_task(str(self.config["initial_msg_worker"]), self.getString)
        client = MongoClient()

    def getString(self, gearman, user_data):
        
        data = json.loads(user_data.data)
        print "\n data inside initial msg => ",data
        localtime = data['timestamp']
        text_str = ""
        
        text_str_list = ["Hi, I am TATA MI Bot. I'm here to help you with marketing insights. <br>You can ask me information on any company that comes to mind.",
                        "Hi there, I'm TATA MI Bot. Welcome to Marketing Insights at TATACOM. <br>Type in any company name and I'll try to fetch some key information for you." ]
        text_str_list_sharepoint = ["Hi, I am TATA Sharepoint Bot. I'm here to help you search documents on sharepoint. <br>You can ask me information on any company that comes to mind.",
                        "Hi there, I'm TATA Sharepoint Bot. Welcome to Sharepoint Insights at TATACOM. <br>Type in any company name and I'll try to fetch some key information for you." ]
        if data["token"] == "sharepointbot":
            text_str_list = text_str_list_sharepoint
        hour = int(localtime)
        if hour >= 4 and hour < 12:
            text_str = "<span>Good Morning.</span><br>" + random.choice(text_str_list)
        elif hour >= 12 and hour < 20:
            text_str = "<span>Good Afternoon. </span><br>" + random.choice(text_str_list)
        elif (hour >= 20 and hour < 24) or (hour >= 0 and hour < 4) :
            text_str = "<span>Good Evening. </span><br>" + random.choice(text_str_list)
        data["response_text"] = text_str
        
        return json.dumps(data)
    
if __name__ == '__main__':
 
    print 'working...'
    RandomMessage().worker.work()
