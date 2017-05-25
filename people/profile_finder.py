import time
import json,gearman
import traceback
import pickle
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from people.get_linkedin import GetHandles
from people.linkedin import Linkedin
from people.mongodb_query import DBQuery
from people.bloomberg import Bloomberg
from people.news import News

from pyvirtualdisplay import Display

class ProfileFinder(object):
    def __init__(self):
        self.linkedin_obj = Linkedin()
        self.mongo_obj = DBQuery()
        self.getlinkedin_obj = GetHandles()
        self.bloomberg_obj = Bloomberg()
        self.news_obj = News()
        
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as filename:
            self.worker_config = json.load(filename)

        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_config["person"]), self.getPerson)
        print "wait logging in LinkedIn"
        self.seleniumLogin()
        print "Now ready ..."
    
    def seleniumLogin(self):
        display = Display(visible=0, size=(1366, 768))
        display.start()
        self.driver = webdriver.Chrome()
        self.headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.81 Safari/537.36'}
        self.driver.get("https://www.linkedin.com/")
        WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="application-body"]')))
        # self.driver.find_element_by_xpath('//*[@id="login-email"]').send_keys("shashankdeshpande18@gmail.com")
        # self.driver.find_element_by_xpath('//*[@id="login-password"]').send_keys("testing")
        
        self.driver.find_element_by_xpath('//*[@id="login-email"]').send_keys("rahul@lightinfosys.com")
        self.driver.find_element_by_xpath('//*[@id="login-password"]').send_keys("UWLIGHT123")
        
        self.driver.find_element_by_xpath('//*[@id="login-submit"]').click()

    def hitLinkedin(self, data_dict):
        
        profile = {}
        link = data_dict["linkedIn_handle"]
        name = data_dict["name"]
        company = data_dict["company"]
        if link and name:
            if not link.startswith("http"):
                link = "https://www.linkedin.com/in/" + link
            
            print "searching on linkedIn ..."
            profile = self.linkedin_obj.getInfo(link, self.driver, name, company)
            # print "Result from LINKEDIN====>",json.dumps(profile, indent=4)
        return profile

    def getData(self, data_dict):
        person_in_db = 0
        if "linkedIn_handle" in data_dict and data_dict["linkedIn_handle"]:
            db_data = self.mongo_obj.checkPersonExistsByLinkedIn(data_dict["linkedIn_handle"])
            
            print db_data
            person_in_db = db_data["count"]
        if not person_in_db:
            db_data = self.mongo_obj.checkPersonExistsByName(data_dict)
            person_in_db = db_data["count"]
            
        profile = {}
        if not person_in_db:
            profile = self.hitLinkedin(data_dict)
            print profile
            if profile:
                self.mongo_obj.insert(profile)
            data_to_send = profile
            
        else:
            print "data found in DB !!!"
            data_to_send = db_data["profile"]    
        return data_to_send

    def getPerson(self, gearman_job, job):
        print "inside getPerson... "
        data_dict = json.loads(job.data)
        data_to_send = {}
        print json.dumps(data_dict,indent=4)
        try:
            data_to_send = self.getData(data_dict)
            if not data_to_send:
                print "IN ELSE ==>>>>>>>>"
                if "name" in data_dict and data_dict["name"]:
                    name = data_dict["name"]
                    company = ""
                    if "company" in data_dict and data_dict["company"]:
                        company = data_dict["company"]
                    linkedin_data = self.getlinkedin_obj.searchPerson(name, self.driver, company)
                    print "After finding linkedin URL ==>", json.dumps(linkedin_data,indent=4)
                    link = linkedin_data["linkedin"]
                    # print "link:",link
                    data_to_send = self.hitLinkedin({
                        "name" : name,
                        "company" : company,
                        "linkedIn_handle" : link
                        })
                    if not data_to_send:
                        data_to_send = self.bloomberg_obj.start(name,company, self.driver)
                    # if data_to_send:
                    #     print "DATA FOUND"
                    #     print "NEWS==>", self.news_obj.main(name, company, self.driver)
                    #     data_to_send["info"]["news"] = self.news_obj.main(name, company, self.driver)
                    #     self.mongo_obj.insert(data_to_send)
            if "_id" in data_to_send:
                del data_to_send["_id"]
        except Exception as e:
            print "ERROR : ",traceback.format_exc()
        print "*"*50
        print "data to send",json.dumps(data_to_send, indent =4)
        self.driver.get("https://www.linkedin.com/")
        return json.dumps(data_to_send)
        
        
if __name__ == '__main__':
    ProfileFinder().gm_worker.work()