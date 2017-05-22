import json

class ArrangeCountryByContinent(object):
    
    def __init__(self):
        with open('continent_company_syn.json') as f:
            self.master = json.load(f)

    def arrangeCountry(self, country_set):

        arrange = {}
        for each in country_set:
            for continent in self.master:
                for country in master[continent]:
                    if each in country:
                        if not arrange.has_key(continent):
                            arrange[continent] = []

                        if not each in arrange[continent]:
                            arrange[continent].append(each)

        return arrange

if __name__ == '__main__':
    country_set = ('India', 'China', 'Australia', 'Russia', 'Italy', 'Germany', 'US', 'Brazil', 'New Zealand')
    obj = ArrangeCountryByContinent()
    arr = obj.arrangeCountry(country_set)
    print(arr)
