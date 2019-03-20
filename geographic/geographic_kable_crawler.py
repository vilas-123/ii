import os
import gearman
import json 
from common.network_IO_requests import Helper
from geographic.common import getCountryDetails
import traceback

class GeographicKableCrawler(Helper):
    def __init__(self):
        super(GeographicKableCrawler,self).__init__()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_kable"]), self.main )
        self.country_syn = self.getCountrySyn()
     
    def getCountrySyn(self,):
        country_syn={}
        try:
            mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getCountryCityRegion",
                "search_key":"country_code_name_mapped",
                "country_code":""}),background = False).result)
            if mongo_status:
                country_syn = mongo_status.get('country_code_name_mapped',{})
                country_syn = {str(name):code for code,name in country_syn.iteritems()}
        except Exception as e:
            print "Error: country_syn",traceback.format_exc()
        return country_syn
    
    def format_data(self,data_list,countryWiseCityCount,address_details):
        for each in data_list:
            try:
                city,country,country_code = '','',''              
                if 'City' in each and each.get('City',''): city = each.get('City','').strip().lower() 
                if 'Country' in each and each.get('Country',''): country = each.get('Country','').strip().title()
                if country : country_code = self.country_syn.get(country.lower())
                if country_code : country_code = country_code.split('|')[0]
                # if country : country_code = getCountryDetails(country).get('country_code')
                if country_code :                
                    address = [each.get(key,'').strip() for key in ["AddressLine1", "AddressLine2", "AddressLine3","City","State","Country","ZipCode"] if each.get(key,'')]
                    if address and city and country :
                        address = ', '.join(address)
                        if country_code not in address_details : address_details[country_code] = {}
                        if country_code and city not in address_details[country_code] : address_details[country_code][city] = []
                        # if city == 'mumbai':import pdb;pdb.set_trace()
                        if  country_code and city and address not in address_details[country_code][city] : address_details[country_code][city].append(address)
                        
                    if country_code not in countryWiseCityCount:countryWiseCityCount[country_code]=[]
                    if city and city not in countryWiseCityCount[country_code] : countryWiseCityCount[country_code].append(city)
            except Exception:
                print  traceback.format_exc()
        return countryWiseCityCount,address_details
                
    def getData(self,node_name,company_name,pid) :
        countryWiseCityCount, address_details,source_url  = {},{},''
        data_url = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+ str(node_name)
        _,response_status,kable_data = self.requestHandler("kable",data_url,15,{},False,True)
        try:
            kable_data_json = json.loads(kable_data)
            temp = [{'City':str(kable_data_json.get('City',"")),"Country":str(kable_data_json.get('Country',""))}] if kable_data_json.get('City',"") or  kable_data_json.get('Country',"") else []
            kable_data_json = [kable_data_json.get(each,[]) for each in ['Locations','Subsidiaries'] if kable_data_json.get(each,[])] 
        except ValueError:
            print "NO JSON Found"
            kable_data_json = []
            temp =[]
        if temp : kable_data_json.append(temp)
        for data_list in kable_data_json:
            countryWiseCityCount,address_details = self.format_data(data_list,countryWiseCityCount,address_details)

        if countryWiseCityCount :
            source_url = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q="+company_name+"&n="+pid
        return countryWiseCityCount,address_details,source_url
        
    def main(self, gjob,gdata):
        print ":::-----------CALL RECIVED------------::::",
        results = []
        data_dic = json.loads(gdata.data)
        data_dic["module_data"] = { "source_link" : [], "country_list": [], "location_info":{}}
        data_dic["crawler_type"] = "geographic"
        data_dic["crawler_name"] = "kable"
        data_dic["fresh_data"] = False
        company_dict = data_dic["company_data"]
        kable_source, kable_json = "", {}
        company_json={'kable_url':True}
        countryWiseCityCount,CountryCodeWiseCount,address_details={},{},{}
        try:
            kable_url = str(company_dict[0]["site_link"].get("kable", ""))
            if kable_url :
                countryWiseCityCount,address_details,kable_source = self.getData(kable_url,str(company_dict[0]["company_name"]),str(company_dict[0].get("pid",'')))
            else : print 'No kable_url FOUND'
        except Exception as e:
            print "Exception in extractCountrykable", traceback.format_exc, e
        
        for code,cities in countryWiseCityCount.items():
            if len(cities) > 0 : CountryCodeWiseCount[code] = len(cities)
            data_dic["module_data"]["country_list"].append(code)
            
        data_dic["module_data"]["location_info"]={'countryWiseCityCount': countryWiseCityCount,'CountryCodeWiseCount':CountryCodeWiseCount,'address_details':address_details}
        if kable_source : data_dic["module_data"]["source_link"].append(kable_source)
        # print json.dumps(data_dic["module_data"]['country_list'],indent=4)
        self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(data_dic), background= True)
        print ":::-----DATA SENT TO ACCUMULATOR------::::"
        return json.dumps({})

if __name__ == '__main__':
    print "waiting for request:\n"
    gobj = GeographicKableCrawler()
    gobj.gm_worker.work()