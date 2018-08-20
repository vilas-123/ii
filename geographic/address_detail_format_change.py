from bs4 import BeautifulSoup
import requests
import json
import pycountry
from geographic.common import unidecodeCheck
import re
from pymongo import MongoClient
import os

class AdressDetailFormatChange(object):
    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        self.source_db = self.client[str(self.config["mongo_data_dump_db"])]
        
    def getCountrySyn(self,):
        try:
            country_syn = self.source_db.country_city_region.find_one({'country_code_name_mapped': { '$exists': True}})
            country_syn = country_syn.get('country_code_name_mapped',{})
            country_syn = {str(name):code for code,name in country_syn.iteritems()}
        except Exception as e:
            print "Error: country_syn"
            country_syn={}
        return country_syn
    
    def main(self):
        try:
            mapping = {
                'united states': 'united states of america',
                'russian federation':'russia',
                'taiwan, province of china':'taiwan',
                'korea (republic of)':'korea'}
            getCountrySyn = self.getCountrySyn()
            tata_geographic_cursor = self.source_db.tata_geographic_collection.find({'location_info.address_details': { '$exists': True}})
            i=0
            for result_object in tata_geographic_cursor:
                try:
                    new_address_details={}
                    # print result_object['_id'],result_object['source_name'],result_object['company_id']
                    address_details = result_object.get('location_info').get('address_details',{})
                   
                    for country,data in address_details.items():
                        new_data = {unidecodeCheck(each):[unidecodeCheck(addr) for addr in list_data] for each,list_data in data.items()}
                        if len(country) > 2 :
                            country = unidecodeCheck(country).lower()
                            mapped_name = mapping.get(country,'')
                            if mapped_name : country = mapped_name
                            if country in getCountrySyn and len(getCountrySyn.get(country).split('|'))>1:
                                new_address_details[str(getCountrySyn.get(country).split('|')[0])] = data
                            else : print 'country_code not found for', country
                        elif len(country) == 2 and country.isupper() : new_address_details[str(country)] = data
                    self.source_db.tata_geographic_collection.update({ '_id': result_object['_id'] },{ '$set': {'location_info.address_details': new_address_details}})
                except Exception as e:
                    print "Error: ", e
                    print traceback.format_exc()
                i += 1
                    
        except Exception:
            print 'Error in Inserting data'
        print i
if __name__ == '__main__':
    AdressDetailFormatChange().main()