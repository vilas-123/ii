from people.focus_word_awards import FocusWord
# from people.triplet.maker import TripletDataMaker
from people.hobbies_exraction.getHobbies import HobbiesExtraction
from nltk.tokenize import sent_tokenize
from bs4 import BeautifulSoup, Comment
from helper.cleaner import Cleaner
from gearman import GearmanClient
from unidecode import unidecode
from datetime import datetime
from copy import deepcopy
import itertools
import traceback
import wptools
import requests
import json
import re

class GetAskData():
    def __init__(self):
        self.ask_url = "https://www.ask.com/web?q="
        self.ask_session = requests.session()
        self.cleaner_obj = Cleaner()
        self.awards_focus_obj = FocusWord()
        self.hobbies_obj = HobbiesExtraction()
        # self.triplet_obj = TripletDataMaker()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("common/worker_name.config","r") as config_file:
            self.worker_name_config = json.load(config_file)
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.current_year = datetime.now().year

    def getSearchData(self, name,company):
        link_dict = self.getLinks(name,company)
        try:
            if "news_blog" in link_dict and link_dict["news_blog"]:
                link_dict["news_blog"] = self.getData(name, company, link_dict["news_blog"])
                print "Fetching Data from ASK completed...!!"
                person_sents = self.extract_personal_sents(name, link_dict["news_blog"])
                user_info = self.extractAwards(person_sents, user_info)
                # user_info["triplets"] = self.triplet_obj.main_other(name, company, link_dict["news_blog"])
                user_info["info"]["hobbies"] = self.hobbies_obj.getHobbies(person_sents)
                #user_info["interests"]["techInterest"] = self.fetchCentroidTechInterets()
            user_info["info"]["ask_search_data"] = deepcopy(link_dict)
            if "wikipedia" in link_dict and link_dict["wikipedia"]:
                wikidata = self.getWikiData(link_dict["wikipedia"])
                if wikidata:
                    user_info["info"]["wikidata"] = deepcopy(wikidata)
        except Exception as e:
            print "Error in getSearchData:\n", traceback.format_exc()
        return user_info

    def searchData(self,name,company):
        link_dict = self.getLinks(name,company)
        try:
            if "news_blog" in link_dict and link_dict["news_blog"]:
                link_dict["news_blog"] = self.getData(name, company, link_dict["news_blog"])
                print "Fetching Data from ASK completed...!!"
                
        except:
              print "Error in getSearchData:\n", traceback.format_exc()
        return link_dict

    def extract_personal_sents(self,person_name, news_blog):
        cleaned_person_name = person_name.lower().strip().replace("\'s", " ")
        cleaned_person_name = re.sub("\s+", " ", cleaned_person_name)
        try:
            data_list = list(itertools.chain.from_iterable(map(lambda x: x['data'], news_blog)))
            data_list = list(itertools.chain.from_iterable(map(lambda x: x.values(), data_list)))
            data_list = list(itertools.chain.from_iterable(map(lambda x: sent_tokenize(x), data_list)))
            data_list = filter(lambda x: self.sentence_based_person(x, person_name), data_list)
        except Exception as e:
            print "Error in extract_personal_sents:\n", traceback.format_exc()
        return data_list

    def extractAwards(self, person_sents, user_info):
        print "Extracting awards from ask_search_data"
        awards = deepcopy(user_info["info"]["honors"])
        try:
            new_awards = []
            award_keywords = ["awarded", "award", "awards", "recognized", "received", "honored", "earned"]
            person_sents = filter(lambda each_sent: filter(lambda keyword: keyword in each_sent, award_keywords), person_sents)
            for query in person_sents:
                table_data  = [["text", "dep_", "head", "tag_", "i"]]
                gjob = self.gm_client.submit_job(str(self.worker_name_config["spacy_worker"]), json.dumps({"query" : unicode(query), "table_headings": table_data}))
                gdata = json.loads(gjob.result)
                table_data = gdata["output"]
                table_data[0] = ["Word", "Dep", "Head", "Pos", "WordIndex"]
                awards_result = self.awards_focus_obj.find_focus_words(table_data)
                award_name_list = list(set(map(lambda x:x.lower(),awards_result.get("awards",[]))))
                award_name_list = [i for i in award_name_list if i not in ["award","awards"]]
                if award_name_list:
                    year = awards_result["year"]
                    year = year if year.isdigit() and int(year)> 1950 and int(year) <= self.current_year else ""
                    source = awards_result["giver"]
                    new_awards.extend(map(lambda x:{"title":x.strip().title(),"date":year,"description":"","source": source},award_name_list))
            if new_awards:
                new_awards = {award_dict['title']:award_dict for award_dict in new_awards}.values()
                all_award_names = map(lambda x:x['title'].strip().lower(),awards)
                for i in new_awards:
                    if i['title'].strip().lower() not in all_award_names:
                        awards.append(i)
        except Exception as e:
            print "Error in extractAwards:\n", traceback.format_exc()
        user_info["info"]["honors"] = awards
        return user_info

    def getLinks(self,name,company):
        name = name.lower().strip()
        company = self.cleaner_obj.synonymsMatch(company.lower().strip(),True)
        query_list = [
            "{0} from {1} Wikipedia",
            "{0} from {1} Blog",
            "{0} from {1} interview"
        ]
        link_dict = {"twitter":[],"linkedin":[],"news_blog":[],"wikipedia":[]}
        for query in query_list:
            query = query.format(name, company)
            print "sending request..", query
            try:
                res = self.ask_session.get(self.ask_url + query, timeout=5)
                if res.status_code ==200:
                    soup = BeautifulSoup(res.content,'lxml')
                    search_res = soup.find_all("div",{"class":"PartialSearchResults-item"})
                    for each_result in search_res:
                        res_dict = {"heading":"","link":"","summary":""}
                        a_tag = each_result.find("a")
                        p_tag = each_result.find_all("p")
                        if a_tag:
                            res_dict["heading"] = unidecode(a_tag.text.strip().lower())
                            res_dict["link"] = a_tag["href"]
                        if p_tag:
                            res_dict["summary"] = unidecode(p_tag[-1].text.strip().lower())
                        if self.validateResults(name, company,res_dict) and res_dict["link"]:
                            all_links = map(lambda x: x["link"],itertools.chain.from_iterable(link_dict.values()))
                            if re.search("linkedin",res_dict["link"], re.I) and res_dict["link"] not in all_links:
                                link_dict["linkedin"].append(res_dict)
                            elif re.search("twitter",res_dict["link"], re.I) and res_dict["link"] not in all_links:
                                link_dict["twitter"].append(res_dict)
                            elif re.search("wikipedia.org/wiki",res_dict["link"], re.I) and res_dict["link"] not in all_links:
                                link_dict["wikipedia"].append(res_dict)
                            elif res_dict["link"] not in all_links:
                                link_dict["news_blog"].append(res_dict)
            except Exception as e:
                print "Error in getLinks",e
        if not any(map(lambda x: bool(link_dict[x]),link_dict)):
            link_dict = {}
        return link_dict

    def getData(self,name,company, link_list):
        final_results = []
        cleaned_name = re.sub(r'\s+',' ',re.sub(r'[^a-zA-Z0-9 ]',' ',name))
        for each_link_details in link_list:
            # each_link_details["link"] = "https://www.slideshare.net/CIOEvent/niit-technologies-outsourcing-services-for-middle-east"
            print "Getting..", each_link_details["link"]
            try:
                resp = requests.get(each_link_details["link"], timeout=2)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.content,'lxml')
                    soup = self.cleaner(soup)
                    each_link_details.update({"title":[],"data":[],"type":""})
                    each_link_details["type"] = self.detectType(soup)
                    matched_tags = list(soup(text=re.compile(r'\b'+r'\b|\b'.join(name.split())+r'\b', re.IGNORECASE)))
                    for elem in matched_tags:
                        current_tag = elem.parent
                        to_check_tags = ["h1","h2","h3","h4","h5","h6",current_tag.name]
                        next_siblings = list(current_tag.findNextSiblings(to_check_tags))
                        previous_siblings = list(current_tag.findPreviousSiblings(to_check_tags))
                        all_siblings = previous_siblings[::-1] + [current_tag] + next_siblings
                        if all(map(lambda x:x.name in ["li"], all_siblings)):
                            all_siblings = []
                        all_siblings_text = []
                        for each_tag in all_siblings:
                            if each_tag.name not in ["a","figcaption"]:
                                each_tag_text = re.sub(r'\s+',' ',re.sub(r'[^a-zA-Z0-9 ]',' ',each_tag.text.strip()))
                                pattern = re.compile(r'\b' + re.escape(cleaned_name) + r'\b', re.IGNORECASE)
                                each_tag_text = pattern.sub(' ', each_tag_text)
                                if each_tag_text.strip():
                                    sub_tag = each_tag.find(text=each_tag.text)
                                    tag_name = sub_tag.parent.name if sub_tag else each_tag.name
                                    cleaned_text = each_tag.text.strip()
                                    cleaned_text = re.sub(r'\s+',' ',cleaned_text)
                                    cleaned_text = unidecode(cleaned_text)
                                    all_siblings_text.append({tag_name: cleaned_text})

                        if current_tag.name.lower().strip() in ["title","h1"]:
                            each_link_details['title'].extend(all_siblings_text)
                        else:
                            each_link_details['data'].extend(all_siblings_text)
                        all_text_data = itertools.chain.from_iterable(map(lambda x:x.values(),all_siblings_text))
                        for each_info in all_text_data:
                            if each_info in matched_tags:
                                matched_tags.remove(each_info)
                    each_link_details = self.removeDup(each_link_details)
                    # each_link_details = self.modifyOutput(each_link_details)
                    final_results.append(each_link_details)
            except Exception as e:
                print "\tError: ",e
        # print json.dumps(final_results,indent=4)
        return final_results

    def removeDup(self, each_link_details):
        check_keys = ["title","data"]
        single_tags = ["li","h1","h2","h3","h4","h5","h6"]
        for key in check_keys:
            distinct_data = []
            distinct_data_keys = []
            for each in each_link_details[key]:
                if each not in distinct_data:
                    distinct_data.append(each)
                    distinct_data_keys.extend(each.keys())
            if key == "data" and set(distinct_data_keys) <= set(single_tags):
                distinct_data = []
            each_link_details[key] = distinct_data
        return each_link_details

    def cleaner(self, soup):
        #remove script and style tags
        for tag in soup(["script", "style","meta"]):
            tag.decompose()
        for comments in soup.findAll(text=lambda text:isinstance(text, Comment)):
            comments.extract()
        return soup

    def validateResults(self, name, company, res_dict):
        flag = False
        to_check_str = res_dict["heading"] + " " + res_dict["summary"]
        to_check_str = to_check_str.strip().lower()
        to_check_str, name, company = map(lambda x: re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',x)), [to_check_str, name, company])
        if to_check_str and re.search(r'\b'+name+r'\b', to_check_str) and re.search(r'\b'+company+r'\b', to_check_str):
            flag = True
        return flag

    def detectType(self, soup):
        detected_type = ""
        to_check_types = ["interview","news","blog"]
        body_text = soup.find("body").text
        matched_type = map(lambda x: x if re.search(r'\b'+x+r'\b',body_text) else '',to_check_types)
        detected_type = ", ".join(filter(None, matched_type))
        return detected_type
    
    def fetchCentroidTechInterets(self):
        # gm_client = gearman.GearmanClient(['localhost:4730'])
        cursor = db["ask_data"].find({})
        for document in cursor:
            news_blog_data = document.get("info", {"ask_search_data":""}).get("ask_search_data", "").get("news_blog", [])
            # print news_blog_data, "\n\n"
            if news_blog_data:
                for each_news in news_blog_data:
                    # print each_news, type(each_news)
                    if each_news.get("data", []):
                        article = ""
                        for values_dict in each_news.get("data", ""):
                            if not "h" in "".join(values_dict.keys()) or not "address" in "".join(values_dict.keys()) or not "figcaption" in "".join(values_dict.keys()):
                                article = article + " ".join(values_dict.values())
                        gearman_submit_job_data = {"article":article, "exec_name":document["name"], "company_name":document["company"]}
                        # import pdb; pdb.set_trace()
                        completed_job_req =  self.gm_client.submit_job("hobbiesCentroidWorker", json.dumps(gearman_submit_job_data))
                        # print json.loads(completed_job_req)
                        print type(completed_job_req)
                        

    def modifyOutput(self,each_link_details):
        try:
            prevtag = ""
            same_tag = {}
            final = []
            headings = ["h1","h2","h3","h4","h5","h6","strong"]
            total_length = len(each_link_details["data"])
            for index, each in enumerate(each_link_details["data"]):
                tagname = each.keys()[0]
                if tagname in headings:
                    tagname = "heading_tag"
                if tagname == prevtag:
                    if tagname not in same_tag:
                        same_tag[tagname] = []
                    same_tag[tagname].extend(each.values())
                else:
                    if same_tag: final.append(same_tag)
                    same_tag = {}
                    same_tag[tagname] = each.values()
                    prevtag = tagname
                if index == total_length-1:
                    if same_tag: final.append(same_tag)

            super_final = []
            for index, each in enumerate(final):
                tagname = each.keys()[0]
                res= {"title":"","text":""}
                if tagname != "heading_tag":
                    res["text"] = each.values()[0]
                    if index >0 and final[index-1].keys()[0] == "heading_tag":
                        res["title"] = final[index-1].values()[0]
                    super_final.append(res)
                elif index == len(final)-1:
                    res["title"] = each.values()[0]
                    super_final.append(res)

            each_link_details["data"] = super_final

        except Exception:
            print "Error in modifyOutput:\n", traceback.format_exc()
        return each_link_details

    def getWikiData(self,wiki_links_list):
        wiki_link = ""
        wiki_data = {"summary":"","wiki_link":"","img_link":"","infobox":{},"wikidata":{}}
        if wiki_links_list:
            wiki_link = wiki_links_list[0].get("link","").split("/wiki/")[-1].strip("/")
        if wiki_link:
            try:
                page = wptools.page(str(wiki_link)).get()
                if "data" in dir(page):
                    data = page.data
                    wiki_data["summary"] = unidecode(BeautifulSoup(data.get("extract",""),'lxml').text)
                    wiki_data["wiki_link"] = wiki_link
                    wiki_data["img_link"] = "".join(filter(None,map(lambda x:x.get("url") if x.get("kind","") == "restbase-original" else "", data['image']))[:1])
                    wiki_data["infobox"] = self.cleanInfobox(data.get("infobox",{}))
                    wiki_data["wikidata"] = self.cleanWikiData(data.get("wikidata",{}))
                    wiki_data = self.mergeData(wiki_data)
            except Exception as e:
                print "Erron in getWikiData:\n", traceback.format_exc()
        if not any(map(lambda x: bool(wiki_data[x]), wiki_data)):
            wiki_data = {}
        return wiki_data

    def cleanInfobox(self, infobox):
        to_delete_keys = ["image","image_size","caption","signature"]
        final_infobox = {}
        if infobox:
            for key, value in infobox.items():
                if key not in to_delete_keys:
                    removed_html = unidecode(re.sub(r'<br/?>','\n',re.sub(r'<(.+?)>.+<\/\1>','',value)))
                    removed_html = re.sub(r'\[\[|\]\]','',removed_html)
                    cleaned_value = re.sub(r'{{.+}}','',removed_html)
                    if key == "birth_date":
                        matched_date = re.findall(r'\d{4}\|\d{1,2}\|\d{1,2}',value)
                        if matched_date:
                            cleaned_value = datetime.strptime(matched_date[0],'%Y|%m|%d').strftime('%d %B, %Y')
                    if cleaned_value:
                        final_infobox[key] = cleaned_value
        # print json.dumps(final_infobox,indent=4)
        return final_infobox

    def cleanWikiData(self, wikidata):
        final_wikidata = {}
        to_include_keys = ["lifestyle","Facebook_profile_ID","TED_speaker_ID","Twitter_username","sex_or_gender","Quora_topic_ID","YouTube_channel_ID","official_website","date_of_birth","educated_at","place_of_birth","spouse","date_of_birth","award_received","country_of_citizenship","nickname","number_of_children","religion","languages_spoken,_written_or_signed","ethnic_group","residence"]
        for key, value in wikidata.iteritems():
            cleaned_value = ""
            try:
                cleaned_key = re.sub(r'\(P\d+\)','',key).strip().replace(" ","_")
                if cleaned_key in to_include_keys:
                    if isinstance(value, str) or isinstance(value, unicode):
                        cleaned_value = unidecode(re.sub(r'\(Q\d+\)','',value).strip())
                    elif isinstance(value,list) and all(map(lambda x: isinstance(x,str) or isinstance(x,unicode), value)):
                        cleaned_value = list(set([unidecode(re.sub(r'\(Q\d+\)','',i).lower().strip()) for i in value]))
                        cleaned_value = ", ".join(map(lambda x: x.title(), cleaned_value))
                    elif isinstance(value,dict):
                        cleaned_value = value.get("amount","")
                    if cleaned_key == "date_of_birth":
                        dob = cleaned_value.strip("+").split("T")[0]
                        cleaned_value = datetime.strptime(dob,'%Y-%m-%d').strftime('%d %B, %Y')
                    if cleaned_key and cleaned_value:
                        if cleaned_key == "languages_spoken,_written_or_signed": cleaned_key = "languages"
                        final_wikidata[cleaned_key.lower()] = cleaned_value
            except:
                continue
        # print json.dumps(final_wikidata, indent=4)
        return final_wikidata

    def mergeData(self, data):
        wikidata = deepcopy(data["wikidata"])
        infobox = deepcopy(data["infobox"])
        key_mappings = {"place_of_birth": "birth_place","date_of_birth":"birth_date","educated_at":"alma_mater","official_website":"website","number_of_children":"children"}
        for key in wikidata:
            if key in key_mappings:
                data["wikidata"][key_mappings[key]] = deepcopy(wikidata[key])
                del data["wikidata"][key]
        infobox.update(data["wikidata"])
        data["infobox"] = deepcopy(infobox)
        del data["wikidata"]
        # print "\n\n", json.dumps(data["infobox"],indent=4)
        return data

    def sentence_based_person(self, sentence, person_name):
        try:
            sentence = sentence.lower().strip().replace("\'s", " ")
            sentence = re.sub("\s+", " ", sentence)
            pronoun_list = [ "he", "she" ]
            valid_sentence_flag = False
            person_name_unigrams = person_name.split()
            sentence_unigrams = sentence.split()
            if (set(person_name_unigrams) & set(sentence_unigrams)) or (set(pronoun_list) & set(sentence_unigrams)):
                valid_sentence_flag = True
        except Exception as e:
           print "Error in checkPerson", traceback.format_exc(), e
        return valid_sentence_flag



if __name__ == '__main__':
    obj = GetAskData()
    default_output = {"info":{
			"profile":{"name":"", "company":"","exec_summary":"", "influencer":0, "position":"", "img_url":""},
			"contact":{"website" : [],"address_dict" : {"building":"","street" : "","locality":"","city" : "","state" : "","zip" : "","country" : ""},"mobile" : [],"twitter_id" : [],"linkedin" : "","phone" : [],"address" : "","email" : [],"fax": []},
			"education":[],
			"experience":[],
			"volunteer_experience":[],
			"certifications":[],
			"skills" : [],
			"twitter_details": {},
			"membership":[],
			"publications": [],
			"honors":[],
			"projects":[],
			"languages":[],
			"comments": {"received":[],"given":[]},
			"interests":{"influencers":[],"companies":[],"groups":[],"schools":[]},
			"company_overview": {},
			"news":[],
			"existing_customer": False,
			"excel_info":{},
			"linkedin_activity":[],
            "wikidata":{}
		}}
    #
    # while True:
    #     name = raw_input("\nName:  " ).replace("_"," ")
    #     company = raw_input("Company:  ").replace("_"," ")
    #     # name = "Sauvik Banerjjee"
    #     # company = "TataCLiQ"
    #     res = obj.getSearchData(name,company,default_output)
    #     print json.dumps(res,indent=4)
    #     with open("TEST.json","w") as f: json.dump(res,f,indent=4)
