import json
from gearman import GearmanClient, GearmanWorker
import re
import redis
import time
from pymongo import MongoClient
import traceback
from helper.log_reg_clf_multilab import LogisticClassifier
from helper.get_feature import financeFeature, peopleFeature, handle_element, overviewFeature, strategyFeature, ictFeature, geographyFeature, swotFeature, recentDevFeatures
from helper.get_accr_val import GetAbbrValue
import pickle
import os
from fuzzywuzzy import fuzz
import copy
from helper.person_name_classifier_query import ClassifierQueryPerson
from helper.fetch_name_org import Organisation
from extract_company_name.find_match_grams import FindMatchGrams
from extract_company_name.search_company_name import check_company_name
with open("config.json","r") as config_file:
    config = json.load(config_file)
from helper.get_peopledata import getLinkedData
from helper.pdfconverter import pptx_to_pdf
from helper.report_ppt import PersonProfile
from get_proxy import GetProxyClass
from nltk import word_tokenize, pos_tag

import time
# "getCompanyName_path" : "/home/azureuser/tata/tata/getCompanyName.py"
# com_name_mod = imp.load_source("getCompanyName", config["getCompanyName_path"])
# com_name = com_name_mod.CompanyName(com_name_mod.__file__.replace("getCompanyName.pyc",""))
#from getCompanyName import CompanyName

