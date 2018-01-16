import random
import json
import time
import re
import sys
from bs4 import BeautifulSoup
from os import listdir
from os.path import isfile, join
from geotext import GeoText
import traceback
from collections import defaultdict

class ReadHTML(object):
    def __init__(self):
        # self.crawled = json.load(open('crawled.json'))
        pass

    def clean_text(self, text):
        return ''.join([i if ord(i) < 128 else ' ' for i in text])

    def read_data(self, read_dir):
        try:
            if len(read_dir.split("/")) > 2:
                only_dir = read_dir.split("/")[-2]
                onlyfiles = [(f, int(f.replace(only_dir + "-", "").replace(".html", ""))) for f in listdir(read_dir) if isfile(join(read_dir, f)) and f.lower().endswith("html") and not f.lower().endswith("-outline.html") and not f.lower().endswith("_ind.html") and f != only_dir + ".html"]
                onlyfiles = sorted(onlyfiles, key=lambda f: f[1])
                print "onlyfiles", onlyfiles, '\n'
                # result = {}
                # result["css"] = []
                # result["shareholdingpattern"] = []
                # result["financialresults"] = []
                # result["plantlocations"] = []
                # result["singleplants"] = []
                result = defaultdict(str)
                result['singleplants'] = []
                for html_file in onlyfiles:
                    print "file: ", html_file[0]
                    html_str = open(read_dir + "/" + html_file[0]).read()
                    html_str = re.sub(r'&#160;', ' ', html_str)
                    #soup = BeautifulSoup(open(read_dir + "/" + html_file[0]), "html.parser")
                    #soup = BeautifulSoup(html_str, "html.parser")
                    html_str = re.sub(r"(-[a-zA-Z]+-transform.*)","",html_str,re.MULTILINE)
                    soup = BeautifulSoup(html_str, "html.parser")
                    elem_found = 0
                    style_px = ""
                    style_top_px = ""
                    allelem = soup.find_all(['p'])
                    shareholding_html = ""
                    top_elem_px = float("inf")
                    left_elem_px = float("inf")
                    direct_match = False
                    head_class = ""
                    comma_count = 0
                    for elem in allelem:
                        this_loop_found = 0
                        shareholding_parent = elem
                        shareholding_string = shareholding_parent.text
                        style_str = shareholding_parent["style"]
                        class_str = shareholding_parent['class']
                        rgx_px = re.search(r"(?<=left:)\d{1,5}", style_str)
                        rgx_top_px = re.search(r"(?<=top:)\d{1,5}", style_str)
                        if "shareholding pattern" in shareholding_string.lower():
                            belemlen = 1
                            #if "shareholding pattern" == shareholding_string.lower().strip():
                                ##exact match don't be bothered to look for b tag
                            #    belemlen = 1
                            #    direct_match = True
                            #belem = shareholding_parent.find_all(['b'])
                            #for bel in belem:
                            #    if "shareholding pattern" in bel.text.lower():
                            #        belemlen = 1
                            #        break
                            if belemlen:
                                #print "rgx_px", rgx_px
                                #print "rgx_top_px", rgx_top_px
                                #raw_input("Found")
                                if rgx_px:
                                    style_px = rgx_px.group(0)
                                if rgx_top_px:
                                    style_top_px = rgx_top_px.group(0)
                                elem_found = 1
                                #print "elem_found {}".format(elem_found)
                                this_loop_found = 1
                                head_class = class_str
                        if elem_found and this_loop_found == 0:
                            #raw_input("In here =========>")
                            if rgx_top_px:
                                if top_elem_px == float("inf"):
                                    top_elem_px = int(rgx_top_px.group(0)) - 5
                            if rgx_px:
                                if left_elem_px == float("inf"):
                                    left_elem_px = int(rgx_px.group(0)) - 5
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
                                if rgx_top_px and rgx_px:
                                    if int(rgx_top_px.group(0)) > top_elem_px:
                                        shareholding_html += str(shareholding_parent)
                    if shareholding_html:
                        comma_count = len(re.findall(r"((\d+),\d{1,})+", shareholding_html))
                        without_comma = len(re.findall(r"(\d{4,})", shareholding_html))
                        if comma_count >= 5 or without_comma >= 5:
                            st_string = ''
                            for styletag in soup.findAll('style', type='text/css'):
                                if not styletag.string: # probably an external sheet
                                    continue
                                st_string += '<style type="text/css">' + str(styletag.string) + '</style>'
                                # st_string += str(styletag.string)
                            # result["shareholdingpattern_css"].append(st_string)
                            # result["shareholdingpattern"].append(shareholding_html)
                            temp = str(time.time()).split(".")[0] + "_annualreport_shareholdings"
                            temp_link = "web/views/tmp/{}.html".format(temp)
                            with open(temp_link, "w") as wh:
                               htmls_str = '<html><head>' + st_string + '</head><body>' + shareholding_html + '<br><br><br><br></body></html>'
                               wh.write(htmls_str)
                               #print "htmls_str", htmls_str
                            result["shareholdingpattern"] = temp_link.split('/')[-1]
                        #raw_input("~~~")
                        #print result
                    #soup = BeautifulSoup(open(read_dir + "/" + html_file[0]), "html.parser")
                    html_str = open(read_dir + "/" + html_file[0]).read()
                    html_str = re.sub(r'&#160;', ' ', html_str)
                    #soup = BeautifulSoup(open(read_dir + "/" + html_file[0]), "html.parser")
                    #soup = BeautifulSoup(html_str, "html.parser")
                    html_str = re.sub(r"(-[a-zA-Z]+-transform.*)","",html_str,re.MULTILINE)
                    soup = BeautifulSoup(html_str, "html.parser")
                    elem_found = 0
                    style_px = ""
                    style_top_px = ""
                    allelem = soup.find_all(['p'])
                    shareholding_html = ""
                    top_elem_px = float("inf")
                    left_elem_px = float("inf")
                    direct_match = False
                    head_class = ""
                    comma_count = 0
                    for elem in allelem:
                        this_loop_found = 0
                        shareholding_parent = elem
                        shareholding_string = shareholding_parent.text
                        style_str = shareholding_parent["style"]
                        class_str = shareholding_parent['class']
                        rgx_px = re.search(r"(?<=left:)\d{1,5}", style_str)
                        rgx_top_px = re.search(r"(?<=top:)\d{1,5}", style_str)
                        if "financial result" in shareholding_string.lower():
                            belemlen = 0
                            if "financial result" == shareholding_string.lower().strip():
                                ##exact match don't be bothered to look for b tag
                                belemlen = 1
                                direct_match = True
                            belem = shareholding_parent.find_all(['b'])
                            for bel in belem:
                                if "financial result" in bel.text.lower():
                                    belemlen = 1
                                    break
                            if belemlen:
                                #print "rgx_px", rgx_px
                                #print "rgx_top_px", rgx_top_px
                                #raw_input("Found")
                                if rgx_px:
                                    style_px = rgx_px.group(0)
                                if rgx_top_px:
                                    style_top_px = rgx_top_px.group(0)
                                elem_found = 1
                                print "elem_found {}".format(elem_found)
                                this_loop_found = 1
                                head_class = class_str
                        if elem_found and this_loop_found == 0:
                            #raw_input("In here =========>")
                            if rgx_px:
                                if top_elem_px > int(rgx_top_px.group(0)):
                                    top_elem_px = int(rgx_top_px.group(0)) - 5
                                if left_elem_px > int(rgx_px.group(0)):
                                    left_elem_px = int(rgx_px.group(0)) - 5
                                rx = rgx_px.group(0)
                                rx_top = rgx_top_px.group(0)
                                if style_px == rx and head_class == class_str:
                                    rgx_px = ""
                                    rgx_top_px = ""
                                    elem_found = 0
                            #print "----", shareholding_string, "shareholding_parent", shareholding_parent
                            #raw_input("Press Enter")
                            if elem_found:
                                #print "==========beffore=========="
                                #print shareholding_parent['style']
                                #print "==========after============="

                                shareholding_parent['style'] = re.sub(r'(?<=top:)\d{1,5}',str(int(rgx_top_px.group(0)) - top_elem_px),shareholding_parent['style'])
                                #print shareholding_parent['style']
                                #raw_input()
                                shareholding_parent['style'] = re.sub(r'(?<=left:)\d{1,5}',str(int(rgx_px.group(0)) - left_elem_px),shareholding_parent['style'])
                                shareholding_html += str(shareholding_parent)
                                # print "financial results found"
                                # raw_input()
                    if shareholding_html:
                        comma_count = len(re.findall(r"((\d+),\d{1,})+", shareholding_html))
                        if comma_count >= 5:
                            st_string = ''
                            for styletag in soup.findAll('style', type='text/css'):
                                if not styletag.string: # probably an external sheet
                                    continue
                                st_string += '<style type="text/css">' + str(styletag.string) + '</style>'
                                # st_string += str(styletag.string)
                        #     result["financialresults_css"].append(st_string)
                        #     result["financialresults"].append(shareholding_html)
                            temp = str(time.time()).split(".")[0] + "_annualreport_finance"
                            temp_link = "web/views/tmp/{}.html".format(temp)
                            with open(temp_link, "w") as wh:
                               htmls_str = '<html><head>' + st_string + '</head><body>' + shareholding_html + '<br><br><br><br></body></html>'
                               wh.write(htmls_str)
                            # #    print "htmls_str", htmls_str
                            result["financialresults"] = temp_link.split('/')[-1]
                    #raw_input("~~~")
                    html_str = open(read_dir + "/" + html_file[0]).read()
                    html_str = re.sub(r'&#160;', ' ', html_str)
                    #soup = BeautifulSoup(open(read_dir + "/" + html_file[0]), "html.parser")
                    #soup = BeautifulSoup(html_str, "html.parser")
                    #soup = BeautifulSoup(open(read_dir + "/" + html_file[0]), "html.parser")
                    html_str = re.sub(r"(-[a-zA-Z]+-transform.*)","",html_str,re.MULTILINE)
                    soup = BeautifulSoup(html_str, "html.parser")
                    elem_found = 0
                    style_px = ""
                    style_top_px = ""
                    allelem = soup.find_all(['p'])
                    shareholding_html = ""
                    top_elem_px = float("inf")
                    left_elem_px = float("inf")
                    direct_match = False
                    head_class = ""
                    for elem in allelem:
                        this_loop_found = 0
                        shareholding_parent = elem
                        shareholding_string = shareholding_parent.text
                        if "plant" in shareholding_string.lower()  and len(shareholding_string.split()) <= 5:
                            places = GeoText(shareholding_string)
                            # words = shareholding_string.lower().split()
                            # non_eng_words = []
                            # for word in words:
                            #     if not self.eng_words.check(word):
                            #         non_eng_words.append(word)
                            # if len(non_eng_words) != 0:
                            #     result['singleplants'].extend(non_eng_words)
                            result['singleplants'].extend(places.cities)
                            result['singleplants'].extend(places.countries)
                        style_str = shareholding_parent["style"]
                        class_str = shareholding_parent['class']
                        rgx_px = re.search(r"(?<=left:)\d{1,5}", style_str)
                        rgx_top_px = re.search(r"(?<=top:)\d{1,5}", style_str)
                        if "plant locations" in shareholding_string.lower():
                            belemlen = 0
                            if "plant locations" == shareholding_string.lower().strip():
                                ##exact match don't be bothered to look for b tag
                                belemlen = 1
                                direct_match = True
                            belem = shareholding_parent.find_all(['b'])
                            for bel in belem:
                                if "plant locations" in bel.text.lower():
                                    belemlen = 1
                                    break
                            if belemlen:
                                #print "rgx_px", rgx_px
                                #print "rgx_top_px", rgx_top_px
                                #raw_input("Found")
                                if rgx_px:
                                    style_px = rgx_px.group(0)
                                if rgx_top_px:
                                    style_top_px = rgx_top_px.group(0)
                                elem_found = 1
                                print "elem_found {}".format(elem_found)
                                this_loop_found = 1
                                head_class = class_str
                        if elem_found and this_loop_found == 0:
                            #raw_input("In here =========>")
                            if rgx_px:
                                if top_elem_px > int(rgx_top_px.group(0)):
                                    top_elem_px = int(rgx_top_px.group(0)) - 5
                                if left_elem_px > int(rgx_px.group(0)):
                                    left_elem_px = int(rgx_px.group(0)) - 5
                                rx = rgx_px.group(0)
                                rx_top = rgx_top_px.group(0)
                                if style_px == rx and head_class == class_str:
                                    rgx_px = ""
                                    rgx_top_px = ""
                                    elem_found = 0
                            #print "----", shareholding_string, "shareholding_parent", shareholding_parent
                            #raw_input("Press Enter")
                            if elem_found:
                                #print "==========beffore=========="
                                #print shareholding_parent['style']
                                #print "==========after============="
                                shareholding_parent['style'] = re.sub(r'(?<=top:)\d{1,5}',str(int(rgx_top_px.group(0)) - top_elem_px),shareholding_parent['style'])
                                shareholding_parent['style'] = re.sub(r'(?<=left:)\d{1,5}',str(int(rgx_px.group(0)) - left_elem_px),shareholding_parent['style'])
                                shareholding_html += str(shareholding_parent)
                    if shareholding_html:
                        st_string = ''
                        for styletag in soup.findAll('style', type='text/css'):
                            if not styletag.string: # probably an external sheet
                                continue
                            st_string += '<style type="text/css">' + str(styletag.string) + '</style>'
                            #st_string += str(styletag.string)
                        # result["plantlocations_css"].append(st_string)
                        # result["plantlocations"].append(shareholding_html)

                        temp = str(time.time()).split(".")[0] + "_annualreport_plantlocations"
                        temp_link = "web/views/tmp/{}.html".format(temp)
                        with open(temp_link, "w") as wh:
                           htmls_str = '<html><head>' + st_string + '</head><body>' + shareholding_html + '<br><br><br><br></body></html>'
                           wh.write(htmls_str)
                        #   print "htmls_str", htmls_str
                        result["plantlocations"] = temp_link.split("/")[-1]
                        #raw_input("~~~")

                # temp = random.random()
                # keys = ["shareholdingpattern", "plantlocations", "financialresults"]
                # for k in keys:
                #     loc = "web/views/tmp/{}_{}.html".format(k,temp)
                #     html_str = ""
                #     for temp_str in result[k][:1]:
                #         html_str += temp_str
                #     with open(loc, 'w') as wh:
                #         if len(result['{}_css'.format(k, 0)]) != 0:
                #             wh.write('<html><head>' + result['{}_css'.format(k)][0] + '</head><body>' + html_str + '</body></html>')
                #         else:
                #             wh.write('<html><head></head><body>' + html_str + '</body></html>')
                #     result[k] = loc.split('/')[-1]
                # self.crawled[read_dir] = result
                # json.dump(self.crawled, open('crawled.json', 'w'), indent=4)
        except Exception as e:
            print "Error in read_data", traceback.format_exc()
        return result

if __name__ == "__main__":
    rhobj = ReadHTML()
    #read_dir = sys.argv[1]
    rhobj.read_data("pdf/Annual_Report_2016-17_1")
