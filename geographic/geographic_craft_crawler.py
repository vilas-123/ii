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
import traceback
from nltk.stem.wordnet import WordNetLemmatizer
from unidecode import unidecode

class CraftLocation(object):
    """
    Fetches craft Ids| Fetches company location data| Calls Accumulator
    """
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./web/craft_config.json") as filename: self.craft_config = json.load(filename)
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

        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_geographic_craft", self.main)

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
        try:
            info_dict = {}
            session.headers.update(self.headers)
            req = session.get(query)
            info_dict = req.json()
        except Exception as e:
            print traceback.format_exc()
        return info_dict

    def fetchCompanyLocations(self, session, craft_id):
        """
        Inputs:
            Expects: craftID
        Outputs:
            Location details of the company

        """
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
            # print "Found country continent in second pass for", formatted_country_name
        except Exception as e:
            print "Still cannot get the country-continent in second pass", e
            continent_name = "other"
            country_code = "XX"
        return continent_name, country_code
    
    def unidecodeCheck(self,data):
        if isinstance(data,unicode): data = unidecode(data)
        return data
    
    def generateFinalResult(self, craftContent, url_to_hit):
        CityWiseCount = []
        StateWiseCount = []
        CountryWiseCount = []
        CountryCodeWiseCount = {}
        complete_results = {}
        address_details = {}
        countryWiseCityCount = {}
        continent_wise_company_data = {"Asia":[], "Africa":[], "Antarctica":[], "Oceania":[], "Europe":[], "North America":[], "South America":[], "other":[]}
        totalOfficeCount = len(craftContent)
        
        for eachLocation in craftContent:
            
            temp_city = self.unidecodeCheck(eachLocation.get("city", "other").replace(".", "")).lower()
            temp_country = self.unidecodeCheck(eachLocation.get("country", "other").replace(".", "")).lower()
            state = self.unidecodeCheck(eachLocation.get("state", "unavailable")).lower()
            address = self.unidecodeCheck(eachLocation.get("address", "unavailable"))
            
            CityWiseCount.append(temp_city)
            StateWiseCount.append(state)
            CountryWiseCount.append(temp_country)

            if temp_country in complete_results : temp_dict = complete_results[temp_country]
            else : temp_dict = {"country":temp_country, "city_list":[], "city_details":[]}

            temp_dict["city_list"].append(temp_city)
            temp_dict["countryCode"] = eachLocation.get("countryCode","")
            temp_dict["city_details"].append({
                "city_name":temp_city,
                "full_address":address,
                "zip_code":eachLocation.get("zip_code", "unavailable"),
                "state":state
                })
            complete_results[temp_country] = temp_dict
            
            country_code = eachLocation.get("countryCode","")
            if country_code not in address_details : address_details[country_code] = {}
            if temp_city in address_details[country_code]:
                address_details[country_code][temp_city].append(address)
            else:
                address_details[country_code][temp_city] = []
                address_details[country_code][temp_city].append(address)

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
            country_code = value.get('countryCode')
            pycountry_country_details = ''
            if len(country_code)== 2 : pycountry_country_details = pycountry.countries.get(alpha_2 = country_code)
            elif len(country_code)== 3 : pycountry_country_details = pycountry.countries.get(alpha_3 = country_code)
            else :
                try:
                    pycountry_country_details = pycountry.countries.get(official_name = key)
                except OfficialNameException as one:
                    pycountry_country_details = pycountry.countries.get(name = key)
                except NameException as ne:
                    print "Error in getting continent name", e                      
            if pycountry_country_details :               
                country_code = pycountry_country_details.alpha_2
                continent_name = Country(pycountry_country_details.alpha_2).continent.name
                CountryCodeWiseCount[country_code] = CountryWiseCount[value.get("country",'')]
            else : continent_name = 'unavailable'; country_code = 'XX'
            
            # if country_code : countryWiseCityCount[country_code] = address_details[value["country"]].keys()
            if country_code : countryWiseCityCount[country_code] = address_details[country_code].keys()           
            total_office_count = len(value["city_list"])
            city_wise_count = dict(Counter(value["city_list"]))
            city_set = list(set(value["city_list"]))
            value.update({"city_set":city_set, "city_wise_count":city_wise_count, "total_office_count":total_office_count})
            continent_wise_company_data[continent_name].append({key:value, "country_details":country_code+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(time())+"_craft"+str(i)})

        continent_wise_company_data["Australia Oceania"] = continent_wise_company_data.pop("Oceania")

        finaldict = {"countryWiseCityCount":countryWiseCityCount,"CityWiseCount":CityWiseCount, "StateWiseCount":StateWiseCount,  "CountryWiseCount":CountryWiseCount,  "source_link":[url_to_hit], "total_offices":totalOfficeCount, "complete_results":continent_wise_company_data, "CountryCodeWiseCount":CountryCodeWiseCount, "address_details": address_details}
        return finaldict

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

    def main(self, gearman_work, gearman_job):
        """
        Main Fucntion to control process flow.
        Fetches the Company Spread using fetchCompanyLocations
        """
        print ":::-----------CALL RECIVED------------::::"
        data_dic = json.loads(gearman_job.data)        
        data_dic["module_data"] = { "source_link" : [], "country_list": [], "location_info":{}}
        data_dic["crawler_type"] = "geographic"
        data_dic["crawler_name"] = "craft"
        data_dic["fresh_data"] = False
        try :
            country_list = []
            craft_crawler_response = self.gm_client.submit_job('craft_crawler', json.dumps(data_dic))       
            craft_crawler_data = json.loads(craft_crawler_response.result)
            if craft_crawler_data:
                locations = craft_crawler_data.get('craft_data',{}).get('locations',[])
                if locations :
                    final_response = self.generateFinalResult(craft_crawler_data['craft_data']['locationsWithCityCountryAddress'], craft_crawler_data.get('source_link',''))
                    if final_response:
                        for eachContinent, ContinetList in final_response["complete_results"].iteritems():
                            for eachCountry in ContinetList:
                                country_list.append(eachCountry.get("country_details", "").split("@#@")[0])
                    data_dic.update({"fresh_data": True, "module_data":{"country_list":country_list, "source_link":craft_crawler_data.get('source_link',[]), "location_info":final_response}})
        
        except Exception as e:
            print "Error:\n", traceback.format_exc(),e

        # print json.dumps(data_dic["module_data"]['country_list'],indent=4)
        self.gm_client.submit_job("tata_geographic_accumulator", json.dumps(data_dic), background= True)
        print ":::-----DATA SENT TO ACCUMULATOR------::::"
        return json.dumps({})


if __name__ == '__main__':
    print "Waiting for request..."
    CL = CraftLocation()
    CL.gm_worker.work()
