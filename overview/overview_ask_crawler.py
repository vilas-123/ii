import gearman
import json
import re
import os
import traceback
import nltk
from bs4 import BeautifulSoup
from copy import deepcopy
from nltk.tokenize import sent_tokenize
from stemming.porter2 import stem
# imports done from scripts
from overview.validate_url import AskReport
from common.mongo_get_store import MongoGetStore
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper
from common.get_proxy import GetProxyClass

class ScrapOverview(Helper):
    def __init__(self):
        super(ScrapOverview, self).__init__()
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)
        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview_ask_search",self.main)
        self.cleaning_phrase = ["read more", "see more", "show more", "click here", "for more details click here", "click here for more details",
                               "visit this", "see this"]
        self.change = {"&nbsp;":" ",
                       "&amp;":"&",
                       '""':'"',
                        "&ndash;":" ",
                       '&lt;'   : '<',
                       '&gt;'  : '>',
                       '&quot;' : '"'}

        self.stemmed_phrase_list = self.phrase()
        self.getValidUrl = AskReport()

    def removeUnwantedPara(self, para = ""):
        after_removing_unwanted_data_list = []
        try:
            unwanted_data_list = ["looking for a job" ,"he","she","his", "her","her team","his team" ,"her global team","his global team" ,"he has deep experience","she has deep experience","in his career he served", "in her career she served", "mr.", "ms.","he was also","he also leads","began his career","he founded", "he has served", "he is", "she was also", "she also leads","began her career","she founded", "she has served", "she is","looks like you are using a browser" , "not fully supported" , "you download the newest version" ,"We detect you are using" ,"using an older browser" ,"upgrading to a modern browser" ,"your current browser Is Outdated" , "using an older version of Chrome" , "update to stay secure" , "We have detected that you are using"]

            after_removing_unwanted_data_list = [el for el in para if not any(" "+ignore+" " in " "+el+" " for ignore in unwanted_data_list)]

        except Exception as e:
            print "\n Error in removeUnwantedPara : ", traceback.format_exc()
        return after_removing_unwanted_data_list

    def main(self, gjob, gdata):

        print "--------inside main------"
        company_id = ""
        company_name = ""
        search_term = ""
        ask_search_data = {}
        company_url = ""
        company_stripped_url = ""

        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "ask_search"
        data_dict["fresh_data"] = False
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("ask_search", {})
        crawl_status = data_dict[unique_id].get("ask_search_crawl_status", True)

        company_data_list = data_dict["company_data"]
        if company_data_list:
            company_dict = company_data_list[0]

        if company_dict:
            company_name = company_dict["company_name"]
            company_id = company_dict["id"]
            company_stripped_url = company_dict["stripped_url"]
            search_term = company_dict["search_term"]
            company_url = company_dict["company_url"]
            print company_stripped_url , "================="

        if crawl_status:
            list_extracted_overview = []
            data_dict["fresh_data"] = True
            try:
                dict_url = self.getValidUrl.validate(company_name, company_url, company_stripped_url)
                for url in dict_url:
                    count = 0
                    print "\n url : ", url
                    text_data_list = self.extractTextData(url)
                    text_data_list = self.removeUnwantedPara(text_data_list)
                    stemmed_text_data = [" ".join([stem(word) for word in nltk.word_tokenize(text_data)]) for text_data in text_data_list]

                    for ind, text_data in enumerate(text_data_list):
                        count = 0
                        if stemmed_text_data[ind] in self.stemmed_phrase_list:
                            count+= 1
                        if count and len(text_data.split()) > 5: #change
                            list_extracted_overview.append((text_data , url , count))

            except Exception as e:
                print "\n Error in ScrapOverview main : ", traceback.format_exc()

            if list_extracted_overview:
                try:
                    sorted_length_overview = []
                    # print "top_maximum_phrase_overview--------------",list_extracted_overview ,
                    merged_extracted_overview =  self.mergingData(list_extracted_overview)
                    top_maximum_phrase_overview = self.topSortedMaximumPhrase(merged_extracted_overview)
                    # print "top_maximum_phrase_overview--------------",top_maximum_phrase_overview , "\n\n\nn\n\n\n"
                    sorted_length_overview = self.sortedLengthElemnt(top_maximum_phrase_overview)
                    # print "sorted_length_overviewr--------------",sorted_length_overview
                    # print "data_dict--------------",data_dict["data"]
                except Exception as e:
                    print "\n Error in ScrapOverview main : ", traceback.format_exc()
                data_dict["data"] = self.dataFormater(sorted_length_overview)
                send_to_para2vec = { "overview_flag": True , "p2v_data" : { "news_overview_data" : { "overview": []}}}
                send_to_para2vec["p2v_data"]["news_overview_data"]["overview"] = [data_dict["data"]["overview"]["description"].split("<br>")]

                job = self.gm_client.submit_job("news_overview", json.dumps(send_to_para2vec))
                disc_p2v = ""
                for i in json.loads(job.result)["overview"]:
                    if len(i) ==2:
                        disc_p2v += i[0] + "<br>"

                data_dict["data"]["overview"]["description"] = disc_p2v
            else:
                data_dict["data"] = {}
        else:
            data_dict["data"] = data_from_mongo
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background= True)
        return json.dumps({})

    def removeUnwantedText(self, cleaned_summary_text):
        try:
            # print "\n clean the extracted news text : "
            cleaned_summary_text = cleaned_summary_text.encode('ascii','ignore')
            for k,v in self.change.items():
                cleaned_summary_text = cleaned_summary_text.replace(k, v)
        except Exception as e:
            print "\n Error in remove Unwanted text : ", traceback.format_exc()
        return cleaned_summary_text

    def phrase(self):
        try:
            phrase_list = []
            stemmed_phrase_list = []
            word_list= {"we":["company"],
                        "company":["we"]
                        }
            with open('overview/overview_phrases.json') as dct:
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

            for phrase in phrase_list:
                stemmed_phrase = " ".join(map(lambda word : stem(word), nltk.word_tokenize(phrase)))
                stemmed_phrase_list.append(stemmed_phrase)

        except Exception as e:
            print "\n Error in ScrapOverview phrase : ", traceback.format_exc()
        return stemmed_phrase_list

    def extractTextData(self, url):
        print "----------------Entered extractTextData----------------"
        text_data_list =[]
        try:
            _,request_status, html_data = self.requestHandler("ask", url)
            if request_status == 200:
                encoded_html_data = html_data.strip().decode('utf-8')
                for k,v in self.change.items():          #<---change
                    encoded_html_data = encoded_html_data.replace(k, v)
                soup = BeautifulSoup(encoded_html_data, "lxml")
                for script in soup(["script", "style", "footer", "DOCTYPE", \
                "head", "!--...--", "em", "img", "map", "area", "canvas", \
                "figcaption", "figure", "picture", "audio", "source", "track", \
                "video", "meta" , "base" , "basefont" , "noscript" , "applet" ,\
                "embed" ,"object" ,"param" ,"menu", "menuitem" , "nav"]): #"tr" , "td" , "table"   #>> Change
                    script.extract()

                text_data_list = soup.find_all(text=True)
                # print text_data_list , "--------------"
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
            formatted_text_list = []
            final_overview_text_list = []
            final_overview_text = final_overview_text.lower().strip()
            for phrase in self.cleaning_phrase:
                final_overview_text = final_overview_text.rstrip(phrase)
            if not final_overview_text.endswith("."):
                final_overview_text_list = nltk.sent_tokenize(final_overview_text)
                final_overview_text = " ".join(final_overview_text_list[:-1])
            final_overview_text = "<br>".join(list(map(lambda x : x.capitalize(), sent_tokenize(final_overview_text))))
        except Exception as e:
            print "\n Error in final cleaner :", traceback.format_exc()
        return final_overview_text

    def dataFormater(self ,sorted_length_overview):
        try:
            with open('overview/overview.json') as dct:
                overview_json = json.load(dct)

            get_description = ""
            get_url = ""
            if sorted_length_overview:
                get_description = self.finalCleaner(sorted_length_overview[0][0])
                get_url = sorted_length_overview[0][1]


            overview_json["overview"]["description"]  =  get_description
            overview_json["source_link"].append(get_url)

            if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                # overview_json["overview"]["description"] = overview_json["overview"]["description"].replace('"', '&quot;')
                overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])

            if isinstance(overview_json["overview"]["founder"], list):
                overview_json["overview"]["founder"] = ", ".join(overview_json["overview"]["founder"])

            geo_string = ""
            if overview_json["overview"]["geographic_presence"]:
                geo_string = "Located in " + ", ".join(overview_json["overview"]["geographic_presence"])
            overview_json["overview"]["geographic_presence"] = geo_string
        except Exception as e:
            print "\n Error in ScrapOverview dataFormater : ", traceback.format_exc()
        return overview_json

    def topSortedMaximumPhrase(self, merged_extracted_overview ):
        try:
            top_Maximum_Phrase_overview = sorted(merged_extracted_overview, key=lambda a: (a[3], a[2]), reverse=True)[:3]
        except Exception as e:
            print "\n Error in ScrapOverview topSortedMaximumPhrase : ", traceback.format_exc()
        return top_Maximum_Phrase_overview

if __name__ == "__main__" :
    print "waiting company name :\n"
    obj = ScrapOverview()
    obj.gm_worker.work()
