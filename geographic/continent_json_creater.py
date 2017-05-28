import json


class InsertCountrySynonyms(object):

    def readJSONFile(self, json_file):
        with open(json_file) as f:
            return json.load(f)


    def new_main(self):
    
        continent_db = self.readJSONFile('Continent.json')
        country_db = self.readJSONFile('country_db.json')
        countries = country_db["country"]
        
        final_json = { "Other" : {}}
        for country, country_variations in countries.items():
            found_flag = False
            for continent, continent_countries in continent_db.items():
                if len(set(continent_countries)&set(country_variations))>0:
                    found_flag = True
                    if continent in final_json:
                        final_json[continent][country] = country_variations
                    else:
                        final_json[continent] = {}
                        final_json[continent][country] = country_variations
            if not found_flag:
                final_json["Other"][country] = country_variations
        
        with open('continent_company_syn1.json', 'w') as f:
            json.dump(final_json, f, indent=4)
        
        
    # def main(self):
    #     continent = self.readJSONFile('Continent.json')
    #     country = self.readJSONFile('country_db.json')
    # 
    #     country = country["country"]
    # 
    #     country_syn_list = []
    #     for i in country.values():
    #         country_syn_list.append(i)
    # 
    #     final_dict = {}
    #     for contint in continent.keys():
    #         country_in_continent = continent[contint]
    #         inner_dict = {}
    #         for country in country_in_continent:
    #             for country_syn in country_syn_list:
    #                 if country in country_syn:
    #                     # country_syn.append(country)
    #                     inner_dict[country] = country_syn
    #                     break
    # 
    #         final_dict[contint] = inner_dict
    # 
    #     with open('continent_company_syn.json', 'w') as f:
    #         json.dump(final_dict, f, indent=4)

if __name__ == '__main__':
    obj = InsertCountrySynonyms()
    obj.new_main()

