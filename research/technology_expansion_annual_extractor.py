from socketIO_client import SocketIO
from bs4 import BeautifulSoup
from HTMLParser import HTMLParser
# from BeautifulSoup import BeautifulStoneSoup
from copy import deepcopy
import random
import traceback
import re, os, json
import pdb
import glob
import time
import gearman
import sys # sys.setdefaultencoding() does not exist, here!
reload(sys) # Reload does the trick!
sys.setdefaultencoding('UTF8')
from collections import Counter
from pymongo import MongoClient

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class tech_abs(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task('get_tech', self.sendData)
        self.company_dict = {}
        self.db = "tata_company_data"
        self.collection = "accenture_pdf_technology_expansion_data"
        print '===init done==='

    def getDataFromMongo(self, company_id):
        try:
            company_data_mongo = {}
            mongo_data_yahoo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            company_data_mongo = mongo_data_yahoo_obj[self.db][self.collection].find_one({"company_id" : str(company_id)})
        except Exception as e:
            print "\nError in getDataFromMongo", traceback.format_exc(), e
        return company_data_mongo

    def dumpInMongo(self, result):
        try:
            mongo_data_yahoo_obj =MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            # company_data_mongo = mongo_data_yahoo_obj[self.db][self.collection].find_one({"company_id" : str(self.company_dict["id"])})
            # if company_data_mongo:
            #     for each in mongo_data:
            #         if each not in company_data_mongo:
            #             company_data_mongo[each] = mongo_data[each]
            #     mongo_data_yahoo_obj[self.db][self.collection].save(company_data_mongo)
            # else:
            mongo_data = {}
            mongo_data["source"] = "annual report"
            mongo_data["company_data"] = self.company_dict
            mongo_data["company_id"] = self.company_dict["id"]
            mongo_data["result"] = result
            company_data_mongo = mongo_data_yahoo_obj[self.db][self.collection].insert(mongo_data)
        except Exception as e:
            print "\nError in dumpInMongo", traceback.format_exc(), e


    def remove_data(self, path_dir):
        # pdb.set_trace()
        path = path_dir
        text_temp = []
        for filename in os.listdir(path):
            if filename.endswith('.html'):
                f = open(path+filename)


                for line in f.readlines():
                    # l = ''.join([i if ord(i) < 128 else ' ' for i in line])
                    l = HTMLParser().unescape(line)
                    soup = BeautifulSoup(l, 'html.parser')
                    text_temp.extend(soup.find_all('p'))
        self.to_remove = []
        cnt = Counter(text_temp)
        for key in cnt.keys():
            if cnt[key] > 2:
                self.to_remove.append(str(key))
        # print self.to_remove

    def makeEachTabData(self, data, key_name, tab_data, input_path, tab_name, tab_css):
        try:
            copied_data = deepcopy(data)
            copied_data["crawler_type"] = "research"
            copied_data["crawler_name"] = "annualreport_" + tab_name
            copied_data["data"] = { key_name + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()).split(".")[0] + "_" + copied_data["crawler_name"]  :  tab_data, tab_name + "_css" : tab_css, key_name + "_crawled_timestamp" : str(time.time()).split(".")[0],
                                    "source_link" : [input_path]
                                   }
            copied_data["source_link"] = [input_path]
            copied_data["fresh_data"] = True
        except Exception as e:
            print "Error in makeEachTabData", traceback.format_exc(), e
        return copied_data

    def sendData(self, gearman_job, gearman_data):
        try:
            data = json.loads(gearman_data.data)
            result = self.get_data(data)
            # import pdb; pdb.set_trace()
            technology_css = result.get("technology_css",[])
            technology_data = result.get("technology_data", "")
            expansion_data = result.get("expansion_data", "")
            expansion_css = result.get("expansion_css", [])
            link = data.get("link", "")
            technology_tab_data = self.makeEachTabData(data, "technology_data", technology_data, link, "technology", technology_css)
            expansion_tab_data = self.makeEachTabData(data, "expansion_data", expansion_data, link, "expansion", expansion_css)
            self.gm_client.submit_job(str(self.worker_names["research_technology_accumulator"]), data=json.dumps(technology_tab_data), background = True, wait_until_complete = False)
            self.gm_client.submit_job(str(self.worker_names["research_expansion_accumulator"]), data=json.dumps(expansion_tab_data), background = True, wait_until_complete = False)
        except Exception as e:
            print "Error in sendData", traceback.format_exc(), e
            import pdb; pdb.set_trace()
        return json.dumps({})

    def get_data(self, data):
        result = { "technology_data" : "", "technology_css": [], "expansion_data" : "", "expansion_css" : []}
        try:
            print "call recieved..."

            # import pdb;pdb.set_trace()
            req_tag = []
            exp_tag = []
            # data = json.loads(gm_data.data)
            # print json.dumps(data, indent = 4)
            path = data['path']

            # result["sId"] = data["sId"]
            # self.company_dict = data['company_dict']
            # company_id = data['company_dict']["id"]
            files = []
            final_text = []
            # company_data = self.getDataFromMongo(company_id)
            self.remove_data(path)
            for filename in os.listdir(path):
                if filename.endswith('.html'):
                    f = open(path+filename)

                    text_temp = []
                    for line in f.readlines():
                        l = HTMLParser().unescape(line)
                        soup = BeautifulSoup(l, 'html.parser')
                        text_temp.extend(soup.find_all('p'))
                    p_txt = text_temp
                    tech_abs = []
                    p_text_cpy = p_txt[:]
                    for i in range(len(p_txt)):
                        txt = p_text_cpy[i].text
                        txt = re.sub(r'\s', '',str(txt))
                        txt = re.sub(r'[^a-zA-Z<>]', '', txt)

                        if re.search('technologyabsorptionadaptationandinnovation', txt.lower()) and not(re.search('conservation|foreign', txt.lower()) or re.search('energy', txt.lower())) and p_txt[i].find_all('b'):
                            print 'from 1===========>>>>>\n\n'
                            f = open(path+filename)
                            style = BeautifulSoup(f, 'html.parser')
                            files.append(filename)
                            for j in range(i, len(p_txt)):
                                # print p_txt[j]
                                if str(p_text_cpy[j]) not in self.to_remove:
                                    req_tag.append(str(p_txt[j]))
                                # print str(p_txt[j].text).lower()
                                final_text.append(p_txt[j].text)
                                if re.search(r'foreign exchange earnings', str(p_txt[j].text).lower()):
                                    # pdb.set_trace()
                                    # req_tag = req_tag[:j]
                                    n = req_tag.pop()
                                    tech_abs = p_txt[i:j]
                                    break
                            break
                    p_text_cpy = p_txt[:]
                    for i in range(len(p_txt)):
                        txt = p_text_cpy[i].text
                        txt = re.sub(r'\s', '',str(txt))
                        txt = re.sub(r'[^a-zA-Z<>]', '', txt)
                        if re.search('strategicandquickexpansion|modernisationandexpansionplans|modernisationandexpansionprogramme|projectsandexpansionplans|strategicinvestments|futureplans|modernisationexpansionprogramme|visionofexpansion|futurefitprogram', txt.lower()) and p_txt[i].find_all('b') and not exp_tag:
                            print 'from 1===========>>>>>\n\n'
                            f = open(path+filename)
                            style2 = BeautifulSoup(f, 'html.parser')
                            files.append(filename)
                            for j in range(i, len(p_txt)):
                                if str(p_text_cpy[j]) not in self.to_remove:
                                    exp_tag.append(str(p_txt[j]))
                                # print str(p_txt[j].text).lower()
                                final_text.append(p_txt[j].text)
                            break
            if not req_tag:
                for filename in os.listdir(path):
                    if filename.endswith('.html'):
                        f = open(path+filename)
                        text_temp = []
                        # pdb.set_trace()
                        for line in f.readlines():
                            l = HTMLParser().unescape(line)
                            soup = BeautifulSoup(l, 'html.parser')
                            text_temp.extend(soup.find_all('p'))
                        p_txt = text_temp
                        tech_abs = []
                        # pdb.set_trace()
                        p_text_cpy = p_txt[:]
                        for i in range(len(p_txt)):
                            txt = p_text_cpy[i].text
                            txt = re.sub(r'\s', '',txt)
                            txt = re.sub(r'[^a-zA-Z<>]', '', txt)
                            if re.search('technologyabsorption', txt.lower()) and not(re.search('conservation|foreign', txt.lower()) or re.search('energy', txt.lower())) and p_txt[i].find_all('b') and not req_tag:
                                files.append(filename)
                                # pdb.set_trace
                                print txt
                                print 'from 2===========>>>>>\n\n'
                                f = open(path+filename)
                                style = BeautifulSoup(f, 'html.parser')
                                for j in range(i, len(p_txt)):
                                    if str(p_text_cpy[j]) not in self.to_remove:
                                        req_tag.append(str(p_txt[j]))
                                    # print str(p_txt[j].text).lower()
                                    final_text.append(p_txt[j].text)
                                    if re.search(r'foreign exchange earnings', str(p_txt[j].text).lower()):
                                        # req_tag = req_tag[:j]
                                        n = req_tag.pop()
                                        tech_abs = p_txt[i:j]
                                        break
                                break

                            elif re.search('technologyabsorption', txt.lower()) and not(re.search('conservation|foreign', txt.lower()) or re.search('energy', txt.lower())) and not(p_txt[i].find_all('b')) and not req_tag:
                                files.append(filename)
                                print 'from 3===========>>>>>\n\n'
                                f = open(path+filename)
                                style = BeautifulSoup(f, 'html.parser')
                                for j in range(i, len(p_txt)):
                                    if str(p_text_cpy[j]) not in self.to_remove:
                                        req_tag.append(str(p_txt[j]))
                                    # print str(p_txt[j].text).lower()
                                    final_text.append(p_txt[j].text)
                                    if re.search(r'foreign exchange earnings', str(p_txt[j].text).lower()):
                                        # pdb.set_trace()
                                        # req_tag = req_tag[:j]
                                        n = req_tag.pop()
                                        tech_abs = p_txt[i:j]
                                        break
                                break
                final_text = '\n'.join(final_text)

            else:
                final_text = '\n'.join(final_text)
            # print req_tag
            print len(req_tag), '<===========len'
            #import pdb;pdb.set_trace()

            req_tag = ''.join(req_tag)
            shareholding_html = req_tag
            shareholding_html = re.sub('\xc2\xa0', ' ', shareholding_html)
            # print shareholding_html
            shareholding_html = re.sub(r'[\\]+', '', shareholding_html)
            if shareholding_html:
                soup = BeautifulSoup(shareholding_html, 'html.parser')
                st_string = ''
                for styletag in style.findAll('style', type='text/css'):
                    if not styletag.string: # probably an external sheet
                        continue
                    st_string += '<style type="text/css">' + str(styletag.string) + '</style>'
                    st_string = re.sub(r"(-[a-zA-Z]+-transform.*)","", st_string,re.MULTILINE)

            soup = BeautifulSoup(shareholding_html, "html.parser")
            elem_found = 1
            style_px = ""
            style_top_px = ""
            allelem = soup.find_all(['p'])
            final_shareholding_html = ""
            top_elem_px = float("inf")
            left_elem_px = float("inf")
            direct_match = False
            head_class = ""
            comma_count = 0
            j = len(allelem)
            i = 0
            for elem in allelem:
                this_loop_found = 0
                shareholding_parent = elem
                shareholding_string = shareholding_parent.text
                style_str = shareholding_parent["style"]
                class_str = shareholding_parent['class']
                rgx_px = re.search(r"(?<=left:)\d{1,5}", style_str)
                rgx_top_px = re.search(r"(?<=top:)\d{1,5}", style_str)
                # pdb.set_trace()
                #print "rgx_px", rgx_px
                #print "rgx_top_px", rgx_top_px
                #raw_input("Found")
                if i==0:
                    if rgx_px:
                        style_px = rgx_px.group(0)
                    if rgx_top_px:
                        style_top_px = rgx_top_px.group(0)
                        this_loop_found = 1
                        head_class = class_str
                i += 1
                elem_found = 1
                #print "elem_found {}".format(elem_found)

                if elem_found and this_loop_found == 0:
                    #raw_input("In here =========>")
                    if rgx_top_px:
                        if top_elem_px > int(rgx_top_px.group(0)):
                            top_elem_px = int(rgx_top_px.group(0))
                    if rgx_px:
                        if left_elem_px > int(rgx_px.group(0)):
                            left_elem_px = int(rgx_px.group(0))
                    if rgx_px and rgx_top_px:
                        rx = rgx_px.group(0)
                        rx_top = rgx_top_px.group(0)
                        if style_px == rx and head_class == class_str:
                            rgx_px = ""
                            rgx_top_px = ""
                            elem_found = 0
                    if elem_found:
                        if rgx_top_px:
                            shareholding_parent['style'] = re.sub(r'(?<=top:)\d{1,5}',str(int(rgx_top_px.group(0)) - top_elem_px),shareholding_parent['style'])
                        if rgx_px:
                            shareholding_parent['style'] = re.sub(r'(?<=left:)\d{1,5}',str(int(rgx_px.group(0)) - left_elem_px),shareholding_parent['style'])
                        final_shareholding_html += str(shareholding_parent)

                temp_file = "web/views/tmp/{}.html".format(str(time.time()).split(".")[0] + "_annualreport_technology")
                with open(temp_file, "w") as wh:
                    htmls_str = '<html><head>' + st_string + '</head><body>' + final_shareholding_html + '<br><br><br><br></body></html>'
                    wh.write(htmls_str)
                    # print "htmls_str", htmls_str
                # raw_input("~~~")
                result["technology_css"] = [st_string]
                if temp_file:
                    result["technology_data"] = temp_file.split('/')[-1]
                else:
                    result["technology_data"] = ""
            print '\n\n================\n\n',exp_tag
            exp_tag = ''.join(exp_tag)
            shareholding_html = exp_tag
            shareholding_html = re.sub('\xc2\xa0', ' ', shareholding_html)
            # print shareholding_html
            shareholding_html = re.sub(r'[\\]+', '', shareholding_html)
            if shareholding_html:
                soup = BeautifulSoup(shareholding_html, 'html.parser')
                st_string = ''
                for styletag in style2.findAll('style', type='text/css'):
                    if not styletag.string: # probably an external sheet
                        continue
                    st_string += '<style type="text/css">' + str(styletag.string) + '</style>'
                    st_string = re.sub(r"(-[a-zA-Z]+-transform.*)","", st_string,re.MULTILINE)


            soup = BeautifulSoup(shareholding_html, "html.parser")
            elem_found = 1
            style_px = ""
            style_top_px = ""
            allelem = soup.find_all(['p'])
            final_shareholding_html = ""
            top_elem_px = float("inf")
            left_elem_px = float("inf")
            direct_match = False
            head_class = ""
            comma_count = 0
            i = 0
            for elem in allelem:
                this_loop_found = 0
                shareholding_parent = elem
                shareholding_string = shareholding_parent.text
                style_str = shareholding_parent["style"]
                class_str = shareholding_parent['class']
                rgx_px = re.search(r"(?<=left:)\d{1,5}", style_str)
                rgx_top_px = re.search(r"(?<=top:)\d{1,5}", style_str)
                # pdb.set_trace()
                #print "rgx_px", rgx_px
                #print "rgx_top_px", rgx_top_px
                #raw_input("Found")
                if i==0:
                    if rgx_px:
                        style_px = rgx_px.group(0)
                    if rgx_top_px:
                        style_top_px = rgx_top_px.group(0)
                        this_loop_found = 1
                        head_class = class_str
                i += 1
                elem_found = 1
                #print "elem_found {}".format(elem_found)

                if elem_found and this_loop_found == 0:
                    #raw_input("In here =========>")
                    if rgx_top_px:
                        if top_elem_px > int(rgx_top_px.group(0)):
                            top_elem_px = int(rgx_top_px.group(0))
                    if rgx_px:
                        if left_elem_px > int(rgx_px.group(0)):
                            left_elem_px = int(rgx_px.group(0))
                    if rgx_px and rgx_top_px:
                        rx = rgx_px.group(0)
                        rx_top = rgx_top_px.group(0)
                        if style_px == rx and head_class == class_str:
                            rgx_px = ""
                            rgx_top_px = ""
                            elem_found = 0
                    if elem_found:
                        if rgx_top_px:
                            shareholding_parent['style'] = re.sub(r'(?<=top:)\d{1,5}',str(int(rgx_top_px.group(0)) - top_elem_px),shareholding_parent['style'])
                        if rgx_px:
                            shareholding_parent['style'] = re.sub(r'(?<=left:)\d{1,5}',str(int(rgx_px.group(0)) - left_elem_px),shareholding_parent['style'])
                        final_shareholding_html += str(shareholding_parent)

                temp_file = "web/views/tmp/{}.html".format(str(time.time()).split(".")[0] + "_annualreport_expansion")
                with open(temp_file, "w") as wh:
                    htmls_str = '<html><head>' + st_string + '</head><body>' + final_shareholding_html + '<br><br><br><br></body></html>'
                    wh.write(htmls_str)
                #     # print "htmls_str", htmls_str
                # raw_input("~~~")

                result["expansion_css"] = [st_string]
                if temp_file:
                    result["expansion_data"] = temp_file.split('/')[-1]
                else:
                    result["expansion_data"] = ""

            print result
            # self.dumpInMongo(result)

            # socketIO.emit("company_details_accenture", json.dumps(result))
            print 'Done'
            # raw_input("---")
        except Exception as e:
            print "Error in technology", traceback.format_exc(), e
        return result

if __name__ == '__main__':
    t_a = tech_abs()
    t_a.gm_worker.work()
