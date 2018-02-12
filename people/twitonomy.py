from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import json
import re, traceback
import gearman
import subprocess
from pyvirtualdisplay import Display
from unidecode import unidecode
import time
from time import sleep
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from common.get_proxy import GetProxyClass

class twit(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("people/linkedin_twitter_login.json") as fr:
            self.login_file = json.load(fr)
        self.login_time = 0
        self.proxy_dict = GetProxyClass().getProxy()
        self.login()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task('twitter_analysis',self.extract)

    def login(self):
        try:
            print "in login"
            self.display = Display(visible=0, size=(1024, 768))
            self.display.start()
            # chromedriver = '/usr/local/bin/chromedriver'
            proxy = self.proxy_dict["http"]
            chrome_options = webdriver.ChromeOptions()
            chrome_options.add_argument('--proxy-server=%s' % proxy)
            chrome_options.add_argument('--no-sandbox')
            self.browser = webdriver.Chrome("/usr/local/bin/chromedriver", chrome_options = chrome_options)
            # print ("please wait for 30 seconds")
            # browser.implicitly_wait(30) # seconds
            # actions = webdriver.ActionChains(browser)
            self.browser.get("http://www.twitonomy.com/auth.php")
            sleep(5)
            WebDriverWait(self.browser, 25).until(EC.presence_of_element_located((By.XPATH,"//*[@id='btnSignIn']/img")))
            sign = self.browser.find_element_by_xpath("//*[@id='btnSignIn']/img")
            sign.click()
            WebDriverWait(self.browser, 25).until(EC.presence_of_element_located((By.XPATH,'//*[@id="username_or_email"]')))
            username = self.browser.find_element_by_xpath('//*[@id="username_or_email"]')
            WebDriverWait(self.browser, 25).until(EC.presence_of_element_located((By.XPATH,'//*[@id="password"]')))
            password = self.browser.find_element_by_xpath('//*[@id="password"]')
            username.send_keys(str(self.login_file["twitter"]["username"]))
            password.send_keys(str(self.login_file["twitter"]["password"]))
            WebDriverWait(self.browser, 25).until(EC.presence_of_element_located((By.XPATH,"//*[@id='allow']")))
            login_attempt = self.browser.find_element_by_xpath("//*[@id='allow']")
            login_attempt.submit()
            self.login_time = time.time()
            print "login successful"
        except Exception as e:
            print traceback.format_exc()
            self.restartWorker()

    #def extract(self,job,gearman_job):
    def extract(self,job,gearman_job):
        current_time = time.time()
        print "Login Time: ", self.login_time
        print "Current Time: ", current_time
        if self.login_time and (current_time - self.login_time > 12000):
            self.login()
        twit_analysis = {"most_retweeted":{},
                         "users_most_retweeted":{}
                        }
        try:
            gearman_data = json.loads(gearman_job.data)
            print gearman_data
            curr_url = self.browser.current_url
            if "login_challenge" in curr_url:
                print "\nLogin challange thrown by twitonomy\n"
                WebDriverWait(self.browser, 25).until(EC.presence_of_element_located((By.ID, "challenge_response")))
                ph_number = self.browser.find_element_by_id("challenge_response")
                ph_number.send_keys(str(self.login_file["twitter"]["registered_mob_num"]))
                WebDriverWait(self.browser, 25).until(EC.presence_of_element_located((By.ID, "email_challenge_submit")))
                submit_button = self.browser.find_element_by_id("email_challenge_submit")
                submit_button.submit()
                print "\nphone number submitted !!!\n"

            WebDriverWait(self.browser, 25).until(EC.presence_of_element_located((By.ID, "getProfile")))
            search_user = self.browser.find_element_by_id("getProfile")
            name  = gearman_data["screen_name"]
            search_user.send_keys(name)
            search_user.send_keys(Keys.RETURN)
            WebDriverWait(self.browser, 75).until(EC.presence_of_element_located((By.ID, "hashtagsTable")))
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
            print "===Error===\n"
            print traceback.format_exc()
            self.restartWorker()

        self.browser.get("http://www.twitonomy.com/dashboard.php")
        print json.dumps(twit_analysis, indent=4)
        print "Processing Time: ", time.time() - current_time
        return json.dumps(twit_analysis)

    def restartWorker(self):
        print "\nRestarting worker.."
        self.browser.quit()
        self.display.stop()
        subprocess.call(['chmod', 'u+x', "people/killall.sh"])
        subprocess.call("people/killall.sh", shell=True)
        print "Done"


if __name__ == '__main__':
    print "running in foreground"
    twit().extract("",{"screen_name":"sachin_rt"})
    # twit().gm_worker.work()
