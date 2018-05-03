import time
import json,gearman
import traceback
import pickle
import redis
import subprocess
import os, requests, random, re, base64
from socketIO_client import SocketIO
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from sshtunnel import SSHTunnelForwarder
from helper.cleaner import Cleaner
from people.get_linkedin import GetHandles
# from people.linkedin import Linkedin
from people.linkedin_requests import LinkedinRequests
from people.ask_search_person import GetAskData
from people.mongodb_query import DBQuery
from people.bloomberg import Bloomberg
from people.news import News
from people.twitter import Twitter
from people.get_twitter import TwitterSearch
from common.mongo_get_store import MongoGetStore
from ppt.profile_ppt import PersonProfile
from ppt.tcsppt import GenPPT
from common.get_proxy import GetProxyClass
from pyvirtualdisplay import Display
from bs4 import BeautifulSoup
from copy import deepcopy
import socket
from pymongo import MongoClient
from collections import OrderedDict
from pprint import pformat

import logging

logging.basicConfig(format='%(pathname)s : %(levelname)s : %(lineno)s : %(message)s', level=logging.CRITICAL)

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()



class ProfileFinder(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as filename:
            self.worker_config = json.load(filename)
        with open("./people/linkedin_twitter_login.json") as filename:
            self.linkedin_config = json.load(filename)
        self.session = requests.session()
        self.aws_server_ip = self.config["person_linkedin_ip"]
        self.proxy_dict = GetProxyClass().getProxy()
        self.server_flag = self.serverMongoCheck()
        self.cln_obj = Cleaner()
        self.ppt_obj = PersonProfile()
        self.overview_obj = MongoGetStore()
        # self.linkedin_obj = Linkedin()
        self.linkedin_req_obj = LinkedinRequests()
        self.mongo_obj = DBQuery()
        self.getlinkedin_obj = GetHandles()
        self.bloomberg_obj = Bloomberg()
        self.news_obj = News()
        self.obj_twitter = Twitter()
        self.obj_twitter_search = TwitterSearch()
        self.ask_search_obj = GetAskData()
        self.tcsppt_obj = GenPPT()
        self.companies_dict = self.getCompaniesJSON()
        self.go_on_linkedin = True
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([str(self.config['gearmanip']) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_config["person_2"]), self.getPerson)
        self.new_update_flag_count = 2
        # self.gm_worker.register_task(str(self.worker_config["person_3"]), self.personRunner)


        print "wait logging in LinkedIn"
        self.loggedin_flag = False
        # self.seleniumLogin()
        self.linkedinLogin()
        print "Now ready ..."
        self.twitter_threshold = 172800   #total seconds in 2 days
        self.blank_profile_threshold = 1036800   #total seconds in 6 days
        self.profile_crawl_threshold = 1296000   #total seconds in 15 days

    def botPPTgen(self, ppl_data, data_dict):
        link = ""
        resp = ""
        session_id = data_dict["session_id"]
        ppl_name = data_dict["name"]
        ppl_data = json.loads(ppl_data)
        if "data_info" in ppl_data:
            ppt_data = ppl_data["data_info"]
        else:
            ppt_data = ppl_data

        if "company_id" not in ppt_data or not ppt_data["company_id"]:
            ppt_data["company_id"] = data_dict.get("company_id", "")

        ppt_flag, link = self.personPptExistenceVerifier(ppl_name, ppt_data["company_id"])
        if ppl_data and not ppt_flag:
            if "company" in ppl_data and not ppl_data["company"]:
                ppl_data["company"] = "direct_person"
            link = self.ppt_obj.run(ppt_data)

        if link and not ppt_flag:
            # resp = "Please get the Report here : http://"+str(self.config["serverip"])+":"+str(self.config["serverport"])+"/docs/"+"".join(str(link).partition("profile_ppts")[1:]).replace(" ","%20")
            url_link = "docs/" + "".join(str(link).partition("profile_ppts")[1:]).replace(" ","%20")
            ppt_name_show = url_link.split("/")[-1]
            # download_ppt = '<br><a href="' + url_link + '"><img src="images/bot/ppt.png" alt="Download PPT" /></a><br><b><a href="' + url_link + '">' + "Download PPT" + '</a></b>'
            # resp = "Please get the Report here : <a href='javascript:void(0)' class='iframe_open' data_file=" + re.sub("pptx?$","pdf", url_link) + ">" + str(ppt_name_show) + "</a>"
            # resp = resp + download_ppt
            heading = '<h3 class="documentHeading">' + random.choice(["Please get the Report here:","Your report is ready. Get it here: ", "Your wait is over. Here is the report: "]) + '</h3>'
            msg = "<div class='document_msg'><a href='javascript:void(0)' class='docName iframe_open' data_file=" + re.sub("pptx?$","pdf", url_link) + ">" + str(ppt_name_show) + '</a><div class="downloadDoc"><a href="' + url_link + '"></a></div><div class="clear"></div></div>'
            resp = heading + msg
        if not link and not resp:
            resp = "Sorry, I couldn't find information for " + ppl_name
        data_to_decider = data_dict["query"]
        data_to_decider["response_text"] = resp
        data_to_decider["send_to_ui"] = True
        self.gm_client.submit_job("tatabot_response_decider", json.dumps(data_to_decider), background = True)
        # socketIO = SocketIO('localhost', self.config["sfbbot_node_port"], transports=['websocket'])
        # socketIO.emit("send_prsn_ppt_to_ui", dict(response_text = resp, sId = session_id))
        # socketIO.disconnect()
        # del socketIO


    # def personRunner(self, gearman_job, job):
    #     print "in PersonRunner"
    #     return_value = {}
    #     data = json.loads(job.data)
    #     link = data["link"]
    #     name = data["name"]
    #     print link, name
    #     # return_value = self.linkedin_obj.getKeyPoepleInfo(link, name , self.driver)
    #     return_value = self.linkedin_req_obj.getPersonInfo(link, self.session, self.csrf_token, self.user_agent, default_output, name)
    #
    #     if "background" in data:
    #         self.botPPTgen(return_value, data["session_id"], name)
    #
    #     return return_value

    def serverMongoCheck(self):
        server_db = False
        try:
            curr_ip = requests.get('http://ip.42.pl/raw', proxies = self.proxy_dict)
            curr_ip = curr_ip.text
            if curr_ip == self.aws_server_ip:
                server_db = True
        except Exception:
            print traceback.format_exc()
        return server_db

    def getCompaniesJSON(self):
        companies_list_data = []
        companies_dict = {}
        try:
            if "companies_list.json" in os.listdir("./"):
                with open("companies_list.json", "r") as comp:
                    companies_list_data = json.load(comp)

            for company in companies_list_data:
                companies_dict[company["account_name"]] = company
        except:
            print "Exception in getCompaniesJSON: ", traceback.format_exc()
        # print companies_dict

        return companies_dict

    def personPptExistenceVerifier(self, name, company_id):
        flag = False
        ppt_link = ""
        try:
            if self.config["mongo_security_flag"]:
                mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            else:
               mongo_obj = MongoClient()
            # mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            coll_obj = mongo_obj["tata_company_data"]["person_ppt"]
            name = re.sub("[^A-Za-z0-9]","_",name.strip().lower())
            return_value = coll_obj.find_one(dict(name = name, company_id = company_id))
            mongo_obj.close()
            if return_value and "link" in return_value and os.path.exists(return_value["link"]):
                flag = True
                ppt_link = return_value["link"]
                if not os.path.exists(re.sub('pptx?$','pdf',ppt_link)):
                    self.tcsppt_obj.savePDF(ppt_link)
        except Exception as e:
            print "Error in personPptExistenceVerifier:\n", traceback.format_exc()
        return flag, ppt_link

    # def savePDF(self, ppt_path):
    #     try:
    #         if ppt_path.startswith("/doc"):
    #             ppt_path = "web" + ppt_path
    #         if os.path.exists(ppt_path):
	# 	print "unoconv command path: ", ppt_path
	# 	print "cwd : ",os.getcwd()
    #             #subprocess.call(['unoconv ' + ppt_path])
	# 	os.system('unoconv ' + ppt_path)
    #             print "ppt converted into pdf and saved successfully"
    #     except Exception, e:
    #         print "Error in savePDF:\n", traceback.format_exc()

    # def seleniumLogin(self):
    #     try:
    #         display = Display(visible=0, size=(1366, 768))
    #         display.start()
    #         # self.driver = webdriver.Chrome()
    #         self.driver = webdriver.PhantomJS(executable_path="people/phantomjs")
    #         self.driver.get("https://www.linkedin.com/")
    #         WebDriverWait(self.driver, 100).until(EC.presence_of_element_located((By.XPATH,'//*[@id="application-body"]')))
    #
    #         self.driver.find_element_by_xpath('//*[@id="login-email"]').send_keys(self.linkedin_config["linkedin"]["username"])
    #         self.driver.find_element_by_xpath('//*[@id="login-password"]').send_keys(self.linkedin_config["linkedin"]["password"])
    #
    #         self.driver.find_element_by_xpath('//*[@id="login-submit"]').click()
    #         print "Current URL: ", self.driver.current_url
    #         if "captcha" in self.driver.current_url:
    #             print "\nCaptcha Challange thrown by LinkedIn !!!\n"
    #         if self.driver.current_url == "https://www.linkedin.com/feed/":
    #             print "Login successfull!"
    #     except Exception as e:
    #         print "LinkedIn Login Failed, Error : \n",traceback.format_exc()

    def linkedinLogin(self):
        try:
            self.profile_counter = 0
            self.csrf_token = ""
            print "-----"*20
            print "in login"
            self.randomWait()
            HOMEPAGE_URL = 'https://www.linkedin.com'
            LOGIN_URL = 'https://www.linkedin.com/uas/login-submit'
            print "getting content"
            user_agents_list = [
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2227.0 Safari/537.36"
                # "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_8_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/32.0.1664.3 Safari/537.36",
                # "Mozilla/5.0 (Windows NT 6.2; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/27.0.1500.55 Safari/537.36",
                # "Mozilla/5.0 (X11; CrOS i686 3912.101.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/27.0.1453.116 Safari/537.36",
                # "Mozilla/5.0 (Windows NT 6.1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/28.0.1468.0 Safari/537.36"
                ]
            self.user_agent = random.choice(user_agents_list)
            headers = {
                'Connection':'close',
                "User-Agent": self.user_agent
                }
            html = self.session.get(HOMEPAGE_URL, headers=headers, proxies = self.proxy_dict).content
            soup = BeautifulSoup(html,'lxml')
            csrf_login_token = soup.find(id="loginCsrfParam-login")['value']
            code = soup.find("code", {"id":"__pageContext__"})
            if code.contents:
                contents = json.loads(code.contents[0])
                if contents and "csrfToken" in contents and contents["csrfToken"]:
                    self.csrf_token = contents["csrfToken"]
                    print "CSRF token ==> ", self.csrf_token

            print "got content"
            print "USERNAME : ",self.linkedin_config["linkedin"]["username"]
            print "PASSWORD : ",self.linkedin_config["linkedin"]["password"]
            login_information = {
                'session_key': self.linkedin_config["linkedin"]["username"],
                'session_password': self.linkedin_config["linkedin"]["password"],
                'loginCsrfParam': csrf_login_token
            }
            print "Login CSRF ==> ", csrf_login_token
            print "sending request"
            res = self.session.post(LOGIN_URL, data=login_information, headers=headers, proxies = self.proxy_dict)


            #for captcha and restricted account
            if "CaptchaV2ChallengeForm" in res.content:
                print "Error in Login"
                print "********** Captcha...!!!"
                # soupCaptcha = BeautifulSoup(res.content,'lxml')
                # challengeId = soupCaptcha.find("input", {"name" : "ChallengeId"})["value"]
                # dts = soupCaptcha.find(id = "dts-CaptchaV2ChallengeForm")["value"]
                # security_challenge_id = soupCaptcha.find(id = "security-challenge-id-CaptchaV2ChallengeForm")["value"]
                # orig_source_alias = soupCaptcha.find(id = "origSourceAlias-CaptchaV2ChallengeForm")["value"]
                # source_alias = soupCaptcha.find(id = "sourceAlias-CaptchaV2ChallengeForm")["value"]
                # captchaData = {
                #     "ChallengeId" : challengeId,
                #     "flow" : "LOGIN",
                #     "dts" : dts,
                #     "security-challenge-id" : security_challenge_id,
                #     "origSourceAlias" : orig_source_alias,
                #     "csrfToken" : self.csrf_token,
                #     "sourceAlias" : source_alias
                # }
                # captcha_url = "https://www.linkedin.com/uas/captcha-v2-submit"
                # res_captcha = self.session.post(captcha_url, headers = headers, data = captchaData)
            elif "account-restricted" in res.content:
                print "Error in Login"
                print "********** Account restricted..!!"
            else:
                self.loggedin_flag = True
                print "logged in successfully!"


            self.headers = {
                "csrf-token": self.csrf_token
            }
            print "-----"*20
        except Exception:
            print "ERROR in linkedinLogin : ", traceback.format_exc()

    def linkedinLogout(self):
        try:
            print "-----"*20
            print "logging out.."
            headers = {
                'Connection':'close',
                "User-Agent": self.user_agent
                }
            params = {
                "csrfToken":self.csrf_token,
                "session_redirect":"/voyager/loginRedirect.html"
            }
            logout_url = "https://www.linkedin.com/uas/logout"
            res = self.session.post(logout_url,data = params, headers=headers, proxies = self.proxy_dict)
            if res.status_code == 200:
                self.loggedin_flag = False
                print "Logged out successfully :)"
            else:
                print "Not logged out, session is active!!"
            print "-----"*20
        except Exception:
            print "ERROR in linkedinLogout : ", traceback.format_exc()

    def hitLinkedin(self,name, company, go_on_linkedin, data_dict, default_output):
        profile = {}
        try:
            if not go_on_linkedin:
                return profile

            link = data_dict["linkedIn_handle"]

            if link and name:
                if link.startswith("www") or re.match(r'linkedin.com', link):
                    link = "https://" + link
                if not link.startswith("http"):
                    link = "https://www.linkedin.com/in/" + link
                print "found linkedIn handle going on linkedIn ..."
                self.profile_counter += 1
                # profile = self.linkedin_obj.getInfo(link, self.driver, name, company, default_output)
                profile = self.linkedin_req_obj.getPersonInfo(link, self.session, self.csrf_token, self.user_agent, default_output, name, company)
                # print "Result from LINKEDIN====>",json.dumps(profile, indent=4)
        except Exception:
            print traceback.format_exc()
        return profile

    def getData(self, data_dict, name, company):
        person_in_db = 0
        if "linkedIn_handle" in data_dict and data_dict["linkedIn_handle"]:
            print "linkedIn handle present in req data"
            db_data = self.mongo_obj.checkPersonExistsByLinkedIn(data_dict["linkedIn_handle"])
            # print db_data
            person_in_db = db_data["count"]
        if not person_in_db:
            db_data = self.mongo_obj.checkPersonExistsByName(name, company)
            person_in_db = db_data["count"]
        data_to_send = {}
        if person_in_db:
            print "data found in DB !!!"
            data_to_send = db_data["profile"]
        return data_to_send

    def updateAgent3Data(self, data_to_send, agent3data):
        try:
            if "source" in agent3data and agent3data["source"] == "agent3":
                if "exec_summary" in agent3data and agent3data["exec_summary"]:
                    data_to_send["info"]["profile"]["exec_summary"] = agent3data["exec_summary"]
                if "phone" in agent3data and agent3data["phone"]:
                    phone_details = data_to_send["info"]["contact"]["phone"]
                    phone_details.extend(agent3data["phone"])
                    phone_details = list(set(phone_details))
                    data_to_send["info"]["contact"]["phone"] = phone_details
                if "email" in agent3data and agent3data["email"]:
                    email_details = data_to_send["info"]["contact"]["email"]
                    email_details.extend(agent3data["email"])
                    email_details = list(set(email_details))
                    data_to_send["info"]["contact"]["email"] = email_details
                if "following" in agent3data and agent3data["following"]:
                    data_to_send["info"]["interests"]["following"] = agent3data["following"]
                if "news" in agent3data and agent3data["news"]:
                    data_to_send["info"]["news"] = agent3data["news"]
        except Exception, e:
            print "Error in updateAgent3Data:\n", traceback.format_exc()
        return data_to_send

    def mergeOldData(self, data_to_send, old_data):
        final_data = {}
        ignore_keys_list = ["link","period","description","institute_logo","location","company_industry","company_logo","relationship","authority_logo","contributors","inventors","image_link","linkedin_link","num_likes","num_comments","num_shares"]
        outer_keys = old_data.keys()
        crawled_timestamp = old_data.get("crawled_timestamp",int(time.time()))
        if "info" in outer_keys:
            outer_keys.remove("info")
        if "crawled_timestamp" in outer_keys:
            outer_keys.remove("crawled_timestamp")
        for key in outer_keys:
            final_data[key] = old_data[key]
        crawled_data = deepcopy(data_to_send["info"])
        db_data = deepcopy(old_data["info"])
        try:
            for section, details in crawled_data.items():
                if isinstance(details, dict):
                    for k,v in details.items():
                        if not v and (isinstance(v, str) or isinstance(v, unicode)):
                            if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                crawled_data[section][k] = db_data[section][k]
                        elif isinstance(v, list):
                            if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                if isinstance(db_data[section][k][0],str) or isinstance(db_data[section][k][0],unicode):
                                    crawled_data[section][k].extend(db_data[section][k])
                                    crawled_data[section][k] = list(set(crawled_data[section][k]))
                                elif isinstance(db_data[section][k][0], dict):
                                    old_data_keys = db_data[section][k][0].keys()
                                    for ignore_key in ignore_keys_list:
                                        if ignore_key in old_data_keys: old_data_keys.remove(ignore_key)
                                    to_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in crawled_data[section][k]]
                                    newly_added_keys = []
                                    if section in crawled_data and crawled_data[section] and k in crawled_data[section] and crawled_data[section][k]:
                                        newly_added_keys = list(set(crawled_data[section][k][0].keys()) - set(old_data_keys))
                                    for each_dict in db_data[section][k]:
                                        for ignore_key in ignore_keys_list:each_dict.pop(ignore_key,None)
                                        if each_dict not in to_compared_dicts:
                                            each_dict.update({k:"" for k in newly_added_keys})
                                            crawled_data[section][k].append(each_dict)
                                    # crawled_data[section][k] = [d for d in crawled_data[section][k] if d not in to_remove_dicts]


                                    # total_list = db_data[section][k] + crawled_data[section][k]
                                    # crawled_data[section][k] = OrderedDict((frozenset(item.items()),item) for item in total_list).values()

                                    # db_info_list = map(lambda x:str(sorted(x.items())),db_data[section][k])
                                    # crawled_info_list = map(lambda x:str(sorted(x.items())),crawled_data[section][k])
                                    # for index,info in enumerate(db_info_list):
                                    #     if info not in crawled_info_list:
                                    #         crawled_data[section][k].append(db_data[section][k][index])
                        elif isinstance(v, dict):
                            if k in ["most_retweeted", "hashtags_most_used"]:
                                if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k]:
                                    retweet_hasgtag_data = deepcopy(db_data[section][k])
                                    retweet_hasgtag_data.update(crawled_data[section][k])
                                    crawled_data[section][k] = deepcopy(retweet_hasgtag_data)
                            for v, inner_v in v.items():
                                if not inner_v and (isinstance(inner_v, str) or isinstance(inner_v, unicode)):
                                    if section in db_data and db_data[section] and k in db_data[section] and db_data[section][k] and v in db_data[section][k] and db_data[section][k][v]:
                                        crawled_data[section][k][v] = db_data[section][k][v]

                if isinstance(details, list):
                    if section in db_data and db_data[section]:
                        if isinstance(db_data[section][0], str) or isinstance(db_data[section][0], unicode):
                            crawled_data[section].extend(db_data[section])
                            crawled_data[section] = list(set(crawled_data[section]))
                        elif isinstance(db_data[section][0], dict):
                            old_data_keys = db_data[section][0].keys()
                            for ignore_key in ignore_keys_list:
                                if ignore_key in old_data_keys: old_data_keys.remove(ignore_key)
                            to_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in crawled_data[section]]
                            newly_added_keys = []
                            if section in crawled_data and crawled_data[section] and k in crawled_data[section] and crawled_data[section]:
                                newly_added_keys = list(set(crawled_data[section][0].keys()) - set(old_data_keys))
                            for each_dict in db_data[section]:
                                for ignore_key in ignore_keys_list:each_dict.pop(ignore_key,None)
                                if each_dict not in to_compared_dicts:
                                    each_dict.update({k:"" for k in newly_added_keys})
                                    crawled_data[section].append(each_dict)
                            # total_list = db_data[section] + crawled_data[section]
                            # crawled_data[section] = OrderedDict((frozenset(item.items()),item) for item in total_list).values()

                            # db_info_list = map(lambda x:str(sorted(x.items())),db_data[section])
                            # crawled_info_list = map(lambda x:str(sorted(x.items())),crawled_data[section])
                            # for index,info in enumerate(db_info_list):
                            #     if info not in crawled_info_list:
                            #         crawled_data[section].append(db_data[section][index])
            crawled_timestamp = int(time.time())
            print "---- Successfully merged old data with recently crawled data ----"
        except Exception as e:
            print "Error in merging:\n", traceback.format_exc()
            crawled_data = db_data
        final_data["info"] = crawled_data
        final_data["crawled_timestamp"] = crawled_timestamp
        return final_data

    def addCompanyOverview(self, company_data):
        output = {}
        try:
            if "overview" in company_data and company_data["overview"]:
                output = company_data["overview"]
            if "key_financials" in company_data and company_data["key_financials"]:
                if "revenue" in company_data["key_financials"] and company_data["key_financials"]["revenue"]:
                    output["revenue"] = company_data["key_financials"]["revenue"]
        except Exception:
            print traceback.format_exc()
        return output

    def getCompanyOverview(self, company_id):
        print "\n\nhitting Mongo for company OverView ... \n\n"
        company_overview = {}
        try:
            redis_overview = self.redis_obj.get(company_id + "_overview")
            overview_data = json.loads(redis_overview) if redis_overview else {}
            if "company_data" in overview_data and overview_data["company_data"]:
                # if "overview" in overview_data["company_data"] and overview_data["company_data"]["overview"]:
                company_overview = overview_data["company_data"]
            # if self.server_flag:
            #     company_overview = self.overview_obj.getCompanyDataServer({
            #         "collection_name" : self.config["overview_collection"],
            #         "company_name" : comp_strip_name
            #         })
            # else:
            #     company_overview = self.overview_obj.getCompanyData({
            #         "collection_name" : self.config["overview_collection"],
            #         "company_name" : comp_strip_name,
            #         "company_id" : company_id
            #         })
        except Exception:
            print traceback.format_exc()
        return company_overview

    def checkTataClient(self, company):
        existing_customer = False
        if company in self.companies_dict:
            # company_dict = self.companies_dict[company]
            existing_customer = True
        return existing_customer

    def logoutCheck(self):
        try:
            print "Number of profiles crawled: ", self.profile_counter
            threshold = int(random.uniform(5,8))
            if self.profile_counter > threshold:
                print "Threshold reached.."
                self.linkedinLogout()
                self.linkedinLogin()
        except Exception:
            print " ERROR in logoutCheck : ",traceback.format_exc()

    def randomWait(self):
        wait_time = random.uniform(1,2)
        print "wait time : ",wait_time
        time.sleep(wait_time)

    def csrfTokenCheck(self):
        if not self.csrf_token:
            if self.loggedin_flag:
                self.linkedinLogout()
            self.linkedinLogin()


    def addHobbies(self,data_to_send):
        try:
            data_to_send["new_update_flag_count"] = self.new_update_flag_count
            name_to_send = data_to_send.get('info', {}).get('profile', {}).get('name', '')
            company_to_send = data_to_send.get('info', {}).get('profile', {}).get('company', '')
            feed_to_data = {'name': name_to_send, 'company':company_to_send}
            logging.debug(pformat(feed_to_data))
            job_req = self.gm_client.submit_job('feed_data', json.dumps(feed_to_data))
            hobbies = json.loads(job_req.result)
            data_to_send.get('info', {'info': {}})['hobbies'] = hobbies
            if hobbies:
                print 'Hobbies added'
            else:
                logging.info('Hobbies not added')
            print logging.info('*'*80)
        except Exception:
            print traceback.format_exc()


    def getPerson(self, gearman_job, job):
        default_output = {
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
                "personal_attributes":[],
                "triplets":[],
                "wikidata":{},
                "patents":[]
    		}
        print "inside getPerson... "
        data_dict = json.loads(job.data)
        company = ""
        company_id = data_dict.get("company_id", "")
        if company_id:
            company = base64.b64decode(company_id).split("_")[0]
            comp_strip_name = self.cln_obj.synonymsMatch(company.lower(), True)

        start_crawling_flag = True
        call_from_tatabot = False
        found_in_blank_db = False
        if "start_crawling" in data_dict:
            start_crawling_flag = data_dict["start_crawling"]

        if "channel" in data_dict and data_dict["channel"]:
            if data_dict["channel"] in ["SFB","sfb_online"]:
                call_from_tatabot = True

        company_overview =  {}
        if "company_overview" in data_dict and data_dict["company_overview"]:
            company_overview = data_dict["company_overview"]
            print "company overview already present"
        else:
            print "company overview not present"
            company_overview = self.getCompanyOverview(company_id)
        name = ""
        if "name" in data_dict and data_dict["name"]:
            name = data_dict["name"]
            name = name.strip()

        data_to_send = {}
        old_data = {}
        current_timestamp = int(time.time())
        # print json.dumps(data_dict,indent=4)
        try:
            st = 0
            self.csrfTokenCheck()
            if name and company and company_id:
                st = time.time()
                twitter_link = ""
                link = ""
                if self.config["mongo_security_flag"]:
                    obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
                else:
                    obj = MongoClient()
                # obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
                collection_person_info = obj["tata_company_data"]["bloomberg_person_data"]
                person_info_dict = collection_person_info.find_one(dict(company_name = comp_strip_name, name = name))
                obj.close()
                linkedin_data = {}
                if person_info_dict and "person_info" in person_info_dict and person_info_dict["person_info"]:
                    print "Found result from Bloomberg"
                    result = person_info_dict["person_info"]
                    if result:
                        data_to_send['name'] = name
                        data_to_send['company'] = company
                        data_to_send['info'] = result

                if not data_to_send:
                    data_to_send = self.getData(data_dict, name, company)
                    if data_to_send:
                        crawled_timestamp = data_to_send.get("crawled_timestamp",0)
                        timestamp_diff = current_timestamp - crawled_timestamp
                        print "Crawled Time difference (in seconds) for Profile in DB: ", timestamp_diff
                        news_crawled_timestamp = data_to_send.get("news_crawled_timestamp",0)
                        news_timestamp_diff = current_timestamp - news_crawled_timestamp
                        print "Crawled Time difference (in seconds) for News, Tweets: ", news_timestamp_diff
                        if timestamp_diff > self.profile_crawl_threshold:
                            old_data = deepcopy(data_to_send)
                            data_to_send = {}
                            if call_from_tatabot and not start_crawling_flag:
                                old_data["update_profile"] = True
                            # start_crawling_flag = True
                        elif news_timestamp_diff > self.twitter_threshold:
                            if call_from_tatabot and not start_crawling_flag:
                                data_to_send["update_profile"] = True


                if not data_to_send:
                    blank_profile = self.mongo_obj.checkInBlankCollection(name, company)
                    if blank_profile:
                        data_to_send = {}
                        blank_crawled_timestamp = blank_profile.get("crawled_timestamp",0)
                        time_diff = current_timestamp - blank_crawled_timestamp
                        print "Found in tata_people_profile_blank"
                        print "Crawled Time difference (in seconds) for Blank Profile: ", time_diff
                        if time_diff < self.blank_profile_threshold:
                            print "Not crawling"
                            found_in_blank_db = True

                if not data_to_send and start_crawling_flag and not found_in_blank_db:
                    print "Data not found in DB"
                    if "linkedIn_handle" in data_dict and data_dict["linkedIn_handle"]:
                        print "linked handle present in request data, hitting LinkedIn ..."
                        data_to_send = self.hitLinkedin(name, company, self.go_on_linkedin, data_dict, default_output)
                    elif name:
                        print "\n\nlinked handle not present in request data, Searching for LinkedIn handle ...\n\n"
                        # linkedin_data = self.getlinkedin_obj.searchPerson(name, self.driver, self.go_on_linkedin, company, comp_strip_name)
                        self.profile_counter += 1
                        linkedin_data = self.getlinkedin_obj.searchPerson(name, self.session, self.csrf_token, self.user_agent, self.go_on_linkedin, company, comp_strip_name)
                        print "After finding linkedin URL ==>", json.dumps(linkedin_data,indent=4)
                        if "linkedin" in linkedin_data:
                            link = linkedin_data["linkedin"]
                        if "twitter" in linkedin_data:
                            twitter_link = linkedin_data["twitter"]
                        # print "link:",link
                        if link.strip():
                            data_to_send = self.hitLinkedin(name, company, self.go_on_linkedin, {
                                "name" : name,
                                "company" : company,
                                "linkedIn_handle" : link
                                }, default_output)
                        #--------added becoz linkedin handle recevied from discover is sometimes wrong start---
                        if not data_to_send and "source" in linkedin_data and linkedin_data["source"] != "linkedin":
                            print "searching again on linkedIn for linkedin Handle ..."
                            self.profile_counter += 1
                            default_search = {
                                "name": name.title(),
                                "company": company.title(),
                                "twitter": "",
                                "linkedin": "",
                                "source": ""
                            }
                            linkedin_data = self.getlinkedin_obj.linkedinSearch(default_search, name, company, self.session, self.csrf_token, self.user_agent)
                            if "linkedin" in linkedin_data:
                                link = linkedin_data["linkedin"]
                            if link.strip():
                                data_to_send = self.hitLinkedin(name, company, self.go_on_linkedin, {
                                    "name" : name,
                                    "company" : company,
                                    "linkedIn_handle" : link
                                    }, default_output)
                        #--------added becoz linkedin handle recevied from discover is sometimes wrong end---

                        if not data_to_send:
                            data_to_send = self.bloomberg_obj.start(name,company, default_output)

                        ####################### ask.com search part #########################
                        if data_to_send and "info" in data_to_send and data_to_send["info"]["profile"]["name"]:
                            data_to_send = self.ask_search_obj.getSearchData(name,company,data_to_send)

                if data_to_send and "info" not in data_to_send:
                    data_to_send["info"] = default_output
                if "name" not in data_to_send:
                    data_to_send["name"] = name
                if "company" not in data_to_send:
                    data_to_send["company"] = company

                #------- save db data for twitter start-----
                # twitonomy_data_from_db = {"most_retweeted" : {}, "hashtags_most_used" : {}}
                # twitter_data_from_db = {}
                # if "info" in data_to_send and "twitter_details" in data_to_send["info"]:
                #     twitter_data_from_db = data_to_send["info"]["twitter_details"]
                #
                #     if "most_retweeted" in twitter_data_from_db:
                #         twitonomy_data_from_db["most_retweeted"] = data_to_send["info"]["twitter_details"]["most_retweeted"]
                #     if "hashtags_most_used" in twitter_data_from_db:
                #         twitonomy_data_from_db["hashtags_most_used"] = data_to_send["info"]["twitter_details"]["hashtags_most_used"]
                #------- save db data for twitter end -----

                if old_data:
                    if data_to_send and "info" in data_to_send and data_to_send["info"]:
                        data_to_send = self.mergeOldData(data_to_send, old_data)
                    else:
                        data_to_send = deepcopy(old_data)

                if data_to_send.get("new_update_flag_count",0) != self.new_update_flag_count or start_crawling_flag:
                    self.addHobbies(data_to_send)               #added on 6 march 2018 need to change logic of script(kind of patch)
                    if not start_crawling_flag:
                        if "update_profile" in data_to_send:
                            del data_to_send["update_profile"]
                        self.mongo_obj.insert(data_to_send)


                if data_to_send and "info" in data_to_send and data_to_send["info"]["profile"]["name"] and start_crawling_flag:
                    data_to_send = self.updateAgent3Data(data_to_send, linkedin_data)
                    news_crawled_timestamp = data_to_send.get("news_crawled_timestamp",0)
                    timestamp_diff = current_timestamp - news_crawled_timestamp
                    print "Crawled Time difference (in seconds) for News, Tweets: ", timestamp_diff
                    if timestamp_diff > self.twitter_threshold:
                        #--------------add tweets start----------------
                        if data_to_send["info"]["contact"] and "twitter_id" in data_to_send["info"]["contact"] and data_to_send["info"]["contact"]["twitter_id"]:
                            print "Found twitter_link from linkedin.py"
                            twitter_link = data_to_send["info"]["contact"]["twitter_id"][0]
                            data_to_send["info"]['twitter_details'] = self.obj_twitter.get_all_tweets(twitter_link, name, company_id)

                        if not data_to_send["info"]['twitter_details']:
                            # twitter_link = "billgates"
                            if twitter_link:
                                print "Found twitter_link from get_linkedin.py"
                                data_to_send["info"]["contact"]["twitter_id"].append(twitter_link)
                                data_to_send["info"]['twitter_details'] = self.obj_twitter.get_all_tweets(twitter_link, name, company_id)
                            else:
                                twitter_link = self.obj_twitter_search.search_person(name, company)
                                if twitter_link:
                                    print "Found twitter_link from get_twitter.py"
                                    data_to_send["info"]["contact"]["twitter_id"].append(twitter_link)
                                    data_to_send["info"]['twitter_details'] = self.obj_twitter.get_all_tweets(twitter_link, name, company_id)
                                else:
                                    twitter_link = data_to_send["info"].get("wikidata",{}).get("infobox",{}).get("twitter_username","")
                                    if twitter_link:
                                        print "Found twitter_link from wikipedia"
                                        data_to_send["info"]["contact"]["twitter_id"].append(twitter_link)
                                        data_to_send["info"]['twitter_details'] = self.obj_twitter.get_all_tweets(twitter_link, name, company_id)

                        print "twitter_link----------",twitter_link
                        if "news" not in data_to_send["info"] or ("news" in data_to_send["info"] and not data_to_send["info"]["news"]):
                            data_to_send["info"]["news"] = self.news_obj.main(company, name)
                        data_to_send["news_crawled_timestamp"] = int(time.time())
                    #--- add twitter data from db if no data found start----
                    # if not data_to_send["info"]['twitter_details']:
                    #     data_to_send["info"]['twitter_details'] = twitter_data_from_db
                    # if "info" in data_to_send and "twitter_details" in data_to_send["info"] and "hashtags_most_used" in data_to_send["info"]['twitter_details'] and not data_to_send["info"]['twitter_details']["hashtags_most_used"]:
                    #     data_to_send["info"]['twitter_details']["hashtags_most_used"] = twitonomy_data_from_db["hashtags_most_used"]
                    #     data_to_send["info"]['twitter_details']["most_retweeted"] = twitonomy_data_from_db["most_retweeted"]
                    #--- add twitter data from db if no data found end----
                    #--------------add tweets end----------------

                    if company_overview:
                        data_to_send["info"]["company_overview"] = self.addCompanyOverview(company_overview)
                    if company.strip():
                        data_to_send["info"]["existing_customer"] = self.checkTataClient(company)
                    if company_id:
                        data_to_send["company_id"] = company_id
                    if not "crawled_timestamp" in data_to_send:
                        data_to_send["crawled_timestamp"] = int(time.time())
                    if "update_profile" in data_to_send:
                        del data_to_send["update_profile"]

                    self.mongo_obj.insert(data_to_send)
                    print "Total Time ==> ", time.time() - st
                else:
                    if start_crawling_flag and not "update_profile" in data_to_send:
                        print "no data found for :",name,",",company
                        print "\nEntering data to blank collection in mongo"
                        data_to_send["crawled_timestamp"] = int(time.time())
                        self.mongo_obj.insertBlankProfile(data_to_send)
                if "_id" in data_to_send:
                    del data_to_send["_id"]


        except Exception as e:
            print "ERROR : ",traceback.format_exc()
        if not ("info" in data_to_send and data_to_send["info"] and "profile" in data_to_send["info"] and data_to_send["info"]["profile"] and "name" in data_to_send["info"]["profile"] and data_to_send["info"]["profile"]["name"]):
            data_to_send = {}
        print "*"*50
        # print time.asctime(), "data to send for ", name, json.dumps(data_to_send, indent =4)
        self.logoutCheck()
        try:
            if "background" not in data_dict and data_to_send:
                data_to_send["company_id"] = company_id
                ppt_link = self.ppt_obj.run(data_to_send)
                if ppt_link.strip():
                    data_to_send["ppt_link"] = ppt_link
        except Exception, e:
            print traceback.format_exc()
        #     with open('profiles/' + name + '_' +company + '.json', 'w') as f:
        #         json.dump(data_to_send, f, indent = 2)
        if "channel" in data_dict and data_dict["channel"] == "ui_p":
            ip = ""
            try:
                ip = socket.gethostbyname(socket.gethostname())
            except:
                print "socketError"
            #if ip in ["10.0.1.4", "127.0.1.1", "10.133.215.3"]:
            if ip:
                print "emitting to :",ip
                socketIO = SocketIO('localhost', 9054, transports=['websocket'])
                # socketIO = SocketIO('52.163.95.175', 8054, transports=['websocket'])
                socketIO.emit('tata_profile', {'profile_data': data_to_send, "sId" : data_dict["socket_id"]})
                socketIO.disconnect()
                del socketIO
            # else:
            #     print "emitting to :",str(self.config['person_linkedin_ip'])
            #     socketIO2 = SocketIO(str(self.config['person_linkedin_ip']), 8054, transports=['websocket'])
            #     socketIO2.emit('tata_profile', {'profile_data': data_to_send, "sId" : data_dict["socket_id"]})
            #     socketIO2.disconnect()
            #     del socketIO2

        if "background" in data_dict:
            output = { "data_info" : data_to_send, "company": company, "name" : name}
            self.botPPTgen(json.dumps(output), data_dict)

        if call_from_tatabot and start_crawling_flag and not "person_ppt_call" in data_dict:
            if not data_to_send:
                data_to_send["name"] = name
                data_to_send["company"] = company
            feature_data = {
                "query": data_dict["query"],
                "person_info": data_to_send,
                "session_id": data_dict["session_id"],
                "redis_data": data_dict["redis_data"],
                "send_to_ui" : True
            }
            print "submitting to tata_person_features"
            self.gm_client.submit_job( "tatabot_person_features",json.dumps( feature_data ), background = True)
        # self.driver.get("https://www.linkedin.com/")
        # time.sleep(2)
        print ">>>>>>>>",name,company
        # print "============================>>>", json.dumps(data_to_send)
        return json.dumps(data_to_send)

if __name__ == '__main__':
    obj = ProfileFinder()
    try:
        # SocketConnection().connect()
        obj.gm_worker.work()
    except:
        print traceback.format_exc()
        obj.linkedinLogout()
        # SocketConnection().disconnect()
