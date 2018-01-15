import gearman
import json
from bs4 import BeautifulSoup as bs
from pymongo import MongoClient
import traceback


class SmcAnnouncement(object):

    def __init__(self):
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("smc_announcement", self.announcementMain)
        self.db = "tata_company_data"
        self.collection = "accenture_smc_data"
        self.company_dict = {}

    def getSmcAnnouncement(self, response_soup):
        ann_ouput_list = []
        try:
            ann_list = response_soup.findAll("div",{"class" : "getquotes-news getCompanyAnnouncedetails"})
            for each_ann in ann_list:
                each_ann_dict = {"date" : "", "announcement_headings" : ""}
                date_html = each_ann.find("p")
                if date_html:
                    date = date_html.text
                    each_ann_dict["date"] = date
                ann_html = each_ann.find("h4")
                if ann_html:
                    announcement = ann_html.text
                    each_ann_dict["announcement_headings"] = announcement
                ann_ouput_list.append(each_ann_dict)
            # if ann_ouput_list:
            #     mongo_data = {}
            #     output_announcement_dict = {"announcement_data" : ann_ouput_list, "sId": sId, "source" : "smc"}
            #     mongo_data["announcement"] = announcement
            #     mongo_data["fin"] = fin
            # print output_announcement_dict
        except Exception as e:
            print "\nError in getSmcAnnouncement", traceback.format_exc(), e
        return ann_ouput_list

    def announcementMain(self, gearman_job, gearman_data):
        data = json.loads(gearman_data.data)
        response_soup = bs(data["response_content"], "lxml")
        data["announcement_data"] = self.getSmcAnnouncement(response_soup)
        return ""


if __name__ == "__main__":
    smct_announcement_obj = SmcAnnouncement()
    smct_announcement_obj.gm_worker.work()
