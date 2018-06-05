import re
import requests
from bs4 import BeautifulSoup, Comment
import json
import traceback
import datetime
import time
import nltk
from people.validate_url import PeopleAskReport
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from gearman import GearmanWorker, GearmanClient
from collections import Counter

class ExtractPeopleFromWeb(object):
    
    def __init__(self, ):
        self.source_name = "official_website"
        self.url_validate_obj = PeopleAskReport()
        self.important_title = ["Chief Executive Officer", "Group Chief Executive", "Lead Independent Director", "President", "Chairman", "Owner", "Officer", "Secretary"]
        self.important_title_pattern = re.compile(r'\b(?:%s)\b(?!\')' % '|'.join(self.important_title), re.I)
        self.black_list_words = ["about", "history", "site link", "meet us","contact", "email", "\n", "contact us", "content",
                                "home", "career", "contact", "copyright", "notice", "link", "website","download", "report", "board", "balance", "read", "more", "visit", "privacy", "policy", "terms",
                                "conditions", "pdf", "image", "tag", "assets", "sites", "publishing", "photo", "contentmain1", "main",
                                "group", "team", "speeches", "code", "conduct", "find", "out", "following", "produtcs", "services", "figures", "key", "story", "search", "faq", "share", "you", "our", "office", "account", "communications", "note",
                                "sheet", "facts", "close", "ivestor", "quries", "portfolios", "scheme", "disclosure", "transactions", "credit", "application", "form", "join", "forgot", "password", "enroll",
                                "limited",  "all", "managed", "founder", "issued", "global", "dynamic", "focus", "founded", "manages", "go", "Based", "displaying", "relationships", "depend", "opportunities", "environment", "to", "program", "helps",
                                "under", "connecting", "include", "resources", "activities", "continues", "choice", "bringing", "entire", "experiencing", "ceaseless",
                                "companies", "standards", "large", "excellence", "guiding", "team", "well-being", "the", "work", "leaders",
                                "be", "consistent", "past", "invention", "professionally", "dynamics", "investment", "established", "what", "investing", "decisions", "find", "access", "supplier", "new", "staff", "ever", "evolving", "focuses",
                                "empower", "never", "delivering", "focused", "making", "safer", "strong", "change", "search", "technical", "inspired", "experience", "founded", "products", "published", "principally", "changes", "involves",
                                "companybsite", "via", "secure", "family", "manage", "outcomes", "Safety", "trained", "apply", "employer","market", "use", "from", "wealth", "working", "brighter", "positive", "give", "visit", "merged", "next", "few",
                                "taken", "length", "markets", "more", "on", "started", "company", "workplaces", "real-time", "known", "retained", "customer", "organizations", "join", "this", "originally", "clients", "values", "can", "learn", "growing",
                                "meet", "my", "history", "challenging", "providers", "process", "enterprenuers", "share", "high", "something", "information", "needs", "united", "provide", "struggles", "located", "employee-owned", "product", "explores",
                                "plans", "earlier", "headquartered", "reflect", "sustainability", "designed", "curiosity", "improving", "data", "grow", "efficiently", "a", "natural", "futures", "supervision", "responsibility", "fundamental", "operate",
                                "dream", "began", "nearly", "operations", "serving", "help", "produces", "developed", "over", "portal", "mission", "years", "finest", "through", "innovative", "responsive",
                                "existence", "its", "roots", "group", "internationally", "personal", "interesting", "better",
                                "platform", "offers", "systems", "continued", "easier", "them", "good", "number", "qualified", "bigger", "execute", "name", "always", "policyholders", "financial", "generation", "series", "energy", "hard", "principles", "challenges", "connect", "distributor", "our",
                                "beyond", "insurance", "try", "canvas", "actively", "network", "driving", "research", "contained", "safety", "millions", "supports", "integrated", "announced", "foundation", "Combining", "maintains", "given", "assures", "approaches", "brightest", "certified", "care",
                                "losely", "incorporates", "benefits", "things,", "gratitude", "american", "place", "massive", "moving",
                                "first", "major", "already", "revenue", "primary", "one", "will", "improvements", "quality", "owning", "size", "company\\u2019re", "story", "service", "leading", "top", "approximately", "priority", "their", "perfectly", "store", "exploring", "enhancing", "that",
                                "continuous", "serve", "environmental", "part", "believe", "than", "professionals", "analytics", "collaborations", "aspiration", "patients", "determined", "risks", "purposeful", "providing", "behaviors", "outstanding", "partnership", "have", "need", "strength", "built",
                                "gravity", "majority", "recognizing", "build", "which", "finding", "performance", "With", "becoming", "worldwide", "who", "reach", "customer-centricity", "most", "experiences", "significant", "position", "services", "why", "adaptability", "dealers", "mobile", "clear",
                                "proud", "stronger", "drive", "order", "traditional", "enterprise", "consumer", "came", "selection", "show", "obligations", "sites", "bring", "businesses", "solutions", "participate", "portfolio", "technologies", "principal", "impact", "highest", "based", "guidance", "distributed",
                                "operational", "moments", "inventions", "employee", "employed", "amplify", "local", "achieve", "regularly", "do", "exports", "his", "exceptional", "companies,", "express", "stop", "coast", "fastest", "shared", "entity", "procedures", "celebrate", "progressive", "sustainable", "vision", "honesty", "achieved", "acquired", "intelligence", "national",
                                "committed", "operates", "connections", "culture", "individual", "are", "operated", "best", "capacity", "ways", "arguably", "user", "commitments", "artificial", "continually", "boundaries", "future", "discovers", "simplest", "stories", "across", "preserve", "we", "ability", "parent", "targeted", "deliver",
                                "efficiency", "ranked", "dedication", "meaningful", "improve", "protect", "last", "country", "annual", "became", "estates", "workplace", "long-term", "operating", "and", "supply", "companyalth", "community", "innovations", "satisfaction", "maximize", "respect", "trust", "caring", "combines", "cares", "union", "come", "create", "locally", "innovation",
                                "been", "strategy", "production", "combined", "interest", "website", "life", "offered", "great", "enterprises", "understand", "general", "spirit", "these", "reliable", "single", "value", "employ", "diverse", "policies", "owns", "promoted", "property", "employees", "financier", "played", "is", "it", "helped", "itself", "embrace", "in", "ready", "partner", "engages",
                                "technology", "trusted", "grown", "education", "develop", "perform", "things", "make", "member", "widely", "largest", "privileged",
                                "development", "independent", "extended", "comprehensive", "driven", "viewing", "uses", "purpose", "attributes", "changing", "tradition", "recent", "empocompanyr", "programs", "makes", "well", "customized", "externally", "solve", "qualities", "In", "organization", "model", "corporate", "investments", "latest", "being", "when", "accurate", "executive",
                                "competitive", "ideas", "human", "profitable", "web", "also", "forward-looking", "Company", "had", "capabilities", "improvement", "transformed", "projects", "easy", "extensive", "has", "Apart", "customers", "around", "results", "possible", "collectively", "know", "world", "unique", "advanced", "success", "journalism", "serves", "specific", "communications",
                                "individuals", "offices", "popular", "become", "security", "works", "essential", "right", "people", "companyll-being", "underwent",
                                "some", "pacific", "growth", "export", "happens", "delivered", "scale", "for", "legal", "creative", "everything", "rewarding", "continue", "passion", "provides", "provider", "leader", "encourages", "core", "business", "continuing", "expansion", "exciting", "by", "manufactures", "evelop", "about", "simplify",
                                "of", "industry", "addition", "ensure", "stand", "connected", "efforts", "or", "seeing", "own", "managers", "presence", "into", "refiner", "commitment", "intellectual", "promise", "your", "additional", "area", "support", "transform", "payment", "forward", "was", "complete", "offering", "offer", "brand", "idea", "goals", "subsidiary", "delivers", "promote", "with",
                                "faster", "type", "us", "lead", "international", "simplifying", "called", "citizenship", "recognize", "sales", "proven", "an", "globally", "as", "reliability", "expertise", "at", "higher-quality", "dealer", "corporation", "we\\u2019re", "virtual", "successful", "role", "holding", "digital", "you", "interpretations", "kinds", "provided", "aster", "helping", "journey", "prudent",
                                "structure", "inspiration", "building", "independently", "assets", "together", "lives", "original"
        ]
        
        with open("people/cleaned_designations.json", "r") as cd:
            self.all_desg = json.load(cd)
            self.all_desg_tokens = [inner_desg.lower().strip() for desg in self.all_desg for inner_desg in desg.split()]
            self.desg_list = "|".join(self.all_desg)
        self.other_title_pattern = re.compile(r'\b(?:%s)\b(?!\')' % '|'.join(self.desg_list), re.I)
        self.source_name = "official_website"
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.proxy_dict = GetProxyClass().getProxy()
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["people_official_website"]), self.main)

    def validateDesg(self, text_to_validate):
        desg = False
        condition = False
        all_tokens = [text.lower().strip() for text in text_to_validate.split()]
        if len(all_tokens) == 1:
            condition = list(set(all_tokens)&set(self.all_desg_tokens))
        elif len(all_tokens) > 1:
            condition = len(list(set(all_tokens)&set(self.all_desg_tokens))) > 1
        if condition:
            desg = True
        return desg
        
        
    def main(self, gjob, gdata):
        complete_data = []
        try:
            gearman_data = json.loads(gdata.data)
            crawl_flag = True
            socket_id = gearman_data["socket_id"]
            company_dict = gearman_data["company_dict"]
            channel = gearman_data.get("channel","")
            ppt_found_flag = gearman_data.get("ppt_found", False)
            ppt_flag = gearman_data.get("ppt_flag", False)
            company_stripped_url = ""
            search_term = ""
            company_url = ""
            company_name = ""
            company_id = ""

            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]
                company_stripped_url = company_dict[0]["stripped_url"]
                search_term = company_dict[0]["search_term"]
                company_url = company_dict[0]["company_url"]
            
                        
            output = {
                "company_id": company_dict[0]["id"],
                "source_name" : self.source_name,
                "company_name" : company_name,
                "source_link" : [ ],
                "company_data" : [],
                "crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
                "worker_data" : gearman_data.get("worker_data", {})
            }

    
            db_data = []
            if "db_data" in gearman_data and self.source_name in gearman_data["db_data"]:
                db_data = gearman_data["db_data"][self.source_name]
                
            if db_data:
                output = db_data
                print "Got data from ", self.config["people_collection"]
                last_crawl_time = output["crawled_timestamp"]
                # last_crawl_time = 1501686234 #epoch time of 2nd August, 2017
                time_now = int(time.time())
                time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                time_diff = time_diff.days
                if time_diff <= 15:
                    crawl_flag = False
                    print " not going to crawl...\n"
                
            if crawl_flag:
                print "getting data for ..", company_name
                url_dict = self.url_validate_obj.validate(company_name, company_url, company_stripped_url)
            
                for url in url_dict.keys():
                     
                    if url.startswith("www."):
                        url = "http://"+url.replace("www.", "")
                    elif not url.startswith("http"):
                        url = "http://"+url
                    
                    extracted_dct = self.algoDecider(url, company_name)
                    final_data = self.jsonMapper(extracted_dct)
                    complete_data.extend(final_data)
                    if final_data:
                        print "url>>>>>",url
                        output["source_link"].append(url)
                    print json.dumps(final_data, indent = 4)
                output["company_data"] = complete_data
                
                output["crawled_timestamp"] = int(datetime.datetime.utcnow().strftime("%s"))
            output["collection_name"] = self.config["people_collection"]
            
            data_to_send = {
                "socket_id": socket_id,
                "timestamp": gearman_data["timestamp"],
                "data": output,
                "total_calls": gearman_data["total_calls"],
                "channel" : channel,
                "ppt_found" : ppt_found_flag,
                "ppt_flag": ppt_flag,
                "fresh_data" : crawl_flag,
                "company_dict" : company_dict
            }
        except Exception as e:
            print "Error in main", e
            output = {
                'source_link': [],
                'source_name': self.source_name,
                'company_data': [],
                'crawled_timestamp': int(datetime.datetime.utcnow().strftime("%s"))
            }
            total_calls = gearman_data.get("total_calls", "")
            socket_id = gearman_data.get("socket_id", "")
            time_stamp = gearman_data.get("timestamp", "")
            channel = gearman_data.get("channel","")
            data_to_send = {
                "socket_id": socket_id,
                "timestamp": time_stamp,
                "data": output,
                "total_calls": total_calls,
                "channel" : channel,
                "ppt_found" : ppt_found_flag,
                "ppt_flag": ppt_flag,
                "fresh_data" : crawl_flag,
                "company_dict" : company_dict
            }
            
        data_to_send['query'] = gearman_data.get("query","")                       
        if "company_coverage" in gearman_data:
            data_to_send['company_coverage'] = gearman_data.get('company_coverage',False)
            data_to_send['source_file_name'] = gearman_data.get("source_file_name","")
        # print "final data to send: ", output
        # raw_input("-=-=-=-=-=-")
        self.gm_client.submit_job(str(self.worker_names["people_accumulator"]), json.dumps(data_to_send), background = True)
        
        return json.dumps({})
        
    
    def fetchNameDesg(self, each_dct, person_name, person_desg, description, key_text="text1"):
        try:
            text = each_dct["text_data"].get(key_text, "")
            splitted_text = re.split(r"\n|,", text.lstrip('0123456789\n-.'))
            for ind, chunk in enumerate(splitted_text):
                if chunk.strip():
                    # #
                    pos_tag0 = nltk.pos_tag(chunk.strip().split(" "))
                    pos_tag0_lower = nltk.pos_tag(chunk.strip().lower().split(" "))
                    if ind == 0:
                        if pos_tag0 and pos_tag0[0][1] == "NNP" and pos_tag0_lower[0][1].startswith("NN"):
                            for chunk_elem in pos_tag0:
                                if not chunk_elem[1].startswith("NN"):
                                    break
                                person_name += " "+ chunk_elem[0]
                    if ind == 1:
                        if pos_tag0 and pos_tag0[0][1].startswith("NNP"):
                            person_desg = chunk
                        
                    if ind>1:
                        description+= " "+chunk
                                
        except Exception as e:
            print "Exception in fetchNameDesg", e, traceback.format_exc()
        
        if person_name:
            if self.validateDesg(person_name):
                person_name = ""
                
        return person_name, person_desg, description
    
    def descriptionAndDesg(self, each_dct, person_desg, description):
        text = each_dct["text_data"].get("text2", "")
        pos_tag_data = nltk.pos_tag(text.split())
        
        for ind, chunk_elem in enumerate(pos_tag_data):
            person_desg += " "+ chunk_elem[0]
            if chunk_elem[1] in ["DT", "VB", "VBZ", "VBD", "VBP", "VBG", "WDT", "WP", "WP$", "WRB"]:
                break
        if len (pos_tag_data[ind:])>1:
            description = text
        return person_desg, description
    
    
    def fetchDescription(self, each_dct, description, index, key_to_fetch):
        try:
            for iteration_num in range(len(each_dct[key_to_fetch].keys()))[index:]:
                key = "text"+str(iteration_num)
                if key in each_dct[key_to_fetch] and each_dct[key_to_fetch][key]:
                    description+= " "+each_dct[key_to_fetch][key]
        except Exception as e:
            print "Exception in fetchDescription", e
                
        return description
            
    def oneElementTag(self, each_dct, person_name, person_desg, description, text_key):
        person_name, person_desg, description = self.fetchNameDesg(each_dct, person_name, person_desg, description, text_key)
        return person_name, person_desg, description
    
    def mapImage(self, each_dct, person_name):
        # 
        img_src = ""
        try:
            img_lst = [{v: v.split("/")} for dct in each_dct["image_link"] for k,v in dct.items() if re.search(r"img", k)]
            person_name_token_pattern = re.compile(r'\b(?:%s)\b' % '|'.join(nltk.word_tokenize(person_name)[:1]), re.I)
            
            for each_img in img_lst:
                for img_k, img_v in each_img.items():
                    string_to_search = " ".join(img_v)
                    if re.search(person_name_token_pattern, string_to_search):
                        img_src = img_k
                        break
                if img_src: break
        except Exception as e:
            print "Exception in mapImage", e
        
        return img_src
            
    def jsonMapper(self, extracted_data):
        final_data = []
        counter = 0
        all_person_name = []
        
        for each_dct in extracted_data:
            person_name = ""
            person_desg = ""
            description = ""
            try:
                if len(each_dct["text_data"].keys()) == 1:
                    person_name, person_desg, description = self.oneElementTag(each_dct, person_name, person_desg, description, "text1")
                elif len(each_dct["text_data"].keys()) == 2:
                    text_keys = each_dct["text_data"].keys()
                    text_keys.sort()
                    for text_key in text_keys:
                        person_name, person_desg, description = self.oneElementTag(each_dct, person_name, person_desg, description, text_key)
                        if person_name: break

                    if not person_desg:
                        person_desg, description = self.descriptionAndDesg(each_dct, person_desg, description)
                        
                elif len(each_dct["text_data"].keys()) >2:
                    text_keys = each_dct["text_data"].keys()
                    text_keys.sort()
                    for text_key in text_keys:
                        person_name, person_desg, description = self.fetchNameDesg(each_dct, person_name, person_desg, description, text_key)
                        if person_name: break
                    description = self.fetchDescription(each_dct, description, 1, "text_data")

                if not description:
                    description = ""
                    description = self.fetchDescription(each_dct, description, 0, "bio_text")

            except Exception as e:
                print "Exception in json mapper", e
                
            counter+=1
            person_name = person_name.strip()
            # print "Before", person_name
            black_list_match = list(set((re.sub(" +", " ", person_name.lower())).split())&set(self.black_list_words))
            if person_name and person_name not in all_person_name and not black_list_match:
                print "===?>", person_name
                all_person_name.append(person_name)

                img_src = self.mapImage(each_dct, person_name)
                people_dct_format = {
                        "description": description.strip(),
                        "city" : "",
                        "reportsToId" : None,
                        "web_id" : 0,
                        "title" : person_desg.strip(),
                        "geography" : "",
                        "no_of_children" : 0,
                        "id" : 0,
                        "twitterHandle" : "",
                        "email" : "",
                        "source" : "official_website",
                        "linkedInUrl" : "",
                        "contact" : "",
                        "image_url" : img_src,
                        "country_code" : "",
                        "address" : "",
                        "department" : "People",
                        "fullName" : person_name.encode("ascii", "ignore") + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter),
                        "country" : "",
                        "children" : [],
                        "cxo" : True
                        }    

                final_data.append(people_dct_format)
        print json.dumps(final_data, indent=4 )
        return final_data
    
    def algoDecider(self, url, comp):
        
        class_name = ""
        tag_name = ""
        class_name_list = []
        repeatable_tag = ""
        repeatable_class = ""
        res = ""
        final_data = []
        print url
        try:
            try:
                res = requests.get(url, proxies=self.proxy_dict, timeout = 15)
            except Exception as e:
                print "Request Error", e
            if res:   
                soup = BeautifulSoup(res.content, "lxml")
                comments = soup.findAll(text=lambda text:isinstance(text, Comment))
                [comment.extract() for comment in comments]
                [s.extract() for s in soup(["script", "style", "footer", "DOCTYPE", "head", "!--...--", "em", "map", "area", "canvas", "figcaption", "audio", "source", "track", "video", "meta" , "base" , "basefont" , "noscript" , "applet" , "embed" ,"object" ,"param" ,"menu", "menuitem" , "nav"])]
                elements = soup(text=self.important_title_pattern)
                
                print "All found elements: ", elements
                if not elements:
                    print "Searching through other pattern"
                    elements = soup(text=self.other_title_pattern)
        
                for elem in elements:
                    class_name_list = [(p.get("class", []), p.name) for p in elem.find_parents()]
                    if class_name_list: break
                print "Found class name and tag name: ", class_name_list
                
                if len(class_name_list) >= 2:
                    repeatable_class = class_name_list[2][0]
                    repeatable_tag = class_name_list[2][1]
                    if not repeatable_class:
                        repeatable_class = class_name_list[1][0]
                        repeatable_tag = class_name_list[1][1]
                        
                    final_data = self.getDataFromRepeatableClass(repeatable_tag, repeatable_class, url, soup, comp)
                elif len(class_name_list) > 1:
                    repeatable_class = class_name_list[1][0]
                    repeatable_tag = class_name_list[1][1]
                    final_data = self.getDataFromRepeatableClass(repeatable_tag, repeatable_class, url, soup, comp)
        
                # print "TAG_NAME: ", tag_name
                # print "CLASS_NAME: ", class_name
                # print "REPEATABLE_CLASS", repeatable_class
                # print "REPEATABLE_TAG", repeatable_tag
        except Exception as er2:
            print "Error in algo decider: ", er2
        
        return final_data

    def findAnchor(self, soup, each, temp_dct):
        j = 0
        try:
            if "href" in each.attrs.keys():
                if each.attrs["href"]:
                    temp_dct["anchor_tag"].append({"anchor_tag0": each.attrs["href"]})
                    j+=1
        except Exception as anchor_err:
            print "Exception in href extraction from outer tag element: ", anchor_err
            
        try:
            if each.find("a") and each("a"):
                for inda, ancrdiv in enumerate(each("a")):
                    inda+=j
                    tmp_ancr_dct = {}
                    tmp_ancr_dct["anchor_tag"+str(inda)] = ancrdiv.get("href", "")
                    temp_dct["anchor_tag"].append(tmp_ancr_dct)
                    print_flag = True
                j = inda
        
            parent_list = [(each_parent.name, each_parent) for each_parent in each.find_parents()]
    
            for parent_tuple in parent_list:
                if parent_tuple[0] in ["a"] and parent_tuple[1]:
                    tmp_ancr_dct = {}
                    tmp_ancr_dct["anchor_tag"+str(j)] = parent_tuple[1].get("href", "")
                    temp_dct["anchor_tag"].append(tmp_ancr_dct)
        
        except Exception as anchor_err2:
            print "Exception in href extraction from inner tag element: ", anchor_err2
            
        return temp_dct
    
    def findBio(self, soup, each, temp_dct):
        try:
            if each:
                if not (len(each.find_previous_siblings()) >1) and each.find_previous_siblings() and each.find_previous_siblings()[0].attrs.get("class", []) != each.attrs.get("class", []):
                    for bind, prev_sibling in enumerate(each.find_previous_siblings()):
                        if prev_sibling:
                            temp_dct["bio_text"]["text"+str(bind)] = prev_sibling.text
                    
                if not (len(each.find_next_siblings()) >1) and each.find_next_siblings() and each.find_next_siblings()[0].attrs.get("class", []) != each.attrs.get("class", []):
                     for nind, next_sibling in enumerate(each.find_next_siblings()):
                        if next_sibling:
                            temp_dct["bio_text"]["text"+str(nind)] = next_sibling.text
        except Exception as bio_err:
            print "Exception in bio extraction", bio_err
        return temp_dct
    
    def findImage(self, soup, each, temp_dct):
        try:
            if each.find("img") and each("img"):
                for indi, imgdiv in enumerate(each("img")):
                    tmp_img_dct = {}
                    tmp_img_dct["img"+str(indi)] = imgdiv.get("src", "")
                    tmp_img_dct["alt"+str(indi)] = imgdiv.get("alt", "")
                    print_flag = True
                    temp_dct["image_link"].append(tmp_img_dct)
        except Exception as img_err:
            print "Exception in image link extraction", img_err
        return temp_dct
                        
    def findText(self, soup, each, temp_dct, repeatable_tag):
        try:
            #
            temp_list = []
            break_outer_loop = False
            parent_list_text = [(each_parent.name, each_parent) for each_parent in each.find_parents()]
            tr_flag = False
            table_div = ""
            tag = ""
            for pind, text_parent in enumerate(parent_list_text):
                if text_parent[0] in ["tr", "li"]:
                    tr_flag = True
                    tag = text_parent[0]
                    for next_p in parent_list_text[pind:]:
                        if next_p[0] in ["table", "ul"]:
                            table_div = next_p[1]
                            break
                    break
            if repeatable_tag in ["table", "ul"]:
                if repeatable_tag == "ul": tag = "li"
                elif repeatable_tag == "table": tag = "tr"
                tr_flag = True
                table_div = each

            if "text" in dir(each):
                print_flag = True
                
                if tr_flag and table_div:
                    for tr_data in table_div.find_all(tag):
                        i = 0
                        tr_temp_dct = self.initializeTempDct()
                        if "text" in dir(tr_data):
                            if tr_data.text.strip():
                                i+=1
                                tr_temp_dct["text_data"]["text"+str(i)] = re.sub( " +", " ", tr_data.get_text(strip=True, separator="\n"))
                                tr_temp_dct = self.findBio(soup, tr_data, tr_temp_dct)
                                # break_outer_loop = True
                                temp_list.append(tr_temp_dct)
                else:
                    i=0
                    for each_elem in each.contents:
                        if "text" in dir(each_elem):
                            if each_elem.text.strip():
                                i+=1
                                temp_dct["text_data"]["text"+str(i)] = re.sub( " +", " ", each_elem.get_text(strip=True, separator="\n"))
        except Exception as text_err:
            print "Exception in text extraction", text_err
            
        return temp_dct, break_outer_loop, temp_list

    def initializeTempDct(self):
        temp_dct = {}
        temp_dct["alt_name"] =  ""
        temp_dct["image_link"] = []
        temp_dct["anchor_tag"] = []
        temp_dct["text_data"] = {}
        temp_dct["bio_text"] = {}
        
        return temp_dct
    
    def dictCreater(self, soup, each, repeatable_tag, final_data):
        #
        temp_dct = self.initializeTempDct()
        temp_dct = self.findAnchor(soup, each, temp_dct)
        temp_dct = self.findBio(soup, each, temp_dct)
        temp_dct = self.findImage(soup, each, temp_dct)
        temp_dct, break_outer_loop, temp_list  = self.findText(soup, each, temp_dct, repeatable_tag)
        if temp_list:
            final_data.extend(temp_list)

        if any(value for value in temp_dct.values()):
            final_data.append(temp_dct)

        return final_data, break_outer_loop

    def getHighestFreqTag(self, each):
        #
        highest_frequency_tag = ""
        try:
            childrens = [k.name for k in each.children if k.name]
            tag_dict = dict(Counter(childrens))
            print "All tags: ", tag_dict
            top_tags = {}
            for k,v in tag_dict.iteritems():
                if v>3: top_tags.update({k:v})
            print "top tags", top_tags
            
            highest_frequency_tag_list = sorted(top_tags.iteritems(), key=lambda x:-x[1])[:1]
            if highest_frequency_tag_list:
                for k in each.children:
                    if k.name == highest_frequency_tag_list[0][0]:
                        highest_frequency_tag = highest_frequency_tag_list[0][0]
           # 
        except Exception as e:
            print "Exception in getHighestFreqTag", e
        return highest_frequency_tag

    def getDataFromRepeatableClass(self, repeatable_tag, repeatable_class, url, soup, comp):
        if not repeatable_class: repeatable_class = [""]
        #
        try:
            if repeatable_tag:
                final_data = []
                break_outer_loop = False
                for ind, each in enumerate(soup.find_all(repeatable_tag, {"class": " ".join(repeatable_class)})):
                    try:
                        highest_frequency_tag = self.getHighestFreqTag(each)
                        
                        if highest_frequency_tag and highest_frequency_tag not in ["table", "li", "tr", "td", "ul"]:
                            for elem in each.findAll(highest_frequency_tag):
                                final_data, break_outer_loop = self.dictCreater(soup, elem, repeatable_tag, final_data)
                                #
                                if break_outer_loop: break
                            if break_outer_loop: break
                        else:
                            final_data, break_outer_loop = self.dictCreater(soup, each, repeatable_tag, final_data)
                        
                        if break_outer_loop: break
                    except Exception as e:
                        print "Type Error", e, type(each)

                # with open("people/crawled_data/"+comp+".json", "w") as df:
                #     json.dump(final_data, df, indent = 4)

        except Exception as er:
            print "Exception in getDataFromRepeatableClass: ", er
        
        return final_data
    

    def getDesgNames(self):
        all_positions = []
        try:
            with open("all_people_data.json", "r") as ef:
                for ind, people_dct in enumerate(ef):
                    print ind
                    dct = json.loads(people_dct)
                    if "info" in dct :
                        if "profile" in dct["info"] and "position" in dct["info"]["profile"] and dct["info"]["profile"]["position"]:
                            all_positions.append(dct["info"]["profile"]["position"].strip())
                        # if "experience" in dct["info"]:
                        #     for exp_dct in dct["info"]["experience"]:
                        #         if "position" in exp_dct and exp_dct["position"]:
                        #             all_positions.append(exp_dct["position"].strip())
                    
            # 
            all_positions = list(set(all_positions))
            with open("all_people_designations.json", "w") as df: json.dump(all_positions, df, indent = 4)
        except Exception as e1:
            print "Exception in getDesgNames", e1
    
    def cleanDesignations(self):
        final_list = []
        try:
            blacklist = ["Mr.", "Mrs", "Sir", "Sale", "events", "Voice", "Boieng", "Office", "Mumbai", "Iran", "Genius", "System"]
            with open("all_people_designations.json", "r") as df:
                list_data = json.load(df)
                for desg in list_data:
                    desg = desg.encode("ascii", "ignore")
                    if desg and len(desg)>2 and not desg.islower():
                        splitted_desg = re.split(",|\-", desg)
                        desg_part = splitted_desg[0]
                        if desg_part and not desg_part.isdigit() and desg_part.count(desg_part[0]) != len(desg_part) and desg_part not in blacklist and len(desg_part.strip())>2:
                            desg_part = re.sub("\*|\(|\)|\?|\\|\^|\@|\!|\#|\+|\=|\`|\.|\:|\&|\/", " ", desg_part.strip())
                            desg_part = re.sub(" +", " ", desg_part)
                            # desg_part = re.escape(desg_part.strip())
                            final_list.append(desg_part.strip())
            final_list = list(set(final_list))
            final_list.sort(key=len, reverse=True)
            with open("cleaned_designations.json", "w") as cf: json.dump(final_list, cf, indent = 4)
        except Exception as e1:
            print "Exception in cleanDesignations", e1
                        

