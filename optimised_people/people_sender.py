import re
import time
import json
import gearman
import traceback
from nameparser import HumanName
from socketIO_client import SocketIO
from optimised_people.constructTree import ConstructTree
from common.update_sourcelink import SourceLink
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class PeopleHelper(object):
    def __init__(self):
        super(PeopleHelper,self).__init__()
        self.current_timestamp = lambda :int(time.time())
        
    def add_missing_key(self,e_sd_data,e_sd_source):
        try:
            if "source_link" not in e_sd_data:
                if "source_link" in e_sd_source and e_sd_source["source_link"]:
                    e_sd_data["source_link"] = e_sd_source["source_link"][0]
                else: e_sd_data["source_link"] = ""   #hardcord later
            if "web_id" not in e_sd_data:
                if "id" in e_sd_data:
                    e_sd_data["web_id"] = e_sd_data["id"]
                else:
                    e_sd_data["web_id"] = 0
                    e_sd_data["id"] = 0
        except Exception as e:  print e
         
    def people_analyzer(self,instant,diary):
        print "people analyser called"
        blank_sources = []
        try:
            parse,is_diff = (True,False) if instant["people"]["stored_data"] and instant["people"]["module_data"] else (True,True) if instant["people"]["stored_data"] else (False,True)
            if parse:
                for e_sd_source in instant["people"]["stored_data"]:
                    try:
                        source_name = e_sd_source["source_name"]
                        sd_data = e_sd_source["company_data"]
                        source_with_crawl_data = bool(source_name and instant["people"]["module_data"].get(source_name) and instant["people"]["module_data"][source_name].get("company_data"))
                        if source_with_crawl_data:
                            if len(instant["people"]["module_data"][source_name]["company_data"]) != len(sd_data): is_diff = True
                            for e_sd_data in sd_data:
                                root_node = bool(e_sd_data.get("root",False))
                                if e_sd_data.get("fullName") and not root_node:
                                    for index,e_cl_data in enumerate(instant["people"]["module_data"][source_name]["company_data"]):
                                        try:
                                            same_dept = bool('department' in e_cl_data and 'department' in e_sd_data and e_cl_data['department'].lower() == e_sd_data["department"].lower())
                                            same_name = bool(self.compareName(e_sd_data,e_cl_data))
                                            if same_name and same_dept:
                                                is_diff_temp = True if list(set(e_cl_data).symmetric_difference(set(e_sd_data))) else False
                                                if not is_diff_temp:
                                                    is_diff_temp = bool(not self.compareDictValues(e_sd_data,e_cl_data))
                                                if is_diff_temp:
                                                    is_diff = True
                                                    # print "picking current emp data"
                                                else:
                                                    self.add_missing_key(e_sd_data,e_sd_source)
                                                    instant["people"]["module_data"][source_name]["company_data"][index] =  e_sd_data
                                                    # print "picking old emp data"
                                                break
                                        except Exception:
                                            print traceback.format_exc()
                                    else:
                                        self.add_missing_key(e_sd_data,e_sd_source)
                                        instant["people"]["module_data"][source_name]["company_data"].append(e_sd_data)
                                # else:print "Delete person from mongo",json.dumps(e_sd_data,indent =2)
                        elif source_name and source_name in instant["people"]["module_data"]:
                            print "WARNING : no data received from :",source_name, " so using old data from DB"
                            blank_sources.append(source_name)
                            for e_sd_data in sd_data:
                                self.add_missing_key(e_sd_data,e_sd_source)
                                instant["people"]["module_data"][source_name]["company_data"].append(e_sd_data)
                        elif source_name and sd_data:
                            print "WARNING : Worker not running :",source_name, " so using old data from DB"
                            blank_sources.append(source_name)
                            instant["people"]["module_data"][source_name] = {
                                "company_data" : map(lambda e_sd_data: (self.add_missing_key(e_sd_data,e_sd_source),e_sd_data)[1],sd_data),
                                "source_link" : e_sd_source["source_link"],
                                "source_name" : source_name,
                                "crawled_timestamp" : e_sd_source["crawled_timestamp"],
                                'company_id' : e_sd_source["company_id"],
                                'company_name' : e_sd_source["company_id"]
                            }
                        else: blank_sources.append(source_name)
                    except Exception:
                        print traceback.format_exc()
                        blank_sources.append("ANY_SOURCE_ISSUE_CHECK")
                        is_diff = True
        except Exception:
            print traceback.format_exc()
            blank_sources.append("ANY_SOURCE_ISSUE_CHECK")
            is_diff = True
        return is_diff,blank_sources
    
    def getDepatments(self):
        return ['Engineering and Research', 'Information Technology', 'Human Resources', 'C-suite', 'Marketing', 'People', 'Operations and administration', 'TEDD', 'Finance', 'Sales']
    
    def recursiveRemoveleaves(self,diary,nodes,recursive):
        if not nodes: return nodes,recursive
        print "********************************" if recursive != -1 else "--------------------------------"
        recursive += 1
        try:
            changed = False       
            for source,s_dept_dict in nodes.items():
                for dept_ ,emp_list in s_dept_dict.items():
                    emp_list_ = []
                    for emp in emp_list:
                        consider_emp = bool(diary["dept_wise_hierarchy"].get(dept_,{}).get(emp["id"]) or emp["status_feedback"])
                        remove_child = bool(emp["reportsToId"] and emp["id"] in diary["dept_wise_hierarchy"].get(dept_,{}).get(emp["reportsToId"],[]))
                        if consider_emp: emp_list_.append(emp)
                        elif bool(not emp["status_feedback"]):
                            if remove_child :diary["dept_wise_hierarchy"][dept_][emp["reportsToId"]].remove(emp["id"])
                            print "Removed : ",emp["actual_name"],":::",emp["id"],"::::",emp["feedback"]["id"],":::",emp["feedback"]["net_result"],"::::",emp["status_feedback"]
                            changed = True 
                    if emp_list_: nodes[source][dept_] = emp_list_
                    else: del nodes[dept_]
                else:time.sleep(0.0009)
            if changed:nodes,recursive = self.recursiveRemoveleaves(diary,nodes,recursive)
        except Exception:
            print traceback.format_exc()
        recursive -= 1
        if not recursive:   #final test just to ensure 
            nodes,recursive = self.recursiveRemoveleaves(diary,nodes,-1)
        return nodes,recursive
    
    def constructTree(self, root_node, people_list, dept):
        data = {}
        source_links = []
        try :
            no_of_children = 6
            if people_list:
                level_1_no = 8
                tree,source_links = self.make_tree.start(people_list, no_of_children, level_1_no)
                if tree:
                    print "Got Children"
                    root_node["children"] = tree
                    data = root_node
        except Exception:
            print "ERROR in constructTree", traceback.format_exc()
        source_links = set(source_links) if data else set()
        return data,source_links
    
    def compareDictValues(self,sd_data,cl_data):
        comp_result = False
        try:
            keys = set(sd_data).union(set(cl_data)).difference({"fullName","department"})
            comp_result = all(map(lambda k: bool(sd_data.get(k,"") == cl_data.get(k,"")),keys))
            # print "comp_result : ",comp_result
        except Exception as e: print e
        #true if same else False
        return comp_result
    
    def duplicate(self,source_name,emp,dept_emp,nodes):
        duplicate = False
        if source_name in ["discover"]: return duplicate
        for index,e_emp in enumerate(nodes.get(source_name,{}).get(dept_emp,[])):
            if self.compareName(e_emp,emp) :#and self.compareDesignation(e_emp,emp):
                duplicate = True
                # print dept_emp,"--NOOOOOO-- :",emp["fullName"]
                # print "---PPPPPPP--:",e_emp["fullName"]
                break
            # else: print dept_emp,"--selected-- :",emp["fullName"]
        return duplicate
    
    def compareName(self,sd_data,cl_data):
        comp_status = False
        try:
            first_name = re.sub(r"@#@upvote.*$", "", sd_data.get("fullName",""))
            second_name = re.sub(r"@#@upvote.*$", "", cl_data.get("fullName",""))
            first_name = re.sub(r"\s+"," ",first_name).lower().strip()
            second_name = re.sub(r"\s+"," ",second_name).lower().strip()
            if first_name != second_name:
                fn_split = HumanName(first_name)
                sn_split = HumanName(second_name)
                fns_fl = fn_split["first"] + fn_split["last"]
                sns_fl = sn_split["first"] + sn_split["last"]
                if fns_fl == sns_fl:
                    if bool(fn_split["middle"] or sn_split["middle"]):
                        small, large = (fn_split["middle"],sn_split["middle"]) if len(re.sub(r"\s+","",fn_split["middle"])) < len(re.sub(r"\s+"," ",sn_split["middle"])) else (sn_split["middle"],fn_split["middle"])
                        if len(small.split()) == 1 and large.startswith(small): comp_status = True
                        elif len(small.split()) > 1:
                            if (len(small.split()) == len(large.split())):
                                s_list = filter(lambda w: w not in large.split(),small.split())
                                l_list = filter(lambda w: w not in small.split(),large.split())
                                le_single = all(map(lambda w: len(w)==1,large.split()))
                                se_single = all(map(lambda w: len(w)==1,small.split()))
                                if (le_single or se_single) and bool(map(lambda w:w[0],s_list) == map(lambda w:w[0],l_list)):
                                    comp_status = True
                    else: comp_status = True
            else: comp_status = True
            # if comp_status: print comp_status ,":::::",first_name ,"::::",second_name
        except Exception:
            print traceback.format_exc()
        return comp_status
    
    def compareDesignation(self,first_emp,second_emp):
        same_designation = False
        return same_designation
            
    def store_in_mongo(self,instant,diary):
        for each_source,each_data in instant["people"]["module_data"].items():
            try:
                self.mongo_obj.storeCompanyData({
                        "collection_name" : "tata_people_collection",
                        "company_id" : diary["company_id"],
                        "company_name" : diary["company_name"],
                        "company_data" : each_data["company_data"],
                        "source_name":each_source,
                        "source_link":each_data["source_link"],
                        "crawled_timestamp":self.current_timestamp()
                        })
            except Exception:
                print traceback.format_exc()
        print "Dumped in Mongo ---"
        if diary["data_changed"]:
            print "Data changed"
            try:
                for each_data in instant["people"]["stored_data"]:
                    self.mongo_obj.storeVersionData({
                        "collection_name" : "tata_people_collection_versions",
                        "company_id" : diary["company_id"],
                        "company_name" : diary["company_name"],
                        "company_data" : each_data["company_data"],
                        "source_name": each_data["source_name"],
                        "source_link": each_data["source_link"],
                        "crawled_timestamp": each_data["crawled_timestamp"],
                        "inserted_timestamp": self.current_timestamp()
                    })
                if instant["people"]["stored_data"]:
                    print "Saved Old Mongo Data Copy in TATA_PEOPLE_COLLECTION_VERSIONS"
            except Exception:
                print traceback.format_exc()
        if diary["source_crawled_status"]:
            try:
                self.mongo_obj.storeFinanceData({
                        "tab_name" : "people",
                        "company_id" : diary["company_id"],
                        "company_name" : diary["company_name"],
                        "missing_fields" : diary["source_crawled_status"],
                        "crawled_timestamp":self.current_timestamp()
                        },"tata_crawler_failed_status")
            except Exception:
                print traceback.format_exc()
            
    def store_in_redis(self,instant,diary):
        redis_data = {
            'people_data': {
                "source_link" : diary.get("source_link",[]),
                "company_data" : diary["people_data"]
                }
        }
        crawled_timestamp_dict = dict(map(lambda (k,v): (k,v.get("crawled_timestamp",self.current_timestamp())),instant["people"]["module_data"].items()))
        self.cache_obj.storeTabData("people", instant["company_id"], redis_data, diary["people_replica"], crawled_timestamp_dict)
        
    def heatMapData(self,diary):
        try:
            keys_people = diary["people_data"].keys()
            final_data=[]
            if len(keys_people) > 1 and "People" in keys_people: keys_people.remove("People")
            for key in keys_people:
                for each in diary["people_data"][key].get("children",[]):
                    tedd={}
                    tedd["Name"] = each.get("fullName","")
                    tedd["Email"] = each.get("email","")
                    tedd["Title"] = each.get("title","")
                    tedd["LinkedInUrl"] = each.get("linkedInUrl","")
                    tedd["Phone_Number"] = each.get("mainPhoneNumber","")
                    tedd["Image_url"] = each.get("image_url","")
                    tedd["Description"] = each.get("department","")
                    tedd["Id"] = each.get("id","")
                    final_data.append(tedd)
        except Exception as e:
            print e
        return final_data

    def linkHandler(self,link):
        try:
            if "bloomberg.com" in link:
                link = "https://www.bloomberg.com"
            link = SourceLink(link)
        except Exception as e:
            print "Error :",e
        return link
        

