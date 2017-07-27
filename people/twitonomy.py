from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import json
import re
import gearman
from pyvirtualdisplay import Display
from unidecode import unidecode
import time
import traceback

class twit(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.login()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task('twitter_analysis',self.extract)

    def login(self):
        try:
            print "in login"
            display = Display(visible=0, size=(1024, 768))
            display.start()
            # chromedriver = '/usr/local/bin/chromedriver'
            self.browser = webdriver.Chrome()
            # print ("please wait for 30 seconds")
            # browser.implicitly_wait(30) # seconds
            # actions = webdriver.ActionChains(browser)
            self.browser.get("http://www.twitonomy.com/auth.php")
            sign = self.browser.find_element_by_xpath("//*[@id='btnSignIn']/img")
            sign.click()
            username = self.browser.find_element_by_xpath('//*[@id="username_or_email"]')
            password = self.browser.find_element_by_xpath('//*[@id="password"]')
            username.send_keys("saranyu55")
            password.send_keys("surya2612")
            login_attempt = self.browser.find_element_by_xpath("//*[@id='allow']")
            login_attempt.submit()
            print "login successful"
        except Exception as e:
            print "Error in Login"
       
    
    def extract(self,job,gearman_job):
        twit_analysis = {"most_retweeted":{},
                         "hashtags_most_used":{}
                        }
        try:
            gearman_data = json.loads(gearman_job.data)
            print gearman_data
            name = gearman_data["screen_name"]
            name = name.strip()
            self.browser.get("http://www.twitonomy.com/profile.php?sn={}".format(name))
            WebDriverWait(self.browser, 15).until(EC.presence_of_element_located((By.XPATH,'//*[@id="blocUserTopRTs"]')))
            time.sleep(5)
            html = self.browser.page_source
            html = html.replace('\\\"',"'")
            html = html.replace("\'","")
            html = html.replace("}}']","}}]")
            data = re.findall('var data = {.*}',html, re.M)
            data = re.sub("u'var data = ", '  ', str(data))
            data = re.sub("[']", '', str(data))
            data = json.loads(data)
            if data:
                data = data[0]
            if "array_rt_own" in data and data["array_rt_own"]:
                twit_analysis["most_retweeted"] = { "@"+key: value for key, value in data["array_rt_own"].items()}
            if "array_hashtags" in data and data["array_hashtags"]:
                twit_analysis["hashtags_most_used"] = { "#"+key: value for key, value in data["array_hashtags"].items()}
        except Exception as e:
            print "Error in extracting analysis data:\n", traceback.format_exc()
        print json.dumps(twit_analysis, indent=4)
        return json.dumps(twit_analysis)
                        
if __name__ == '__main__':
    twit().gm_worker.work()