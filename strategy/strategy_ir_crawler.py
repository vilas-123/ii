import requests
import gearman
from bs4 import BeautifulSoup
import json
import re
from copy import deepcopy
import traceback
from stemming.porter2 import stem
from nltk.corpus import stopwords
import nltk
#from overview.validate_url import AskReport
from strategy.investor_release_validate_url import UrlValidator
from common.mongo_get_store import MongoGetStore
from preprocess.summarization_gensim import Summarize
import pdb
import os
import random
import nltk

from common.get_proxy import GetProxyClass
from nltk.tokenize import sent_tokenize

class ScrapOverview(object):
    def __init__(self):
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config", "r") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["strategy_ir_crawl"]),self.main)
        self.change = {"&nbsp;":" ",
                       "&amp;":"&",
                       '""':'"',
                       '&lt;'   : '<',
                       '&gt;'  : '>',
                       '&quot;' : '"'}
        self.clening_phrase = ["read more", "see more", "show more", "click here", "for more details click here", "click here for more details",
                               "visit this", "see this"]
        # self.user_agent_list = [               #<---change
        #         "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
        #         "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2227.0 Safari/537.36"
        #         "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_8_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/32.0.1664.3 Safari/537.36",
        #         "Mozilla/5.0 (Windows NT 6.2; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/27.0.1500.55 Safari/537.36",
        #         "Mozilla/5.0 (X11; CrOS i686 3912.101.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/27.0.1453.116 Safari/537.36",
        #         "Mozilla/5.0 (Windows NT 6.1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/28.0.1468.0 Safari/537.36"
        #                         ]

        self.tags_to_remove = ["script", "style", "footer", "DOCTYPE", "head", "!--...--",
                                "em", "img", "map", "area", "canvas", "figcaption", "figure",
                                "picture", "audio", "source", "track", "video", "meta" , "base" ,
                                "basefont" , "noscript" , "applet" , "embed" ,"object" ,
                                "param" ,"menu", "menuitem","nav"]
        self.stemmed_phrase_list = self.phrase()
        self.getValidUrl = UrlValidator()
        self.unwanted_data_list = [
                                    "looks like you are using a browser",
                                    "not fully supported",
                                    "you download the newest version",
                                    "We detect you are using",
                                    "using an older browser",
                                    "upgrading to a modern browser",
                                    "your current browser Is Outdated",
                                    "using an older version of Chrome",
                                    "update to stay secure" ,
                                    "We have detected that you are using"
                                    ]
        self.proxy_dict = GetProxyClass().getProxy()


    def removeUnwantedPara(self, para = []):
        after_removing_unwanted_data_list = []
        try:
            after_removing_unwanted_data_list = [el for el in para if not any(" " + ignore + " " in " " + el + " " for ignore in self.unwanted_data_list)]
        except Exception as e:
            print "\n Error in removeUnwantedPara : ", traceback.format_exc()
        return after_removing_unwanted_data_list

    def formatChanger(self, sorted_length_overview = [],timestamp="",crawler_name=""):

        get_description,get_url= "",""

        try:
            output_dict = {
                                "source_link" : [],
                                "data" : []
                            }
            inner_dict = {}
            if sorted_length_overview:
                get_description = self.finalCleaner(sorted_length_overview[0][0])
                get_url = sorted_length_overview[0][1]
            if get_description:
                output_dict["source_link"].append(get_url)
                inner_dict["text"] = "Investor Release@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(timestamp)+"_"+"0"+"_"+str(crawler_name)

                inner_dict["subtext"] = {}
                inner_dict["subtext"]["sub_heading"] = ""
                inner_dict["subtext"]["subtext"] = [{ "subtext" : get_description, "heading" : ""}]
                output_dict["data"].append(inner_dict)
        except Exception as e:
            print "\n Error in formatChanger : ", traceback.format_exc()
        return output_dict

    def main(self, gjob, gdata):
        print "\n --------inside main------"
        try:
            data_dict = json.loads(gdata.data)
            data_dict["data"] = {}
            company_id = ""
            data_from_mongo = {}
            company_name = ""
            data_dict["crawler_type"] = "strategy"
            data_dict["crawler_name"] = "investor_release"
            data_dict["fresh_data"] = False
            unique_id = data_dict["unique_id"]
            crawler_name = data_dict["crawler_name"]
            timestamp = data_dict["timestamp"]

            data_from_mongo = data_dict[unique_id].get("investor_release", {})
            crawl_status = data_dict[unique_id].get("investor_release_crawl_status", True)
            list_extracted_overview = []

            company_dict = data_dict["company_data"]
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]
                company_stripped_url = company_dict[0]["stripped_url"]
                search_term = company_dict[0]["search_term"]
                company_url = company_dict[0]["company_url"]
            if crawl_status:
                print "Going to collect data..........."
                data_dict["fresh_data"] = True
                try:
                    dict_url = self.getValidUrl.validate(company_name, company_url, company_stripped_url)
                    for url in dict_url:
                        text_data_list = self.extractTextData(url)
                        text_data_list = self.removeUnwantedPara(text_data_list)
                        for text_data in text_data_list:
                            if text_data:
                                stemmed_text_data = " ".join(map(lambda word : stem(word), nltk.word_tokenize(text_data)))
                                count = 0
                                for stemmed_phrase in self.stemmed_phrase_list:
                                    if " " + stemmed_phrase + " " in  " " + stemmed_text_data + " " :
                                        count+= 1
                                if count and len(text_data.split()) > 5: #change
                                    list_extracted_overview.append((text_data , url , count))
                except Exception as e:
                    print "\n Error in investor release crawling : ", traceback.format_exc()
                            # print list_extracted_overview
                try:
                    merged_extracted_overview =  self.mergingData(list_extracted_overview)
                    top_maximum_phrase_overview = self.topSortedMaximumPhrase(merged_extracted_overview)
                    print "top_maximum_phrase_overview--------------",top_maximum_phrase_overview , "\n\n\nn\n\n\n"
                    sorted_length_overview = self.sortedLengthElemnt(top_maximum_phrase_overview)
                    data_dict["data"] = self.formatChanger(sorted_length_overview,timestamp,crawler_name)

                except Exception as e:
                    print "\n Error in Scrap investor release main : ", traceback.format_exc()
            else:
                data_dict["data"] = data_from_mongo
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        self.gm_client.submit_job(str(self.worker_names["strategy_accumulator"]), json.dumps(data_dict), background = True)
        return json.dumps({})


    def removeUnwantedText(self, cleaned_summary_text):
        try:
            # print "\n clean the extracted news text : "
            cleaned_summary_text = cleaned_summary_text.encode("ascii", "ignore")

            for k,v in self.change.items():
                cleaned_summary_text = cleaned_summary_text.replace(k, v)
        except Exception as e:
            print "\n Error in remove Unwanted text : ", traceback.format_exc()


        return cleaned_summary_text

    def phrase(self):
        try:
            word_list= {
                            "we":["company"],
                            "company":["we"],
                        }
            with open('strategy/strategy_phrases.json') as dct:
                phrase_list = json.load(dct)

            phrase_list = map(lambda x : x.lower().strip(), phrase_list)
            final_list = []
            temp_phrase_list = deepcopy(phrase_list)

            for word_key, word_value in word_list.items():
                for phrase in temp_phrase_list:
                    phrase = phrase.lower().strip()
                    if " " + word_key + " " in  " " + phrase+ " ":
                        for word in word_value:
                            data =  phrase.replace( " " + word_key + " ", " " + word + " ")
                            data = re.sub("\s+", " ", data).lower().strip()
                            phrase_list.append(data)

            phrase_list = list(set(phrase_list))
            with open('orignal.json' , "w") as files:
                json.dump(phrase_list , files)
            stemmed_phrase_list = []
            for phrase in phrase_list:
                stemmed_phrase = " ".join(map(lambda word : stem(word), nltk.word_tokenize(phrase)))
                stemmed_phrase_list.append(stemmed_phrase)

            with open('strategy/stemmed_phrase_file.json', 'w') as fw:
                json.dump(stemmed_phrase_list , fw , indent = 4)
            # with open('stemmed_phrase_file.json') as dct:
            #     stemmed_phrase_list = json.load(dct)
        except Exception as e:
            print "\n Error in ScrapOverview phrase : ", traceback.format_exc()
        return stemmed_phrase_list

    def extractTextData(self, url):
        print "----------------Entered extractTextData----------------"
        text_data_list =[]
        # headers = {
        #             'User-Agent': random.choice(self.user_agent_list)  #<---change
        #             }

        try:
            if not url.startswith('http'):
                try:
                    url = "http://" + url

                    response_from_url = requests.get(url, proxies = self.proxy_dict, timeout = 20) #<---change #<---change
                except Exception as e:
                    url = "https://" + url
                    response_from_url = requests.get(url, proxies = self.proxy_dict, timeout = 20) #<---change #<---change
            else:
                response_from_url = requests.get(url, proxies = self.proxy_dict, timeout = 20) #<---change #<---change
            print "crawling for ----->   ", url

            if response_from_url.status_code == 200:
                html_data = response_from_url.text
                encoded_html_data = html_data.strip().encode('utf8')
                soup = BeautifulSoup(encoded_html_data,"lxml")
                for script in soup(self.tags_to_remove): #"tr" , "td" , "table"   #>> Change
                    script.extract()

                text_data_list = soup.find_all(text=True)
                d1 = dict((k,v) for v,k in enumerate(reversed(text_data_list)))
                text_data_list = sorted(d1, key=d1.get, reverse=True)
                text_data_list = map(lambda x : self.removeUnwantedText(x.lower().strip()), text_data_list)
                text_data_list = filter(lambda x: x not in ["\n", " ", "."], text_data_list)
        except Exception as e:
            print "\n Error in extractTextData : ", traceback.format_exc()
        return text_data_list


    def sortedLengthElemnt(self , list_extracted_overview):
        sorted_length_overview = []
        try:
            cnt = 0
            for all_data_extracted_overview in list_extracted_overview:
                (extracted_overview  ,url, count, phrase_count ) = all_data_extracted_overview
                cleanr = re.compile('<.*?>')
                extracted_overview = re.sub(cleanr, '', extracted_overview)
                extracted_overview = " " + extracted_overview
                extracted_overview = re.sub("\s\s+", " ", extracted_overview)
                extracted_overview = re.sub("\n+", "\n", extracted_overview)
                extracted_overview = extracted_overview.encode('ascii','ignore')
                # extracted_ovearview = extracted_overview.encode('utf-8')
                # extracted_overview = extracted_overview.decode('unicode_escape').encode('ascii','ignore')
                each_extracted_len = len(extracted_overview.split())
                cnt = each_extracted_len
                if cnt >= 50:
                    sorted_length_overview.append((extracted_overview , url))
                    break
        except Exception as e:
            print "\n Error in ScrapOverview sortedLengthElemnt : ", traceback.format_exc()
        return  sorted_length_overview

    def mergingData(self, list_extracted_overview):
        merged_extracted_overview = []
        try:
            tmp_dct = {}
            tmp_count_dct = {}
            for tpl in list_extracted_overview:
               text = tpl[0]
               link = tpl[1]
               count = tpl[2]
               if link not in tmp_dct:
                   tmp_dct[link] = []
                   tmp_count_dct[link] = 0
               tmp_dct[link].append(text)
               tmp_count_dct[link] += count

            for link, data in tmp_dct.items():
               tpl_elem = (" ".join(data), link, len(data), tmp_count_dct[link])
               merged_extracted_overview.append(tpl_elem)
        except Exception as e:
            print "\n Error in ScrapOverview mergingData : ", traceback.format_exc()
        return merged_extracted_overview

    def finalCleaner(self, final_overview_text):

        try:
            final_overview_text_list = []
            final_overview_text_filtered_list = []
            final_overview_text = final_overview_text.lower().strip()
            for phrase in self.clening_phrase:
                final_overview_text = final_overview_text.rstrip(phrase)
            if not final_overview_text.endswith("."):
                final_overview_text_list = nltk.sent_tokenize(final_overview_text)
                final_overview_text = " ".join(final_overview_text_list[:-1])
            all_data = map(lambda x : x.capitalize(), sent_tokenize(final_overview_text))
            temp_list = []

            for ind, data in enumerate(all_data):
                if data:
                    if ind == 0: temp_list.append(data)
                    else:
                        try:
                            pos_chunks = nltk.pos_tag(data.strip().lower().split(" ")[:1])
                            if pos_chunks and pos_chunks[0][1] in ["NN", "NNP"]:
                                final_overview_text_filtered_list.append(deepcopy(" ".join(temp_list)))
                                temp_list = [data]
                            else:
                                temp_list.append(data)
                        except Exception as er1:
                            print "Exception in Chunks creater", er1
            
            # final_overview_text = "<br>".join()

        except Exception as e:
            print "\n Error in final cleaner :", traceback.format_exc()
        return final_overview_text_filtered_list

    def topSortedMaximumPhrase(self, merged_extracted_overview ):
        try:
            top_Maximum_Phrase_overview = sorted(merged_extracted_overview, key=lambda a: (a[3], a[2]), reverse=True)[:3]
        except Exception as e:
            print "\n Error in ScrapOverview topSortedMaximumPhrase : ", traceback.format_exc()
        return top_Maximum_Phrase_overview

if __name__ == "__main__" :
    print "waiting company name :\n"
    obj = ScrapOverview()
    # while True:
    # 	url = raw_input("waiting company name :\n")
    # 	obj.extractTextData(url)
    obj.gm_worker.work()

#function Extract text data
# text_data_list = soup.get_text(separator = "\n")
# text_data_list = text_data_list.split('\n')
# print json.dumps(text_data_list, indent = 4)
# raw_input('===')
# text_data_list = [each for each in text_data_list if each]
# text_data_list = filter(lambda x: x not in ["\n", " ", "."], text_data_list)
# text_data_list = filter(lambda x: x not in ["\n", " ", "."], text_data_list)
