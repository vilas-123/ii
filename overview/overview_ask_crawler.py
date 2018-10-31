import gearman
import json
import re
import traceback
import itertools
import nltk
from bs4 import BeautifulSoup
from copy import deepcopy
from nltk.tokenize import sent_tokenize
from stemming.porter2 import stem
from overview.validate_url import AskReport
from preprocess.summarization_gensim import Summarize
from common.network_IO_requests import Helper
from concurrent.futures import ThreadPoolExecutor, as_completed


class ScrapOverview(Helper):
    def __init__(self):
        super(ScrapOverview, self).__init__()
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)

        with open('overview/overview_phrases.json') as dct:
            self.phrase_list = json.load(dct)

        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) +":" + str(self.config["gearmanport"])])
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) +":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("tata_overview_ask_search", self.main)

        self.stemmed_phrase_list = self.phrase()
        self.get_valid_url = AskReport()

    def remove_unwanted_para(self, para=[]):
        after_removing_unwanted_data_list = []
        try:
            unwanted_data_list = ["looking for a job", "he", "she", "his", "her", "her team", "his team", "her global team", "his global team", "he has deep experience", "she has deep experience", "in his career he served", "in her career she served", "mr.", "ms.", "he was also", "he also leads", "began his career", "he founded", "he has served", "he is", "she was also", "she also leads", "began her career", "she founded", "she has served", "she is", "looks like you are using a browser", "not fully supported", "you download the newest version", "We detect you are using", "using an older browser", "upgrading to a modern browser", "your current browser Is Outdated", "using an older version of Chrome", "update to stay secure", "We have detected that you are using"]
            after_removing_unwanted_data_list = [el for el in para if not any(" "+ignore+" " in " "+el+" " for ignore in unwanted_data_list)]

        except Exception:
            print "\n Error in remove_unwanted_para : ", traceback.format_exc()
        return after_removing_unwanted_data_list

    def main(self, gjob, gdata):
        print "--------inside main------"
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "overview"
        data_dict["crawler_name"] = "ask_search"
        company_name = ""
        company_dict = data_dict["company_data"]
        company_url = ""
        company_stripped_url = ""

        if company_dict:
            company_name = company_dict[0]["company_name"]
            company_stripped_url = company_dict[0]["stripped_url"]
            company_url = company_dict[0]["company_url"]
            # print company_stripped_url, "================="
            

        list_extracted_overview = []
        try:
            dict_url = self.get_valid_url.validate(company_name, company_url, company_stripped_url)
            with ThreadPoolExecutor(16) as pool:
                futures = [pool.submit(self.extract_text_data, url) for url in dict_url]
                results = [r.result() for r in as_completed(futures)]
            text_data_list = list(itertools.chain.from_iterable(results))
            text_data_list = self.remove_unwanted_para(text_data_list)
            for text_data in text_data_list:
                if text_data:
                    stemmed_text_data = " ".join(map(lambda word: stem(word), nltk.word_tokenize(text_data)))
                    count = 0
                    for stemmed_phrase in self.stemmed_phrase_list:
                        if " " + stemmed_phrase + " " in " " + stemmed_text_data + " ":
                            count += 1

                    if count and len(text_data.split()) > 5:
                        list_extracted_overview.append((text_data, url, count))

        except Exception:
            print "\n Error in ScrapOverview main : ", traceback.format_exc()
        if list_extracted_overview:
            try:
                sorted_length_overview = []
                merged_extracted_overview = self.merging_data(list_extracted_overview)
                top_maximum_phrase_overview = self.topSortedMaximumPhrase(merged_extracted_overview)
                sorted_length_overview = self.sorted_length_elemnt(top_maximum_phrase_overview)

            except Exception:
                print "\n Error in ScrapOverview main : ", traceback.format_exc()
            data_dict["data"] = self.data_formater(sorted_length_overview)

            send_to_para2vec = {"overview_flag": True, "p2v_data": {"news_overview_data": {"overview": []}}}
            send_to_para2vec["p2v_data"]["news_overview_data"]["overview"] = [data_dict["data"]["overview"]["description"].split("<br>")]
            print "foreground call sent to p2v"
            job = self.gm_client.submit_job("news_overview", json.dumps(send_to_para2vec))
            print "received response from p2v"
            disc_p2v = ""
            for i in json.loads(job.result)["overview"]:
                if len(i) == 2:
                    disc_p2v += i[0] + "<br>"

            data_dict["data"]["overview"]["description"] = disc_p2v
        else:
            data_dict["data"] = {}
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(data_dict), background=True)
        return json.dumps({})

    def remove_unwanted_text(self, cleaned_summary_text):
        try:
            to_change = {"&nbsp;": " ", "&amp;": "&",
                     '""': '"', "&ndash;": " ", '&lt;': '<',
                     '&gt;': '>', '&quot;': '"'}
            cleaned_summary_text = cleaned_summary_text.encode('ascii', 'ignore')
            for k, v in to_change.items():
                cleaned_summary_text = cleaned_summary_text.replace(k, v)
        except Exception:
            print "\n Error in remove Unwanted text : ", traceback.format_exc()
        return cleaned_summary_text

    def phrase(self):
        try:
            phrase_list = []
            stemmed_phrase_list = []
            word_list = {
                            "we": ["company"],
                            "company": ["we"],
                        }

            phrase_list = deepcopy(self.phrase_list)

            phrase_list = map(lambda x: x.lower().strip(), phrase_list)
            temp_phrase_list = deepcopy(phrase_list)

            for word_key, word_value in word_list.items():
                for phrase in temp_phrase_list:
                    phrase = phrase.lower().strip()
                    if " " + word_key + " " in " " + phrase + " ":
                        for word in word_value:
                            data = phrase.replace(" " + word_key + " ", " " + word + " ")
                            data = re.sub("\s+", " ", data).lower().strip()
                            phrase_list.append(data)

            phrase_list = list(set(phrase_list))

            for phrase in phrase_list:
                stemmed_phrase = " ".join(map(lambda word: stem(word), nltk.word_tokenize(phrase)))
                stemmed_phrase_list.append(stemmed_phrase)

        except Exception:
            print "\n Error in ScrapOverview phrase : ", traceback.format_exc()
        return stemmed_phrase_list

    def extract_text_data(self, url):
        print "----------------Entered extract_text_data----------------"
        text_data_list = []
        change_to = {"&nbsp;":" ",
                       "&amp;":"&",
                       '""':'"',
                        "&ndash;":" ",
                       '&lt;'   : '<',
                       '&gt;'  : '>',
                       '&quot;' : '"'}
        try:
            _, request_status, html_data = self.requestHandler("ask", url)
            if request_status == 200:
                encoded_html_data = html_data.strip().decode('utf-8')
                for k, v in change_to.items():
                    encoded_html_data = encoded_html_data.replace(k, v)
                soup = BeautifulSoup(encoded_html_data, "lxml")
                for script in soup(["script", "style", "footer", "DOCTYPE", "head", "!--...--", "em", "img", "map", "area", "canvas", "figcaption", "figure", "picture", "audio", "source", "track", "video", "meta", "base", "basefont", "noscript", "applet", "embed", "object", "param", "menu", "menuitem", "nav"]):
                    script.extract()

                text_data_list = soup.find_all(text=True)
                d1 = dict((k, v) for v, k in enumerate(reversed(text_data_list)))

                text_data_list = sorted(d1, key=d1.get, reverse=True)
                text_data_list = map(lambda x: self.remove_unwanted_text(x.lower().strip()), text_data_list)
                text_data_list = filter(lambda x: x not in ["\n", " ", "."], text_data_list)
        except Exception:
            print "\n Error in extract_text_data : ", traceback.format_exc()
        return text_data_list

    def sorted_length_elemnt(self, list_extracted_overview):
        sorted_length_overview = []
        try:
            cnt = 0
            for all_data_extracted_overview in list_extracted_overview:
                (extracted_overview, url, count, phrase_count) = all_data_extracted_overview
                cleanr = re.compile('<.*?>')
                extracted_overview = re.sub(cleanr, '', extracted_overview)
                extracted_overview = " " + extracted_overview
                extracted_overview = re.sub("\s\s+", " ", extracted_overview)
                extracted_overview = re.sub("\n+", "\n", extracted_overview)
                extracted_overview = extracted_overview.encode('ascii', 'ignore')
                each_extracted_len = len(extracted_overview.split())
                cnt = each_extracted_len
                if cnt >= 50:
                    sorted_length_overview.append((extracted_overview, url))
                    break
        except Exception:
            print "\n Error in ScrapOverview sorted_length_elemnt : ", traceback.format_exc()
        return sorted_length_overview

    def merging_data(self, list_extracted_overview):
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
        except Exception:
            print "\n Error in ScrapOverview merging_data : ", traceback.format_exc()
        return merged_extracted_overview

    def final_cleaner(self, final_overview_text):
        try:
            cleaning_phrase = ["read more", "see more", "show more", "click here", "for more details click here", "click here for more details",
                                   "visit this", "see this"]

            formatted_text_list = []
            final_overview_text_list = []
            final_overview_text = final_overview_text.lower().strip()
            for phrase in cleaning_phrase:
                final_overview_text = final_overview_text.rstrip(phrase)
            if not final_overview_text.endswith("."):
                final_overview_text_list = nltk.sent_tokenize(final_overview_text)
                final_overview_text = " ".join(final_overview_text_list[:-1])
            final_overview_text = "<br>".join(list(map(lambda x : x.capitalize(), sent_tokenize(final_overview_text))))
        except Exception:
            print "\n Error in final cleaner :", traceback.format_exc()
        return final_overview_text

    def data_formater(self ,sorted_length_overview):
        try:
            with open('overview/overview.json') as dct:
                overview_json = json.load(dct)

            get_description = ""
            get_url = ""
            if sorted_length_overview:
                get_description = self.final_cleaner(sorted_length_overview[0][0])
                get_url = sorted_length_overview[0][1]


            overview_json["overview"]["description"]  =  get_description
            overview_json["source_link"].append(get_url)

            if "description" in overview_json["overview"] and overview_json["overview"]["description"]:
                overview_json["overview"]["summarized_description"] = self.summarize_obj.run(overview_json["overview"]["description"])

            if isinstance(overview_json["overview"]["founder"], list):
                overview_json["overview"]["founder"] = ", ".join(overview_json["overview"]["founder"])

            geo_string = ""
            if any([True for each in overview_json["overview"]["geographic_presence"] if each]):
                geo_string = "Located in " + ", ".join(overview_json["overview"]["geographic_presence"])
            overview_json["overview"]["geographic_presence"] = geo_string
        except Exception:
            print "\n Error in ScrapOverview data_formater : ", traceback.format_exc()
        return overview_json

    def topSortedMaximumPhrase(self, merged_extracted_overview ):
        try:
            top_Maximum_Phrase_overview = sorted(merged_extracted_overview, key=lambda a: (a[3], a[2]), reverse=True)[:3]
        except Exception:
            print "\n Error in ScrapOverview topSortedMaximumPhrase : ", traceback.format_exc()
        return top_Maximum_Phrase_overview

if __name__ == "__main__" :
    print "waiting company name :\n"
    obj = ScrapOverview()
    obj.gm_worker.work()
