import re
import json
import gearman
import requests
import pycountry
import traceback
from copy import deepcopy
from helper.cleaner import Cleaner
from nltk.stem.wordnet import WordNetLemmatizer
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class CraftSearch():

    def __init__(self):
        with open("web/config.json") as filename:
	    self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
        with open('helper/sysnonyms.json') as f:
            synonyms = json.load(f)
            self.stop_list = [i for sublist in synonyms.values() for i in sublist]
        with open("common/craft_stoplist.json") as f:
            craft_stoplist = json.load(f)
            self.stop_list.extend(craft_stoplist)
        self.lemma = WordNetLemmatizer()
        self.cln_obj = Cleaner()
        self.stop_list = {self.lemma.lemmatize(word) for word in self.stop_list}
        self.UNIVERSAL_SEARCH_URL = 'https://craft.co/frontend/api/universal-search?q={}'
        self.SEARCH_URL = 'https://craft.co/frontend/api/search_companies/list?q={}&tags=&cities=&countries=&investors=&companies=apple&locationType=&order=&page=0&companyList=&jobCategories=&locations=&company=&bsizes=&egrowthes=&tcompanies=&fundings=&lastFundings=&revenues=&marketCaps=&layout=&type=companies'
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["craft_login"]), self.process_craft_json)
        self.telegram_alarm = TelegramAlarm()

	def telegramAlert(self,error):
		error_dict = {"worker_name" : str(self.config["discover_login"]), "error_desc" : str(error)}
		if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

    def get_search_json(self,session, query):
        info_dict = {}
        headers = {
            'accept': 'application/json',
            'accept-encoding': 'gzip, deflate, br',
            'accept-language': 'en-US,en;q=0.9',
            'connection': 'keep-alive',
            'content-type': 'application/json',
            'authority': 'craft.co',
            'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/63.0.3239.132 Safari/537.36'
        }

        session.headers.update(headers)
        req = session.get(query, timeout=10)
        if "json" in dir(req) and req.status_code == 200:
            info_dict = req.json()
        return info_dict

    def company_name_norm(self,company_name):
        try:
            company_name = re.sub('\(.*?\)', '', company_name)
            company_name = company_name.replace('-', ' ')
            company_name = [''.join([char for char in word if char.isalpha()]).lower()
                            for word in company_name.split()]
            company_name = [self.lemma.lemmatize(word) for word in company_name]
            company_name = [word.lower() for word in company_name if word.lower() not in self.stop_list]
            company_name = ' '.join(company_name)
            company_name = str(company_name.encode('utf-8'))
        except Exception as e:
            print "Error in company_name_norm",e
        return company_name


    def process_craft_json(self, gjob,gdata):
        data = json.loads(gdata.data)
        search_list = deepcopy(data["results"])
        company_name_list = data["company_name"]
        print "\ncompany_list: ", company_name_list
        session = requests.Session()
        try:
            if not search_list:
                for company in company_name_list:
                    intermediate_results = []
                    company_norm = self.company_name_norm(company)
                    info_dict = self.get_search_json(session, self.SEARCH_URL.format(company.strip()))
                    info_dict = [i for i in info_dict.get('items',[]) if 'company_type' in i.keys()]
                    items = [i for i in info_dict if re.match(company.strip().lower(), i['name'].lower())]
                    if not items:
                        items = [
                                    i for i in info_dict
                                    if
                                    re.match(
                                        company_norm.strip().lower(),
                                        self.company_name_norm(i['name'].lower())
                                    )
                                 ]
                    if not items:
                        intermediate_results.extend(self.secondSearch(session,company))
                    else:
                        for item in items:
                            comp_info = deepcopy(self.empty_comp_dict)
                            comp_info["search_term"] = company
                            comp_info["company_name"] = item["name"].strip().lower()
                            comp_info["stripped_name"] = self.cln_obj.synonymsMatch(comp_info["company_name"],True)
                            hq_info = item.get("hq","").split(",")
                            if len(hq_info) == 2:
                                country_code = str(hq_info[1].strip().upper())
                                try:
                                    country_info = pycountry.countries.get(alpha_2=country_code)
                                    comp_info["country"] = str(country_info.name).lower().strip()
                                    comp_info["stripped_country"] = country_code
                                    # comp_info["city"] = str(hq_info[0].strip().lower())
                                except Exception as e:
                                    print "Country code not valid",e
                            craft_link = {
                                "slug":item.get('slug',''),
                                "craft_id":str(item.get('id',''))
                                }
                            if filter(None,craft_link.values()):
                                comp_info['site_link'].update({"craft":craft_link})
                                intermediate_results.append(comp_info)
                    search_list.extend(intermediate_results)

                #TO GET DISTINCT SORTED RESULTS
                search_list = {i["site_link"]["craft"]["slug"]:i for i in search_list}.values()
                search_list = sorted(search_list, key=lambda x: (len(x['company_name']),x["company_name"]))
                print "printing first 10 search results..."
                print json.dumps(map(lambda x:x["company_name"],search_list)[:10], indent=4)
        except Exception, e:
            print '\n Error in crawling the company name search', traceback.format_exc()
            self.telegramAlert(e)
        data["search_resources"]["craft"] = search_list
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})

    def secondSearch(self, session,company_name):
        second_search_results = []
        company_norm = self.company_name_norm(company_name)
        print 'second search for company ', company_norm, ':....'
        string = ''
        try:
            for char in company_norm:
                string = string + char
                u_info_dict = self.get_search_json(session, self.UNIVERSAL_SEARCH_URL.format(string))
                if not u_info_dict:
                    break
                temp = u_info_dict

            u_info_dict = temp

            if u_info_dict:
                items = []
                cmp_split = company_norm.strip().lower().split()
                for i in u_info_dict:
                    truth_table = [word in self.company_name_norm(i['name'].lower()).split() for word in cmp_split]
                    prob = truth_table.count(True) / float(len(truth_table))
                    print 'probability : ', prob
                    if prob >= 0.5:
                        items.append(i)

                for item in items:
                    comp_info = deepcopy(self.empty_comp_dict)
                    comp_info["search_term"] = company_name
                    comp_info["company_name"] = item["name"].strip().lower()
                    comp_info["stripped_name"] = self.cln_obj.synonymsMatch(comp_info["company_name"],True)
                    slug = item['payload'].get('url','').lstrip('/')
                    image_url = item['payload']['image_url']
                    craft_id = image_url.split('/')[-2]
                    craft_id = craft_id if craft_id.isdigit else None
                    craft_link = {"slug":slug,"craft_id":craft_id}
                    if filter(None,craft_link.values()):
                        comp_info['site_link'].update({"craft":craft_link})
                        second_search_results.append(comp_info)
        except Exception as e:
            print "Error in secondSearch",e
        return second_search_results


if __name__ == '__main__':
    CraftSearch().gm_worker.work()
    # CraftSearch().process_craft_json(raw_input("company_name: "))
