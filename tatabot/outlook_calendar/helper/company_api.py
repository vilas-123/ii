import json
import clearbit
import requests
import traceback
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass

class CompanyAPI():
    
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.full_contact_header = {
            'X-FullContact-APIKey': 'c367d44f1506ecec',
        }
        self.clearbit_header = "sk_aa586c62a15f32987d3cfc04049adc3a"
    
    def pummelFullContact(self,domain):
        company_details = {}
        company_name = city = country = ""
        params = (
            ('domain', domain),
        )
        try:
           company_details =  requests.get('https://api.fullcontact.com/v2/company/lookup.json', headers=self.full_contact_header, params=params, proxies = self.proxy_dict).json()
        except Exception:
            print "Exception while pummeling Full Contact API", traceback.format_exc()
        if "status" in company_details and company_details["status"] == 200:
            company_name = company_details["organization"]["name"] if "organization" in company_details and "name" in company_details["organization"] and company_details["organization"]["name"] else ""
            if "organization" in company_details and "contactInfo" in company_details["organization"] and "addresses" in company_details["organization"]["contactInfo"]:
                city_country = map(lambda contactInfo : (contactInfo["region"]["name"],contactInfo["country"]["name"])  if contactInfo and "region" in contactInfo and "name" in contactInfo["region"] and contactInfo["region"]["name"] and "country" in contactInfo and "name" in contactInfo["country"] and contactInfo["country"]["name"] else (contactInfo["locality"],contactInfo["country"]["name"]) if contactInfo and "locality" in contactInfo  and contactInfo["locality"] and "country" in contactInfo and "name" in contactInfo["country"] and contactInfo["country"]["name"] else ("",""),company_details["organization"]["contactInfo"]["addresses"])
                city_country = filter(lambda pair: pair[1],city_country)
                city,country = city_country[0] if city_country else ("","")
        return company_name,city,country
        
    def pummelClearbit(self,domain):
        company_details = {}
        company_name = city = country = ""
        auths = (self.clearbit_header,'')
        try:
            company_details = requests.get('https://company-stream.clearbit.com/v1/companies/domain/'+domain, auth=auths, proxies = self.proxy_dict).json()
        except Exception:
            print "Exception when pummeling Clearbit API", traceback.format_exc()
        if company_details:
            company_name = company_details["name"] if "name" in company_details and company_details["name"] else ""
            city = company_details["geo"]["city"] if "geo" in company_details and "city" in company_details["geo"] and company_details["geo"]["city"] else ""
            country = company_details["geo"]["country"] if "geo" in company_details and "country" in company_details["geo"] and company_details["geo"]["country"] else ""
        return company_name,city,country

    def companyAPI(self,domain):
        company_name = city = country = ""
        if domain:
            company_name,city,country = self.pummelClearbit(domain)
            # if not company_name:
            #     company_name,city,country =  self.pummelFullContact(domain)
        print "-------Name--------",company_name,"--------City-------",city,"-------Country--------",country
        return company_name,city,country


if __name__ == '__main__':
    while True:
        domain = raw_input(":::----Doamin <<<----:: ")
        print CompanyAPI().companyAPI(domain)