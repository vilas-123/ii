import redis
import json
import traceback
import urllib
from gearman import GearmanClient, GearmanWorker

class PPtAccumulator(object):
    def __init__(self):
        #self.dir_list=['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","research_product","research_shareholding","research_finance","research_location","research_financial_analysis","heatmap","sharepoint","geographic",'All']#"research_technology","research_expansion",
        #self.tab_names = ['overview','finance','swot','strategy','ict', "key_people", "recent_development","vendor","client_relation","heatmap","sharepoint","geographic"]
        self.dir_list=['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic",'All']#"research_technology","research_expansion",
        self.tab_names = ['overview','finance','swot','strategy','ict',"recent_development","sharepoint","geographic"]
        with open("./web/config.json") as filename : self.config = json.load(filename)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("tata_ppt_accumulator",self.main)
        self.crawl_link = "_ppt_crawler"
        self.call_link = "_ppt_calls"
        self.ttl = 86400
        print "ready to receive..."
        # self.tab_names = ['overview','finance','swot','strategy','ict']
    
    def getStoredData(self, key_in_redis):
        if self.redis_obj.exists(key_in_redis+ self.crawl_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.crawl_link))
        else:
            redis_data = {
            "ppt": {},
            "crawler_call" : [],
            "notified_to_with" : {},
            "track_completeness" : {}
        }
        return redis_data
    
    def getStoredCall(self, key_in_redis, instant):
        redis_data = {}
        if self.redis_obj.exists(key_in_redis+self.call_link):
            redis_data = json.loads(self.redis_obj.get(key_in_redis+self.call_link))
        # if instant['tab_label'] == "finalizer" :
        #     print('timestamp: ', instant["timestamp"])
        #     unique_id = str(instant["socket_id"]) +"_"+ str(instant["timestamp"])
        #     redis_data[unique_id] = instant
        return redis_data
    
    def getParameters(self,company_dict):
        company_id,company_name,modified_company_id,data_link = '','','',''
        try:
            if company_dict:
                company_id = company_dict.get("id",'')
                company_name = company_dict.get("company_name",'')
                modified_company_id = company_dict.get("mod_company_id",'')
                if company_name:
                    linked_company_name = company_name
                    city = str(company_dict.get('city',""))
                    country = str(company_dict.get('country',""))
                    if city: linked_company_name += ','+city.capitalize()
                    if country: linked_company_name += ','+country.capitalize()
                    data_link = "http://"+str(self.config["serverip"])+":"+str(self.config["serverport"])+"/?"+ urllib.urlencode((('company',linked_company_name),('id',str(company_id))))
        except Exception:
            print traceback.format_exc()
        return company_id,company_name,modified_company_id,data_link
    
    def update_queued_instant(self,queued_instant):
        # queued_instant["socket_id"] = socket_id
        queued_instant["button_enable"] = True
        # queued_instant["link"] = ppt_url if ppt_url else ''
        # queued_instant['ppt_name'] = ppt_name
        queued_instant["timestamp"] = queued_instant["generated_timestamp"]
        # queued_instant['tabs_present_in_ppt'] = tabs_present_in_ppt

    def main(self,_,gd):
        try:
            instant = json.loads(gd.data)
            source_name = instant["tab_label"]
            company_id,company_name,modified_company_id,data_link = self.getParameters(instant['company_data'][0])
            redis_data = self.getStoredData(company_id)
            print company_name, company_id, " received from :", source_name
            dataChangedFlag = False
            # HANDLING DATA CHANGES 
            if instant.get('feedback_flag',False) or instant.get('update_flag',False): 
                dataChangedFlag = True
            # CLONING DATA AND SETTING UP DEFAULT TRACKING DICT 
            track_completed_data = redis_data.copy()
            response_to = {}
            if source_name in ["UI"]:
                instant['ppt_data'] = redis_data["ppt"]
                instant['company_id'] = company_id
                instant['company_name'] = company_name
                instant['modified_company_id'] = instant['company_data'][0]['mod_company_id']
                self.gm_client.submit_job("tata_ppt_full_generator",json.dumps(instant),background = True)
                print( ":::-----CALL SENT TO GENRATE PPT FOR ------::::",company_id,company_name)
            
            else:
                if source_name=='finalizer' and 'socket_id' in instant:
                    socket_id_ = instant["socket_id"]
                    if 'track_completeness' not in track_completed_data: 
                        track_completed_data.update({'track_completeness': {socket_id_: {'module': {}, 'data_changed': False}}})
                    elif not bool(track_completed_data['track_completeness']): 
                        track_completed_data['track_completeness'].update({socket_id_: {'module': {}, 'data_changed': False}})
            
                elif instant.get('grouped_socket_id',{}):
                    for socket_ids,dicts in instant['grouped_socket_id'].items():
                        socket_id_ = socket_ids
                        if 'track_completeness' not in track_completed_data:    
                            track_completed_data.update({'track_completeness': {socket_id_: {'module': {}, 'data_changed': False}}})
                        elif not bool(track_completed_data['track_completeness']): 
                            track_completed_data['track_completeness'].update({socket_id_: {'module': {}, 'data_changed': False}})
                        if source_name in self.tab_names:
                            data = {
                                "company_name":company_name,
                                "data" :  instant.get("data",{}),
                                "data_link" : data_link,
                                "feedback_flag" : instant.get("feedback_flag", False),
                                "update_flag" : instant.get("update_flag", False) 
                            }
                            track_completed_data["ppt"].update({source_name : data})
                            if source_name not in track_completed_data["crawler_call"]: track_completed_data["crawler_call"].append(source_name)
            
                            # UPDATING REDIS DATA BASED ON RETRIEVED TAB
                            for _id, _info in redis_data.items():
                                if _id == 'track_completeness': 
                                    if socket_id_ in _info:
                                        if 'module' in _info[socket_id_]:
                                            if source_name not in track_completed_data['track_completeness'][socket_id_]['module']: 
                                                track_completed_data['track_completeness'][socket_id_]['module'].update({source_name: dataChangedFlag})
                                        else: track_completed_data['track_completeness'][socket_id_].update({'module': {source_name: dataChangedFlag}})
                                        if 'data_changed' not in track_completed_data['track_completeness'][socket_id_]:
                                            track_completed_data['track_completeness'][socket_id_].update({'data_changed': dataChangedFlag})
                                        elif dataChangedFlag and not track_completed_data['track_completeness'][socket_id_].get('data_changed', False):
                                            track_completed_data['track_completeness'][socket_id_].update({'data_changed': dataChangedFlag})
                                    else: track_completed_data['track_completeness'].update({socket_id_: {'module': {source_name: dataChangedFlag}, 'data_changed': dataChangedFlag}})
                
                        redis_data = track_completed_data.copy()
                        # IF ALL MODULES CALL HAVE BEEN RECEIVED THEN ONLY PROCEED TO SENDER 
                        if bool(redis_data['track_completeness'][socket_id_].get('finalizer_call', False)) and bool(redis_data['track_completeness'][socket_id_]['module']) and not bool(set(redis_data['crawler_call']).difference(redis_data['track_completeness'][socket_id_]['module'].keys())):
                            data_changed_dict = []
                            for key, value in redis_data['track_completeness'][socket_id_]['module'].items():
                                data_changed_dict.append(value)
                            redis_data['track_completeness'][socket_id_]['data_changed'] = any(data_changed_dict)
                            response_to[redis_data['track_completeness'][socket_id_]['finalizer_call'].keys()[0]] = redis_data['track_completeness'][socket_id_]['finalizer_call'].values()[0]
                            # response_to = redis_data['track_completeness'][socket_id_]['finalizer_call']
                        else: response_to = self.getStoredCall(company_id, dicts)
                
                
                if source_name == 'finalizer': 
                    unique_id = str(socket_id_) +"_"+ str(instant["timestamp"])
                    if socket_id_ in track_completed_data['track_completeness']:
                        track_completed_data['track_completeness'][socket_id_].update({'finalizer_call': {unique_id: instant}})
                    else: 
                        track_completed_data['track_completeness'].update({socket_id_: {'module': {}, 'data_changed': dataChangedFlag, 'finalizer_call': {unique_id: instant}}})
    
                redis_data = track_completed_data.copy()
                rule_primary = bool(redis_data["crawler_call"])
                if rule_primary:
                    re_response_to = {}
                    unique_id_send = []
                    endmost = False
                    for unique_id,queued_instant in response_to.items():
                        if unique_id not in redis_data["notified_to_with"]: redis_data["notified_to_with"][unique_id] = []
                        rule_ping = bool(set(redis_data["crawler_call"]).difference(set(redis_data["notified_to_with"].get(unique_id,[]))))
                        rule_all = bool(len(list(set(self.tab_names)-set(redis_data['crawler_call']))) == 0)
                        if rule_ping: redis_data["notified_to_with"][unique_id] = redis_data["crawler_call"]
                        if rule_ping and rule_all:
                            print "READY TO SEND ON :",unique_id
                            if unique_id not in unique_id_send: unique_id_send.append(unique_id)
                            self.update_queued_instant(queued_instant)
                            queued_instant["data_changed"] = redis_data['track_completeness'][queued_instant['socket_id']].get('data_changed', False)
                            self.gm_client.submit_job("tata_ppt_sender", json.dumps(queued_instant), background = True)
                            del redis_data['track_completeness'][queued_instant['socket_id']]
                            print "------------Call to Sender------------"
                        elif not rule_ping and rule_all:
                            print "ALREADY SENT ON :",unique_id
                            if unique_id not in unique_id_send: unique_id_send.append(unique_id)
                    if re_response_to:
                        self.pptSender(re_response_to)
                    for each in unique_id_send:
                        if each in response_to: del response_to[each]
                if not response_to:
                    self.redis_obj.delete(company_id+self.call_link)
                else:
                    self.redis_obj.setex(company_id+self.call_link, self.ttl, json.dumps(response_to))
                self.redis_obj.setex(company_id+ self.crawl_link, self.ttl, json.dumps(redis_data))
                print "DONE WITH JOB"
            return ""
        except Exception as e:
            print(traceback.format_exc())

if __name__ == '__main__':
    PPtAccumulator().gm_worker.work()
