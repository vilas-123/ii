import time
import json,gearman
import traceback
import pickle
import redis
import subprocess
import os, requests, random, re, base64
from people.mongodb_query import DBQuery
from people.get_linkedin import GetHandles
# from people.linkedin import Linkedin
from people.linkedin_requests import LinkedinRequests
from people.news import News
from people.twitter import Twitter
from people.get_twitter import TwitterSearch
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
from bs4 import BeautifulSoup

class profileCrawlerLinkedin(object):
    
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./people/linkedin_twitter_login.json") as filename:
            self.linkedin_config = json.load(filename)
        
        self.mongo_obj = MongoGetStore()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("profile_finder_LinkedIn", self.crawlLinkedIn)
        
        self.session = requests.session()
        self.aws_server_ip = self.config["person_linkedin_ip"]
        # self.linkedin_obj = Linkedin()
        self.linkedin_req_obj = LinkedinRequests()
        self.mongo_obj = DBQuery()
        self.getlinkedin_obj = GetHandles()
        self.obj_twitter = Twitter()
        self.news_obj = News()
        self.obj_twitter_search = TwitterSearch()
        self.go_on_linkedin = True
        print "Now ready ..."
        
        print "wait logging in LinkedIn"
        self.loggedin_flag = False
        # self.seleniumLogin()
        self.linkedinLogin()
        print "Now ready ..."
        self.twitter_threshold = 172800   #total seconds in 2 days
        self.blank_profile_threshold = 1036800   #total seconds in 6 days
        self.profile_crawl_threshold = 1296000   #total seconds in 15 days
  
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
                ]
            self.user_agent = random.choice(user_agents_list)
            headers = {
                'Connection':'close',
                "User-Agent": self.user_agent
                }
            html = self.session.get(HOMEPAGE_URL, headers=headers, proxies = self.proxy_dict).content
            soup = BeautifulSoup(html,'lxml')
            csrf_login_token = soup.find(id="loginCsrfParam-login")
            if csrf_login_token:csrf_login_token = csrf_login_token['value']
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
    
    def crawlLinkedIn(self,gjob,gdata):
        data_dict = json.loads(gdata.data)
        data_dict.update({"crawler_type":'profile',"crawler_name":'profile_finder_LinkedIn',"fresh_data":False,"data":{}})
        name = data_dict["name"]
        company = data_dict["company"]
        default_output = data_dict["default_output"]
        twitter_flag = ''
        comp_strip_name = data_dict["comp_strip_name"]
        twitter_flag = data_dict.get('twitter_flag',False)
        data_to_send = {'info' :default_output,'twitter_flag': twitter_flag}
        linkedin_data = {}
        company_id = data_dict.get("company_id", "")
        try:
            if twitter_flag:
                #   import pdb;pdb.set_trace()
               if data_dict["old_data"]["info"]["contact"] and "twitter_id" in data_dict["old_data"]["info"]["contact"] and data_dict["old_data"]["info"]["contact"] ["twitter_id"]:
                   print "Found twitter_link from Mongo"
                   twitter_link =  data_dict["old_data"]["info"]["contact"]["twitter_id"][0]
                   data_to_send['info'].update({'twitter_details':self.obj_twitter.get_all_tweets(twitter_link, name, company_id)})
               
               if "news" not in data_dict["old_data"]["info"] or ("news" in data_dict["old_data"]["info"] and not data_dict["old_data"]["info"]["news"]):
                   data_to_send['info'].update({'news':self.news_obj.main(company, name)})
                   data_to_send["news_crawled_timestamp"] = int(time.time())
                   
               data_dict["data"] = data_to_send
               print "Twitter data to accumalator"
               self.gm_client.submit_job("tata_profile_finder_accumulator", json.dumps(data_dict) , background= True)
   
   
            else:
                if "linkedIn_handle" in data_dict and data_dict["linkedIn_handle"]:
                    print "linked handle present in request data, hitting LinkedIn ..."
                    data_to_send = self.hitLinkedin(name, company, self.go_on_linkedin, data_dict, default_output)
                elif name:
                    print "\n\nlinked handle not present in request data, Searching for LinkedIn handle ...\n\n"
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
                    if data_to_send and "info" in data_to_send and data_to_send["info"]["profile"]["name"]:
                        data_to_send = self.updateAgent3Data(data_to_send, linkedin_data)
                    # news_crawled_timestamp = data_to_send.get("news_crawled_timestamp",0)
                    # timestamp_diff = int(time.time()) - news_crawled_timestamp
                    # print "Crawled Time difference (in seconds) for News, Tweets: ", timestamp_diff
                    # if timestamp_diff > self.twitter_threshold:

                        # if not data_to_send["info"]['twitter_details']:
                        #     # twitter_link = "billgates"
                        #     if twitter_link:
                        #         print "Found twitter_link from get_linkedin.py"
                        #         data_to_send["info"]["contact"]["twitter_id"].append(twitter_link)
                        #         data_to_send["info"]['twitter_details'] = self.obj_twitter.get_all_tweets(twitter_link, name, company_id)

                twitter_link = self.obj_twitter_search.search_person(name, company)
                if twitter_link:
                    print "Found twitter_link from get_twitter.py"
                    data_to_send["info"]["contact"]["twitter_id"].append(twitter_link)
                    data_to_send['info'].update({'twitter_details':self.obj_twitter.get_all_tweets(twitter_link, name, company_id)})
                    
                else:
                    twitter_link = data_to_send["info"].get("wikidata",{}).get("infobox",{}).get("twitter_username","")
                    if twitter_link:
                        print "Found twitter_link from wikipedia"
                        data_to_send["info"]["contact"]["twitter_id"].append(twitter_link)
                        data_to_send['info'].update({'twitter_details':self.obj_twitter.get_all_tweets(twitter_link, name, company_id)})

                print "twitter_link----------",twitter_link
                if "news" not in data_to_send["info"] or ("news" in data_to_send["info"] and not data_to_send["info"]["news"]):
                    data_to_send['info'].update({'news':self.news_obj.main(company, name)})
                    data_to_send["news_crawled_timestamp"] = int(time.time())
                        
                data_dict["data"] = data_to_send
                data_dict["fresh_data"] = True
                del data_dict["default_output"]
                    
                print "call to accumulator"        
                self.gm_client.submit_job("tata_profile_finder_accumulator", json.dumps(data_dict) , background= True)
        except Exception as e:
                print "Error in crawlLinkedin() function: ", traceback.format_exec()
        return ""
            
        
    
if __name__ == '__main__':
    profileCrawlerLinkedin().gm_worker.work()