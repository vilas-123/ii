import json
import re
import traceback
from copy import deepcopy
import sys
import itertools
import codecs
reload(sys)
sys.setdefaultencoding('utf-8')

class GetCountry(object):
    """docstring for GetCountry."""
    def __init__(self, ):
        with open("helper/country_db.json","r") as country:
            self.country_db = json.load(country)["country"]

        with codecs.open("geographic/country_city.json", "r", encoding='utf-8', errors='replace') as city_country:
            self.city_db = json.load(city_country)
        
        with open("./geographic/tata_region_mapping.json") as region_file:
            self.region_map = json.load(region_file)

    def get_country(self, found_hq):
        found_country = ""
        try:
            for country, city in self.city_db.items():
                if (found_hq.lower().strip() in city) or (found_hq.lower().strip()== country):
                    found_country = country
                    break
    
            if not found_country:
                for country, country_code in self.country_db.items():
                    lower_country_codes = map(lambda x:x.strip().lower(),country_code)
                    if found_hq.lower().strip() in lower_country_codes:
                        common_contry_name = sum(map(lambda x:list(set(lower_country_codes).intersection(x)),self.region_map.values()),[])
                        found_country = common_contry_name[0] if common_contry_name else country
                        break
        except Exception as e:
            print "Error in get_country: ", e
        print "found_hq", found_country
        return found_country

if __name__ == '__main__':
    print GetCountry().get_country("Finland")
