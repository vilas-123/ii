import re
import json
import urllib
import wptools
import traceback
from unidecode import unidecode
from common.network_IO_requests import Helper

class Wikipedia(Helper):

    def __init__(self):
        super(Wikipedia, self).__init__()

    def get_wikilink(self, company_name):
        wiki_link = ""
        try:
            PARAMS = {
             'action':"opensearch",
             'search':company_name,
             'limit': 5,
             'namespace':0,
             'format':"json"
            }
            URL = "https://en.wikipedia.org/w/api.php?{}".format(urllib.urlencode(PARAMS))
            _, status_code, response = self.requestHandler("wikipedia", URL, timeout=15, type_json=True)
            if status_code == 200 and len(filter(None,response)) == 4:
                search_names = map(lambda x:x.strip().lower(),response[1])
                if company_name in search_names:
                    match_index = search_names.index(company_name)
                    wiki_link = response[3][match_index].split("/")[-1]
        except Exception as e:
            print "Error in get_wikilink:\n", traceback.format_exc(), e
        return wiki_link

    def get_wikidata(self, wikilink):
        wiki_data = {}
        try:
            page = wptools.page(str(wikilink)).get()
            if "data" in dir(page):
                data = page.data
                wiki_data["img_link"] = "".join(filter(None,map(lambda x:x.get("url") if x.get("kind","") == "restbase-original" else "", data.get('image',[])))[:1])
                wiki_data["infobox"] = self.get_infobox(data.get("infobox",{}))
        except Exception as e:
            print "Erron in get_wikidata:\n", traceback.format_exc(), e
        return wiki_data

    # def main(self, company_dict):
    #     match_flag = False
    #     wikipedia_link = self.get_wikilink(company_dict["company_name"])
    #     if wikipedia_link:
    #         wikidata = self.get_wikidata(wikipedia_link)
    #         city_name =  wikidata.get("infobox","").get("location_city","").strip().lower()
    #         if city_name == company_dict["city"]:
    #             match_flag = True
    #     return match_flag
    
    def get_headquarter(self,search_term):
        city_name = ""
        try:
            if search_term:
                wikipedia_link = self.get_wikilink(search_term)
                if wikipedia_link:
                    wikidata = self.get_wikidata(wikipedia_link)
                    city_name =  wikidata.get("infobox",{}).get("location_city","").strip().lower()
        except Exception:
            print traceback.format_exc()
        return city_name
    
    def get_match_status(self,city_name,company_dict):
        match_flag = False
        try:
            if city_name == company_dict["city"]:
                match_flag = True
            elif company_dict["city"] in city_name.split("|"):
                match_flag = True
            elif company_dict["city"] in city_name.split(","):
                match_flag = True
        except Exception:
            print traceback.format_exc()
        return match_flag
            
    def get_infobox(self, infobox):
        final_infobox = {}
        try:
            if infobox:
                for key, value in infobox.items():
                    match = re.search(r'(?P<prefix>.+)?{{.*?\|(?P<text>.+?)}}(?P<suffix>.+)?', value)
                    match = match.groupdict() if match else {}
                    if match.get("text",""):
                        match = dict(filter(lambda x:x[1], match.items()))
                        value = match.get("prefix","") + match["text"] + match.get("suffix","")
                    removed_html = unidecode(re.sub(r'<br\s?/?>','\n',re.sub(r'<(.+?)>.+<\/\1>','',value)))
                    removed_html = re.sub(r'\[\[|\]\]','',removed_html)
                    cleaned_value = re.sub(r'{{.+}}','',removed_html)
                    if cleaned_value:
                        final_infobox[key] = cleaned_value
        except Exception as e:
            print "Error in get_infobox:\n", traceback.format_exc(), e
        return final_infobox


if __name__ == '__main__':
    obj = Wikipedia()
    obj.main({"company_name":"unilever"})
