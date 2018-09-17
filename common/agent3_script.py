import random, os
import json, re, pymongo
import requests,traceback
from bs4 import BeautifulSoup
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
import time,datetime
from dateutil import relativedelta
import pickle
from copy import deepcopy
from fuzzywuzzy import fuzz
from collections import OrderedDict
from helper.cleaner import Cleaner
from common.network_IO_requests import Helper

class Agent3Functions(Helper):
    def __init__(self):
        super(Agent3Functions, self).__init__()
        self.username = "tanvi.anand@tatacommunications.com"
        self.passwd = "Coldplay2017"
        self.proxy_dict = GetProxyClass().getProxy()
        # self.received_session = requests.Session()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            mongo_client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_client = pymongo.MongoClient()
        # mongo_client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        MONGO_DB = "tata_company_data"
        self.mongo_db = mongo_client[MONGO_DB]
        self.mongo_obj = MongoGetStore()
        self.cleaner_obj = Cleaner()
        # self.fetchData()
        # self.readData()
        user_agents_list = [
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2227.0 Safari/537.36"

                ]
        self.user_agent = random.choice(user_agents_list)
        self.headers = {
                'Connection':'close',
                "User-Agent": self.user_agent
                }
        # self.agent3Login()
        # self.getSession()
        with open('recent_development/agent3topic_of_interest.json') as f:
            self.interest_topics = json.load(f)
        self.interest_ids = [i["id"] for i in self.interest_topics]
        # self.topics_map = self.updateTopicsMapp()
        self.comp_id_list = list(self.mongo_db["agent3CompaniesMap"].find())
        self.sample_mongo_person = self.mongo_db["agent3employees"].find_one()
        if self.sample_mongo_person and "_id" in self.sample_mongo_person:
            del self.sample_mongo_person["_id"]

    def getSession(self):
        session_alive = False
        session = ""
        try:
            if os.path.exists('common/session_files/agent3session'):
                with open('common/session_files/agent3session') as f:
                    session = pickle.load(f)
                    print "agent 3 session found and loaded"
                session_alive = self.loginTester(session)
            if not session_alive:
                print "session is expired !!!, getting new session"
                session = self.agent3Login()
        except Exception:
            print "ERROR in getSession : ",traceback.format_exc()
        return session

    def loginTester(self, session):
        print "in agent 3 loginTester"
        session_alive = False
        try:
            url = "https://tata.agent3.net/api/keywords"
            res = session.get(url, headers=self.headers, proxies = self.proxy_dict)
            if res.status_code == 200:
                session_alive = True
                print "loaded session is alive"
        except Exception:
            print "\nError in loginTester : \n",traceback.format_exc()
        return session_alive

    def agent3Login(self):
        session = requests.Session()
        try:
            self.profile_counter = 0
            self.csrf_token = ""
            print "in login>>>"
            url_1 = "https://tata.agent3.net/"

            #--------- getting tokens 1 start --------------
            print "hitting First URL, getting tokens"
            res = session.get(url_1, headers=self.headers, proxies = self.proxy_dict)
            html = res.content
            soup = BeautifulSoup(html,'lxml')
            raw_data = soup.find(id="modelJson").text
            data = json.loads(raw_data.strip().replace("&quot;",'"'))
            xsrf = data["antiForgery"]["value"]
            requestid = data["requestId"]
            signin_token = data["custom"]["signin"]
            #--------- getting tokens 1 end --------------

            # print json.dumps(data, indent = 4)
            #
            payload = {
                "idsrv.xsrf" : xsrf,
                "username" : self.username,
                "password" : self.passwd
            }

            #--------- getting tokens 2 start --------------
            print "hitting 2nd URL, getting tokens"
            url_2 = "https://tata.login.agent3.net/ids/login?signin=" + signin_token
            res = session.post(url_2, headers=self.headers, data = payload, proxies = self.proxy_dict)
            html = res.content
            soup = BeautifulSoup(html,'lxml')
            nonce_token = re.search(r"nonce=(\d+)", res.url)
            nonce_token = nonce_token.group(1)
            id_token = soup.find("input",{"name":"id_token"}).attrs["value"]
            access_token = soup.find("input",{"name":"access_token"}).attrs["value"]
            token_type = soup.find("input",{"name":"token_type"}).attrs["value"]
            expires_in = soup.find("input",{"name":"expires_in"}).attrs["value"]
            scope = soup.find("input",{"name":"scope"}).attrs["value"]
            state = soup.find("input",{"name":"state"}).attrs["value"]
            session_state = soup.find("input",{"name":"session_state"}).attrs["value"]
            #--------- getting tokens 2 end --------------

            print "hitting 3rd URL"
            url_3 = "https://tata.login.agent3.net/ids/connect/authorize?state=" + state + "&nonce=" + nonce_token + "&client_id=agent3-webapp&redirect_uri=https%3A%2F%2Ftata.agent3.net%2Fauth%2Fcallback&response_type=id_token%20token&scope=openid%20openid%20profile%20email%20agent3&response_mode=form_post"
            res = session.get(url_3, headers=self.headers, proxies = self.proxy_dict)

            print "hitting 4th URL"
            url_4 = "https://tata.login.agent3.net/ids/assets/app.FormPostResponse.js"
            res = session.get(url_4, headers=self.headers, proxies = self.proxy_dict)

            print "hitting 5th URL"
            url_5 = "https://tata.agent3.net/auth/callback"

            payload = {
                "id_token" : id_token,
                "access_token" : access_token,
                "token_type" : token_type,
                "expires_in" : expires_in,
                "scope" : scope,
                "state" : state,
                "session_state" : session_state
            }
            res = session.post(url_5, headers=self.headers, data = payload, proxies = self.proxy_dict)


            # test_url = "https://tata.agent3.net/api/accounts/all"
            # res = session.get(test_url, headers=self.headers, proxies = self.proxy_dict)
            # data = res.json()

            if res.status_code == 200:
                print "\nLogin successful ...!!!\n", "api access code : ", res.status_code
            else:
                print "\nLogin NOT successful ...!!!\n", "api access code : ", res.status_code
            # with open("recent_development/agent3session", "w") as f:
            #     pickle.dump(session, f)

        except Exception:
            print "ERROR in Agent 3 Login : ", traceback.format_exc()
        return session


    def saveJson(self, file_name, data):
        folder = "./recent_development/agent3data/"
        if not os.path.exists(folder):
            os.makedirs(folder)
        file_path = folder + file_name + ".json"
        with open(file_path, 'w') as f:
            json.dump(data, f, indent = 4)

    def getDateList(self):

        date_list = []
        try:
            url = "https://tata.agent3.net/api/intent/weeks?limit=1000"
            res = self.received_session.get(url, headers=self.headers, proxies = self.proxy_dict)
            date_list = res.json()
        except Exception:
            print "\nError in getDateList\n",traceback.format_exc()
        return date_list

    def readJson(self, file_name):
        data = []
        try:
            with open("./common/agent3data/" + file_name + ".json") as f:
                data = json.load(f)
        except Exception:
            print "ERROR in readJson\n",traceback.format_exc()
        return data

    def saveAllPeople(self, session):
        print "in saveAllPeople"
        try:
            print "job started on : ",datetime.datetime.now().strftime("%d, %b %Y at %H:%M:%S")
            a= time.time()
            employees_map = self.hitAllPeopleApi(session)
            print "time taken to hit API : ",time.time() - a
            if employees_map:
                [i.update({"crawled_time" : int(time.time())}) for i in employees_map]
                a= time.time()
                batch = []
                for index,emp in enumerate(employees_map):
                    batch.append(emp)
                    if len(batch) > 9 or (index == len(employees_map) - 1):
                        bulk_op = self.mongo_db["agent3employees"].initialize_ordered_bulk_op()
                        for item in batch:
                            bulk_op.find({'id': item["id"]}).upsert().update({'$set':item})
                        bulk_op.execute()
                        batch = []
                        time.sleep(2)
                        # print "batch : ",index + 1, "time elapsed",str(datetime.timedelta(seconds=time.time() - a))
                print "time taken to saveData in mongo : ",time.time() - a
                print "job completed on : ",datetime.datetime.now().strftime("%d, %b %Y at %H:%M:%S")
                print "-*"*30
                self.sample_mongo_person = employees_map[0]
                # print "sample mongo person after :", json.dumps(self.sample_mongo_person, indent = 4)
        except Exception:
            print "ERROR in saveCompaniesMapping : ",traceback.format_exc()

    def hitAllPeopleApi(self, session):
        people_data = []
        try:
            url = "https://tata.agent3.net/api/executives/all"
            res = session.get(url, headers=self.headers, proxies = self.proxy_dict, timeout = 10)
            people_data = res.json()
            people_data = people_data.get("results", [])
        except Exception:
            print "\nError in hitPeopleApi\n",traceback.format_exc()
        return people_data

    def getPeopleList(self, agent3_comp_id):
        employees = []
        try:
            employees = list(self.mongo_db["agent3employees"].find({"accounts" : {"$in":[agent3_comp_id]}}))
        except Exception:
            print "ERROR in getPeopleList",traceback.format_exc()
        return employees

    def updateAllPeople(self, session):
        try:
            doc = {}
            print "sample mongo person before :", json.dumps(self.sample_mongo_person, indent = 4)
            if self.sample_mongo_person:
                doc = self.sample_mongo_person
            else:
                print "Warning : No agent3employees collection data found in mongo"
            if doc and "crawled_time" in doc:
                last_crawl_time = doc["crawled_time"]
                time_now = int(time.time())
                time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                time_diff = time_diff.days
                if time_diff > 7:
                    print "Going for recrawl ..."
                    self.saveAllPeople(session)
            else:
                print "Going to hit Companies map API for the First time"
                self.saveAllPeople(session)
        except Exception:
            print "ERROR in updateCompanyMapp : \n",traceback.format_exc()

    def adjustApiDates(self,data):
        output = deepcopy(data)
        try:
            for item in data:
                curr_date = item['week'].split("T")[0]
                curr_timestamp = item['week'].split("T")[-1]
                curr_date = datetime.datetime.strptime(curr_date, '%Y-%m-%d')
                curr_date = curr_date + datetime.timedelta(days=(curr_date.weekday())) #to get next saturday from curr_date coz this is what shown on Agent3 trending graph
                curr_date = curr_date.strftime("%Y-%m-%d")
                item['week'] = curr_date + "T" + curr_timestamp
        except Exception:
            print "ERROR in adjustApiDates", traceback.format_exc()
        output = data
        return output

    def hitAllTopicsApi(self, agent3_id):
        output = []
        try:
            date = datetime.datetime.now()
            idx = (date.weekday() -6 ) % 7 #SUN = 0 .. SAT = 6
            date = date - datetime.timedelta(days=idx+7) # to get date of the sunday b4 last sunday, i.e. last to last week's sunday
            date = date.strftime("%Y-%m-%d")

            url = "https://tata.agent3.net/api/intent/results/week/" + date + "/account/" + agent3_id
            res = self.received_session.get(url, headers=self.headers, proxies = self.proxy_dict)
            snapshot = res.json()
            snapshot = self.adjustApiDates(snapshot)
            output = snapshot
        except Exception:
            print "ERROR in hitAllTopicsApi", traceback.format_exc()
        return output



    # def intentSnapshotnAllTopics(self, agent3_id, topics_list = []):
    #     output = []
    #     try:
    #
    #         date = datetime.datetime.now()
    #         idx = (date.weekday() -6 ) % 7 #SUN = 0 .. SAT = 6
    #         date = date - datetime.timedelta(days=idx+7) # to get date of the sunday b4 last sunday, i.e. last to last week's sunday
    #         date = date.strftime("%Y-%m-%d")
    #         topics_string = ""
    #         for index,item in enumerate(topics_list):
    #             if (index + 1) < len(topics_list):
    #                 topics_string += item + "&keywords="
    #             else:
    #                 topics_string += item
    #
    #
    #         if topics_list:
    #             url = "https://tata.agent3.net/api/intent/results/week/" + date + "/account/" + agent3_id + "?keywords=" + topics_string
    #         else:
    #             url = "https://tata.agent3.net/api/intent/results/week/" + date + "/account/" + agent3_id
    #         res = self.received_session.get(url, headers=self.headers, proxies = self.proxy_dict)
    #         snapshot = res.json()
    #         snapshot = self.adjustApiDates(snapshot)
    #     except Exception:
    #         print "\nError in intentSnapshotnAllTopics : \n",traceback.format_exc()
    #     return snapshot

    def getTopicsMapping(self):
        topics_map = []
        try:
            url = "https://tata.agent3.net/api/keywords"
            res = self.received_session.get(url, headers=self.headers, proxies = self.proxy_dict)
            if "json" in dir(res):
                topics_map = res.json()
                topics_map = topics_map.get("results", [])
        except Exception:
            print "\nError in getRegionsmapping : \n",traceback.format_exc()
        return topics_map


    def getNextSunday(self, from_date = datetime.datetime.now()):
        # from_date = datetime.datetime.now()
        start = from_date - datetime.timedelta((from_date.weekday() + 1) % 7)
        # sat = start + relativedelta.relativedelta(weekday=relativedelta.SA(-1))
        sun = start + relativedelta.relativedelta(weekday=relativedelta.SU(+1))
        return sun

    def addSpikeInfo(self, trending_data):
        output = deepcopy(trending_data)
        try:
            for topic, data in trending_data.iteritems():
                previous_score = "NA"
                for item in data:
                    if previous_score == "NA":
                        item["diff_percent"] = 0
                        item["diff_slope"] = 0
                    else:
                        if not item['score']:
                            item['score'] = 0
                        if not previous_score:
                            previous_score = 0
                        item["diff_percent"] = (item['score'] - previous_score)
                        item["diff_slope"] = item["diff_percent"]/12.5
                    item["above_engg_pt"] = False
                    if item['score'] > 50:
                        item["above_engg_pt"] = True
                    previous_score = item['score']
        except Exception:
            print "ERROR in addSpikeInfo",traceback.format_exc()
        output = trending_data

        return output

    def getAllTopicsData(self, agent3_id):
        output = []
        try:
            collection_name = "agent3TopicScores"
            doc = self.mongo_obj.getAgent3Data(agent3_id, collection_name)
            if doc:
                if "crawled_time" in doc:
                    last_crawl_time = doc["crawled_time"]
                    # last_crawl_time = 1501686234 #epoch time of 2nd August, 2017
                    time_now = int(time.time())
                    time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                    time_diff = time_diff.days
                    if time_diff > 7:
                        print "found old data, hitting API again..."
                        doc = self.hitAllTopicsApi(agent3_id)
                        self.mongo_obj.saveAgent3Data(agent3_id, collection_name, doc)
                    else:
                        print "data received from Mongo..."
                else:
                    print "ERROR ... !!! \nInconsistent data encountered in agent3TopicScores collection, 'crawled_time' key missing"
            else:
                doc = self.hitAllTopicsApi(agent3_id)
                self.mongo_obj.saveAgent3Data(agent3_id, collection_name, doc)
            output = doc
        except Exception:
            print "\nError in intentSnapshotnAllTopics : \n",traceback.format_exc()
        return output

    def setSession(self, session):
        self.received_session = session

    def hitTopicsMappingApi(self, session):
        topics_map = {
            "data" : [],
            "crawled_time" : int(time.time())
            }
        try:
            url = "https://tata.agent3.net/api/keywords"
            res = session.get(url, headers=self.headers, proxies = self.proxy_dict)
            res = res.json()
            res = res.get("results", [])
            topics_map["data"] = res
        except Exception:
            print "\nError in getRegionsmapping : \n",traceback.format_exc()
        return topics_map

    def updateTopicsMapp(self, session):
        doc = []
        try:
            if os.path.exists("recent_development/agent3data/topics_map.json"):
                with open("recent_development/agent3data/topics_map.json") as f:
                    doc = json.load(f)
                if doc and "crawled_time" in doc:
                    last_crawl_time = doc["crawled_time"]
                    time_now = int(time.time())
                    time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                    time_diff = time_diff.days
                    if time_diff > 7:
                        doc = self.hitTopicsMappingApi(session)
                        if "data" in doc and doc["data"]:
                            self.saveJson("topics_map", doc)
                        print "Crawled new topics map and saved in json ..."
            else:
                doc = self.hitTopicsMappingApi(session)
                if "data" in doc and doc["data"]:
                    self.saveJson("topics_map", doc)
                print "Crawled topics map for first time"
            doc = doc["data"]
        except Exception:
            doc = []
            print "ERROR in updateTopicsMapp ", traceback.format_exc()
        return doc

    def addTopicNames(self, data_list):
        output = deepcopy(data_list)
        try:
            for item in data_list:
                topic_id = item["keyword"]
                topic_name = next((i["name"] for i in self.topics_map if i["id"] == topic_id),"")
                if topic_name:
                    item["topic_name"] = topic_name
                else:
                    print "ERROR : no topic name found for the Agent 3 ID"
            output = data_list
        except Exception:
            print "ERROR in addTopicNames : ",traceback.format_exc()
        return output

    def hitTrendingApi(self, agent3_id, topics_list, session):
        res = []
        output = {}
        try:

            print "in hitTrendingApi ... "
            to_date = self.getNextSunday()
            from_date = (to_date - relativedelta.relativedelta(weeks=+9)).strftime("%Y-%m-%d")
            to_date = to_date.strftime("%Y-%m-%d")

            topics_string = ""
            for index, item in enumerate(topics_list):
                if (index + 1) < len(topics_list):
                    topics_string += item + "&keywords="
                else:
                    topics_string += item
            url = "https://tata.agent3.net/api/intent/results/account/" + agent3_id + "/trending?fromWeek="+ from_date +"&toWeek="+ to_date +"&keywords=" + topics_string
            # url = "https://tata.agent3.net/api/intent/results/account/" + company_id + "/trending?fromWeek=" + from_date + "&toWeek=" + to_date #+ ??? what if drop the keywords"&keywords=DFj7qbQ6hEeUZTDU7ze6JQ&keywords=C6wscqcmXEyc14N4qAMfJA"
            res = session.get(url, headers=self.headers, proxies = self.proxy_dict)
            if res.status_code != 200:
                if res.status_code == 401:
                    print "ERROR : Unauthorised Access on agent 3, Please check the agent3 session supplied by source_login worker."
                else:
                    print "ERROR : Unable to access Agent3 API, Reason :",res.reason,"response code :", res.status_code
            else:
                res = res.json()
                if res:
                    # res = map(dict, set(tuple(i.items()) for i in res)) #coz sometimes duplicate dictionaries  are received by the API
                    res = OrderedDict((frozenset(item.items()),item) for item in res).values()
                    res = self.adjustApiDates(res)
                    res = self.addTopicNames(res)
                    for item in res:
                        if item['keyword'] not in output:
                            output[item['keyword']] = []
                        output[item['keyword']].append(item)
                    output = self.addSpikeInfo(output)

            # self.received_session.close()
        except Exception:
            print "ERROR in hitTrendingApi",traceback.format_exc()
        return output

    def getTrending(self, agent3_id, comp_name, topics_list, session):
        # note: the api data has dates 1 week older but on agent 3 UI it is shown as expected,
        # so added a function to adjust dates
        output = {}
        try:
            print "in getTrending Data..."
            collection_name = "agent3TrendingScores"
            doc = self.mongo_obj.getAgent3Data(agent3_id, collection_name)
            if doc:
                if "crawled_time" in doc:
                    last_crawl_time = doc["crawled_time"]
                    # last_crawl_time = 1501686234 #epoch time of 2nd August, 2017
                    time_now = int(time.time())
                    time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                    time_diff = time_diff.days
                    if time_diff > 7:
                        print "found old data, hitting API again..."
                        doc = self.hitTrendingApi(agent3_id, topics_list, session)
                        if doc:
                            self.mongo_obj.saveAgent3Data(agent3_id, comp_name, collection_name, doc)
                    else:
                        print "data received from Mongo..."
                else:
                    print "ERROR ... !!! \nInconsistent data encountered in agent3TopicScores collection, 'crawled_time' key missing"
            else:

                doc = self.hitTrendingApi(agent3_id, topics_list, session)
                if doc:
                    self.mongo_obj.saveAgent3Data(agent3_id, comp_name, collection_name, doc)
            if "_id" in doc:
                del doc["_id"]
            if "topic_data" in doc:
                output = doc["topic_data"]
            else:
                output = doc
        except Exception:
            print "ERROR in getTrending",traceback.format_exc()
        return output

    def getTopTopics(self, all_topic_list):
        print "in getTopTopics"
        all_topic_list = sorted(all_topic_list, key = lambda x:x["score"], reverse = True)
        all_topic_list = all_topic_list[:20]

    def processDates(self, graph_data):
        output = deepcopy(graph_data)
        try:
            for k,v in graph_data.iteritems():
                for item in v:
                    item["week"] =  item["week"].split("T")[0]
                    item["week"] = datetime.datetime.strptime(item["week"], '%Y-%m-%d').strftime('%d %b %Y')

            output = graph_data
        except Exception:
            print "ERROR in processDates : ",traceback.format_exc()
        return output

    def selectNotificationData(self, trending_data):

        output_dict = {
            "spike" : [],
            "engagement" : []
                }
        graph_data = {}
        try:
            # --- for graph data ----
            for k,v in trending_data.iteritems():
                topic_name = v[0]["topic_name"]
                graph_data[topic_name] = v
            #----------------------------

            for topic, data in trending_data.iteritems():
                data = data[-2:]
                this_week_data = data[-1]
                if this_week_data["score"] > 50:
                    if this_week_data["topic_name"] not in output_dict["engagement"]:
                        output_dict["engagement"].append(this_week_data["topic_name"])
                for i in data:
                    if i["diff_slope"] > 0.5:
                        if i["topic_name"] not in output_dict["spike"]:
                            output_dict["spike"].append(i["topic_name"])
            for k,v in output_dict.iteritems():
                output_dict[k] = sorted(v, key = lambda x : len(x))

            # --- for graph data ----
            all_selected_names = []
            all_selected_names.extend(output_dict["spike"])
            all_selected_names.extend(output_dict["engagement"])
            all_names = graph_data.keys()
            remove_names = list(set(all_names).symmetric_difference(all_selected_names))
            for name in remove_names:
                if name in graph_data:
                    del graph_data[name]

            #for removing time stamp
            graph_data = self.processDates(graph_data)

            #----------------------------
        except Exception:
            print "ERROR in selectNotificationData",traceback.format_exc()
        # print "sorted words : ",json.dumps(output_dict,indent = 4)
        return output_dict, graph_data

    def frameSentencesForTrending(self, trending_data):
        # trending_data = {
        #                     "engagement": [
        #                         "IoT",
        #                         "Managed hosting"
        #                     ],
        #                     "spike": [
        #                         "IoT",
        #                         "Cloud Security"
        #                     ]
        #                 }

        output = []
        try:
            engg_topics = trending_data.get("engagement",[])
            spiked_topics = trending_data.get("spike",[])
            spiked_topics = [i for i in spiked_topics if i not in engg_topics]
            if engg_topics:
                if len(engg_topics) > 3:
                    string = "Engagement opportunities in following areas has been identified :<br><br>"
                    for i in engg_topics:
                        string += "- " + i + "<br>"
                else:
                    if len(engg_topics) > 1:
                        string = "Engagement opportunities in "
                        for index,i in enumerate(engg_topics):
                            if index == len(engg_topics) -1:
                                string += "and " + i
                            else:
                                string += i + " "
                        string += " has been identified in the last few days."
                    else:
                        string = "Engagement opportunities in " + engg_topics[0] + " has been identified."
                output.append(string)
            if spiked_topics:
                if len(spiked_topics) > 3:
                    string = "A recent rise in interest has been tracked in following fields :<br><br>"
                    for i in spiked_topics:
                        string += "- " + i + "<br>"
                else:
                    if len(spiked_topics) > 1:
                        string = "A recent rise in interest for "
                        for index,i in enumerate(spiked_topics):
                            if index == len(spiked_topics) -1:
                                string += "and " + i
                            else:
                                string += i + " "
                        string += " has been tracked in the last few days."
                    else:
                        string = "A recent rise in interest for " + spiked_topics[0] + " has been tracked."
                output.append(string)
        except Exception:
            print "ERROR in frameSentencesForTrending", traceback.format_exc()
        return output

    def callApiCompaniesMapping(self,session):
        company_map = []
        try:
            url = "https://tata.agent3.net/api/accounts/all"
            # _, status_code, company_map = self.requestHandler('agent3', url, timeout=10, headers=self.headers, type_json=True, session_obj_needed=True)
            res = session.get(url, headers=self.headers, proxies = self.proxy_dict, timeout = 10)
            if "json" in dir(res):
                company_map_dict = res.json()
                company_map = company_map_dict.get("results", [])
        except Exception:
            print "\nError in getCompaniesMapping\n",traceback.format_exc()
        return company_map

    def saveCompaniesMapping(self, session):
        try:
            companies_map = self.callApiCompaniesMapping(session)
            if companies_map:
                [i.update({"crawled_time" : int(time.time())}) for i in companies_map]
                bulk_op = self.mongo_db["agent3CompaniesMap"].initialize_ordered_bulk_op()
                for item in companies_map:
                    bulk_op.find({'id': item["id"]}).upsert().update({'$set':item})
                bulk_op.execute()
            self.comp_id_list = deepcopy(companies_map)
        except Exception:
            print "ERROR in saveCompaniesMapping : ",traceback.format_exc()

    def updateCompanyMapp(self, session):
        try:
            # doc = self.mongo_db["agent3CompaniesMap"].find_one()
            doc = {}
            if self.comp_id_list:
                doc = self.comp_id_list[0]
            else:
                print "Warning : No company map data found in mongo"
            if doc and "crawled_time" in doc:
                last_crawl_time = doc["crawled_time"]
                time_now = int(time.time())
                time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
                time_diff = time_diff.days
                if time_diff > 7:
                    self.saveCompaniesMapping(session)
            else:
                print "Going to hit Companies map API for the First time"
                self.saveCompaniesMapping(session)
        except Exception:
            print "ERROR in updateCompanyMapp : \n",traceback.format_exc()

    def matchName(self, stripped_comp_name, comp_id_list):

        top_scorer = {}
        for i in comp_id_list:
            if "_id" in i:
                del i["_id"]

        comp = ' ' + self.cleanString(stripped_comp_name) + ' '
        for agent_dict in comp_id_list:
            agent_comp = ' ' + agent_dict["name"] + ' '
            score = fuzz.token_sort_ratio(comp, agent_comp)
            agent_dict.update({"score" : score})
        comp_id_list = sorted(comp_id_list, key=lambda x:x["score"], reverse = True)
        # score_list = [i for i in score_list if i[1] > 90]
        if comp_id_list:
            top_scorer_temp = comp_id_list[0]
            if top_scorer_temp["score"] > 90:
                top_scorer = top_scorer_temp
            else:
                for agent_dict in comp_id_list:
                    # agent_comp = self.cleaner_obj.synonymsMatch(agent_dict["name"],True)
                    agent_comp = ' ' + agent_dict["stripped_name"] + ' '
                    score = fuzz.token_sort_ratio(comp, agent_comp)
                    agent_dict.update({"score" : score})
                comp_id_list = sorted(comp_id_list, key=lambda x:x["score"], reverse = True)
                # score_list = [i for i in score_list if i[1] > 90]
                if comp_id_list:
                    top_scorer_temp = comp_id_list[0]
                    if top_scorer_temp["score"] > 90:
                        top_scorer = top_scorer_temp


        return top_scorer

    def cleanString(self, comp_name):
       comp_name = comp_name.lower().strip()
       comp_name = re.sub(r"&", "and", comp_name)
       comp_name = re.sub(r"[^a-z\d]", " ", comp_name)
       comp_name = re.sub(r"\s+", " ", comp_name)
       comp_name = comp_name.strip()
       return comp_name

    def getMatchedId(self, stripped_comp_name, search_term, session):
        print "###################",stripped_comp_name
        output = {
            "matched_id" : "",
            "agent3_comp_name" : ""
                  }
        try:
            self.updateCompanyMapp(session)
            matched_id = ""
            comp_id_list = []
            first_name = stripped_comp_name.strip().split()
            if first_name:
                first_name = first_name[0].strip().lower()
            for item in self.comp_id_list:
                if first_name in item["name"].lower():
                    curr_dict = {}
                    curr_dict["id"] = item["id"]

                    curr_dict["name"] = self.cleanString(item["name"])
                    curr_dict["stripped_name"] = self.cleaner_obj.synonymsMatch(curr_dict["name"],True)
                    comp_id_list.append(curr_dict)
            print "matching with stripped name"
            matched_dict = self.matchName(stripped_comp_name, comp_id_list)
            if not matched_dict and search_term.strip():
                print "matching again with search term"
                matched_dict = self.matchName(search_term.strip(), comp_id_list)
            if matched_dict:
                output["matched_id"] = matched_dict["id"]
                output["agent3_comp_name"] = matched_dict["name"]

        except Exception:
            print "ERROR in getMatchedId", traceback.format_exc()
        return output

    def start(self):
        try:
            #managed_hosting = cPCCHw2xz0ioeHZ1xRZ-wg
            # mapped_topics = next((i["keywords"] for i in self.intent_group if i["id"] == "cPCCHw2xz0ioeHZ1xRZ-wg"), [])
            mapped_topics = ["rEYB88XzM0mEluLnbxn5Tg"]
            # intent_snapshot = self.intentSnapshotnAllTopics("Buexlr8vpEWbNnjFosVHdQ", mapped_topics)
            time.sleep(2)
            # all_topics = self.getAllTopicsData("Buexlr8vpEWbNnjFosVHdQ")
            # top_topics_list = self.getTopTopics(all_topics)
            # company_id = "Buexlr8vpEWbNnjFosVHdQ" # ali baba's id
            # company_id = "LzIjDVbj80OQfrU0-INhGw" # Amazon's id
            # comp_name = "Amazon"
            company_id = "e4mIZha9L0Wl3iPL260mZg" #oracle's id
            comp_name = "oracle"

            trending_data = self.getTrending(company_id, comp_name, self.interest_ids)
            trending_data = trending_data.get("topic_data",{})
            trending_data = self.selectNotificationData(trending_data)
            trending_data = self.frameSentencesForTrending(trending_data)
            # self.received_session.close()
            print json.dumps(trending_data, indent = 4)
        except Exception:
            # self.received_session.close()
            print "Error in start()\n",traceback.format_exc()



if __name__ == '__main__':
    obj = Agent3Functions()
    obj.start()

#testing
