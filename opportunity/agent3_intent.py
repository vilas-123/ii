import json
import traceback
from datetime import datetime, timedelta
from common.agent3_script import Agent3Functions

class Agent3Intent():

    def __init__(self):
        self.agent3_obj = Agent3Functions()
        self.topics_id_mapping = {i["id"]: i["name"] for i in self.agent3_obj.interest_topics}
        self.intent_category_mapping = {i:k for k,v in self.agent3_obj.intent_mapping.items() for i in v}
        with open("propensity/data/intent_mapping.json") as f:
            self.intent_insights_mapping = json.load(f)

    def add_agent3_intent(self, company_dict):
        agent3_intent = {}
        stripped_comp_name = company_dict["stripped_name"]
        search_term = company_dict["search_term"]
        session = self.agent3_obj.sourceSessionObject("agent3")
        agent3_out = self.agent3_obj.getMatchedId(stripped_comp_name, search_term, session)
        agent3_id = agent3_out["matched_id"]
        agent3_comp_name = agent3_out["agent3_comp_name"]
        if agent3_id:
            trending_data = self.agent3_obj.getTrending(agent3_id, agent3_comp_name, self.agent3_obj.interest_ids,session)
            for topic_id, weekly_intent in trending_data.items():
                topic_name = self.topics_id_mapping[topic_id]
                weekly_intent = {i["week"]: i["score"] for i in weekly_intent}
                end_dates = sorted(map(lambda x: datetime.strptime(x,"%Y-%m-%dT%H:%M:%S"), weekly_intent.keys()))[-4:]
                start_dates = map(lambda x:x - timedelta(days=6), end_dates)
                week_list = zip(start_dates, end_dates)

                sorted_dates = [start_dates[0] - timedelta(days=1)] + end_dates
                sorted_dates = map(lambda x: datetime.strftime(x, "%d-%b-%y"), sorted_dates)
                week_list = map(lambda x: " to ".join(map(lambda date: datetime.strftime(date, "%d-%b-%Y"), x)), week_list)
                weekly_status = dict(map(lambda x: (x, self.calculate_engagement(x, weekly_intent)), week_list))
                if len(set(weekly_status.values())) > 1:  # condition to filter out Unestablished intent topics
                    category_short_mapping = {"R": "Researching (High)", "E":"Engaging (High)", "Q":"Qualifying (High)", "-": "Unestablished"}
                    intent_category = self.intent_category_mapping[topic_name]
                    topic_data = {
                        "Intent_Topic": topic_name,
                        "Weekly_Status": weekly_status,
                        "sorted_dates": sorted_dates,
                        "Response": self.add_response_block(weekly_intent),
                        "Intent_Category": intent_category,
                        "Account_Name": company_dict["SFAccounts_Name"] if company_dict.get("SFAccounts_Name","") else company_dict["company_name"]
                        }
                    topic_data = self.dates_to_week(topic_data)
                    topic_data["Final_Category"] = category_short_mapping.get(topic_data["Weekly_Status"].get("week4","-"),"Unestablished")
                    agent3_intent.setdefault(intent_category,{}).setdefault(topic_name,[]).append(topic_data)
        return agent3_intent

    def calculate_engagement(self, str_date, weekly_intent):
        date_key = datetime.strftime(datetime.strptime(str_date.split(" to ")[1],'%d-%b-%Y'),'%Y-%m-%dT%H:%M:%S')
        score = weekly_intent.get(date_key,0)
        grade = "-"
        if score > 50:
            grade = "R"
        return grade

    def add_response_block(self, weekly_intent):
        response = {}
        category = "Unestablished"
        try:
            latest_date = sorted(weekly_intent, key=lambda x:datetime.strptime(x,'%Y-%m-%dT%H:%M:%S'), reverse=True)[0]
            score = weekly_intent[latest_date]
            if score >= 75:
                category = "Researching (High)"
            elif score > 50:
                category = "Researching (Low)"
            response = self.intent_insights_mapping[category]
        except Exception as e:
            print "Error in add_response_block:\n", traceback.format_exc(), e
        return response

    def dates_to_week(self, data):
        try:
            dates = sum(map(lambda x:x.split(' to '),data["Weekly_Status"].keys()),[])
            min_date = min(map(lambda x:datetime.strptime(x,"%d-%b-%Y"),dates))
            mapping_dict = {}
            initial_date = min_date
            for i in range(1,5):
                end_date = initial_date + timedelta(days=6)
                mapping_dict[datetime.strftime(initial_date,"%d-%b-%Y") + " to " + datetime.strftime(end_date,"%d-%b-%Y")] = "week"+str(i)
                initial_date += timedelta(days=7)
            new_weekly_status = {}
            for date, value in data["Weekly_Status"].items():
                key = mapping_dict[date] if mapping_dict.get(date) else date
                new_weekly_status[key] = value
            data["Weekly_Status"] = new_weekly_status
        except Exception as e:
            print "Error in dates_to_week:\n", traceback.format_exc(), e
        return data

if __name__ == '__main__':
    obj = Agent3Intent()
