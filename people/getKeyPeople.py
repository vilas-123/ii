import json
import gearman
import requests
import pickle
import traceback
import re, time
from copy import deepcopy
from people.traverse_tree import TraverseTree
from people.discoverPeople import KeyPeopleDiscover
from people.kablePeople import KeyPeopleKable
from people.zaubaPeople import KeyPeopleZauba
from people.insideView import InsideViewEmployees
from people.insideViewApi import InsideViewApi
from people.constructTree import ConstructTree
from bs4 import BeautifulSoup
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from common.bloombergCompanyInfo import BloombergCrawl
socketIO = SocketIO('localhost', 8054, transports=['websocket'])


class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()
class KeyPeople(object):
    def __init__(self):
        self.net_threshold = -5
        self.send_to_aws = False
        self.tree_obj = ConstructTree()
        self.traverse_tree_obj = TraverseTree()
        self.obj_discover = KeyPeopleDiscover()
        self.obj_kable = KeyPeopleKable()
        self.obj_zauba = KeyPeopleZauba()
        self.obj_insideview = InsideViewEmployees()
        self.obj_iv_api = InsideViewApi()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as filename:
            self.worker_config = json.load(filename)
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_config["people"]),self.getKeyPeople)
        self.bloom_obj = BloombergCrawl()
    def genrateProfile(self, data_dict, result, company_name, company_overview):
        data_for_profile = self.traverse_tree_obj.run(result)
        # print json.dumps(data_for_profile,indent=4)
        people_list = self.makePeopleList(data_for_profile)
        self.mongo_obj.storePeopleData({ "collection_name" : self.config["people_name_collection"], "people_list" : people_list})
        # data_for_profile = data_for_profile[-3:]
        for emp in data_for_profile:
            emp["company"] = company_name
            # emp["comp_strip_name"] = comp_strip_name
            # emp["company_overview"] = company_overview
            emp["linkedIn_handle"] = ""
            emp["channel"] = data_dict["channel"]
            emp["socket_id"] = data_dict["socket_id"]
            # print "request for ",json.dumps(emp, indent = 4),"\n"
            if self.send_to_aws:
                client = gearman.GearmanClient([ str(self.config["person_linkedin_ip"]) + ":" + str(self.config["gearmanport"]) ])
                client.submit_job(str(self.worker_config["person"]), json.dumps(emp), background = True)
            else:
                self.gm_client.submit_job(str(self.worker_config["person"]), json.dumps(emp), background = True)
    
    def makePeopleList(self, data):
        temp = data
        people_list = []
        for doc in temp:
            if "name" in doc and doc["name"] and doc["name"] not in people_list:
                name = re.sub('[^A-Za-z0-9 -]', '', doc["name"])
                name = re.sub(' +',' ', name).strip()
                people_list.append(name)
        return people_list
    
    def addRootCompany(self, emp_list, company_name):
        final_output = [
            {
                "reportsToId":  None, 
                "contact": "", 
                "image_url": "images/company1.jpg", 
                "title": "", 
                "department": "", 
                "fullName": company_name, 
                "address": "", 
                "children": [],
                # "id": 1, 
                "email": ""
            } ]
        for each in emp_list:
            final_output[0]["children"].append(each)
        return final_output
    
    def format_modify_bloomberg(self, blommberg_res, company_name):
        output = []
        counter = 0
        for each in blommberg_res:
            counter += 1
            temp = {}
            temp["address"] = ""
            temp["email"] =""
            temp["image_url"] = "images/icon-person1.png"
            temp["fullName"] = each["name"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
            temp["title"] = each["title"]
            temp["department"] = ""
            temp["reportsToId"] = None
            temp["address"] = ""
            temp["children"] = []
            temp["contact"] = ""
            temp["joined"] = ""
            output.append(temp)
        if output:
            output = self.addRootCompany(output, company_name)
            # print json.dumps(output, indent = 4)
            # raw_input("----")
        return output
    
    def flattenDict(self, org_chart_data):
        for each in org_chart_data:
            self.flatten_data.append(each)
            if each["children"]:
                children = deepcopy(each["children"])
                each["children"] = []
                self.flattenDict(children)	
    
    def createReplica(self, voted_data, source_link):
        replica = {}
        if "bloomberg" in source_link:
            source_name = "bloomberg"
        elif "discover" in source_link:
            source_name = "discover"
        elif "kable" in source_link:
            source_name = "kable"
        elif "insideview" in source_link:
            source_name = "iv"
        elif "zauba" in source_link:
            source_name = "zauba"
            
        for person_dict in voted_data:
            keys = person_dict["fullName"].split("@#@")
            name = keys[0]
            
            upvote = int(keys[1].split(":")[-1])
            downvote = int(keys[2].split(":")[-1])
            net_result = int(keys[3].split(":")[-1])
            curr_id = keys[4].split(":")[-1]
            
            replica[name] = {
                "id" : curr_id, 
                "net_result" : net_result,
                "downvote": downvote, 
                "upvote": upvote, 
                "source_name": source_name, 
                "source_link": [source_link],
                "tab_name" : "people"
            }
        return replica
    
    def processVotedDataDiscover(self, voted_data, source_link):
        print len(voted_data)
        root = next(i for i in voted_data if not i["reportsToId"])
        voted_data = [i for i in voted_data if i["reportsToId"]]
        replica = self.createReplica(voted_data, source_link)
        remove_ids = []
        for person_dict in voted_data:
            print json.dumps(person_dict, indent = 4)
            keys = person_dict["fullName"].split("@#@")
            person_dict["fullName"] = keys[0]
            net_result = next((k for k in keys if "net_result" in k), None)
            if net_result:
                net_result = net_result.split(":")
                if int(net_result[1]) < self.net_threshold:
                    remove_ids.append(person_dict["id"])
        # remove_ids.extend([126137, 126146, 118106]) #remove after testing 118106
        
        voted_data = [i for i in voted_data if i["id"] not in remove_ids]
        voted_data.append(root)
        no_of_children = 3
        tree = self.tree_obj.start(voted_data, no_of_children)
        # print "*"*50
        # print json.dumps(tree, indent = 4)
        return tree, replica
        
    
    def processVotedData(self, voted_data, source_link):
        print voted_data
        root = voted_data[0]
        person_list = voted_data[0]["children"]
        replica = self.createReplica(person_list, source_link)
        print len(person_list)
        remove_persons = []
        for person_dict in person_list:
            keys = person_dict["fullName"].split("@#@")
            net_result = next((k for k in keys if "net_result" in k), None)
            if net_result:
                net_result = net_result.split(":")
                if int(net_result[1]) < self.net_threshold:
                    remove_persons.append(person_dict["fullName"])
        # remove_persons.extend(["Mark Hurd@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500304154.91_1"])
        person_list = [i for i in person_list if i["fullName"] not in remove_persons]
        
        for person_dict in person_list:
            print "\n", person_dict["fullName"], "\n"
            keys = person_dict["fullName"].split("@#@")
            person_dict["fullName"] = keys[0]
        print len(person_list)
        root["children"] = person_list
        voted_data[0] = root
        print len(voted_data[0]["children"])
        return voted_data, replica
    
    def getKeyPeople(self, gearman_job, job):
        discover_url = ""
        iv_url = ""
        kable_url = ""
        discover_session = ""
        iv_session = ""
        kable_session = ""
        company_overview = ""
        result = []
        kable_source = ""
        print "in getKeyPeople worker run"
        ppt_data = []
        bot_return = []
        data_dict = json.loads(job.data)
        # print "*"*30
        # print json.dumps(data_dict, indent = 4)
        # print "*"*30
        try:
            company_dict = []
            if "company_data" in data_dict and data_dict["company_data"]:
                company_dict = data_dict["company_data"]
            
            country = ""
            if company_dict and "stripped_country" in company_dict[0]:
                country = company_dict[0]["stripped_country"]
                
            ppt_found_flag = data_dict.get("ppt_found", False)
            company_name = ""
            if company_dict and "company_name" in company_dict[0] and company_dict[0]["company_name"]:
                company_name = company_dict[0]["company_name"]
                kable_source = "http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=" + str(company_name) + "&n=" + str(company_dict[0]["pid"])
            # ticker_list = company_dict[0]["ticker"].split(",")
            # ticker_list = [i.strip() for i in ticker_list]
            # if company_dict[0]["stripped_country"] == "US":
            #     data_sent = dict(company_name = company_dict[0]["stripped_name"],ticker_list = ticker_list, country_code = company_dict[0]["stripped_country"], type = "key_people_executives")
            #     print "submitting request to bloomberg"
            #     result = json.loads(self.gm_client.submit_job("bloomberg_request", json.dumps(data_sent)).result)
                
            # if not result:
            
            mongo_company_name = ""
            if len(company_dict) >= 0:
                if "stripped_name" in company_dict[0]:
                    mongo_company_name = company_dict[0]["stripped_name"]
            result = self.mongo_obj.getCompanyData({ "collection_name" : self.config["people_collection"], "company_name" : mongo_company_name})
            mongo_result = deepcopy(result)
            #---- upvote processing for data start----
            if result:
                source_link = ""
                if "source_link" in result[0] and result[0]["source_link"]:
                    source_link = result[0]["source_link"][0]
                person_data = mongo_result[0]["company_data"]
                if "discover" in source_link:
                    self.flatten_data = []
                    self.flattenDict(person_data)
                    print json.dumps(self.flatten_data, indent = 4)
                    person_data, replica = self.processVotedDataDiscover(self.flatten_data, source_link)
                else:
                    person_data, replica = self.processVotedData(person_data, source_link)
                
                result[0]["company_data"] = person_data
            #---- upvote processing for data end----
            
            company_overview = self.mongo_obj.getCompanyData({ "collection_name" : self.config["overview_collection"], "company_name" : mongo_company_name})
                # print json.dumps(company_dict,indent=4)
            if not result:
                if company_dict:
                    if "discover" in company_dict[0]["site_link"]:
                        discover_url = company_dict[0]["site_link"]["discover"]
                    if "iv" in company_dict[0]["site_link"]:
                        iv_url = company_dict[0]["site_link"]["iv"]
                    if "kable" in company_dict[0]["site_link"]:
                        kable_url = company_dict[0]["site_link"]["kable"]
                if "req_obj_discover" in data_dict:
                    discover_session = pickle.loads(data_dict["req_obj_discover"])
                # if "req_obj_iv" in data_dict:
                #     iv_session = pickle.loads(data_dict["req_obj_iv"])
                if "req_obj_kable" in data_dict:
                    kable_session = pickle.loads(data_dict["req_obj_kable"])
                data_source = ""
                source_name = ""
                ticker_list = company_dict[0]["ticker"].split(",")
                ticker_list = [i.strip() for i in ticker_list]
                if company_dict[0]["stripped_country"] == "US":
                    data_sent = dict(company_name = company_dict[0]["stripped_name"],ticker_list = ticker_list, country_code = company_dict[0]["stripped_country"], type = "key_people_executives")
                    print "submitting request to bloomberg"
                    # result = json.loads(self.gm_client.submit_job("bloomberg_request", json.dumps(data_sent)).result)
                    if result:
                        print "data found from bloomberg"
                        data_source = "www.bloomberg.com"
                        source_name = "bloomberg"
                        if "blmbrg_link" in result[-1]:
                            data_source = result[-1]["blmbrg_link"]
                            result = result[:-1]
                        result = self.format_modify_bloomberg(result, company_name)
                        
                if not result and discover_url and discover_session:
                    print "inside discover"
                    discover_url_list = discover_url.split('/')
                    discover_company_id = discover_url_list[-1]
                    result = self.obj_discover.start(discover_session, discover_url)
                    if result:
                        data_source = "https://go.discoverydb.com/eui/#/company/" + str(discover_company_id )
                        result[0]["source"] = data_source
                        source_name = "discover"
                        self.mongo_obj.storeCompanyData({
                            "collection_name" : self.config["people_collection"],
                            "company_name" : mongo_company_name,
                            "company_data" : result,
                            "crawled_timestamp" : time.time(),
                            "source_name" : source_name,
                            "source_link" : [data_source]
                            })
                    self.flatten_data = []
                    self.flattenDict(result)
                    print json.dumps(self.flatten_data, indent = 4)
                    
                    result, replica = self.processVotedDataDiscover(self.flatten_data, data_source)
                if not result:      # and iv_url and iv_session:
                    print "data not found from discover"
                    print "inside insideView"
                    # result = self.obj_insideview.start(iv_session, iv_url)
                    result = self.obj_iv_api.run(company_name)
                    if result:
                        data_source = "https://www.insideview.com/"
                        source_name = "iv"
                if not result and kable_url and kable_session:
                    print "data not found from insideView"
                    print "inside kable"
                    result = self.obj_kable.extractEmployee(kable_session, kable_url, kable_source)
                    if result:
                        source_name = "kable"
                        data_source = kable_source
                if not result:
                    print "data not found from kable"
                    if country == "IN":
                        print "inside zauba"
                        result, zuba_link = self.obj_zauba.searchZauba(company_name)
                    if result:
                        source_name = "zauba"
                        data_source = zuba_link
                if result and "children" in result[0] and "go.discoverydb.com" not in data_source:
                    result[0]["source"] = data_source
                    if len(result[0]["children"]) > 10:
                        result[0]["children"] = result[0]["children"][:10]
                    self.mongo_obj.storeCompanyData({
                        "collection_name" : self.config["people_collection"],
                        "company_name" : mongo_company_name,
                        "company_data" : result,
                        "source_name" : source_name,
                        "crawled_timestamp" : time.time(),
                        "source_link" : [data_source]
                        })
                    
                    result, replica = self.processVotedData(result, data_source)
                # if result:
                #     self.mongo_obj.storeCompanyData({ "collection_name" : self.config["people_collection"], "company_name" : mongo_company_name, "company_data" : result})
                    # people_list = self.makePeopleList(result)
                    # self.mongo_obj.storePeopleData({ "collection_name" : self.config["people_name_collection"], "people_list" : people_list})
                    # print json.dumps(result, indent = 4)
            # else:
            #     pass
                # print "data found from bloomberg"
                # data_source = "www.bloomberg.com"
                # if "blmbrg_link" in result[-1]:
                #     data_source = result[-1]["blmbrg_link"]
                #     result = result[:-1]
                # result = self.format_modify_bloomberg(result, company_name)
                # if data_source and result and "children" in result[0]:
                #     result[0]["source"] = data_source
                #     if len(result[0]["children"]) > 10:
                #         result[0]["children"] = result[0]["children"][:10]
            if result:
                # ---- generate profile start ---
                if not company_overview:
                    company_overview = {}
                self.genrateProfile(data_dict, result, company_name, company_overview)
                # ---- generate profile end ---
        except Exception:
            print traceback.format_exc()
        try:
            if not ppt_found_flag:
                if result:
                    ppt_data = result[0].get("company_data", [])

                data_for_ppt = {
                                "data" : ppt_data,
                                "ppt_name" : data_dict["timestamp"],
                                "tab_label" : "key_people",
                                "channel" : data_dict["channel"],
                                "socket_id" : data_dict["socket_id"],
                                "req_obj_kable" : data_dict["req_obj_kable"],
                                "req_obj_iv" : data_dict["req_obj_iv"],
                                "req_obj_discover" : data_dict["req_obj_discover"]
                                }
                self.gm_client.submit_job(str(self.worker_config["tata_ppt"]), json.dumps(data_for_ppt), background= True)
        except Exception:
            print traceback.format_exc()
        # print json.dumps(result, indent = 2)
        if result:
            bot_return = result[0].get("company_data", [])
            
        if data_dict["channel"] in ["SFB"]:
            return json.dumps(bot_return)
        else:
            data_to_node = {}
            if result:
                web_source = ""
                if "source" in result[0]:
                    web_source = result[0]["source"]
                result[0]["replica"] = replica
                
                data_to_node = {'people_data': result[0], "sId" : data_dict["socket_id"]}
            # else:
            #     result["replica"] = {}
            #     data_to_node = {'people_data': result[0], "sId" : data_dict["socket_id"]}
            print "key people found and sent to nodeserver"
            # print json.dumps(result, indent = 4)
            print "*"*50
           
            # print "to node server---",json.dumps(data_to_node, indent = 4)
            socketIO.emit('tata_people', json.dumps(data_to_node))
        return json.dumps(bot_return)

	# def loginDiscover(self,company_name):
	# 	auth = {
	# 				"username":"neeraj.jain@tatacommunications.com",
	# 				"password":"Tata@123",
	# 				"_spring_security_remember_me":"true",
	# 				"submit":"Login"
	# 			}
	# 	session = requests.Session()
	# 	session.post("https://go.discoverydb.com/eui/api/authentication", params = auth)
	# 	company_search_link  = "https://go.discoverydb.com/eui/api/rest/search/quicksearch?searchString=" + company_name
	# 	search_result = session.get(company_search_link)
	# 	search_result = json.loads(search_result.text)
	# 	if "_embedded" in search_result:
	# 		search_result = search_result["_embedded"]["quickSearchResultList"][0] #selecting result with best match need to add functionality here, to see if a match actually found
	# 		company_url = search_result["_links"]["self"]["href"]
	# 	else:
	# 		search_result = {}
	# 		company_url = ""
	# 	
	# 	print "login discover"
	# 	return session, company_url
	# 
	# def loginKable(self, company_name):
	# 	auth = {
	# 	"pwd":"evs@1234",
	# 	"rme":"true",
	# 	"uid":"Smriti.singh@tatacommunications.com"
	# 	}
	# 	req_obj = requests.Session()
	# 	req_obj.get("https://intelligence.kable.co.uk/Account/GetBillingWithLogin/", params = auth)
	# 	company_url = "http://intelligence.kable.co.uk/ict-client-prospector/ClientProspectorQuery?DimensionIdNumber=&AppliedDimensions=&SearchTerms={}&SearchByExactWord=false&ExpandMore=&ReturnContracts=false&PageNumber=&RecordsPerPage=&SortKeyName=&SortDirection=&Filters=&CompareFilters=&EqlExpression=&ItEventsRequired=false&MyprospectorId=&GraphList=false".format(company_name)
	# 	print "login kable"
	# 	return req_obj, company_url
	# 
	# def searchInsideView(self, session, company_name):
	# 	url = "https://my.insideview.com/iv/autoCompleteCompany.do?callFunction=globalAutoComplete&searchString=" + company_name
	# 	result = session.get(url)
	# 	result = json.loads(result.text)
	# 	if result:
	# 		result = [item for item in result if item["type"] == "company"]
	# 	return result
	# 
	# def loginInsideView(self, company_name):
	# 	login_data = dict(userId = "Pritesh.saparia@tatacommunications.com",password ="$Insightsdb17")
	# 	session = requests.Session()
	# 	session.post("https://my.insideview.com/iv/login.do", login_data, headers={'Connection':'close'})
	# 	search_result = self.obj_insideview.searchInsideView(session, company_name)
	# 	company_id = search_result[0]["id"]
	# 	company_url = "https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=" + company_id
	# 	return session, company_url
	
if __name__ == '__main__':
    try:
        SocketConnection().connect()
        KeyPeople().gm_worker.work()
    except Exception:
        print traceback.format_exc()
        SocketConnection().disconnect()

	# company_name = 'light information systems'
	# input_dict = {"discover":{},"kable":{}, "insideView":{}}
	# input_dict["discover"]["session"], input_dict["discover"]["company_url"] = obj.loginDiscover(company_name)
	# input_dict["kable"]["session"], input_dict["kable"]["company_url"] = obj.loginKable(company_name)
	# input_dict["insideView"]["session"], input_dict["insideView"]["company_url"] = obj.loginInsideView(company_name)
	# # print input_dict
	# result = obj.getKeyPeople(input_dict, company_name)
	# print json.dumps(result, indent = 4)
	
	
