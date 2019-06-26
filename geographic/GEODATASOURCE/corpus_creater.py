import re
import json
import codecs
from copy import deepcopy
syn_dct = {
    "Falkland Islands": [u"Falkland Islands (Islas Malvinas)"],
    "Cocos [Keeling] Islands": [u"Cocos (Keeling) Islands"],
    "U.S. Virgin Islands": [u"Virgin Islands (US)"],
    "Republic of Moldova": [u"Moldova, Republic of"],
    "Bahamas": [u"Bahamas, The"],
    "Syria": [u"Syrian Arab Republic"],
    "Palestine": [u"Palestine, State of"],
    "Federated States of Micronesia": [u"Micronesia, Federated States of', u'Holy See (Vatican City)"],
    "Republic of Lithuania": [u"Lithuania"],
    "Republic of the Congo": [u"Congo, Republic of the", u"Congo, Democratic Republic of the"],
    "Gambia": [u"Gambia, The"],
    "Macedonia": [u"The Former Yugoslav Republic of Macedonia"],
    "North Korea": [u"Korea, North"],
    "Hashemite Kingdom of Jordan": [u"Jordan"],
    "Bonaire": [u"Bonaire, Sint Eustatius and Saba"],
    # "South Georgia and the South Sandwich Islands": [""],
    "Svalbard and Jan Mayen": [u"Jan Mayen"],
    "Macao": [u"Macau"],
    "Congo": [u"Congo, Republic of the", u"Congo, Democratic Republic of the"],
    "Republic of Korea": [u"Korea, South"],
    "Myanmar [Burma]": [u"Myanmar"],
    "R\xe9union": [u"Reunion"],
    "Cura\xe7ao": [u"Curacao"],
    "Tanzania": [u"Tanzania, United Republic of"],
    "French Southern Territories": [u"French Southern and Antarctic Lands"]
}

def createCountryJson():
    final_data = {}
    all_countries = []
    try:
        with open("./geographic/GEODATASOURCE/GEODATASOURCE-COUNTRY.TXT", "r") as fp:
            data = fp.readlines()
            header = data[0].split("\t")
                
            for each in data[1:]:
                tmp = {"CITIES": []}
                each = each.strip("\n").strip("\r")
                spllited_line = each.split("\t")
                cc_fips = spllited_line[0]
                all_countries.append(spllited_line[-1])
                for head,value in  zip(header, spllited_line):
                    if value == "-": value = ""
                    
                    tmp[head.strip("\n").strip("\r")] = value
                     
                final_data[cc_fips] = tmp
        # print json.dumps(final_data, indent=4)
    except Exception as er1:
        print "Error", er1
    return final_data, all_countries
        
def citiesOfCountriesJson(old_data):
    all_country_data, all_countries = createCountryJson()
    new_dct = {}
    try:
        with open("./geographic/GEODATASOURCE/GEODATASOURCE-CITIES-FREE.TXT", "r") as fp:
            city_data = fp.readlines()
            
            for city_row in city_data:
                city_row = city_row.strip("\n").strip("\r").split("\t")
                cc_fips = city_row[0]
                city_name = city_row[1]
                
                if cc_fips in all_country_data:
                    all_country_data[cc_fips]["CITIES"].append(city_name)
            
            # with codecs.open("../country_city.json", "r",encoding='utf-8', errors='ignore')  as fp2:
            #     old_data = json.loads(fp2.read())
                
                
            for each_dct in all_country_data.values():
                ncountry = unicode(each_dct["COUNTRY_NAME"])
                all_old = checkSyn(ncountry)
    
                if ncountry in old_data or all_old:
                    if all_old:
                        for o in all_old:
                            if list(set(o)&set(old_data.keys())):
                                old_data[o].extend(each_dct["CITIES"])
                    else:
                        old_data[ncountry].extend(each_dct["CITIES"])
                    
                else:
                    new_dct[ncountry] = each_dct["CITIES"]
    
            old_data.update(new_dct)
        
    except Exception as e2:
        print "Error", e2
    return old_data

def checkSyn(ncountry):
    all_old = []
    for k,v in syn_dct.items():
        if ncountry in v:
            all_old.append(k)
    # print "old: ", all_old
    return all_old
    
    # print json.dumps(all_country_data, indent=4)
        
        
# old_data = citiesOfCountriesJson()
# import pdb
# pdb.set_trace()

