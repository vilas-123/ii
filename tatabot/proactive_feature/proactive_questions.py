import json
import re
import random
from tatabot.helper.get_feature import financeFeature, peopleFeature, handle_element, overviewFeature, strategyFeature, ictFeature, geographyFeature, swotFeature, recentDevFeatures, callProfileFinderActive, personQueries, vendorFeature, researchExpansion, researchFinance, researchLocations, researchProduct, researchShareholding, researchTechnology, heatmapFeature
from common.platform_redis import PlatfromCacheDb
from helper.getCountryLatLong import addCountryLatLong
from geographic.geographic_sender import GeographicSender
from copy import deepcopy

class SuggestQuest(object):

    def __init__(self):

        self.cache_obj = PlatfromCacheDb()
        self.geographic_sender_obj = GeographicSender()
        self.domain_quest = json.load(open("./tatabot/proactive_feature/questions.json","r"))
        self.domain_mapper = {
            "geographic" : geographyFeature,
            "people" : personQueries,
            "ict" : ictFeature,
            "swot" : swotFeature,
            "overview" : overviewFeature,
            "finance" : financeFeature,
            "strategy" : strategyFeature,
            "recent_development" : recentDevFeatures,
            "people": personQueries,
            "vendor": vendorFeature,
            "research_expansion": researchExpansion,
            "research_finance": researchFinance,
            "research_locations": researchLocations,
            "research_product": researchProduct,
            "research_shareholding": researchShareholding,
            "research_technology": researchTechnology,
            "heatmap": heatmapFeature
        }

    def proactiveFeatures(self, classifier_label, company_id,comp_data, catched_keywords, session_id= "", redis_data_bot={},addition_needs={"channel":""}):

        domain_data ={}
        all_keys = self.domain_quest["question_mapping"]

        for label in all_keys:
            redis_data = self.cache_obj.getTabData(label, company_id)
            if redis_data:
                domain_data[label] = {}
                domain_data[label]["json_data"] = redis_data["company_data"] if label not in ["people"] else redis_data["company_data"]["people_data"]["company_data"]
                domain_data[label]["replica_data"] = redis_data["replica"] if label not in ["finance"] else redis_data["replica"].get("company_data", {})

        selected_quest = self.domainTipOff(domain_data, comp_data, classifier_label, catched_keywords, session_id, redis_data_bot,addition_needs)

        # print selected_quest
        return selected_quest

    def domainTipOff(self, domain_data, comp_data, domain, catched_keywords1, session_id, redis_data_bot,addition_needs): #pass domain_data as dict and key will be like swot , recent development
        suggested_quest_ans = {}
        attributes = ""
        for domain_name , domain_quests in self.domain_quest["all_questions"].items():
            if domain_name in domain_data:
                domain_json_data = deepcopy(domain_data[domain_name]["json_data"])
                for quest in domain_quests:
                    original_quest = self.domain_quest["questions"][quest]["key"]
                    quest_var = self.domain_quest["questions"][quest]["key_var"]
                    for variation in quest_var:
                        variation = variation.lower().strip()
                        if domain_name in ["people"]:
                            answer_text, _, catched_keywords2, domain_data[domain_name]["json_data"], attributes = self.domain_mapper[domain_name](domain_data[domain_name]["json_data"], redis_data_bot, variation, session_id,addition_needs)

                        elif domain_name in ["geographic","recent_development","heatmap"]:
                            answer_text, attributes, catched_keywords2, domain_data[domain_name]["json_data"] = self.domain_mapper[domain_name](domain_json_data, variation, comp_data,addition_needs, proactive_flag = True)

                        else:
                            answer_text, attributes, catched_keywords2 = self.domain_mapper[domain_name](domain_data[domain_name]["json_data"], variation, comp_data,addition_needs, proactive_flag = True)

                        if answer_text:
                            if list(set(catched_keywords1)-set(catched_keywords2)) or not catched_keywords1:
                                if original_quest not in redis_data_bot["proactive_selected"]:
                                    suggested_quest_ans[original_quest] = {}
                                    suggested_quest_ans[original_quest]["answer_text"] = answer_text
                                    suggested_quest_ans[original_quest]["attributes"] = deepcopy(attributes)
                                    suggested_quest_ans[original_quest]["json_data"] = deepcopy(domain_data[domain_name]["json_data"])
                                    suggested_quest_ans[original_quest]["replica_data"] = deepcopy(domain_data[domain_name]["replica_data"])
                                    # if domain_name == "geographic":
                                    #     suggested_quest_ans[original_quest]["json_data"] = deepcopy(addCountryLatLong(domain_data[domain_name]["json_data"]))
                                    #     Count_data = self.cache_obj.getTabData("geographic_craft", comp_data[0].get("id",""))
                                    #     if Count_data:
                                    #         suggested_quest_ans[original_quest]["json_data"], _ = self.geographic_sender_obj.GetCountryCount(deepcopy(suggested_quest_ans[original_quest]["json_data"]), Count_data)

                                    break

        # if len(suggested_quest_ans)>2:
        #     suggested_quest_ans = dict(random.sample( suggested_quest_ans.items(), 3 ))
        # else:
        #     suggested_quest_ans = dict(suggested_quest_ans.items())
        return suggested_quest_ans