class PeopleSender(PeopleHelper):
    def __init__(self):
        super(PeopleSender,self).__init__()
        self.make_tree = ConstructTree()
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.gm_client = gearman.GearmanClient([ str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.mongo_obj.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.mongo_obj.config["gearmanip"]) + ":" + str(self.mongo_obj.config["gearmanport"]) ])
        self.gm_worker.register_task("people_sender", self.people_interface)
        self.threshold_hide = -3
        self.threshold_remove = -7
        print "ready to receive......"
        
    def check_feedback_and_modify(self,emp,source):
        try:
            source_link = emp.get("source_link","")
            keys = emp["fullName"].split("@#@")
            name = keys[0]
            emp["actual_name"] = name
            net_result = int(keys[3].split(":")[-1])
            emp["feedback"] = {
                "id" : keys[4].split(":")[-1],
                "net_result" : net_result,
                "downvote": int(keys[2].split(":")[-1]),
                "upvote": int(keys[1].split(":")[-1]),
                "source_name": source,
                "source_link": source_link,
                "tab_name" : "people"
            }
            emp["status_feedback"] = 1 if net_result >= self.threshold_hide else 0
            emp["fullName"] = name if net_result >= self.threshold_hide else "UNKOWN"
            if net_result <=self.threshold_remove:
                # print emp["actual_name"] ,net_result
                emp = {}
        except Exception:
            print "IMP :::::: ",traceback.format_exc()
            return {}
        return emp
    
    def generate_raw(self,instant,diary):
        roots = []
        nodes = {}
        i = 0
        try:
            try:
                for source in instant["sources"]:
                    for emp in instant["people"]["module_data"].get(source,{}).get("company_data",[]):    
                        if "root" not in emp:
                            dept_ = "C-suite" if emp["cxo"] else emp["department"]
                            group_source = source
                            if source not in ["discover"]: group_source ="ALL_SOURCE_DATA"
                            duplicate = self.duplicate(group_source,emp,dept_,nodes)
                            if dept_ in self.getDepatments() and not duplicate:
                                emp = self.check_feedback_and_modify(emp,source)
                                if emp and bool(emp["no_of_children"] or emp["status_feedback"]):     #removing leaves if crossed threshold limit
                                    nodes.setdefault(group_source,{}).setdefault(dept_,[]).append(emp)
                                    if emp["reportsToId"] and emp["id"]: diary["dept_wise_hierarchy"].setdefault(dept_,{}).setdefault(emp["reportsToId"],[]).append(emp["id"])
                            elif not duplicate:print "missed ::",dept_
                        else:roots.append(emp)
                    else:
                        time.sleep(0.0009)
            except Exception:
                print traceback.format_exc()
            nodes,_ = self.recursiveRemoveleaves(diary,nodes,0)
        except Exception:
            print traceback.format_exc()
        diary["people_raw"] = nodes
        
    def generate_data(self,instant,diary):
        people_data = {}
        source_wise_link = {}
        try:
            if diary["people_raw"]:
                for source,dept_emp_dict in diary["people_raw"].iteritems():
                    print "For source :-------",source
                    for dept,emp_list in dept_emp_dict.iteritems():
                        root = {							#right now we have hard coded root for each dept, n every source
                            "city": "",
                            "reportsToId": None,
                            "title": "",
                            "country": "",
                            "twitterHandle": "",
                            "email": "",
                            "source": "",
                            "linkedInUrl": "",
                            "contact": "",
                            "image_url": "images/company1.jpg",
                            "country_code": "",
                            "address": "",
                            "department": "",
                            "fullName": instant["company_name"],
                            "root": True,
                            "geography": "",
                            "children":[]
                        }
                        map(lambda emp: diary["people_replica"].update({emp["feedback"]["id"]:emp["feedback"]}),emp_list)
                        print "For department:---------",dept
                        people_data.setdefault(source,{})[dept],source_links = self.constructTree(root, emp_list, dept)
                        source_wise_link.setdefault(source,set()).update(source_links)
            if "discover" in people_data and bool(filter(lambda d: d,people_data["discover"].values())):
                people_data = people_data["discover"]
                diary["source_link"] = list(source_wise_link["discover"])
                print "Discover selected"
            else:
                people_data = people_data.get("ALL_SOURCE_DATA",{})
                diary["source_link"] = list(source_wise_link.get("ALL_SOURCE_DATA",[]))
                print "ALL_SOURCE_DATA selected"
            
                
            # if "ALL_SOURCE_DATA" in people_data and people_data["ALL_SOURCE_DATA"].values():
            #     people_data = people_data["ALL_SOURCE_DATA"]
            #     diary["source_link"] = list(source_wise_link["ALL_SOURCE_DATA"])
            #     print "Discover selected"
            # else:
            #     people_data = people_data.get("discover",{})
            #     diary["source_link"] = list(source_wise_link["discover"])
            #     print "ALL_SOURCE_DATA selected"
                
            if diary["source_link"]:
                diary["source_link"] = [self.linkHandler(link) for link in diary["source_link"] if link]
                
        except Exception:
            print traceback.format_exc()
        try:
            for k,v in people_data.iteritems():
                if v:
                    if k == "Information Technology": k = "Information-Technology"
                    diary["people_data"][k] = v
            # # diary["people_data"]["vishwvir"] = diary["people_data"]["Information-Technology"]
        except Exception:
            print traceback.format_exc()
    
    def post_office(self,instant,diary):
        ppt_call_sent = False
        coverage_call_sent = False
        diary["data_status"] = True if diary["people_data"]  else False
        for each_instant in instant["response_to"]:
            try:
                if each_instant["channel"].strip().lower() == "ui":
                    data_to_node = {
                        'people_data': {
                            "company_id" : instant["company_id"],
                            "company_name" : instant["company_name"],
                            "source_link" : diary["source_link"],
                            "replica" : diary["people_replica"],
                            "company_data" : diary["people_data"]
                        },
                        'sId' : each_instant["socket_id"]
                    }
                    socketIO.emit('tata_people', json.dumps(data_to_node))
                    print "emitting to ui"
                    
                elif each_instant["channel"] in ["SFB","sfb_online"] and each_instant.get("ppt_flag", False) and not instant.get("skip_receiver_to_sender",False):
                    bot_data_dict = {
                        "timestamp": each_instant["timestamp"],
                        "company_name" :instant["company_name"],
                        "data" : diary["people_data"],
                        "tab_name" : "people",
                        "socket_id" : each_instant["socket_id"],
                        "replica_data": diary["people_replica"],
                        "company_id" : instant["company_id"],
                        "query": each_instant.get("query",""),
                        "channel" :each_instant["channel"],
                        "query_details": each_instant.get("query_details",{})
                    }
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)
                    print "emitting to bot"
                
                if (not each_instant.get("ppt_found", False) and not "ppt_flag" in each_instant) and not ppt_call_sent and not instant.get("skip_receiver_to_sender",False):
                    data_for_ppt = {
                        "company_data": each_instant["company_data"],
                        "ppt_name" : each_instant["timestamp"],
                        "tab_label" : "key_people",
                        "channel" : each_instant["channel"],
                        "socket_id" : each_instant["socket_id"],
                        "ppt_found" : each_instant.get("ppt_flag", False),
                        "ppt_flag": each_instant.get("ppt_found", False),
                        "query_details": each_instant.get("query_details",{}),
                        "feedback_flag" : each_instant.get("feedback_flag",False),
                        "update_flag" : diary["data_changed"],
                        "data" : diary["people_data"]
                    }
                    ppt_call_sent = True
                    if len(data_for_ppt['data'].keys()) > 1 and 'People' in data_for_ppt['data']:
                        del data_for_ppt['data']['People']
                    self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
                    print "ppt call sent ..."
                    
                if not instant.get("skip_receiver_to_sender",False) and each_instant["channel"].strip().lower() == "ui":
                    coverage_data = {'query':each_instant.get('query',''),'company_id': instant["company_id"],'company_name': instant["company_name"],'tab':'people','data_status': diary["data_status"],'channel' : 'ui'}
                    if each_instant.get('company_coverage',False) :
                        coverage_data['channel'] ='coverage'
                        coverage_data['source_file_name'] = each_instant.get("source_file_name","")
                    self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
                    print "coverage call sent ...."
                
                
                if not instant.get("skip_receiver_to_sender",False):
                    final_data = self.heatMapData(diary)
                    each_instant['data'] = final_data
                    each_instant['tab_label'] = "key_people"
                    each_instant['crawler_name'] = "key_people"
                    each_instant['query'] = each_instant.get("query","")
                    # each_instant['unique_id'] = instant["unique_id"]
                    self.gm_client.submit_job("tata_heatmap_accumulator",json.dumps(each_instant), background= True)
                    print "heatMap call sent ...."
            except Exception:
                print traceback.format_exc()
    
    def people_interface(self,_,gd):
        instant = json.loads(gd.data)
        diary = {
            "people_replica" : {},
            "people_raw" : {},
            "people_data" : {},
            "source_link" : {},
            "dept_wise_hierarchy" : {},
            "data_changed" : False,
            "source_crawled_status":[],
            "company_id" :instant["company_id"],
            "company_name" : instant["company_name"]
        }
        print "###########################\nJob received : ",instant["company_name"]
        if not instant["people"]["redis_data"]:
            if not instant.get("receiver_to_sender",False):
                diary["data_changed"],diary["source_crawled_status"] = self.people_analyzer(instant,diary)
            if instant.get("accumulator_endmost",False):
                self.store_in_mongo(instant,diary)
            self.generate_raw(instant,diary)
            self.generate_data(instant,diary)
            if not instant.get("skip_receiver_to_sender",False):self.store_in_redis(instant,diary)
        else:
            diary["people_data"] = instant["people"]["redis_data"]["company_data"]["people_data"]["company_data"]
            diary["people_replica"] = instant["people"]["redis_data"]["replica"]
            diary["source_link"] = instant["people"]["redis_data"]["company_data"]["people_data"]["source_link"]
        if diary.get('source_link',[]) : diary['source_link'] = [SourceLink(link) for link in diary['source_link']]
        self.post_office(instant,diary)
        print "+++++++++++++++++++++++++++\nJob completed : ",instant["company_name"]
        return ""
        
if __name__ == '__main__':
	PeopleSender().gm_worker.work()

        
        
        

    
