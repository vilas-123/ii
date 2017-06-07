from pyvirtualdisplay import Display
from bs4 import BeautifulSoup
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium import webdriver
from selenium.webdriver.common.by import By
import traceback
import time
import json
display = Display(visible=0, size=(1366, 768))
display.start()
driver = webdriver.Chrome()

def seleniumLogin():
        headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.81 Safari/537.36'}
        driver.get("https://www.linkedin.com/")
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH,'//*[@id="application-body"]')))
        driver.find_element_by_xpath('//*[@id="login-email"]').send_keys("rahul@lightinfosys.com")
        driver.find_element_by_xpath('//*[@id="login-password"]').send_keys("UWLIGHT123")
        driver.find_element_by_xpath('//*[@id="login-submit"]').click()


def hitLinkedInSearch(search_phrase):
		results = ""
		try:
			class_name = "nav-search-bar"
			WebDriverWait(driver, 25).until(EC.presence_of_element_located((By.CLASS_NAME, class_name)))
			div_tag = driver.find_element_by_class_name(class_name)
			search_box = div_tag.find_element_by_tag_name("input")
			search_box.send_keys(search_phrase)
			time.sleep(2)
			search_box.send_keys(Keys.ENTER)
			WebDriverWait(driver, 25).until(EC.presence_of_element_located((By.CLASS_NAME, "search-results-container")))
			search_result = driver.page_source
			search_result = search_result.encode("utf-8")
			soup = BeautifulSoup(search_result,'lxml')
			results = soup.find("ul", {"class":"results-list"})
		except Exception:
			print traceback.format_exc()
		return results

def matchPerson(res_list, name):
    res_list = res_list[:3]
    name_flag = False
    link = ""
    returnvalue = {}
    name =name.split()
    name = [i.strip().lower() for i in name]
    name = [i for i in name if i]
    for res in res_list:
        l_name = ""
        l_name = res.find("span",{"class":"name actor-name"})
        if l_name:
            l_name = l_name.text
            l_name = l_name.split()
            l_name = [i.strip().lower() for i in l_name]
        else:
            l_name = ""	
        
        if len(name) == 1 and name[0] in l_name:
            name_flag = True
        elif len(name) >= 2 and name[0] in l_name and name[1] in l_name:
            name_flag = True
            return_value = res
            break
    if name_flag:
        link = res.find("a")["href"]
        if link:
            if link.startswith('/in/'):
                link = link[4:]
    return link
if __name__ == '__main__':
    try:
        with open("/home/chinmaya/tatabot/helper/key_people_list.txt") as newfile:
                key_people_list = filter(None, map(lambda x:x.strip(),newfile.readlines()))
        seleniumLogin()
        new_list = []
        for search_phrase in key_people_list:
            res = hitLinkedInSearch(search_phrase)
            if res:
                print "found search results on linkedIn for ",search_phrase
                res_info = res.findAll("div", {"class":"search-result__info"})
            if res_info:
                person_info = matchPerson(res_info, search_phrase)
                new_list.append({search_phrase : person_info })
            driver.get("https://www.linkedin.com/")
            time.sleep(2)
        json.dump(new_list,open("key_ppl_dict.json","w"),indent = 4)
    except KeyboardInterrupt:
        json.dump(new_list,open("key_ppl_dict.json","w"),indent = 4)
driver.close()