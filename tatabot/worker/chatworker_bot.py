import re
import json
import redis
import traceback
from copy import deepcopy
from tatabot.helper.fetch_name_org import Organisation
from gearman import GearmanClient, GearmanWorker
from tatabot.extract_person_name.get_person import PersonFinder
from tatabot.extractor.company_identifier import CompanyIdentifier
from tatabot.worker.common_scripts import CommonScripts
from tatabot.proactive_feature.proactive_questions import SuggestQuest
# from nltk.stem import WordNetLemmatizer
from helper.cleaner import Cleaner
import itertools
from tatabot.worker import newsletter_store
from tatabot.worker.set_default_company import SetDefaultCompany
from tatabot.worker.city_comp_resolution import CityCompResolution
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from tatabot.product_marketing.helpers.product_identifier import ProductIdentifier
from tatabot.product_marketing.db.redis_handler import DBase
from tatabot.sfdc_data.db.redis_handler import Sfdc
from heatmap.sfdc_authentication import checkAccess
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class TataChatClass(object):

    def __init__(self):
        self.ttl = 80000
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        with open("tatabot/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.comp_identifier = CompanyIdentifier()
        # self.lemmatizer = WordNetLemmatizer()
        self.debug = 0
        self.default_company_obj = SetDefaultCompany()
        self.city_comp_obj = CityCompResolution()
        self.org_obj = Organisation(self.comp_identifier)
        self.proactive_obj = SuggestQuest()
        self.person_finder_obj = PersonFinder(self.comp_identifier)
        self.common_scripts = CommonScripts()
        self.product_identifier_obj = ProductIdentifier()
        self.cln_obj = Cleaner()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
        self.skype_redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.product_redis_script = DBase()
        self.sfdc_redis_script = Sfdc()
        self.gm_worker.register_task(str(self.config["bot_chat_worker"]), self.gearmanMain)
        self.telegram_alarm = TelegramAlarm()

    def userClassifiedQuery(self,user_query,label):
        try:
            path = "user_classified_labels/" + str(label+".txt")
            with open(path,'a') as manually_classified_query_file:
                manually_classified_query_file.write(user_query+"\n")
        except Exception as e:
            print traceback.format_exc()
            print "Exception, while storing manually classified queries"

    def telegramAlert(self,error):
        error_dict = {"worker_name" : str(self.config["bot_chat_worker"]), "error_desc" : str(error)}
        if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def operateOnSkypeRedis(self,user_id, query_id,key,query):
        response = ""
        skype_redis_data = self.getSkypeRedis(user_id,query_id)
        if skype_redis_data and key in skype_redis_data and skype_redis_data[key+"_status"]:
            if query in skype_redis_data[key]:
                response = str(skype_redis_data[key][query]).strip()
            #beyond range
        return response

    def getSkypeRedis(self,user_id,query_id):
        try:
            redis_data = {}
            if self.skype_redis_obj.exists(user_id):
                redis_data = json.loads(self.skype_redis_obj.get(user_id))
            # if redis_data and str(query_id) in redis_data:
            #     redis_data = redis_data[str(query_id)]
            # else:
            #     redis_data = {}
        except:
            print "EXCEPTION IN SKYPE REDIS DATA READ",traceback.format_exc()
        return redis_data

    def explicityForSkype(self,json_data,redis_data):
        user_id = json_data["user_id"]
        query_id = json_data["qid"]
        try:
            if str(json_data["query"]).isdigit():
                if not redis_data["company_suggestion_asked"]:
                    last_query_id =  int(str(query_id).split("_")[-1])-1
                    mapped_query = self.operateOnSkypeRedis(user_id,last_query_id,"proactive_question",json_data["query"])
                    if mapped_query:
                        print "MAPPED QUERY :: ",mapped_query
                        json_data["selection_type"] = "proactive_question"
                        json_data["query"] = mapped_query
                if redis_data["company_suggestion_asked"]:
                    json_data["flag"] = "btn"
            elif redis_data["ask_classifier_label"] and str(json_data["query"]).lower().startswith("c_"):
                    last_query_id =  int(str(query_id).split("_")[-1])-1
                    mapped_query = self.operateOnSkypeRedis(user_id,last_query_id,"classifier",str(json_data["query"]).lower())
                    if mapped_query:
                        print "MAPPED QUERY :: ",mapped_query
                        json_data["query"] = mapped_query
        except Exception as e:
            print "EXCEPTION IN EXPLICITY FOR SKYPE"
            self.telegramAlert(e)
        return json_data

    def gearmanMain(self, gearman_job, gearman_data):
        print "-----------"*10
        if self.debug : print "\n-=-=-=-=-=-=-=-Inside gearman main function-=-=-=-=-=-=-=-"
        try:
            json_data = json.loads(gearman_data.data)
            channel = json_data["channel"]
            response = { "response_text" : "", "sessionId" : json_data["sessionId"], "channel" : json_data["channel"] , "suggestions": False, "selection_type": "", "user_type" : json_data.get("user_type", "analyst")}
            company_name = ""
            person_name = ""
            session_id = json_data["uId"]
            redis_data = self.common_scripts.getRedisData(session_id)
            redis_data = self.updateRedisStructure(redis_data)
            redis_data, json_data = self.handleRedirection(redis_data, json_data)
            redis_data["session_id"] = session_id
            user_query = json_data["query"]
            query_id = json_data["qid"]
            user_id = json_data["user_id"]
            sfdc_authentication = checkAccess(user_id)
            call_crore_extraction = False
            if self.debug : print "\n-=-=-=-=-=-=-=-Redis Data-=-=-=-=-=-=-=-", redis_data, "\n"
            print "Session id: ", session_id
            print "Query: ", user_query
            if channel in ["sfb_online"]:
                try:
                    json_data = self.explicityForSkype(json_data,redis_data)
                    user_query = json_data["query"]
                except Exception as e:
                    print "EXCEPTION WHEN CALL FROM SKYPE"

            if redis_data["person_name"]: person_name = redis_data["person_name"]
            if redis_data["company_name"]: company_name = redis_data["company_name"]
            # if json_data["selection_type"] == "product_question":
            #     redis_data["product_proactive_questions"].append(user_query.strip().lower())
            #     user_query = "@product " + user_query.strip()

            if json_data["selection_type"] == "proactive_question":
                redis_data["show_not_this_company"] = False
                user_query = user_query.strip()
                if not person_name: redis_data = self.common_scripts.resetPersonContext(redis_data)
                if not company_name: redis_data = self.common_scripts.resetCompanyContext(redis_data)
                if user_query in redis_data["proactive_questions"]:
                    person_proactive_questions = map(lambda q_num: self.proactive_obj.domain_quest["questions"][q_num]["key"].format(person_name.title()), self.proactive_obj.domain_quest["all_questions"]["person_profile"])
                    if user_query in person_proactive_questions and user_query not in redis_data["proactive_selected_person"]:
                        redis_data["proactive_selected_person"].append(user_query)
                    elif user_query not in redis_data["proactive_selected"]:
                        redis_data["proactive_selected"].append(user_query)

                    response["response_text"] = redis_data["proactive_questions"][user_query]["answer_text"]
                    response["selection_type"] = "proactive_question"
                    redis_data["query_details"]["attributes"] = redis_data["proactive_questions"][user_query]["attributes"]
                    redis_data["query_details"]["data_json"] = redis_data["proactive_questions"][user_query]["json_data"]
                    redis_data["query_details"]["replica_data"] = redis_data["proactive_questions"][user_query]["replica_data"]
                    if redis_data["company_dict"]:
                        catched_keywords = redis_data["proactive_questions"][user_query].get("catched_keywords",[])
                        addition_needs = {"channel":channel,"sfdc_authentication":sfdc_authentication}
                        redis_data = self.proactive_obj.proactiveFeatures("", redis_data["company_dict"][0].get("id",""), redis_data["company_dict"], catched_keywords, "", redis_data, addition_needs)
                    redis_data["classifier_label"] = redis_data["query_details"]["attributes"].get("json_type","")
                else:
                    #when user remove company or person context and clicks on proactive questions
                    call_crore_extraction = True
                redis_data["query_details"]["proactive_questions"] = redis_data["proactive_questions"]
            elif redis_data["show_not_this_company"]:
                redis_data["show_not_this_company"] = False
                if json_data["query"].strip().lower() == "not this company":
                    user_query = redis_data["query_context"]
                    query_id = redis_data["query_context_id"]
                    redis_data["classifier_user_query"] = user_query
                    company_options = redis_data["searched_company"]
                    selected_company_id = redis_data["company_dict"][0]["id"] if redis_data["company_dict"] else ""
                    remaining_companies = filter(lambda each_dict: each_dict["id"] != selected_company_id,company_options)
                    current_comp = [i for i in company_options if i not in remaining_companies]
                    remaining_companies = current_comp + remaining_companies
                    return_text = self.createCompanyOptions(remaining_companies)
                    response["suggestions"] = True
                    response["response_text"] = "I've found more than one entity related to your query. Do select the one you wish to know more about. " + return_text
                    redis_data["company_suggestion_asked"] = True
                    redis_data = self.common_scripts.resetCompanyContext(redis_data)
                    redis_data["fetched_data"]["person_profile"] = {}
                    if self.common_scripts.checkNewsletter(user_query):
                        # this added to remove wrongly catched company from newsletter subscriptions
                        print newsletter_store.user_details_collection.update({"user_id":user_id},{"$pull":{"newsletter_data.subscribed_company_ids":selected_company_id}})
                        profile_data = newsletter_store.getSubscriptions({"user_id":user_id})
                        socketIO.emit('send_profile_data', profile_data)
                else:
                    call_crore_extraction = True
                    redis_data["classifier_user_query"] = user_query
            elif redis_data["company_suggestion_asked"]:
                if self.debug : print "\n-=-=-=-=-=-=-=-In Company Selection Block-=-=-=-=-=-=-=-", redis_data, "\n"
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                redis_data = self.common_scripts.resetCompanyContext(redis_data)
                redis_data["company_suggestion_asked"] = False
                if json_data.get("flag","") == "btn":
                    if channel in ["sfb_online"]:
                        selected_company = filter(lambda x:x[0] == int(json_data["query"].strip()), enumerate(redis_data["searched_company"]))
                        if selected_company: redis_data["company_dict"] = [selected_company[0][1]]
                    else:
                        comp_id_dict = json.loads(json_data["query"])
                        selected_comp_id = comp_id_dict["company_id"]
                        redis_data["company_dict"] = filter(lambda x:x["id"] == selected_comp_id,redis_data["searched_company"])
                        # json_data["query"] = re.sub('"[A-Za-z]{1} ', " ", str(json_data["query"]))
                        # redis_data["company_dict"] = [json.loads(json_data["query"][1:-1])]
                    if redis_data["classifier_user_query"] == "company":
                        response["response_text"] = "Please specify, what do you want to know about this company?"
                        # redis_data["asked_company"] = False
                    else:
                        redis_data["classifier_user_query"] = redis_data["query_context"]
                else:
                    redis_data["query_context"] = json_data["query"]
                    user_query = redis_data["query_context"]
                    query_id = redis_data["query_context_id"]
                    redis_data["classifier_user_query"] = user_query
                    redis_data["classifier_label"] = ""
                    call_crore_extraction = True
                if redis_data["company_dict"]:
                    company_name = redis_data["company_dict"][0]["company_name"]
                    redis_data["company_name"] = company_name
                    self.default_company_obj.saveCompanySuggestions(redis_data["resolved_company_names"], redis_data["company_dict"][0], user_id)
            elif redis_data["asked_city_comp_question"]:
                call_crore_extraction = True
                if json_data.get("flag","") == "radio":
                    city_comp_resp = json_data["query"]
                    redis_data["asked_city_comp_question"] = False
                    user_query = redis_data["query_context"]
                    query_id = redis_data["query_context_id"]
                    redis_data["classifier_user_query"] = user_query
                    redis_data["classifier_label"] = ""
                    json_data["remove_city_names"] = self.city_comp_obj.saveCityComp(city_comp_resp, user_query)
                else:
                    user_query = json_data["query"]
            elif redis_data["ask_classifier_label"]:
                if self.debug: print "\n-=-=-=-=-=-=-=-In ask_classifier_label Block-=-=-=-=-=-=-=-"
                redis_data["show_not_this_company"] = False
                redis_data["ask_classifier_label"] = False
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                redis_data["classifier_user_query"] = user_query
                redis_data["classifier_label"] = ""
                label = json_data["query"].lower().strip()
                # self.userClassifiedQuery(user_query,label)
                if label in self.common_scripts.callFeatureFunc:
                    redis_data["classifier_label"] = label
                else:
                    user_query = label
                    redis_data["classifier_user_query"] = user_query
                    redis_data["classifier_label"] = ""
                    call_crore_extraction = True
            elif redis_data["fetched_multiple_companies"]:
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                redis_data["classifier_user_query"] = user_query
                redis_data["fetched_multiple_companies"] = False
                call_crore_extraction = True
            else:
                call_crore_extraction = True
                if self.debug : print "\n-=-=-=-=-=-=-=-In Else Block of Main-=-=-=-=-=-=-=-", redis_data, "\n"


            ############################## newsletter section #############################
            newsletter_query = self.common_scripts.checkNewsletter(user_query)
            call_crore_extraction, response, redis_data = self.common_scripts.newsletter_subscribe_bot_flow(user_query, json_data, redis_data, response, newsletter_query, call_crore_extraction)
            # if not json_data["selection_type"] == "proactive_question" and redis_data["company_dict"]:
            #     if newsletter_query:
            #         company_id = redis_data["company_dict"][0].get('id','')
            #         subscription_data = newsletter_store.getUserDetails(user_id)
            #         if company_id not in subscription_data.get('subscribed_company_ids',[]):
            #             redis_data["newsletter_subscription"] = "ask_subscription"
            #             json_data["flag"] = "btn"
            #         else:
            #             resp_day = " " + subscription_data["day"].title() if subscription_data["type"] == "weekly" else "day"
            #             response["response_text"] = "You have already subscribed to this company. You will receive newsletters via mail every{} at {}".format(resp_day,subscription_data["time"].lower())
            #
            #     if redis_data["newsletter_subscription"]:
            #         if json_data.get("flag","") == "btn":
            #             call_crore_extraction = False
            #             redis_data, response = newsletter_store.newsletterSection(redis_data, user_id, user_query, response, json_data)
            #         else:
            #             redis_data["newsletter_subscription"] = ""
            #             call_crore_extraction = True
            ############################ newsletter section ends ##########################


            ############# sharepoint/product query check ####################
            product_redis_data = self.product_redis_script.reloadStatus(session_id)
            sfdc_redis_data = self.sfdc_redis_script.reloadStatus(session_id)

            # print json.dumps(product_redis_data,indent=4)
            if product_redis_data["exit_product_flow"] and self.checkExitConfirm(user_query):
                redis_data = self.common_scripts.resetProductContext(redis_data)
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                print "Exit from product flow"

            if sfdc_redis_data["exit_sfdc_flow"] and self.checkExitConfirm(user_query):
                redis_data = self.common_scripts.resetSFDCContext(redis_data)
                user_query = redis_data["query_context"]
                query_id = redis_data["query_context_id"]
                print "Exit from sfdc flow"

            sharepoint_query, user_query = self.checkSharepoint(user_query)
            product_query, user_query, redis_data = self.checkProduct(user_query, redis_data, sharepoint_query)
            sfdc_query, user_query, redis_data = self.checkSFDC(user_query, redis_data, product_query)

            if product_query:
                # json_data["selection_type"] = "product"
                redis_data = self.handleProduct(user_query,redis_data)
            # if not redis_data["product_context"] or sharepoint_query :

            # if not redis_data["SFDC_context"] or sharepoint_query :
            ############# sharepoint/product query check ends ###############

            get_comp_search_flag = False
            if call_crore_extraction and not product_query:
                query_data = {
                    "user_query": user_query,
                    "query_id": query_id,
                    "user_id": user_id,
                    "sharepoint_query": sharepoint_query,
                    "product_query": product_query,
                    "sfdc_query":sfdc_query,
                    "newsletter_query":newsletter_query,
                    "sfdc_authentication": sfdc_authentication
                }
                redis_data, response, user_query, get_comp_search_flag = self.coreExtraction(json_data, redis_data, response, query_data, get_comp_search_flag)

            print "Flag====", get_comp_search_flag
            if not get_comp_search_flag:
                data_for_processor = {
                        "redis_data":redis_data,
                        "user_query": user_query,
                        "query_id": query_id,
                        "user_id": user_id,
                        "response": response,
                        "company_name": redis_data["company_name"],
                        "comp_search_flag": get_comp_search_flag,
                        "sharepoint_query": sharepoint_query,
                        "sfdc_query": sfdc_query,
                        "product_query": product_query,
                        "newsletter_query": newsletter_query,
                        "sfdc_authentication": sfdc_authentication
                    }
                json_data["processor_data"] = data_for_processor
                self.gm_client.submit_job(str(self.worker_name_config["chatworker_bot_processor"]), json.dumps(json_data), background = True)
                print "Calling chatworker processor..."

        except Exception as e:
            print "Exception type in worker is ", e
            print traceback.format_exc()
            self.telegramAlert(e)
        return json.dumps({})

    def coreExtraction(self, json_data, redis_data, response, query_data, get_comp_search_flag):
        user_query = query_data["user_query"]
        query_id = query_data["query_id"]
        user_id = query_data["user_id"]
        # redis_data = self.common_scripts.callLightAPI(user_query, redis_data,query_id, user_id, json_data)
        person_name = redis_data["person_name"]
        company_name = redis_data["company_name"]
        redis_data["resolved_company_names"] = []
        current_query_person = ""
        to_remove_city = json_data.get("remove_city_names",[])
        person_name_list, company_name_dict, redis_data = self.orgPersonIdentifier(user_query, redis_data)
        print "Name extraction completed"

        # if redis_data["fetched_data"]["key_people_dict"]:
        #     match_name_list = self.getMatchedNames(redis_data, user_query)
        #     if match_name_list:
        #         person_name_list = match_name_list
        #         company_name = redis_data['company_name']

        print "To remove city ==>", to_remove_city
        company_name_list = list(set(itertools.chain.from_iterable(company_name_dict.values())) - set(to_remove_city))
        results = []
        if person_name_list:
            results = self.person_finder_obj.getCompany( person_name_list[0] )
        if results:
            if "name" in results[0] and results[0]["name"]:
                found_from_keyppl = False
                current_query_person = results[0]["name"]
                redis_data = self.common_scripts.resetPersonContext(redis_data)
                redis_data['person_name'] = results[0]["name"]
                # person_name = redis_data['person_name']
                # redis_data["classification"] = False
                if redis_data["fetched_data"]['key_people_dict'] and current_query_person:
                    match_name_list = self.getMatchedNames(redis_data, current_query_person)
                    if match_name_list:
                        found_from_keyppl = True
                        company_name = redis_data["company_name"]
                #     else:
                #         redis_data = self.common_scripts.resetCompanyContext(redis_data)
                #         company_name = ""
                #
                # elif person_name and redis_data["person_name"] and person_name != redis_data["person_name"] and company_name != redis_data["company_name"]:
                #     redis_data = self.common_scripts.resetCompanyContext(redis_data)
                #     company_name = ""

            res_comp_names = [i["company"].strip().lower() for i in results if "company" in i and i["company"]] if not found_from_keyppl else []
            res_comp_names = list(set(map(lambda x:self.cln_obj.synonymsMatch(x,True),res_comp_names)))
            if not company_name or self.cln_obj.synonymsMatch(company_name,True) not in res_comp_names:
                company_name_list.extend(res_comp_names)

        company_name_list = list(set(company_name_list))
        if company_name_list:
            if not company_name:
                company_name = company_name_list[0]
            elif list(set(company_name.split()) - set(company_name_list)):
                company_name = company_name_list[0]

            get_comp_search_flag = True
            if get_comp_search_flag:
                data_for_processor = {
                    "redis_data":redis_data,
                    "user_query": user_query,
                    "query_id": query_id,
                    "user_id": user_id,
                    "response": response,
                    "company_name": company_name,
                    "current_person_name": current_query_person,
                    "comp_search_flag": get_comp_search_flag,
                    "resolved_comp_dict": company_name_dict,
                    "sharepoint_query": query_data["sharepoint_query"],
                    "sfdc_query": query_data["sfdc_query"],
                    "product_query": query_data["product_query"],
                    "sfdc_authentication": query_data["sfdc_authentication"]
                }
                redis_data = self.getCompaniesList(redis_data, json_data, company_name_list, data_for_processor)
        return redis_data, response, user_query, get_comp_search_flag

    def orgPersonIdentifier(self, query, redis_data):
        user_query = re.sub('@sharepoint','',query, flags=re.IGNORECASE)
        redis_data["classifier_label"], matched_keyword = self.common_scripts.preClassification(user_query)
        if redis_data["classifier_label"] != "people":
            person_name_list, company_name_dict = self.org_obj.findOrgPrsn(user_query, redis_data)
        elif redis_data["classifier_label"] == "people":
            if matched_keyword:
                user_query = user_query.replace(matched_keyword,"PEOPLESECTIONKEYWORD")
            person_name_list, company_name_dict = self.org_obj.findOrgPrsn(user_query, redis_data)

        classifier_user_query = user_query
        if person_name_list and person_name_list[0]:
            classifier_user_query = classifier_user_query.replace(person_name_list[0], 'person')
        # if company_name_dict and company_name_list[0]:
        #     classifier_user_query = classifier_user_query.replace(company_name_list[0], 'company')
        redis_data['classifier_user_query'] = classifier_user_query
        return person_name_list, company_name_dict, redis_data

    def getCompaniesList(self, redis_data, json_data, company_names, data_for_processor):
        new_json_data = deepcopy(json_data)
        previous_company_name = redis_data['company_name']
        previous_company_dict = redis_data['company_dict']
        previous_proactive_questions = deepcopy(redis_data["proactive_questions"])
        previous_proactive_selected = deepcopy(redis_data["proactive_selected"])
        previous_proactive_selected_person = deepcopy(redis_data["proactive_selected_person"])
        redis_data = self.common_scripts.resetCompanyContext(redis_data)
        if self.debug : print "\n-=-=-=-=-=-=-=-In Companies List Processing Function-=-=-=-=-=-=-=-", redis_data, "\n"
        redis_data["resolved_company_names"] = company_names
        new_json_data["query"] = data_for_processor["user_query"]
        new_json_data["company_name"] = map(lambda x:self.cln_obj.synonymsMatch(x,True),company_names)
        data_for_processor["redis_data"] = redis_data
        data_for_processor["previous_company_name"] = previous_company_name
        data_for_processor["previous_company_dict"] = previous_company_dict
        data_for_processor["previous_proactive_questions"] = previous_proactive_questions
        data_for_processor["previous_proactive_selected"] = previous_proactive_selected
        data_for_processor["previous_proactive_selected_person"] = previous_proactive_selected_person
        new_json_data["processor_data"] = data_for_processor
        company_results = self.gm_client.submit_job(str(self.config["chat_worker"]), json.dumps(new_json_data), background= True)
        print "Calling platform worker...", company_names
        return redis_data

    def createCompanyOptions(self, company_options):
        return_text = ""
        i=0
        btn_id = 0

        for each_dict in company_options:
            try:
                each_dict["company_name"] = each_dict["company_name"].replace("'", "")
                company_info = str(each_dict)
                company_info = company_info.replace("u'", '\"')
                company_info = company_info.replace('u"', '\"')
                company_info = company_info.replace('"', '\"')
                company_info = company_info.replace("'", '\"')
                if each_dict["city"]:
                    show_comp_name = each_dict["company_name"] + ", " + each_dict["city"] + ", " + each_dict["country"]
                else:
                    show_comp_name = each_dict["company_name"] + ", " + each_dict["country"]
                show_comp_name = show_comp_name.strip().strip(",")
                btn_id = str(int(btn_id)+1)
                # return_text += '''<br><input class= 'company_list'  id= ' ''' +btn_id+ ''' ' comp-data= ' '''+company_info+ ''' ' selection-type= 'company' comp-name= ' ''' +str(show_comp_name).title() + ''' ' type="button" value = ' ''' +show_comp_name+ ''' ' />'''
                return_text += '''<br><input class= 'company_list'  id= ' ''' +btn_id+ ''' ' comp-data= ' '''+json.dumps({"company_id":each_dict["id"]})+ ''' ' selection-type= 'company' comp-name= ' ''' +str(show_comp_name).title() + ''' ' type="button" value = ' ''' +show_comp_name+ ''' ' />'''

                # return_text += '''<br><input class= 'company_list'  id= ' ''' +btn_id+ ''' ' comp-data= ' '''+company_info+ ''' ' comp-name= ' ''' +str(show_comp_name).title() + ''' ' type="button" value = ' ''' +show_comp_name+ ''' ' /><br>'''
                i = i+1
            except:
                continue
        return return_text

    def getMatchedNames(self, redis_data, user_query):
        key_people_dict = redis_data["fetched_data"]["key_people_dict"]
        final_matched_names = []
        cleaned_user_query = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',user_query.strip().lower()))
        key_people_list = list(itertools.chain.from_iterable(key_people_dict.values()))
        processed_key_people = {}
        for each_person in key_people_list:
            person_name = each_person['fullName'].strip().lower()
            cleaned_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',person_name))
            short_name = " ".join([i for i in cleaned_name.split() if len(i)>1])
            processed_key_people[person_name] = list(set([person_name,cleaned_name,short_name]))

        for name, variations in processed_key_people.items():
            match = re.findall(r'\b('+'|'.join(variations)+r')\b', cleaned_user_query)
            if match:
                final_matched_names.append(name)
                break

        if not final_matched_names:
            matched_by_grams = {}
            query_grams = cleaned_user_query.split()
            query_grams = [i for i in query_grams if len(i)>1]
            for word in query_grams:
                matched_by_grams[word] = []
                for name, variations in processed_key_people.items():
                    match = re.findall(r'\b('+word+r')\b', ' '.join(variations))
                    if match:
                        matched_by_grams[word].append(name)

            if matched_by_grams:
                # print json.dumps(matched_by_grams, indent=4)
                matched_sets = [set(i) for i in matched_by_grams.values() if i ]
                if matched_sets:
                    final_matched_names = list(set.intersection(*matched_sets))
                    person_name = redis_data["person_name"]
                    if person_name and person_name in final_matched_names:
                        final_matched_names = [person_name]
        return final_matched_names

    def handleRedirection(self, redis_data, json_data):
        """To set company context in redis and process further whenever any link is redirected to bot with parameters as company id and tab name."""
        if "query" not in json_data: json_data["query"] = "hello"
        if "qid" not in json_data: json_data["qid"] = ""
        if "selection_type" not in json_data: json_data["selection_type"] = ""
        if json_data.get("redirection_resp_flag", False) and json_data.get("company_dict",{}):
            comp_dict = json_data.get("company_dict",{})
            redis_data["company_dict"] = [comp_dict]
            redis_data["company_name"] = comp_dict["company_name"]
        return redis_data, json_data

    def updateRedisStructure(self, redis_data):
        if "proactive_selected" not in redis_data:
            redis_data["proactive_selected"] = []
        if "proactive_selected_person" not in redis_data:
            redis_data["proactive_selected_person"] = []
        if "classifier_label" not in redis_data:
            redis_data["classifier_label"] = ""
        if "asked_city_comp_question" not in redis_data:
            redis_data["asked_city_comp_question"] = False
        if "product_name" not in redis_data:
            redis_data["product_name"] = ""
        if "product_proactive_questions" not in redis_data:
            redis_data["product_proactive_questions"] = []
        if "newsletter_subscription" not in redis_data:
            redis_data["newsletter_subscription"] = False
        if "newsletter_data" not in redis_data:
            redis_data["newsletter_data"] = {}
        if "product_context" not in redis_data:
            redis_data["product_context"] = False
        if "SFDC_context" not in redis_data:
            redis_data["SFDC_context"] = False
        if "product_comp_name" not in redis_data:
            redis_data["product_comp_name"] = ""
        return redis_data

    def handleProduct(self,user_query,redis_data):
        product_name = self.product_identifier_obj.getProductName(user_query)
        product_comp_name = self.product_identifier_obj.getProductComp(user_query)
        if not product_name and redis_data["product_name"]:
            product_name = redis_data["product_name"]

        if not product_comp_name and redis_data["product_comp_name"]:
            product_comp_name = redis_data["product_comp_name"]

        if product_name != redis_data["product_name"]:
            redis_data["product_proactive_questions"] = []

        redis_data["product_name"] = product_name
        redis_data["product_comp_name"] = product_comp_name
        return redis_data

    def checkSharepoint(self, query):
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        report_flag = False

        regex_pattern = [ "@sharepoint", "#sharepoint"]
        if re.search(r'' + '|'.join(regex_pattern), query, re.I):
            report_flag = True
            redis_data = self.common_scripts.resetSFDCContext(redis_data)
            redis_data = self.common_scripts.resetProductContext(redis_data)

        query = re.sub(r'(@\bsharepoint\b|#\bsharepoint\b)', "", query, flags = re.IGNORECASE)
        return report_flag, query

    def checkSFDC(self, query, redis_data, product_query):
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        report_flag = False
        regex_pattern = ['closed\s?(\w?|\w+)\s?(won|lost|drop|duplicate)', '(account|opportunit\w+)\s?owner',\
        '(short\s?listed|verbal\w+\s?agree\w+|proposal\s?sent|identif\w+)', '(mrc|reveue|sell|sold)','(america|mecaa|europe|india|apac)']
        if not product_query and (redis_data["SFDC_context"] or re.search(r'' + '|'.join(regex_pattern), query, re.I)):
            report_flag = True
            redis_data["SFDC_context"] = True
        # query = re.sub(r'' + '|'.join(regex_pattern), "", query, flags = re.IGNORECASE)
        return report_flag, query, redis_data


    def checkProduct(self, query, redis_data, sharepoint_query):
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        report_flag = False

        regex_pattern = [ "@product", "#product",'playbook']
        if not sharepoint_query and (redis_data["product_context"] or re.search(r'' + '|'.join(regex_pattern), query, re.I)):
            report_flag = True
            redis_data["product_context"] = True
            redis_data = self.common_scripts.resetPersonContext(redis_data)
            redis_data = self.common_scripts.resetCompanyContext(redis_data)

        query = re.sub(r'(@\product\b|#\product\b)', "", query, flags = re.IGNORECASE)
        return report_flag, query, redis_data

    def checkExitConfirm(self, query):
        exit_flag = False
        if re.search(r"(no|nope|nay|naa|na|nah|naaa)(s*)(\s|$)", query, re.I):
                exit_flag = True
        return exit_flag

if __name__ == '__main__':
    obj = TataChatClass()
    print "waiting for call"
    obj.gm_worker.work()
