import json
import traceback
from tatabot.helper.get_feature import GetFeature
from common.platform_redis import PlatfromCacheDb
from tatabot.helper.get_peopledata import getPersonFeatures
from copy import deepcopy

class SuggestQuest(object):

    def __init__(self):
        self.cache_obj = PlatfromCacheDb()
        self.feature_obj = GetFeature()
        self.person_feature_obj = getPersonFeatures()
        self.domain_quest = json.load(open("./tatabot/proactive_feature/questions.json","r"))
        self.domain_mapper = {
            "strategy": self.feature_obj.strategyFeature,
            "finance": self.feature_obj.financeFeature,
            "overview": self.feature_obj.overviewFeature,
            "people": self.feature_obj.personQueries,
            "ict": self.feature_obj.ictFeature,
            "geographic": self.feature_obj.geographyFeature,
            "swot": self.feature_obj.swotFeature,
            "recent_development": self.feature_obj.recentDevFeatures,
            "vendor": self.feature_obj.vendorFeature,
            "research_expansion": self.feature_obj.researchExpansion,
            "research_finance": self.feature_obj.researchFinance,
            "research_locations": self.feature_obj.researchLocations,
            "research_product": self.feature_obj.researchProduct,
            "research_shareholding": self.feature_obj.researchShareholding,
            "research_technology": self.feature_obj.researchTechnology,
            "heatmap": self.feature_obj.heatmapFeature,
            "person_profile": self.person_feature_obj.getResponse
            }

    def proactiveFeatures(self, classifier_label, company_id,comp_data, catched_keywords, session_id, redis_data_bot,addition_needs):
        domain_data = {}
        all_keys = self.domain_quest["question_mapping"]
        person_redis_key = company_id + "_person_profile_" + redis_data_bot["person_name"].strip().lower().replace(" ","_")
        try:
            for label in all_keys:
                if label in ["person_profile"]:
                    redis_data = self.cache_obj.redis_obj.get(person_redis_key)
                    redis_data = json.loads(redis_data) if redis_data else {}
                    if redis_data:
                        domain_data[label] = {}
                        domain_data[label]["json_data"] = deepcopy(redis_data)
                        domain_data[label]["replica_data"] = {}
                else:
                    redis_data = self.cache_obj.getTabData(label, company_id)
                    if redis_data:
                        domain_data[label] = {}
                        domain_data[label]["json_data"] = redis_data["company_data"] if label not in ["people"] else redis_data["company_data"]["people_data"]["company_data"]
                        domain_data[label]["replica_data"] = redis_data["replica"] if label not in ["finance"] else redis_data["replica"].get("company_data", {})

            redis_data_bot = self.domainTipOff(domain_data, comp_data, classifier_label, catched_keywords, session_id, redis_data_bot,addition_needs)
        except Exception as e:
            print "Error in proactiveFeatures:\n",traceback.format_exc(),e
        return redis_data_bot

    def domainTipOff(self, domain_data, comp_data, domain, catched_keywords1, session_id, redis_data_bot,addition_needs):
        # pass domain_data as dict and key will be like swot , recent development
        person_name = redis_data_bot["person_name"]
        proactive_selected = deepcopy(redis_data_bot["proactive_selected"] + redis_data_bot["proactive_selected_person"])
        proactive_questions = deepcopy(redis_data_bot["proactive_questions"])
        attributes = ""
        for domain_name, domain_quests in self.domain_quest["all_questions"].items():
            if domain_name in domain_data:
                domain_json_data = deepcopy(domain_data[domain_name]["json_data"])
                for quest in domain_quests:
                    original_quest = self.domain_quest["questions"][quest]["key"]
                    quest_var = self.domain_quest["questions"][quest]["key_var"]

                    for variation in quest_var:
                        if domain_name in ["person_profile"] and person_name:
                            variation = variation.format(person_name.title())
                            original_quest = original_quest.format(person_name.title())

                        if original_quest not in proactive_questions and original_quest not in proactive_selected:
                            variation = variation.lower().strip()
                            if domain_name in ["person_profile"] and person_name:
                                answer_text, catched_keywords2, attributes, _ = self.domain_mapper[domain_name](variation, redis_data_bot, domain_data[domain_name]["json_data"], proactive_flag=True)
                            elif domain_name in ["people", "recent_development"]:
                                answer_text, _, catched_keywords2, domain_data[domain_name]["json_data"], attributes = self.domain_mapper[domain_name](domain_json_data, redis_data_bot, variation, session_id,addition_needs,proactive_flag=True)

                            elif domain_name in ["geographic","heatmap"]:
                                answer_text, attributes, catched_keywords2, domain_data[domain_name]["json_data"] = self.domain_mapper[domain_name](domain_json_data, variation, comp_data,addition_needs, proactive_flag=True)

                            else:
                                answer_text, attributes, catched_keywords2 = self.domain_mapper[domain_name](domain_json_data, variation, comp_data,addition_needs, proactive_flag=True)

                            if answer_text:
                                diff_keywords = list(set(catched_keywords2) - set(catched_keywords1))
                                if diff_keywords or not catched_keywords1:
                                    proactive_questions[original_quest] = {}
                                    proactive_questions[original_quest]["answer_text"] = answer_text
                                    proactive_questions[original_quest]["attributes"] = deepcopy(attributes)
                                    proactive_questions[original_quest]["json_data"] = deepcopy(domain_data[domain_name]["json_data"])
                                    proactive_questions[original_quest]["replica_data"] = deepcopy(domain_data[domain_name]["replica_data"])
                                    proactive_questions[original_quest]["catched_keywords"] = deepcopy(catched_keywords2)
                                    break
                                elif catched_keywords1 and not diff_keywords and original_quest not in proactive_selected:
                                    print "ADDED: ", original_quest
                                    proactive_selected.append(original_quest)
        # to remove selected question and current query with same catched_keywords from proactive questions
        repeated_ques = dict(filter(lambda x: not set(x[1].get("catched_keywords",[])) - set(catched_keywords1),proactive_questions.items())).keys()
        repeated_ques.extend(list(set(proactive_questions.keys()).intersection(proactive_selected)))
        repeated_ques = list(set(repeated_ques))
        for question in repeated_ques:
            print "DELETED: ", question
            del proactive_questions[question]
            if question not in proactive_selected: proactive_selected.append(question)
        redis_data_bot["proactive_questions"] = proactive_questions
        redis_data_bot["proactive_selected"] = list(set(proactive_selected) - set(redis_data_bot["proactive_selected_person"]))
        return redis_data_bot
