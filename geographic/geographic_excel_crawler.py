import gearman
import json
import traceback
import os
from geographic.common import getCountryDetails
from pymongo import MongoClient

class GeographicExcelCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_geographic_excel", self.main )
        if self.config["mongo_security_flag"]: self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else: self.client = MongoClient()
        self.sfaccounts_mongo_collection = self.client.tata_sfdc_data.SFAccounts
        
    def getCompaniesJSON(self):
        companies_list_data = []
        companies_dict = {}
        try:
            if "companies_list.json" in os.listdir("./"):
                with open("companies_list.json", "r") as comp:
                    companies_list_data = json.load(comp)

            for company in companies_list_data:
                # companies_dict[company["account_name"]] = company
                companies_dict[company["account_id"]] = company
        except:
            print "Exception in getCompaniesJSON: ", traceback.format_exc()
        return companies_dict

    def getFromHeadoffice(self,address_list):
        try:
            for each in address_list:
                each[1] = each[1].strip()
                if len(each[1])>3 : each[1] = each[1].title()
                if each[1] : each[1] = getCountryDetails(each[1]).get('country_code','')
            
            if len(address_list)>0:
                for i in range(0,len(address_list)-1):
                    if address_list[i]:
                        for j in range(1,len(address_list)):
                            if i != j and address_list[j] and  address_list[i][1] == address_list[j][1]:
                                duplicate_flag = False
                                if address_list[i][0].startswith(address_list[j][0]) or address_list[i][0].endswith(address_list[j][0]) : duplicate_flag = True
                                if not duplicate_flag and (address_list[j][0].startswith(address_list[i][0]) or address_list[j][0].endswith(address_list[i][1])): duplicate_flag = True
                                if duplicate_flag:
                                    if len(address_list[i][0]) >= len(address_list[j][0]): address_list[j]=[]
                                    else :  address_list[i]=[]
        except Exception:
            pass
        
        return [each for each in address_list if each]
    
    def main(self, gjob, gdata):
        print ":::-----------CALL RECIVED------------::::",
        excel_countries,countryWiseCityCount,CountryCodeWiseCount = [],{},{}
        companies_dict = self.getCompaniesJSON()
        data_dic = json.loads(gdata.data)
        data_dic.update({"module_data": { "source_link" : [], "country_list": []},"crawler_type":"geographic","crawler_name":"excel","fresh_data":True,"source_link": []})
        company_dict = data_dic["company_data"]
        unique_id = data_dic["unique_id"]
        crawl_status = data_dic[unique_id].get("excel_crawl_status", True)
        query = data_dic.get('query','').strip().lower()
        print company_dict[0]["company_name"]
        # if company_dict:
        #     company_name = company_dict[0]["company_name"]
        #     company_id = company_dict[0]["id"]
        #     stripped_name = company_dict[0]["stripped_name"]
        # else : company_name, company_id, stripped_name= "","",""
        
        SFAccounts_Id = company_dict[0].get('SFAccounts_Id','') if company_dict else ""
        # SFAccounts_Id = '00120000014C0w5AAC'
        if SFAccounts_Id : SFAccounts_Id = self.sfaccounts_mongo_collection.find_one({"Id": SFAccounts_Id},{"Account_ID__c": 1,'_id':0})
        if SFAccounts_Id : SFAccounts_Id = SFAccounts_Id.get('Account_ID__c','') if SFAccounts_Id else ""
          
        try:
            # tmp_company_name = ''
            # if company_name.lower() in companies_dict: tmp_company_name = company_name
            # if not tmp_company_name and stripped_name.lower() in companies_dict : tmp_company_name = stripped_name
            # if not tmp_company_name and query in companies_dict  :tmp_company_name = query
            # 
            # if tmp_company_name :
            #     excel_company_dict = companies_dict[tmp_company_name]
            #    # if isinstance(company_dict, list ) and company_dict: company_dict = company_dict[0]
            
            if SFAccounts_Id and SFAccounts_Id in companies_dict:
                print 'searching',SFAccounts_Id,'in excel'
                excel_company_dict = companies_dict[SFAccounts_Id]
                presence_keys = [each.encode('utf-8') for each in excel_company_dict.keys() if each.startswith("presence_in_")]                
                for presence in presence_keys:
                    if len(presence.split('presence_in_')) == 2 and not presence.split('presence_in_')[1].startswith("number_of_") and excel_company_dict[presence] in ["Yes"]:
                        country = presence.split('presence_in_')[1].replace('_',' ')
                        country_code = getCountryDetails(country.title()).get('country_code','')
                        if country_code and country_code not in excel_countries:
                            excel_countries.append(country_code)
                            countryWiseCityCount[country_code] = []
                        
             
                address_list = []
            
                if excel_company_dict and (excel_company_dict.get('hq_city','') or  excel_company_dict.get('hq_country','')) : address_list.append([excel_company_dict.get('hq_city',''),excel_company_dict.get('hq_country','')])
                if excel_company_dict and (excel_company_dict.get('ho_city','') or  excel_company_dict.get('ho_country','')) : address_list.append([excel_company_dict.get('ho_city',''),excel_company_dict.get('ho_country','')])
                address_list = self.getFromHeadoffice(address_list)
                if address_list:
                    for each in address_list:
                        excel_countries.append(each[1])
                        if each[1] not in countryWiseCityCount : countryWiseCityCount[each[1]] = []
                        if each[0] not in countryWiseCityCount[each[1]]: countryWiseCityCount[each[1]].append(each[0])       
            else : print "not found in excel"
        except:
            print traceback.format_exc()
        
        data_dic["module_data"]["country_list"] = excel_countries
        data_dic["module_data"]["location_info"] = {"CountryCodeWiseCount": CountryCodeWiseCount,"countryWiseCityCount" : countryWiseCityCount}
        if excel_countries : data_dic["module_data"]["source_link"] = ["excel"]
        
        # print json.dumps(data_dic["module_data"]['country_list'],indent=4)
        self.gm_client.submit_job("tata_geographic_accumulator", json.dumps(data_dic), background= True)
        print ":::-----DATA SENT TO ACCUMULATOR------::::"
        return json.dumps({})

if __name__ == '__main__':
    print "waiting for request:\n"
    gobj = GeographicExcelCrawler()
    gobj.gm_worker.work()