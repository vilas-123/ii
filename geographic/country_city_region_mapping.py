from bs4 import BeautifulSoup
import requests
import json
import pycountry
import unidecode
import re
from pymongo import MongoClient
import os

class CountryCityRegionMapping(object):
    def __init__(self):
        self.wiki_url= 'https://en.wikipedia.org/wiki/List_of_city_name_changes'
        with open("./web/config.json") as filename: self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]

    def countryRegionCityMapping(self):
        country_city_mapped = {}
        country_syn = {}
        folder_path = './geographic/country_city_data/'
        json_files = [pos_json for pos_json in os.listdir(folder_path) if pos_json.endswith('.json')]
        exclude_cities=['media','home','see','center','english','post','holiday','university','august','sales','enterprise','mobile','bath','welcome','republic','hill','mission']
        for file_name in json_files:
            
            try:
                with open(folder_path + file_name ) as outfile:
                    data = json.load(outfile)
                    country_data = data.get('country_data',{})
                    country_code = country_data.get('ISO','')
                    country_code_ISO3 = country_data.get('ISO3','')
                    country_info = self.getCountryDetails(country_code)
                    if not country_info.get('country_code','') :country_info = self.getCountryDetails(country_code_ISO3)
                    if not country_info.get('country_code','') :country_info = self.getCountryDetails(file_name.split('.')[0])
                    if country_info.get('country_code','') : country_code = country_info.get('country_code','')
                    # if file_name == 'Curacao.json': import pdb;pdb.set_trace()
                    if country_code:						
                        country_name = file_name.split('.json')[0].lower()
                        # print country_name,country_info.get('country').lower(),country_data.get('country','').lower()
                        if country_name:		
                            country_syn[country_code +'|'+country_code_ISO3] = country_name
                            for each in data.get('cities',[]):
                                if country_code not in country_city_mapped:country_city_mapped[country_code] = {'cities':[],'all_cities':[]}
                                if len(each['asciiname'])>3 and each['asciiname'].lower() not in exclude_cities:
                                    country_city_mapped[country_code]['cities'].append({'name':each['asciiname'].lower(),'latitude': each['latitude'],'longitude':each['longitude']})
                                    if each['asciiname'].lower() not in country_city_mapped[country_code]['all_cities'] : country_city_mapped[country_code]['all_cities'].append(each['asciiname'].lower())
                    else:
                        print "::::: ::::: Error in getting country details by country names", file_name
            except Exception as e:
                print "Error: ", file_name
        return country_city_mapped,country_syn
    
    def getCountryDetails(self,country_code):
        pycountry_country_details = ''
        try:
            if len(country_code)== 2 :
                pycountry_country_details = pycountry.countries.get(alpha_2 = country_code)	
            elif len(country_code)== 3 :	
                pycountry_country_details = pycountry.countries.get(alpha_3 = country_code)
        except Exception as e:
            pass
        
        if len(country_code) > 3 :
            try:
                pycountry_country_details = pycountry.countries.get(official_name = country_code)
            except Exception as e:
                try:
                    pycountry_country_details = pycountry.countries.get(name = country_code)
                except Exception as f:
                    pass
        
        continent_name = ''; country_name = '';country_official_name = '';country_code=''			
        if pycountry_country_details :               
            country_code = pycountry_country_details.alpha_2
            if 'continent' in dir(pycountry_country_details): continent_name = Country(pycountry_country_details.alpha_2).continent.name
            if 'name' in dir(pycountry_country_details): country_name = pycountry_country_details.name
            if 'official_name' in dir(pycountry_country_details):country_official_name = pycountry_country_details.official_name
        
        return {"continent" : continent_name,'country':country_name,'country_official_name':country_official_name,'country_code' : country_code }         
    
    def getCountries(self,tag):       
        code=''
        mapping ={
            'North Korea':'KP','South Korea':'KR',
            'Democratic Republic of the Congo':'CD',
            'Laos':'LA','Russia':'RU','Syria':'SY',
            'Brunei':'BN','Venezuela':'VE','Vietnam':'VN',
            'Tanzania':'TZ','Iran':'IR','Moldova':'MD',
            'Republic of China (Taiwan)':'TW'
         }
        country_name = [each.text for each in tag.select('span a') if each.text not in ['edit']]
        if country_name:
            country_name = country_name[0]            
            if country_name in mapping: country_name = mapping.get(country_name)
            code = self.getCountryDetails(country_name).get('country_code','')
        return code
    
    def getCities(self,country,country_code,result) :
        cities = country.find_next("ul")
        cities = cities.find_all("li")
        for city in cities:
            if not country_code in result: result[country_code]= []
            alternative_names = re.sub(r'\([^)]*\)|\[[^)]*\]', '', unidecode.unidecode(city.text))
            if alternative_names :
                alternative_names = (',').join([each.strip() for each in alternative_names.strip().split('-')])          
                result[country_code].append(alternative_names)
                 
    def getData(self):       
        wiki_url= 'https://en.wikipedia.org/wiki/List_of_city_name_changes'
        result = {}
        try:
            response  = requests.get(wiki_url)            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text.replace('\n',''), 'html.parser')
                data_html = soup.find("div", class_="mw-parser-output")
                countries = data_html.find_all('h2')                
                format_data = {}
                h2_tag_countries_index=[]
                country_codes = {}
                
                for each in countries:
                    if each.text in ['Contents']: continue
                    format_data[str(data_html.index(each))]= [each]   
                
                for h3_tag in data_html.find_all('h3'):                   
                    h2_index = data_html.index(h3_tag.find_previous_sibling('h2'))
                    if h2_index : format_data[str(h2_index)].append(h3_tag)
                    
                for index,element in format_data.items():
                    h2_code = ''
                    h3_tags = [each for each in element if each.name =='h3']
                    h2_tag = list(set(element) - set(h3_tags))
                                   
                    if h2_tag:
                        h2_tag=h2_tag[0]
                        h2_code = self.getCountries(h2_tag)
                        if h2_code and not h3_tags :
                            self.getCities(h2_tag,h2_code,result)
                        elif not h2_code and not h3_tags :
                            print 'code for ',h2_tag.text,' country in h2 tag not found'
                    
                    if h3_tags :
                        for h3_tag in h3_tags:
                            code = ''
                            code = self.getCountries(h3_tag)                            
                            if not code :
                                if h2_code: code = h2_code;
                                else:
                                    print h2_tag.text,'h2 tag not Found-----------'
                                    print h3_tag.text,'h3 tag not Found-----------'
                            
                            if code : self.getCities(h3_tag,code,result)
                            if not code : print 'code for ',h3_tag.text,' country in h3 tag not found' 

        except Exception:
            print 'Error in Getting Data'
        return result
    
    def main(self):
        country_city_mapped,country_syn= self.countryRegionCityMapping()
        city_alternative_name = self.getData()
        try:
            self.source_db.country_city_region.update({"id":"1"},{"id":"1","country_city_mapped":country_city_mapped,"country_code_name_mapped":country_syn,'city_alternative_name':city_alternative_name}, upsert=True)
            print 'Data inserted in Mongo sucessfully.........'
        except Exception:
            print 'Error in Inserting data'
        
if __name__ == '__main__':
    CountryCityRegionMapping().main()