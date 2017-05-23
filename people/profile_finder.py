import time
import json,gearman
import traceback
import pickle
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from linkedin import Linkedin
from mongodb_query import DBQuery

class ProfileFinder(object):
    def __init__(self):
        self.linkedin_obj = Linkedin()
        self.mongo_obj = DBQuery()
        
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
        self.driver = webdriver.Chrome()
        self.headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.81 Safari/537.36'}
        self.driver.get("https://www.linkedin.com/")
        WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="application-body"]')))
        self.driver.find_element_by_xpath('//*[@id="login-email"]').send_keys("shashankdeshpande18@gmail.com")
        self.driver.find_element_by_xpath('//*[@id="login-password"]').send_keys("testing")
        self.driver.find_element_by_xpath('//*[@id="login-submit"]').click()

    def getPerson(self, gearman_job, job):
        print "inside getPerson... "
        data_dict = json.loads(job.data)
        data_to_send = ""
        try:
            db_data = self.mongo_obj.checkPersonExistsByLinkedIn(data_dict["linkedIn_handle"])
            person_in_db = db_data["count"]
            
            if not person_in_db:
                print "data not found in db searching on linkedIn ..."
                a = time.time()
                link = data_dict["linkedIn_handle"]
                link = "https://www.linkedin.com/in/" + link
                profile = self.linkedin_obj.getInfo(link, self.driver)
                print json.dumps(profile, indent=4)
                
                print "time taken :",time.time() - a
                
                self.mongo_obj.insert(profile)
                data_to_send = profile
                
            else:
                print "data found in DB !!!"
                data_to_send = db_data["profile"]    

        except Exception as e:
            print "ERROR : ",traceback.format_exc()
        
        print "data to send",data_to_send
        if "_id" in data_to_send:
            del data_to_send["_id"]
        return pickle.dumps(data_to_send)
        
        
if __name__ == '__main__':
    ProfileFinder().gm_worker.work()