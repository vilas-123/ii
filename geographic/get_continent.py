import json

class ArrangeCountryByContinent(object):
    
    def __init__(self):
        with open('continent_company_syn.json') as f:
            self.master = json.load(f)

    def arrangeCountry(self, country_list):
        arrange = {}
        for each in country_list:
            for continent, country_dicts in self.master.iteritems():
                for country, country_variations in country_dicts.iteritems():
                    if each.lower() in [varr.lower() for varr in country_variations]:
                        if not arrange.has_key(continent):  arrange[continent] = [country]
                        elif not each in arrange[continent]: arrange[continent].append(country)

        return arrange

# if __name__ == '__main__':
#     country_set = ['IN', 'CN', 'AU', 'RUSSIA', 'IT', 'DE', 'US', 'BR', 'NZ', 'ME', 'SE ASIA']
#     obj = ArrangeCountryByContinent()
#     arr = obj.arrangeCountry(country_set)
#     print(arr)