class Chatterbot(object):
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.config = config
        with open("worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
        self.redis_obj_comp = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.ttl = 80000
        self.link_obj = getLinkedData()
        self.org_obj = Organisation()
        self.accr_obj = GetAbbrValue()
        self.findMatchObj = FindMatchGrams()
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_worker.register_task(str(self.config["chat_worker"]), self.run)
        self.corpus = []
        with open("helper/key_people_list.txt") as newfile:
            self.key_people_list = filter(None, map(lambda x:x.strip(),newfile.readlines()))
            self.key_people_dict = {}
        with open("helper/key_ppl_dict.json") as people_dict:
            self.all_key_people = json.load(people_dict)
        for each_val in self.key_people_list:
            try:
                self.key_people_dict[each_val[0].lower()].append(each_val.lower())
            except KeyError:
                self.key_people_dict[each_val[0].lower()] = [ each_val.lower() ]
        for files in os.listdir("data/training/"):
            if files.endswith(".txt"):
                self.corpus.extend(open("data/training/"+files).read().split())
        self.corpus = list(set(self.corpus))
        self.classifier_obj = LogisticClassifier()
        self.reverse_abbr =json.load(open("helper/reverse_abbr.json"))
        #self.com_name = CompanyName()
        self.default_response = "Sorry , We couldnt find the results you were looking for"
        with open("helper/syn2.json") as design:
            self.designation_list = sum(json.load(design).values(),[])

        self.callFeatureFunc = {"strategy" : strategyFeature, "finance": financeFeature, "overview": overviewFeature, "people": peopleFeature, "ict":ictFeature, "geographic" : geographyFeature, "swot":swotFeature,"recent_development":recentDevFeatures}
        self.get_name_obj = ClassifierQueryPerson()
        self.gen_ppt = PersonProfile()
        with open("helper/companies_dict.json") as check_company_file:
            self.check_company_dict = json.load(check_company_file)
        with open("helper/companylist.json") as check_company_file2:
            self.check_company_uk = json.load(check_company_file2)

    def readRedisJson(self):
        with open("db/redis_config.json", "r") as f:
            return json.load(f)

    def getRedisData(self, session_id):
        redis_data = self.readRedisJson()
        redis_keys = self.redis_obj.keys(pattern = session_id)
        if session_id not in redis_keys:
            self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
        else:
            redis_data = json.loads(self.redis_obj.get(session_id))
        return redis_data
        
    def storeLog(self, query, response, redis_data , timestamp):
        with open("logs/logfile.json") as logfile:
            logread = json.load(logfile)
        if "company_name" not in redis_data:
            redis_data["company_name"] = []
        if "person_name" not in redis_data:
            redis_data["person_name"] = ""
        logread.append(dict(query = query, response = response ,company = redis_data["company_name"], person = redis_data["person_name"], timestamp = timestamp))
        with open("logs/logfile.json","w") as logwriter:
            json.dump(logread,logwriter)
        return "done"
    
    def writeChatLog(self, query, response, redis_data , timestamp, remote_ip = ""):
        print "in writeChatLog"
        try:
            today = time.strftime("%d%m%Y")
            if not os.path.exists("logs/" + today):
                os.makedirs("logs/" + today)
            # filename =
            if os.path.exists("logs/"+ today +"/querylog.txt"):
                fs = open("logs/"+ today+"/querylog.txt", "a")
            else:
                fs = open("logs/"+ today+ "/querylog.txt", "w+")
            if redis_data["company_name"]:
                log_name = redis_data["company_name"][0]["company_name"]
            else:
                log_name = ""
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(float(timestamp)/1000))
            log_data = {"query":query,
                        "ip":remote_ip,
                        "timestamp":timestamp,
                        "response":response,
                        "company_name":log_name,
                        "person":redis_data["person_name"]}
            stringtowrite = json.dumps(log_data)
            fs.write(stringtowrite.encode("utf-8")+"\n")
            fs.write("\n")
            fs.close()
        except Exception as e:
            print "Exception occurred", e
            print traceback.format_exc()
    
    def callWorker(self, classifier_label, data_to_send, context_query, comp_data):
        response_text = ""
        try:
            returned_value = self.gm_client.submit_job(str(self.worker_name_config[classifier_label]), json.dumps(data_to_send))
            result_value = json.loads(returned_value.result)
            print result_value
            print "#"*30
            if classifier_label in self.callFeatureFunc:
                result_value = self.callFeatureFunc[classifier_label](result_value, context_query, comp_data)
            response_text = str(result_value)
            print response_text
        except Exception, e:
            print traceback.format_exc()
        return response_text

    def patternCleaner(self, response, channel = "ui"):
        patternResponse = response["response_text"]
        # print "in patternCleaner", patternResponse
        patternResponse = patternResponse.replace('([(','<')
        patternResponse = patternResponse.replace(')])','>')
        if "@" not in response["sessionId"]:
            patternResponse = patternResponse.replace('\n', '<br>')
        else:
            patternResponse = patternResponse.replace('<br>','\n')
        return patternResponse
    
    def check_if_special_person_query(self, query):
        query_list = query.split()
        flag = False
        name_found = ""
        query_list.sort()
        chr = lambda x: x[0]
        chr_list = filter(lambda x:x.lower() in self.key_people_dict.keys(), map(chr, query_list))
        if chr_list:
            people_list = sum(map(lambda x:self.key_people_dict[x.lower()],chr_list),[])
            for each_name in people_list:
                if each_name.lower() in query.lower():
                    flag = True
                    name_found = each_name
                    break
        print flag
        return flag, name_found
    
    
    def pptNameCreator(self,pptName):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',pptName)
        # pptName = re.sub(r'\s',r'',pptName)
        return pptName
    
    def pptExistenceVerifier(self, company_name_gen):
        mongo_obj = MongoClient()
        db = mongo_obj[str(self.config["ppt_names_mongodb"])]["ppt_company_list"]
        mongo_doc = db.find_one({"company_name":company_name_gen})
        mongo_obj.close()
        if mongo_doc:
            return True, mongo_doc["ppt_name"]
        else:
            return False, ""
    
    def inSpecialCase(self, query):
        print query
        print "inSpecialCase",
        company_list = filter(lambda x:x.lower() in query.lower(), self.check_company_uk)
        if not company_list:
            alpha_list = map(lambda x:x[0],query.split())
            print alpha_list
            if alpha_list :
                alpha_list = filter(lambda x:x in self.check_company_dict, alpha_list)
                print alpha_list
            if alpha_list :
                company_list = sum(map(lambda x:self.check_company_dict[x], alpha_list), [])
                print company_list
                company_list = filter(lambda x:x.lower() in query.lower(), company_list)
                print company_list
        print company_list
        print "leaving inSpecialCase"
        return company_list
    

    def checkPersonTypeQuery(user_query, person_name):
        print "inside checkPersonTypeQuery", user_query, person_name
        if user_query.strip():
            person_name_replaced = False
            query = re.sub(" +", " ", user_query.strip())
            
            prp_dict = {
                "subjective" : ["he", "she", "they"], # verb after this
                "objective" : ["him", "her", "them"], # conjunction  before this
                "possesive" : ["his", "hers", "their", "theirs"], # noun and adjective any form after this
            }
    
            prp_check = {
                "subjective" : ["NN","VB", "VBZ", "VBP", "VBN", "VBG", "VBD"], 
                "objective" : ["IN"], #Preposition or subordinating conjunction
                "possesive" : ["NN", "JJ", "JJS", "JJR", "NNP", "NNS", "NNPS"], 
            }
    
            tagged_token_dict = {}
            for tagged_token_tuple in pos_tag(word_tokenize(query)):
                tagged_token_dict[tagged_token_tuple[0]] = tagged_token_tuple[1]
    
            for prp_type, prp_type_val in prp_dict.items():
                for each_prp in prp_type_val:
                    if bool(re.search(r'\b' + each_prp + r'\b', query)):
                        if prp_type == "objective":
                            token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[0].strip()).split(" ")[-1]
                        else:
                            token = "".join(re.split(r'\b'+ each_prp +r'\b', query)[-1].strip()).split(" ")[0]
                        
                        if token:
                            if token in tagged_token_dict and tagged_token_dict[token] in prp_check[prp_type]:
                                user_query = re.sub(r'\b' + each_prp + r'\b', person_name, query)
                                person_name_replaced = True
                                break
                        elif query.startswith("wh"):
                            user_query = re.sub(r'\b' + each_prp + r'\b', person_name, query)
                            person_name_replaced = True
                            break
                if person_name_replaced:
                    break
        print "end of  checkPersonTypeQuery", user_query
        return user_query
    
    def run(self, job, gm_job):
        print "in Chat Worker"
        # print gm_job.data
        response = {}
        comp_data = ""
        final_person_name = ""
        company_selection_process = False
        try:
            json_data = json.loads(gm_job.data)
            remote_ip = json_data["remote_ip"]
            print "##json##",json_data
            session_id = json_data["uId"]
            response = dict(
                response_text = "Sorry, I am not trained to handle that",
                sessionId = json_data["sessionId"],
		user_type=json_data.get("user_type", "analyst"),
                channel = json_data["channel"],
                return_flag = "0",
                data_present_flag = False
            )
            query = json_data["query"]
            redis_data = self.getRedisData(session_id)
            if "person_name" in redis_data and redis_data["person_name"]:
                
                query = self.checkPersonTypeQuery(query, redis_data["person_name"])
                
                json_data["query"] = query
            if "return_flag"  in json_data and json_data["return_flag"] == "1" and "yes" in query:
                response["response_text"] = "got data"
                rtimestamp = json.loads(self.redis_obj.get(session_id + "_timestamp"))
                # pptName = self.pptNameCreator(json_data["company_name"])
                response["response_text"] = "Please get the Report here : http://" + str(self.config["serverip"]) + ":" + str("7054") +"/docs/All/" + rtimestamp.replace(".","") + ".pptx"
                # try:
                #     pptx_to_pdf("../tata/web/docs/All/"+ rtimestamp.replace(".","") + ".pptx")
                # except Exception, e:
                #     print "Unable to conver to pdf ", e
                self.redis_obj.setex(session_id + "_timestamp", self.ttl, json.dumps(""))
                return json.dumps(response)
            alice_response = self.callAlice(query)
            #Calling Gearman worker to send the query to Alice
            if not filter(lambda x:x in alice_response,["0","AIML", "REPORT"]):
                response["response_text"] = alice_response
            else:
                person_info_query_flag = False
               
                person_info_query_flag, name_found = self.check_if_special_person_query(query)
                if ( not json_data["query"].strip().isdigit() or not redis_data["company_question_asked"] )and not person_info_query_flag:
                    print "redis data", redis_data["company_question_asked"]
                    new_query = json_data["query"]
                    company_name = ""
                    print "*"*30
                    classifier_query = re.sub('[^A-Za-z0-9 -&]', '',new_query)
                    classifier_query = re.sub(' +',' ', classifier_query).strip()
                    classifier_query = classifier_query.lower()
                    person_name, company_name = self.org_obj.findOrgPrsn(classifier_query)
                    valz = self.inSpecialCase(new_query)
                    if valz:
                        company_name = valz
                    print "person_name", person_name
                    print "company_name", company_name
                    if company_name:
                        company_name = company_name[0]
                        if company_name.lower() in classifier_query:
                            classifier_query = classifier_query.replace(company_name.lower().strip(),"company")
                        elif company_name.lower() in self.reverse_abbr:
                            classifier_query = classifier_query.replace(self.reverse_abbr[company_name.lower()].strip(),"company")
                    if not person_name:
                        person_name = [self.getSpecialCasePerson(person_name, company_name, classifier_query).strip()]
                    if filter(None, person_name):
                        person_name = person_name[0]
                        classifier_query = classifier_query.replace(person_name.lower().strip(),"person")
                    # company_name = com_name.getName(new_query)
                    # if company_name and not (set(company_name.split()) & set(self.corpus)):
                    #     print "intersection result", (set(company_name.split()) & set(self.corpus))
                    #     classifier_query = new_query.lower().replace(company_name,"company")
                    #     new_query = new_query.lower().replace(company_name,"")
                    # 
                    if not company_name:
                        if "company_name" not in redis_data or not redis_data["company_name"]:
                            response["response_text"] = "Please provide the company name"
                            return json.dumps(response)
                        else:
                            company_name = redis_data["company_name"][0]["company_name"]
                    else:
                        if "company_name" in redis_data and redis_data["company_name"]:
                            print "set diff", set(redis_data["company_name"][0]["stripped_name"].split()) - set(company_name.split())
                            if list(set(redis_data["company_name"][0]["stripped_name"].split()) - set(company_name.split()) ):
                                redis_data["company_name"] = []
                                print "BLANKED OUT"
                        else:
                            redis_data["company_name"] = []
                    # person_name, company_name = self.get_name_obj.run(new_query)
                    # print "got -----", company_name , person_name
                    # if not person_name:
                    #     person_name = com_name.getName(new_query, "Person")
                    # 
                    # print "*"*30
                    # if person_name and not (set(person_name.split()) & set(self.corpus)):
                    #     classifier_query = classifier_query.replace(person_name,"person")
                    
                                                                 
                    print "classifier_query", classifier_query
                    classifier_dict= self.classifier_obj.test(classifier_query)
                    classifier_label = classifier_dict["class"]
                    classifier_lable_score = classifier_dict["prediction"].values()[0]
                    redis_data["classified_data"] = classifier_label
                    print "CLASSIFIER : ", classifier_label
                    redis_data["context_query"] = query
                    flag = False
                    if str(json_data["channel"]) == "Calendar" :
                        print "found Calender call"
                        new_json_data = copy.deepcopy(json_data)
                        new_json_data["query"] = company_name
                        completed_task = self.gm_client.submit_job(str(self.config["tata_chat_worker"]), json.dumps(new_json_data))
                        # print "job done", completed_task.result, type(completed_task.result)
                        return_response = json.loads(completed_task.result)
                        self.req_obj_kable = pickle.loads(return_response["req_objects"]["kable"])
                        self.req_obj_iv = pickle.loads(return_response["req_objects"]["iv"])
                        self.req_obj_discover = pickle.loads(return_response["req_objects"]["discover"])
                        if return_response:
                            print "received response from tata worker"
                            return_response = return_response["returnvalue"]
                            new_list_country, new_list_city = [], []
                            for dictionaries in return_response:
                                print dictionaries
                                if str(dictionaries["stripped_country"]).lower() == str(json_data["country"]).lower():
                                    new_list_country.append(dictionaries)
                                    if str(dictionaries["city"]).lower() == str(json_data["city"]).lower():
                                        new_list_city.append(dictionaries)
                            if new_list_city:
                                _finallist = new_list_city
                                data_present_flag = True
                            elif new_list_country:
                                _finallist = new_list_country
                                data_present_flag = True
                            else:
                                data_present_flag = False
                            comp_data = []
                            if data_present_flag:
                                for each_dictionary in _finallist:
                                    if fuzz.ratio(each_dictionary["stripped_name"], json_data["company_name"]) > 0.8:
                                        comp_data.append(each_dictionary)
                                        break
                            if not comp_data:
                                print "company data not  found"
                                data_present_flag = False
                            else:
                                print "company data found"
                                data_to_send = {
                                    "company_data" : comp_data,
				    "user_type":json_data.get("user_type", "analyst"),	
                                    "req_obj_kable" : pickle.dumps(self.req_obj_kable),
                                    "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                                    "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                                    "socket_id" : json_data["uId"],
                                    "channel":"Calender",
                                    "classifier":classifier_label,
                                    "timestamp" : json_data["timestamp"].replace(".","")
                                    }
                                data_present_flag = self.callAllWorkers(data_to_send)
                                response["response_text"] = ""
                                response["data_present_flag"] = data_present_flag
                                if data_present_flag:
                                    response["return_flag"] = "1"
                                    self.redis_obj.setex(session_id + "_timestamp", self.ttl, json.dumps(str(json_data["timestamp"])))
                        return json.dumps(response)    
                    else:# if request is from other channel
                        if not redis_data["company_name"]:
                            new_json_data = copy.deepcopy(json_data)
                            new_json_data["query"] = company_name
                            completed_task = self.gm_client.submit_job(str(self.config["tata_chat_worker"]), json.dumps(new_json_data))
                            # print "job done", completed_task.result, type(completed_task.result)
                            return_response = json.loads(completed_task.result)
                            print "job done",return_response
                            if not return_response["returnvalue"]:
                                response["response_text"] = self.default_response
                            else:
                                if alice_response == "REPORT":
                                    print "saving redis classifer data as REPORT"
                                    redis_data["classified_data"] = "REPORT"
                                self.req_obj_kable = pickle.loads(return_response["req_objects"]["kable"])
                                self.req_obj_iv = pickle.loads(return_response["req_objects"]["iv"])
                                self.req_obj_discover = pickle.loads(return_response["req_objects"]["discover"])
                                return_text = "<br>"
                                count = 1
                                for each_dict in return_response["returnvalue"]:
                                    show_comp_name = each_dict["company_name"] + " , " + each_dict["city"] + " , " + each_dict["country"]
                                    btn_id =  str(int(each_dict["_id"])+1)
                                    if json_data["channel"] != "sfb":
                                        return_text += "<br><input class='company_list' id= "+btn_id+" onclick='selectButton(\""+btn_id+"\",  \""+str(show_comp_name)+"\")' type='button'  value = '" + show_comp_name+ "'/><br>"
                                    else:
                                        return_text += str(count) + ". " + show_comp_name + "\n"
                                        count += 1
                                redis_data["company_question_asked"] = True
                                response_text = "Please select the Organisation you want to know about : "
                                response["response_text"] = response_text + return_text
                        else:
                            if alice_response == "REPORT":
                                print "saving redis classifer data as REPORT"
                                redis_data["classified_data"] = "REPORT"
                            comp_data = redis_data["company_name"]
                    final_person_name = "".join(person_name)
                    if person_name and redis_data["person_name"] != "".join(person_name):
                        print "person_name++=-=-=-=-=-=-=--=", "".join(person_name)
                        redis_data["person_name"] = "".join(person_name)
                elif person_info_query_flag:
                    print "Direct Match person found"
                    link_found = self.all_key_people.get(name_found, "")
                    data_to_send = {
                        "link" : link_found,
                        "name" : name_found
                    }
                    if " ".join(name_found) and redis_data["person_name"] != "".join(name_found):
                        redis_data["person_name"] = "".join(name_found)
                    print "calling", str(self.worker_name_config["person_3"])

                    if alice_response == "REPORT":
                        data_to_send["background"] = True
                        data_to_send["session_id"] = session_id
                        self.gm_client.submit_job(str(self.worker_name_config["person_3"]), json.dumps(data_to_send), background = True)
                        response["response_text"] = "Data extraction has been started for  " + str(name_found)
                    else:
                        return_value = self.gm_client.submit_job(str(self.worker_name_config["person_3"]), json.dumps(data_to_send)).result
                        if return_value:
                            return_value = json.loads(return_value)
                            response_text = "<br>".join(self.link_obj.getInfo(query, json.loads(return_value)))
                            response["response_text"] = response_text
                        else:
                            response["response_text"] = "Sorry, I couldn't find information on "+name_found
                   
                else:
                    redis_data["company_question_asked"] = False
                    company_selection_process = True
                    redis_comp = json.loads(self.redis_obj_comp.get(json_data["uId"]))
                    comp_data = filter(lambda x:x["id"] == int(json_data["query"].strip())-1, redis_comp)
                    response["response_text"] = "Sorry , we could not find any results matching the ID provided"
                print "comp_data >>>>>>>", comp_data
                
                if comp_data and not person_info_query_flag:
                    print "company name will be saved"
                    # print redis_data
                    if not redis_data["company_name"]:
                        redis_data["company_name"] = comp_data
                        if comp_data:
                            redis_data["company_name_value"] = comp_data[0]["company_name"].title()
                        else:
                            redis_data["company_name_value"] = ""
                    classifier_label = redis_data["classified_data"]
                    json_data["classifier"] = classifier_label
                    data_to_send = {
                        "company_data" : comp_data,
                        "req_obj_kable" : pickle.dumps(self.req_obj_kable),
                        "req_obj_iv" : pickle.dumps(self.req_obj_iv),
                        "req_obj_discover" : pickle.dumps(self.req_obj_discover),
                        "socket_id" : json_data["uId"],
                        "channel":"SFB",
                        "classifier":classifier_label,
                        "timestamp" : json_data["timestamp"]
                    }
                    # print "CLASSIFIER WORKER CALL : ", classifier_label
                    
                    if str(classifier_label) == "REPORT":
                        if company_selection_process:
                          final_person_name = redis_data["person_name"]  
                        if final_person_name:
                            print "Call to prsn ppt generation: ", final_person_name
                            data_to_send = { "name" : final_person_name , "company" : comp_data[0]["company_name"] , "background" : True, "session_id" : session_id}
                            self.gm_client.submit_job(str(self.worker_name_config["person_2"]), json.dumps(data_to_send), background = True)
                            response["response_text"] = "Data extraction has been started for " + str(final_person_name) 
                        else:
                            print "PPT CALL HAPPENS"
                            comp_name_gen = self.pptNameCreator(comp_data[0]["company_name"])
                            flag, pptname = self.pptExistenceVerifier(comp_name_gen)
                            if flag:
                                response["response_text"] = "Please get the Report here :  http://" + str(self.config["serverip"]) + ":" + str("7054")+"/docs/All/" + pptname + ".pptx"
                            else:
                                mongo_obj = MongoClient()
                                db = mongo_obj[str(self.config["ppt_names_mongodb"])]["ppt_company_list"]
                                db.insert_one(dict(company_name = comp_name_gen, original_company_name = comp_data[0]["company_name"], ppt_name = str(json_data["timestamp"]).replace(".","")))
                                mongo_obj.close()
                                data_present_flag = self.callAllWorkers(data_to_send)
                                # response["response_text"] = "Please get the Report here : http://52.187.40.235:7054/docs/All/" + str(json_data["timestamp"]).replace(".", "") + ".pptx"
                                response["response_text"] = "We are generating your report, are there any queries on details pertaining to finance, key people, overview or the strategy of the company"
                                # response["response_text"] = "Please get the Report here : http://"+str(self.config["serverip"])+":7054/docs/All/" + str(json_data["timestamp"]).replace(".", "") + ".pptx"
                    else:
                        print "calling respective worker", str(self.worker_name_config[classifier_label])
                        orginal_com_name = comp_data[0]["company_name"]
                        kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + str(orginal_com_name) + "&n=" + str(comp_data[0]["pid"])
                        result_value = ""
                        if str(self.worker_name_config[classifier_label]) == "tata_finance":
                            response_text = self.callWorker(classifier_label, data_to_send, redis_data["context_query"], comp_data)
                            if response_text:
                                response["response_text"] = response_text
                            else:
                                response["response_text"] = "Sorry we dont have information for Finance"
                        elif str(self.worker_name_config[classifier_label]) == "tata_overview_swot":
                            response_text = self.callWorker(classifier_label, data_to_send, redis_data["context_query"], comp_data)
                            if response_text:
                                response["response_text"] = response_text
                            else:
                                response["response_text"] = "Sorry we dont have information for Overview"
                        elif str(self.worker_name_config[classifier_label]) == "tata_geographic":
                            print comp_data
                            node_name = ""
                            summary_link = ""
                            summary_response = []
                            if comp_data and "kable" in comp_data[0]["site_link"]:
                                node_name = comp_data[0]["site_link"]["kable"]
                            if node_name:
                                summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
                                summary_response = self.req_obj_kable.get(summary_link, proxies = self.proxy_dict).json()
                                datatosend = { "kable_source":kable_source ,"summary_response" : summary_response, "summary_link" : summary_link, "socket_id" : "", "company_dict" : comp_data, "timestamp" : json_data["timestamp"], "mongo_result" : {"tata_geographic_collection":{}}, "channel": "SFB", "req_obj_dict" : data_to_send,  "user_type":json_data.get("user_type", "analyst") }
                            response_text = self.callWorker(classifier_label, datatosend, redis_data["context_query"], comp_data)
                            if response_text:
                                response["response_text"] = response_text
                            else:
                                response["response_text"] = "Sorry we dont have geographic information for "
                        elif str(self.worker_name_config[classifier_label]) == "tata_strategy":
                            response_text = self.callWorker(classifier_label, data_to_send, redis_data["context_query"], comp_data)
                            response["response_text"] = response_text
                        elif str(self.worker_name_config[classifier_label]) == "tata_recent_development":
                            node_name = ""
                            summary_link = ""
                            summary_response = []
                            if comp_data and "kable" in comp_data[0]["site_link"]:
                                node_name = comp_data[0]["site_link"]["kable"]
                            if node_name:
                                summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
                                summary_response = self.req_obj_kable.get(summary_link, proxies = self.proxy_dict).json()
                                datatosend = { "kable_source":kable_source , "summary_response" : summary_response, "summary_link" : summary_link, "socket_id" : "", "company_dict" : comp_data, "timestamp" : json_data["timestamp"], "mongo_result" : {"tata_recent_development_collection":{}}, "channel": "SFB", "req_obj_dict" : data_to_send,  "user_type":json_data.get("user_type", "analyst")}

                            response_text = self.callWorker(classifier_label, datatosend, redis_data["context_query"], comp_data)
                            response["response_text"] = response_text
                        elif str(self.worker_name_config[classifier_label]) == "tata_ict":
                            response_text = self.callWorker(classifier_label, data_to_send, redis_data["context_query"], comp_data)
                            response["response_text"] = response_text
                        elif str(self.worker_name_config[classifier_label]) == "tata_people":
                            
                            print "submitting job", data_to_send
                            returned_value = self.gm_client.submit_job("tata_people", json.dumps(data_to_send))
                            print "job done"
                            # print returned_value.result
                            people_json = json.loads(returned_value.result)
                            print json.dumps(people_json, indent=4)
                            new_people_json = handle_element(people_json, [])
                            print "++++++++++++++++++++++++++++++",
                            print json.dumps(new_people_json, indent=4)
                            print "output of worker : "
                            print new_people_json
                            if new_people_json and filter(lambda x:x in redis_data["context_query"].lower(),["key people","key executives",
                                                                                                             "main people","important persons",
                                                                                                             "important people","top management",
                                                                                                             "executives","top people",
                                                                                                             "high ranking individuals",
                                                                                                             "top level executives",
                                                                                                             "significant people",
                                                                                                             "key persons"]):
                                 response["response_text"] = "<br>".join([ "<br> Name : "+ each["fullName"] + " <br> Title : "+each["title"] for each in new_people_json ])
                            else:
                                print "*"*20
                                print new_people_json
                                print "*"*20
                                _ = [each for each in new_people_json if re.sub(r"[^a-z]","",re.sub(r"\b(\w)\b"," ",re.sub(r"[^a-z ]"," ",each["fullName"].strip().lower()))) in re.sub(r"[^a-z]","",re.sub(r"\b(\w)\b"," ",re.sub("[^a-z ]"," ",redis_data["context_query"].lower())))]
                                result_value = peopleFeature(new_people_json, redis_data["context_query"], comp_data)
                                if result_value and redis_data["context_query"].strip().lower().startswith("who"):
                                    response["response_text"] = "The  " + result_value["title"] + " is " + result_value["fullName"]
                                    if result_value["fullName"] and redis_data["person_name"] != result_value["fullName"]:
                                        redis_data["person_name"] = result_value["fullName"]
                                elif _:
                                    print "calling tata_person", _
                                    try:
                                        result_ = ""
                                        print comp_data[0]["company_name"]
                                        result_ = self.gm_client.submit_job( str(self.config["get_linked_in"] ),json.dumps(dict(name = _[0]["fullName"], company = comp_data[0]["company_name"])))
                                        result_ = json.loads(result_.result)
                                    except Exception:
                                        print "Exception in gearman job submit"
                                    if result_:
                                        print result_
                                        _0_ = self.link_obj.getInfo(redis_data["context_query"], result_)
                                        if "".join(_0_) and not "".join(_0_).startswith("Sorry"):
                                            response["response_text"] = "The information about "+result_["name"] +" is as follows : <br>"+"<br>".join(_0_)
                                        else:
                                            response["response_text"] = "".join(_0_)
                                        if result_["info"]["profile"]["name"] and redis_data["person_name"] != result_["info"]["profile"]["name"]:
                                            redis_data["person_name"] = result_["name"]  
                                        # response["response_text"] = "<br><br>".join([ keys.title() + " : "+result_["info"]["profile"][keys] for keys in result_["info"]["profile"] if result_["info"]["profile"][keys]])
                                    else:
                                        response["response_text"] = "Sorry couldnt find the information you were looking for"
                                else:
                                    response["response_text"] = "Sorry we couldnt get the information you were looking for"
                            if not response["response_text"].strip():
                                 response["response_text"] = "Sorry we couldnt get the information you were looking for"
                        else:
                            response["response_text"] = "Sorry I couldnt find the information you wanted " + "( "+classifier_label+" )"
                # response["response_text"] = response["response_text"] + "(  "+classifier_label+" : "+str(classifier_lable_score)+" )"
            response["response_text"] = self.patternCleaner(response)
            self.writeChatLog(query, response["response_text"], redis_data, json_data["timestamp"], remote_ip)
            print "going to save to redis"
            self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
            # print "RESPONSE to NODE ======= ", response
        except Exception , e:
            print traceback.format_exc()
            print e
        return json.dumps(response)
    
    def getSpecialCasePerson(self, person, company, query):
        person = ""
        if( query.lower().startswith("who") or  query.lower().startswith("tell me about") ) and not person:
            if company:
                query = query.replace("company","").strip()
            grams_list = self.findMatchObj.getGrams(query,1,3)
            print grams_list
            new_gram_list = []
            grams_list.sort(key = lambda x:len(x.split()), reverse = True)
            for each in grams_list:
                if not filter(lambda x:each in x,new_gram_list):
                    new_gram_list.append(each)
            for each in new_gram_list:
                if check_company_name(each,search_type = "Person"):
                    person = each
                    break
        return person
            
                
    def callAllWorkers(self, data_to_send):
        try:
            print "in multi job submit"
            useless_list = []
            list_of_jobs = []
            # print self.worker_name_config
            for keys in set(self.worker_name_config.keys()) - set(["overview","swot","person"]):
                list_of_jobs.append(dict(task=str(self.worker_name_config[keys]), data=json.dumps(data_to_send)))
            # print list_of_jobs
            submitted_requests = self.gm_client.submit_multiple_jobs(list_of_jobs, wait_until_complete=True)
            # print submitted_requests
            completed_requests = self.gm_client.wait_until_jobs_completed(submitted_requests, poll_timeout=15.0)
            for completed_job_request in completed_requests:
                useless_list.append(completed_job_request.result)
            print "multijob submit complete"
            # useless_list.append(self.gm_client.submit_job(str(self.worker_name_config["client_relation"]), json.dumps(data_to_send)).result)
        except Exception, e:
            print "Exception Occurred in gearman calls for calender", e
            data_present_flag = False
        if not filter(None, useless_list):
            print "len(useless_list) and filtered useless_list", len(useless_list), len(list(filter(None, useless_list)))
            data_present_flag = False
        else:
            data_present_flag = True
        return data_present_flag
    
    def callAlice(self,query, topic = "unknown"):
        result = "0"
        query = re.sub("\!", "", query)
        user_data = {'query':query, 'topic':topic}
        job_request = self.gm_client.submit_job(str(self.config["alice"]), json.dumps(user_data))
        if job_request and job_request.complete:
            result = job_request.result
        return result

if __name__ == '__main__':
    try:
        # Chatterbot().gm_worker.work()
        print Chatterbot().checkPersonTypeQuery("who is bill gates", "bill gates")
    except Exception as e:
        print traceback.format_exc()
        print "\n Error in main !!!! ",e,"\n"
