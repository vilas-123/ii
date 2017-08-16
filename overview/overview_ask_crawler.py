import requests
import gearman
from bs4 import BeautifulSoup
import json
import re
from copy import deepcopy
import traceback
from stemming.porter2 import stem
from nltk.corpus import stopwords
from urllib import urlopen
import nltk
import time
from overview.validate_url import AskReport
from common.mongo_get_store import MongoGetStore
from preprocess.summarization_gensim import Summarize

class ScrapOverview(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_ask_search"]),self.main)
        
        self.stemmed_phrase_list = self.phrase()
        self.getValidUrl = AskReport()
    
    def main(self, gjob, gdata):
        import pdb
        
        data_dict = json.loads(gdata.data)
        company_dict = data_dict["company_data"]
        comp_url = ""
        orginal_com_name = ""
        search_term = ""
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "ask_search"
        data_dict["fresh_data"] = False
        company_name = ""
        company_id = ""
        company_dict = data_dict["company_data"]
        data_from_mongo = {}
        
        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_id = company_dict[0]["id"]
            comp_url = company_dict[0]["stripped_url"]
            search_term = company_dict[0]["search_term"]
            
        req_obj = { "collection_name": self.config["overview_collection"],  "company_id": company_id }
        
        for record in self.mongo_obj.getCompanyData(req_obj):
            
            if "ask_search" in record.get("source_name", ""):
                data_from_mongo = record["company_data"]
                data_dict["data"] = data_from_mongo
                break


        if not data_from_mongo:
            list_extracted_overview = []
            data_dict["fresh_data"] = True
            try:
                dict_url = self.getValidUrl.validate(company_name)
                for url in dict_url:
                    text_data_list = self.extractTextData(url)
                    for text_data in text_data_list:
                        stemmed_text_data = " ".join(map(lambda word : stem(word), nltk.word_tokenize(text_data)))
                        count = 0
                        for stemmed_phrase in self.stemmed_phrase_list:
                            if " "+stemmed_phrase+ " " in  " "+stemmed_text_data+" " :
                                count+= 1
                        if count:        
                             list_extracted_overview.append((text_data , url , count))

            except Exception as e:
                print "\n Error in ScrapOverview main : ", traceback.format_exc()
            
            top_maximum_phrase_overview = self.sortedMaximumPhrase(list_extracted_overview)
            sorted_length_overview = self.sortedLengthElemnt(top_maximum_phrase_overview)
            merged_extracted_overview =  self.mergingData(sorted_length_overview)
            
            data_dict["data"] = self.dataFormater(merged_extracted_overview)
            import pdb
            
            
        self.gm_client.submit_job(str(self.worker_names["overview_accumulator"]), json.dumps(data_dict), background= True)
        
        return json.dumps({})
        
        
    def phrase(self):
        try:
            word_list= {"we":["company" ,"we"],
                        "company":["company" ,"we"],
                        }
            with open('overview/overview_phrases.json') as dct:
                phrase_list = json.load(dct)
                
            phrase_list = map(lambda x:x.lower().strip(),phrase_list)
            final_list = []
            temp_phrase_list = deepcopy(phrase_list)
            
            for word_key , word_value in word_list.items():
                for phrase in temp_phrase_list:
                        phrase = phrase.lower()
                        if bool(re.search(r"\b"+ word_key +r"\b", phrase)):
                           for word in word_value:
                                data =  phrase.replace(word_key, word)
                                phrase_list.append(data)
                                
            phrase_list = list(set(phrase_list))
            with open('orignal.json' , "w") as files:
                json.dump(phrase_list , files)
            stemmed_phrase_list = []
            for phrase in phrase_list:
                stemmed_phrase = " ".join(map(lambda word : stem(word), nltk.word_tokenize(phrase)))
                stemmed_phrase_list.append(stemmed_phrase)
            with open('stemmed_phrase_file.json', 'w') as fw:
                json.dump(stemmed_phrase_list , fw , indent = 4)
            with open('stemmed_phrase_file.json') as dct:
                stemmed_phrase_list = json.load(dct)        
            
        except Exception as e:
            print "\n Error in ScrapOverview main : ", traceback.format_exc()
        return stemmed_phrase_list    

    def extractTextData(self, url):
        text_data_list =[]
        try:
            if not url.startswith('http'):
                try:
                    url = "http://" + url
                except HandleableErrors:
                    url = "https://" + url
                    
            response_from_url = requests.get(url)
            html_data = response_from_url.text
            encoded_html_data = html_data.strip().encode('utf8')
            soup = BeautifulSoup(encoded_html_data)
            text_data_list = soup.find_all(text=True)
            text_data_list = filter(lambda x: x not in ["\n", " ", "."], text_data_list)
            
        except Exception as e:
            print "\n Error in extractTextData : ", traceback.format_exc()
        return text_data_list

    
    def sortedLengthElemnt(self , list_extracted_overview):
        sorted_length_overview = []
        try:
            cnt = 0
            for all_data_extracted_overview in list_extracted_overview:
                    (extracted_overview  ,url, count ) = all_data_extracted_overview
                    each_extracted_len = len(extracted_overview.split())
                    
                    sorted_length_overview.append((extracted_overview , url))
                    cnt = cnt + each_extracted_len
                    if cnt >= 200:
                        break
        except Exception as e:
            print "\n Error in ScrapOverview main : ", traceback.format_exc()       
        return  sorted_length_overview
    
    def mergingData(self ,sorted_length_overview):
        merged_text_same_url = dict()
        for text_data, url in sorted_length_overview:
            if url in merged_text_same_url:
                text_data = " " +text_data
                text_data = re.sub("\s\s+", " ", text_data)
                merged_text_same_url[url] += text_data
            else:
                merged_text_same_url[url] = text_data
        
        merged_extracted_overview = [(text,url) for url,text in merged_text_same_url.iteritems()]
        return merged_extracted_overview
    
    def dataFormater(self ,merged_extracted_overview):
        import pdb
        
        
        if merged_extracted_overview:
            get_description = merged_extracted_overview[0][0]
            get_url = merged_extracted_overview[0][1]
        
        with open('overview/overview.json') as dct:
            overview_json = json.load(dct)
    
        overview_json["overview"]["description"]  =  get_description
        overview_json["source_link"].append(get_url)
        
        if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
            overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
            overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])
            
        if isinstance(overview_json["overview"]["founder"], list):
            overview_json["overview"]["founder"] = ", ".join(overview_json["overview"]["founder"])
        
        geo_string = ""
        if overview_json["overview"]["geographic_presence"]:
            geo_string = "Located in " + ", ".join(overview_json["overview"]["geographic_presence"])
        overview_json["overview"]["geographic_presence"] = geo_string
            
        
        
        return overview_json
        
    def sortedMaximumPhrase(self ,list_extracted_overview ):
        try:
            # print "list_extracted_overview--------", "\n" ,list_extracted_overview , "\n\n\n\n\n\n\n\n"
            top_Maximum_Phrase_overview = sorted(list_extracted_overview, key=lambda a: (a[2], a[1], a[0]), reverse=True)[:1]
            # print "sorted_extracted_overview--------", "\n" , sorted_extracted_overview
        except Exception as e:
            print "\n Error in ScrapOverview main : ", traceback.format_exc()
        return top_Maximum_Phrase_overview
        
if __name__ == "__main__" :
    obj = ScrapOverview()
    obj.gm_worker.work()
    # obj.main("sgi")
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    