if __name__ == '__main__':
    
    obj = ExtractPeopleFromWeb()
    # while True:
    #     obj.validateDesg(raw_input("T: "))
    # obj.jsonMapper("")
    print "Website people listening..."
    obj.gm_worker.work()
    # while True:
        # obj.main(raw_input("Company Name: "))
    
    # obj.getDesgNames()
    # obj.cleanDesignations()
    
    dct = {
        # "tata ltd":"https://www.tatacommunications.com/about/leadership/",
        # "oracle":"https://www.oracle.com/corporate/executives/board-of-directors.html",
        # "hdfc":"https://www.hdfc.com/board-of-directors",
        # "hdfcergo":"http://hdfcergo.com/about-us/board-of-directors.html",
        # "netflix":"http://media.netflix.com/en/management-team",
        # "ir.netflix":"http://ir.netflix.com/management.cfm",
        # "tatacomm":"https://www.tatacommunications.com/about/leadership/",
        # "pepsico":"http://www.pepsico.com/company/leadership",
        # "experianplc":"https://www.experianplc.com/about-us/board-and-senior-management/",
        # "cielotalent":"http://www.cielotalent.com/about-us/leadership/",
        # "falabella":"http://www.falabella.com/static/staticContent/content/minisitios/Inversionistas/memoriaWeb/2012/falabella-eng/the-company/management/index.html", #not working
        # "cocacola":"http://www.coca-colacompany.com/our-company/leadership",
        # "pandora":"http://investor.pandora.com/management",
        # "equifax": "https://www.equifax.com/about-equifax/corporate-leadership/",
        # "intuit":"https://www.intuit.com/company/executives/", #not working
        # "baidu":"http://ir.baidu.com/Mobile.view?c=188488&d=11&v=100",
        # "mastercard":"https://www.mastercard.us/en-us/about-mastercard/who-we-are/executive-management.html",
        # "perrigo":"https://www.perrigo.com/about/perrigo-management.aspx",
        # "visa":"http://investor.visa.com/corporate-governance/board-of-directors/default.aspx", # not working
        # "shimano":"http://www.shimano.com/en/company/executives.html",
        # "expediainc":"http://www.expediainc.com/about/leadership/",
        # "genmab":"http://www.genmab.com/about-us/senior-leadership",
        # "almarai":"https://www.almarai.com/en/about/board-of-directors",
        # "coloplast":"https://www.coloplast.com/about-coloplast/management1/",
        # "autodesk":"https://www.autodesk.com/company/newsroom/corporate-info/executive-bios",
        # "incyte":"https://www.incyte.com/who-we-are/our-leadership.aspx", # not working
        # "netflix":"https://media.netflix.com/en/management-team",
        # "exide":"https://www.exide.com/en/leadership",
        # "airtel":"https://www.exide.com/en/leadership",
        # "adityabirla":"http://www.adityabirla.com/about-us/leadership-team",
        # "reliance":"http://www.ril.com/Careers/MeetourPeople.aspx",
        # "onida":"http://www.onida.com/board-of-directors",
        # "mondeleze":"http://www.mondelezinternational.com/about-us/our-management-team",
        # "westernunion":"https://corporate.westernunion.com/leadership.html",
        # "cybage":"http://www.cybage.com/company/leadership",
        # "htc":"http://investors.htc.com/phoenix.zhtml?c=148697&p=irol-govorganizationchart",
        # "ai":"http://www.airindia.in/board-of-directors.htm",
        # "capita":"http://www.capita.com/about-us/about-the-board/",
        # "rbi":"http://www.investor.rbi.com/en/executive-team.aspx",
        # "tableau":"https://www.tableau.com/about/leadership",
        # "salesforce":"https://www.salesforce.com/eu/company/leadership/executive-team/",
        # "redhat":"https://www.redhat.com/en/about/company/leadership",
        # "sandisk": "https://www.sandisk.com/management",
        # "intel":"https://newsroom.intel.com/biographies/board-of-directors/",
        # "zeeentertainament": "https://www.zeeentertainment.com/about-us/about-us-leadership/",
        # "blackberry":"https://us.blackberry.com/company/newsroom/executive-team",
        # "milton":"http://www.milton.edu/about/milton-leadership/", # not working
        # "amd":"http://www.amd.com/en-us/who-we-are/corporate-information/leadership", #not working
        # "ubisoft":"https://www.ubisoft.com/en-US/company/investor_center/governance.aspx", #not working
        # "nokia":"https://www.nokia.com/en_int/investors/corporate-governance/group-leadership-team", # not working
        # "abott":"http://www.abbott.com/corpnewsroom/utilities/executive-team.html", # not working
        # "samsung": "http://www.samsung.com/us/aboutsamsung/samsung_electronics/management/usexecutiveteam.html", # not working
        # "honeywell": 'https://www.honeywell.com/who-we-are/leadership',
        # "larsentoubro":'http://www.larsentoubro.com/corporate/about-lt-group/leadership/',
        # "hindalco":'http://www.hindalco.com/about-us/management-team/company-leadership-teams',
        # "havells":'http://www.havells.com/en/aboutus/directors.html',     
        # "zeeentertainment":'https://www.zeeentertainment.com/about-us/about-us-leadership/',
        # "tvsmotor":'https://www.tvsmotor.com/directors',
        # "hcl":'http://www.hcl.com/leadership',
        # "hdfcbank":'https://www.hdfcbank.com/aboutus/cg/Profiles_of_Directors.htm',
        # "kotak":'https://assetmanagement.kotak.com/management',
        # "emamiltd":'http://www.emamiltd.in/about-us/bod-management-team.php',
        # "bergerpaints":'https://www.bergerpaints.com/about-us/management-team.html',
        # "axisbank":'https://www.axisbank.com/about-us#board-of-directors',
        # "logitech":'http://ir.logitech.com/corporate-governance/management-team/default.aspx',
        # "accenture":'https://www.accenture.com/us-en/company-leadership',
        # "nasa":'https://www.nasa.gov/offices/hsf/members/index.html',
        # "gm":'https://www.gm.com/company/leadership/corporate-officers.html',
        # "pepsico":'http://www.pepsico.com/company/leadership',
        # "techmahindra":'https://www.techmahindra.com/General/leaders.aspx',
        # "genpact":'http://www.genpact.com/about-us/management-team',
        # "cisco":'https://www.cisco.com/c/en_in/about/executive-profiles.html',
        # "motorola":'https://www.motorola.com/us/about/motorola-executive-team',
        # "britannia":'http://britannia.co.in/about-us/leadership',
        # "dell":'http://www.dell.com/learn/us/en/uscorp1/about-dell-leadership',
        # "mindtree":'https://www.mindtree.com/about-us/leadership',
        # "ford":'http://shareholder.ford.com/corporate-governance/executive-team',
        # "goindigo":'https://www.goindigo.in/about-us/leadership-team.html',
        # "mahindra":'http://www.mahindra.com/about-us/leaders',
        # "cellogroup":'https://www.cellogroup.com/cello-leadership/',
        # "apple":'https://www.apple.com/leadership/',
        # "hondatrading":"http://asia.hondatrading.com/en/about_us/management/index.html", #President & CEO
        # "bajajauto":"https://www.bajajauto.com/about-us/our-team",  #Executive Director
        # "vodafone":"https://www.vodafone.in/about-us/management-team", #Managing Director & CEO
        # "wipro":"https://www.wipro.com/leadership/", #Chairman
        # "infosys":"https://www.infosys.com/about/management-profiles/", #Chairman of the Board
        # "harman":"http://www.harman.in/about-us/corporate-executive-team/executive-committee/",
        # "morganstanley":"https://www.morganstanley.com/about-us-governance/board",
        # "fasttrackdcn":"http://www.fasttrackdcn.net/organization/",
        # "tatamotors":"http://www.tatamotors.com/about-us/leadership/", #Non-Executive Director and Chairman
        # "cnpc":"http://www.cnpc.com.cn/en/topmanagement/topmanagement.shtml",
        # "walmart":"https://corporate.walmart.com/our-story/leadership", #President and CEO, Walmart
        # "toyota":"http://corporatenews.pressroom.toyota.com/corporate/biographies",
        # "jpmorganchase":"https://www.jpmorganchase.com/corporate/About-JPMC/operating-committee.htm", #Secretary
        # "nestle":"http://www.nestle.com/aboutus/management/executiveboard",
        # "siemens":"https://www.siemens.com/global/en/home/company/about/management.html",
        # "hitachi":"http://www.hitachi.com/corporate/about/officers/index.html",
        # "tescoplc":"https://www.tescoplc.com/about-us/board-and-executive-committee/executive-committee/", #Group Chief Executive
        # "sony":"https://www.sony.net/SonyInfo/CorporateInfo/executive/", #Chairman of the Board
        # "panasonic":"https://www.panasonic.com/global/corporate/profile/executives.html", #Director, Chairman of the Board
        # "target":"https://corporate.target.com/press/leadership", #Board Chairman and CEO
        # "unilever":"https://www.unilever.com/about/who-we-are/our-leadership/", #Chief Executive Officer #not working
        # "pepsico":"http://www.pepsico.com/company/leadership", #Chairman and Chief Executive Officer
        # "thewaltdisneycompany":"https://thewaltdisneycompany.com/about/", #Chairman and Chief Executive Officer
        # "fedex":"http://about.van.fedex.com/our-story/leadership/", #Chairman and CEO
        # "volvocars":"https://group.volvocars.com/company/board-of-directors", #Chairman of the Board of Directors
        # "autonation":"http://investors.autonation.com/phoenix.zhtml?c=85803&p=irol-govmanage", #Central Region President
        # "randstadusa":"https://www.randstadusa.com/about/leadership/", #President
        # "fb":"https://investor.fb.com/corporate-governance/?section=board",
        # "godrejcp":'http://www.godrejcp.com/leadership-team.aspx',
        # "eicher":'http://www.eicher.in/board-of-directors'
    }
    # for comp, url in dct.items():
    #     extracted_dct = obj.algoDecider(url, comp)
    #     datas = obj.jsonMapper(extracted_dct)
    #     with open("mapped_data/"+comp+".json", "w") as f:
    #         json.dump(datas, f, indent =4)
        

# https://www.oracle.com/corporate/executives/board-of-directors.html
# https://www.hdfc.com/board-of-directors
# http://hdfcergo.com/about-us/board-of-directors.html
# http://oracle.com/corporate/executives/board-of-directors.html
#         
# http://media.netflix.com/en/management-team
# http://ir.netflix.com/committees.cfm?bio=3562
# http://ir.netflix.com/management.cfm

        
        
        
        
        
