########## ###############################################################
import json
import gearman
import traceback
from copy import deepcopy
from tatabot.product_marketing.db.redis_handler import DBase
########## #################################################################

#***************************************************************************************************************#

class Responder(object):
    def __init__(self):
        self.redis_ref = DBase()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["product_responder"]), self.interface)
        self.sources = ["product_playbook","product_sharepoint","product_customer"]
        print "Waiting for requests on {} ........".format(str(self.worker_names["product_responder"]))

#################################################################
    def prefix(self,instant,response):
       # import pdb; pdb.set_trace()
       prefix = ""
       if "product_industry" in instant["response_text"] and instant["response_text"]:
           prefix = "<b> Please select an Industry : </b><br>"
       elif instant["response_text"].startswith("<b>Please select a playbook :</b><br>") and instant["response_text"]:
           prefix = ""
       elif instant["response_text"] and not instant["response_text"].startswith("<b>Look At These"):
           prefix = "<b>Look At These :</b><br>"
       if instant["response_text"] : instant["response_text"] = prefix + instant["response_text"]

    def merchant(self,instant,response):
        # import pdb; pdb.set_trace()
        replica = instant["replica"]
        print "*+*"*100
        print json.dumps(response,indent = 4)
        instant["source_caller"] =  instant["channel"]
        instant["selection_type"] = "product"
        attributes = {
            "json_type": "",
            "attributes_data": {
                "inner_keys": []
                }
        }
        if response["panel"]:
            attributes["json_type"] = "product"
            instant["attributes"] = attributes
            instant["data_json"] = {"product_html_response": response["panel"]}

        instant["response_text"] = response["chat_panel"] if response["chat_panel"] else "<b>Look At These :</b><br>" if response["panel"] else ""
        self.prefix(instant,response)
        if not instant["response_text"]:
            if replica["exit_product_flow"]:
                instant["response_text"] = "I'm sorry, I don't seem to have any information on your input but you can keep asking to me."
                replica["exit_product_flow"] = False
            else:
                replica["exit_product_flow"] = True
                buttons = ""
                for btn_id, btn_name in enumerate(["Yes","No"]):
                    show_btn_name = btn_name.replace("_", " ")
                    show_btn_name = show_btn_name.title()
                    buttons += '''<input class= 'company_list'  id= ' ''' +str(btn_id)+ ''' ' comp-data= ' '''+str(btn_name)+ ''' ' selection-type= 'classifier'  comp-name= ' ''' +str(show_btn_name) + ''' ' type="button" value = ' ''' +show_btn_name+ ''' ' /> '''
                response_text = "Are you still looking for answer from product section?<br>" + buttons
                instant["response_text"] = response_text
                instant["outside_question"] = True
                print "EXIT PRODUCT FLOW"
        self.gm_client.submit_job("tatabot_response_decider", json.dumps(instant), background = True)
        print "Forwarded data to decider..!!"
        self.redis_ref.saveStatus(instant["session_id"],replica)
        # print "*+*"*100
        # print json.dumps(replica, indent=4)
        return json.dumps({})

#################################################################
    def askUserToSee(self,instant,source_response,source_name):
        try:
            chat_panel = "<b>Click to see more from :</b><br>" + '''<input class= 'company_list'  id= ' ''' +instant["query"]+ ''' ' comp-data= ' ''' +instant["query"]+ ''' ' selection-type= 'show_product_customer'  comp-name= ' ''' +instant["query"]+ ''' ' type="button" value = ' ''' +"Customer Reference"+ ''' ' /><br>'''
            instant["replica"]["show_product_customer"] = source_response[source_name]
        except Exception:
            print "EXCEPTION IN ASK USER TO SEE MORE ",traceback.format_exc()
        return chat_panel

    def organise(self,instant,response,sources_response,source_name,need_to_ask):
        # import pdb; pdb.set_trace()
        if sources_response[source_name]["panel"]:
            response["panel"] = sources_response[source_name]["panel"]
        if sources_response[source_name]["chat_panel"]:
            response["chat_panel"] += (str(sources_response[source_name]["chat_panel"]),self.askUserToSee(instant,sources_response,source_name))[bool(need_to_ask)] + "<br>"

#################################################################
    def rules(self,instant):
        response = {}.fromkeys(["chat_panel","panel","prefix"],"")
        selected_sources = []
        product_response = instant["product_response"]
        sources_response = dict(map(lambda r: (r["source_name"],r["response"]), product_response))
        rule_one = lambda x: sources_response.get(x,{}).get("panel","") or sources_response.get(x,{}).get("chat_panel","")
        source_with_response = filter(rule_one,sources_response)

        if "product_sharepoint" in source_with_response:
            self.organise(instant,response,sources_response,"product_sharepoint",False)

        if "product_chatworker" in source_with_response:
            self.organise(instant,response,sources_response,"product_chatworker",False)

        if "product_playbook" in source_with_response:
            self.organise(instant,response,sources_response,"product_playbook",False)

        if "product_customer" in source_with_response:
            if "product_playbook" not in source_with_response:
                self.organise(instant,response,sources_response,"product_customer",False)
            else:
                self.organise(instant,response,sources_response,"product_customer",True)
        return response

    def decisionMaking(self,instant):
        # import pdb; pdb.set_trace()
        product_response = instant["product_response"]
        sources_response = dict(map(lambda r: (r["source_name"],r["response"]), product_response))
        combine_response = self.rules(instant)
        return combine_response

 #################################################################
    def updateReplica(self,instant,sources_response):
        try:# print "REPLICA BEFORE :", json.dumps(instant["replica"],indent=4)
            map(lambda (k,v): instant["replica"].update(v["redis_changes"]) if bool("redis_changes" in v) else "",sources_response.items())
        # print "REPLICA AFTER :", json.dumps(instant["replica"],indent=4)
        except Exception:
            print "EXCEPTION IN UPDATEREPLICA :", traceback.format_exc()

#################################################################
    def interface(self,g_j,g_d):
        merchant_response = {}.fromkeys(["chat_panel","panel","prefix"],"")
        try:
            instant = json.loads(g_d.data)
            # import pdb; pdb.set_trace()
            product_response = instant["product_response"]
            sources_response = dict(map(lambda r: (r["source_name"],r["response"]), product_response))
            self.updateReplica(instant,sources_response)
            if "product_chatworker" in sources_response:
                merchant_response = sources_response["product_chatworker"]
            else:
                merchant_response = self.decisionMaking(instant)
        except Exception:
            print "EXCEPTION IN INTERFACE : ",traceback.format_exc()
        self.merchant(instant,merchant_response)
        return ""

#***************************************************************************************************************#

if __name__ == '__main__':
    Responder().gm_worker.work()

#***************************************************************************************************************#
