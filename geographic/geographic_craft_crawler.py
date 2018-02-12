import json
from time import sleep, time
from datetime import datetime, timedelta
from collections import Counter
import re
import gearman
import requests
from pymongo import MongoClient
from incf.countryutils.datatypes import Country
import pycountry
from nltk import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer

class CraftLocation(object):
    """
    Fetches craft Ids| Fetches company location data| Calls Accumulator
    """
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
            
        with open("./web/craft_config.json") as filename:
            self.craft_config = json.load(filename)
        self.client = MongoClient()
        self.db = self.client.tata_company_data
        self.headers = {
            'accept': 'application/json',
            'accept-encoding': 'gzip, deflate, br',
            'accept-language': 'en-US,en;q=0.9',
            'connection': 'keep-alive',
            'content-type': 'application/json',
            'authority': 'craft.co',
            'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/63.0.3239.132 Safari/537.36'
        }
        self.session = requests.Session()
        self.lemma = WordNetLemmatizer()
        self.stop_list = []
        self.SEARCH_URL = 'https://craft.co/frontend/api/search_companies/list?q={}&tags=&cities=&countries=&investors=&companies=apple&locationType=&order=&page=0&companyList=&jobCategories=&locations=&company=&bsizes=&egrowthes=&tcompanies=&fundings=&lastFundings=&revenues=&marketCaps=&layout=&type=companies'
        self.UNIVERSAL_SEARCH_URL = 'https://craft.co/frontend/api/universal-search?q={}'
        with open("./geographic/stop_list2", "r") as stoplistFile:
            for word in stoplistFile.readlines():
                self.stop_list.append(word.strip())
                
        with open("./common/worker_name.config", "r") as worker_names:
            self.worker_names = json.load(worker_names)

        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["geographic_craft"]), self.run)
        # self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(data_dic), background= True)
        
    def create_store(self):
        default_dict = {
            'craft_id': '',
            'site_link': {
                'craft': ''
            }
        }
    
        return default_dict
    
    def checkSessionValidty(self):
        if self.craft_config["craft_session_create_time"] > int(datetime.now().strftime("%s")):
            session = self.session
        else:
            self.session = requests.Session()
            session = self.session
            self.craft_config["craft_session_create_time"] = int((datetime.now()+timedelta(minutes=30)).strftime("%s"))
            if isinstance(self.craft_config, dict):
                print "writing new timestamp"
                with open("./web/craft_config.json", "w") as filename:
                    filename.write(json.dumps(self.craft_config))
        return session
    
    def get_search_json(self, session, query):
        session.headers.update(self.headers)
        req = session.get(query)
        print req.status_code
        info_dict = req.json()
        return info_dict
    
    def fetchCompanyLocations(self, session, craft_id):
        """
        Inputs:
            Expects: craftID
        Outputs:
            Location details of the company
        
        """
        #Call to Craft Service
        url_to_hit = "https://craft.co/frontend/api/companies/{}/locations".format(craft_id)
        responseData = self.get_search_json(session, url_to_hit)
        return self.generateFinalResult(responseData, url_to_hit)
    
    def getCountryCont(self, formatted_country_name):
        
        try:
            if "Ivoire" in formatted_country_name:
                formatted_country_name = formatted_country_name.split()
                formatted_country_name[1] = "d'Ivoire"
                formatted_country_name = " ".join(formatted_country_name)
            elif "Macedonia" in formatted_country_name:
                formatted_country_name = "Macedonia, Republic of"
            elif "Moldova" in formatted_country_name:
                formatted_country_name = "Moldova, Republic of"
            elif "Korea" in formatted_country_name:
                formatted_country_name = "Korea, Republic of"
            temp_country_obj = Country(pycountry.countries.get(name=formatted_country_name).alpha_2)
            country_code = temp_country_obj.alpha2
            continent_name = temp_country_obj.continent.name
            print "Found country continent in second pass for", formatted_country_name 
        except Exception as e:
            print "Still cannot get the country-continent in second pass", e
            continent_name = "other"
            country_code = "XX"
        return continent_name, country_code
        
    
    def generateFinalResult(self, craftContent, url_to_hit):
        CityWiseCount = []
        StateWiseCount = []
        CountryWiseCount = []
        CountryCodeWiseCount = {}
        # dataDump = []
        complete_results = {}
        address_details = {}
        continent_wise_company_data = {"Asia":[], "Africa":[], "Antarctica":[], "Oceania":[], "Europe":[], "North America":[], "South America":[], "other":[]}
        totalOfficeCount = len(craftContent)
        for eachLocation in craftContent:
            temp_city = (eachLocation.get("city", "other").replace(".", "") if eachLocation.get("city", "other") else "other").lower()
            temp_country = (eachLocation.get("country", "other").replace(".", "") if eachLocation.get("country", "other") else "other").lower()
            CityWiseCount.append(temp_city)
            StateWiseCount.append((eachLocation.get("state", "other").replace(".", "") if eachLocation.get("state", "other") else "other").lower())
            CountryWiseCount.append(temp_country)
            
            if temp_country in complete_results:
                temp_dict = complete_results[temp_country]
            else:
                temp_dict = {"country":temp_country, "city_list":[], "city_details":[]}
            
            temp_dict["city_list"].append((eachLocation.get("city", "other").replace(".", "") if eachLocation.get("city", "other") else "other").lower())
            temp_dict["city_details"].append({
                "city_name":eachLocation.get("city", "other"),
                "full_address":eachLocation.get("full_address", "unavailable"),
                "zip_code":eachLocation.get("zip_code", "unavailable"),
                "state":eachLocation.get("state", "unavailable")
                })
            complete_results[temp_country] = temp_dict
            if temp_country not in address_details:
                address_details[temp_country] = {}
            
            if temp_city in address_details[temp_country]:
                address_details[temp_country][temp_city].append(eachLocation.get("full_address", ""))
            else:
                address_details[temp_country][temp_city] = []
                address_details[temp_country][temp_city].append(eachLocation.get("full_address", ""))
            # dataDump.append(eachLocation)
        # print dict(Counter(StateWiseCount))
        
        CityWiseCount = dict(Counter(CityWiseCount))
        StateWiseCount = dict(Counter(StateWiseCount))
        CountryWiseCount = dict(Counter(CountryWiseCount))
        if CityWiseCount.get("", ""):
            CityWiseCount["other"] = CityWiseCount.get("other", 0) + CityWiseCount[""]
            del CityWiseCount[""]
        if StateWiseCount.get("", ""):
            StateWiseCount["other"] = StateWiseCount.get("other", 0) + StateWiseCount[""]
            del StateWiseCount[""]
        if CountryWiseCount.get("", ""):
            CountryWiseCount["other"] = CountryWiseCount.get("other", 0) + CountryWiseCount[""]
            del CountryWiseCount[""]        
        
        for i, (key, value) in enumerate(complete_results.iteritems()):
            # import pdb; pdb.set_trace();
            try:
                #Find continent
                formatted_country_name = value["country"]
                formatted_country_name = formatted_country_name.replace("(", "") 
                formatted_country_name = formatted_country_name.replace(")", "")
                # formatted_country_name = " ".join([x.title() if x not in ["and", "of", "the", "d"] else x for x in word_tokenize(formatted_country_name)])
                formatted_country_name = " ".join([x.title() if x not in ["and", "of", "the", "d"] else x for x in formatted_country_name.split()])
                # print formatted_country_name, "#"*10, value["country"], "#"*10, value["country"].split()
                temp_country_obj = Country(pycountry.countries.get(name=formatted_country_name).alpha_2)
                country_code = temp_country_obj.alpha2
                continent_name = temp_country_obj.continent.name
                
                #Store Country Count based on country Code
                CountryCodeWiseCount[country_code] = CountryWiseCount[value["country"]]
            except Exception as e:
                print "Error in getting continent", e, "going for second pass"
                # self.telegramAlert(e)                
                continent_name, country_code = self.getCountryCont(formatted_country_name)
                # country_code = "XX"
            
            total_office_count = len(value["city_list"])
            city_wise_count = dict(Counter(value["city_list"]))
            city_set = list(set(value["city_list"]))
            value.update({"city_set":city_set, "city_wise_count":city_wise_count, "total_office_count":total_office_count})
            continent_wise_company_data[continent_name].append({key:value, "country_details":country_code+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(time())+"_craft"+str(i)})
        
        continent_wise_company_data["Australia Oceania"] = continent_wise_company_data.pop("Oceania")
        
        # for eachCountKey, eachCountValue in CountryCodeWiseCount.iteritems():
        #     CountryCode = eachCountKey
        #     CountryCodeWiseCount[CountryCode] = eachCountValue
        finaldict = {"CityWiseCount":CityWiseCount, "StateWiseCount":StateWiseCount,  "CountryWiseCount":CountryWiseCount,  "source_link":[url_to_hit], "total_offices":totalOfficeCount, "complete_results":continent_wise_company_data, "CountryCodeWiseCount":CountryCodeWiseCount, "address_details": address_details}
        
        # print json.dumps(complete_results)
        # print dict(Counter(StateWiseCount))
        # print json.dumps(finaldict)
        return finaldict
        #self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(data_dic), background= True)
    
    # Old function
    # def process_craft_json(self, session, company):
    #     SEARCH_URL = 'https://craft.co/frontend/api/universal-search?q='
    #     info_dict = self.get_search_json(session, SEARCH_URL + company.strip())
    #     info_dict = [i for i in info_dict if 'company_type' in i['payload'].keys()]
    #     info_dict = [
    #                     i for i in info_dict
    #                     if
    #                     re.match(company.strip(), i['name'].lower())
    #                 ]
    # 
    #     company_store = {}
    #     company_store['company_name'] = company.strip().lower()
    #     company_store['company_data_list'] = []
    # 
    #     for i in info_dict:
    #         store = self.create_store()
    # 
    #         site_link = i['payload']['url'][1:]
    #         store['site_link']['craft'] = site_link if site_link else None
    # 
    #         image_url = info_dict[0]['payload']['image_url']
    #         craft_id = image_url.split('/')[-2]
    #         store['craft_id'] = craft_id if craft_id.isdigit else None
    #         company_store['company_data_list'].append(store)
    # 
    #     return company_store
       
    def company_name_norm(self, company_name):
        company_name = re.sub('\(.*?\)', '', company_name)
        company_name = company_name.replace('-', ' ')
        # company_name = [''.join([char for char in word if char.isalpha()]).lower()
                        # for word in word_tokenize(company_name)]
        company_name = [''.join([char for char in word if char.isalpha()]).lower()
                        for word in company_name.split()]
        company_name = [self.lemma.lemmatize(word) for word in company_name]
        company_name = [word.lower() for word in company_name if word.lower() not in self.stop_list]
        company_name = ' '.join(company_name)
        return str(company_name.encode('utf-8'))
    
    def process_craft_json(self, session, company):
        company_store = {}
        company_store['company_name'] = company.strip().lower()
        company_store['company_data_list'] = []
    
        info_dict = self.get_search_json(session, self.SEARCH_URL.format(company.strip()))
        info_dict = [i for i in info_dict['items'] if 'company_type' in i.keys()]
        items = [
                        i for i in info_dict
                        if
                        re.match(company.strip().lower(), i['name'].lower())
                    ]
        if not items:
            # Second Pass -- using stop-word list
            if self.stop_list:
                print 'Second search for company ', company, ':....'
                company_norm = self.company_name_norm(company)
                items = [i for i in info_dict if re.match(company_norm.strip().lower(),  self.company_name_norm(i['name'].lower()))]
    
            if not items:
                # Third pass -- using universal search
                print 'Third search for company ', company_norm, ':....'
                string = ''
                for char in company_norm:
                    string = string + char
                    u_info_dict = self.get_search_json(session, self.UNIVERSAL_SEARCH_URL.format(string))
                    sleep(1)
                    if not u_info_dict:
                        break
                    temp = u_info_dict
    
                u_info_dict = temp
    
                if u_info_dict:
                    items = []
                    cmp_split = company_norm.strip().lower().split()
                    for i in u_info_dict:
                        truth_table = [
                         word in self.company_name_norm(i['name'].lower()).split()
                         for word in cmp_split
                         ]
                        print truth_table
    
                        prob = truth_table.count(True) / float(len(truth_table))
                        print 'probability : ', prob
                        if prob >= 0.5:
                            items.append(i)
    
                    for item in items:
                        store = self.create_store()
                        site_link = item['payload']['url'][1:]
                        store['site_link']['craft'] = site_link if site_link else None
    
                        image_url = item['payload']['image_url']
                        craft_id = image_url.split('/')[-2]
                        store['craft_id'] = craft_id if craft_id.isdigit else None
                        company_store['company_data_list'].append(store)
                        print store
    
                    if items:
                        return company_store
        if items:
            for item in items:
                store = self.create_store()
    
                store['site_link']['craft'] = item['slug']
    
                store['craft_id'] = item['id']
                company_store['company_data_list'].append(store)
    
            return company_store
        else:
            print company.title(), 'not found!', '='*70
            return None
    
    def run(self, gearman_work, gearman_job):
        """
        Main Fucntion to control process flow.
        Fetches the CraftID using process_craft_json
        Fetches the Company Spread using fetchCompanyLocations
        """
        # import pdb; pdb.set_trace()
        # print json.loads(gearman_job.data)
        data_dic = json.loads(gearman_job.data)
        unique_id = data_dic["unique_id"]
        company_dict = data_dic["company_data"]
        data = { "source_link" : [], "country_list": []}
        country_list = []
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            stripped_name = company_dict[0]["stripped_name"]

        session = self.checkSessionValidty()
        company_store = self.process_craft_json(session, stripped_name)
        # print company_store
        # print company_store['company_data_list'][0]["craft_id"], company_store.get('company_data_list', [{}])[0].get("craft_id", "")
        final_result_dict = {}
        if company_store['company_data_list']:
            if company_store['company_data_list'][0]["craft_id"]:
                final_response = self.fetchCompanyLocations(session, company_store['company_data_list'][0]["craft_id"])
                
                if final_response:
                    for eachContinent, ContinetList in final_response["complete_results"].iteritems():
                        for eachCountry in ContinetList:
                            country_list.append(eachCountry.get("country_details", "").split("@#@")[0])
                #updating the final result with necessary keys
                final_result_dict.update({"company_data":data_dic["company_data"],"channel":data_dic["channel"],"platform_redis_data":data_dic["platform_redis_data"], "stored_data":data_dic["stored_data"], "unique_id":unique_id, "country_list":country_list, "timestamp":data_dic["timestamp"], "ppt_found":data_dic["ppt_found"], "socket_id":data_dic["socket_id"], "crawler_name":"craft", "crawler_type":"geographic", "fresh_data": True})
                final_result_dict.update({"data":{"country_list":country_list, "source_link":final_response["source_link"], "complete_craft_data":final_response}})
                # print json.dumps(final_result_dict)
                self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(final_result_dict), background= True)
            else:
                print "unable to find any data on Craft.co"
        else:
            print "unable to find any data on Craft.co"
        
        return json.dumps({})
    
    def run2(self, comapny):
        """
        This function has same functionality as Run
        function but for testing in foreground
        """

        session = self.checkSessionValidty()
        company_store = self.process_craft_json(session, comapny)
        # print company_store
        # print company_store['company_data_list'][0]["craft_id"], company_store.get('company_data_list', [{}])[0].get("craft_id", "")
        if company_store['company_data_list']:
            if company_store['company_data_list'][0]["craft_id"]:
                final_result_json = self.fetchCompanyLocations(session, company_store['company_data_list'][0]["craft_id"])    #self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), final_result_json, background= True)
            else:
                print "unable to find any data on Craft.co in [0][craft_id]", comapny
        else:
            print "unable to find any data on Craft.co in company_data_list", comapny
        
        return json.dumps({})


if __name__ == '__main__':
    print "Waiting for request..."
    CL = CraftLocation()
    # CL.run2("microsoft")
    CL.gm_worker.work()
    #For Test
    # with open("geographic/NameOfCompaniesForLocation.txt", "r") as f:
    #     for i, eachLine in enumerate(f):
    #         print "iteration number", i
    #         eachLine = eachLine.replace("\n", "")
    #         CL.run2(eachLine.lower())
    #         sleep(randint(3, 5))
        
    
    
    
    
    