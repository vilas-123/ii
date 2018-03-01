import gearman
import traceback
import json
import os
# from helper.getCompanyNameBySqarql import check_company_name
import datetime
import time
import pytz
import shutil
from copy import deepcopy
from tatabot.outlook_calendar.helper.company_api import CompanyAPI
from common.mongo_get_store import MongoGetStore
from tatabot.worker.company_logo_crawler import LogoCrawler
class TcsCalendar(object):

    def __init__(self):
        print "\n Inside Calendar Worker....."
        self.company_api = CompanyAPI()
        self.mongo_obj = MongoGetStore()
        self.logo_crawler = LogoCrawler()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.server_path = 'http://'+str(self.config["serverip"])+":"+ str(self.config["serverport"])+"/"
        
    def updateEvents(self, filename,old_dict,new_dict):
        mod_dict = deepcopy(old_dict)
        try:
            for new_attendee_dict in new_dict["attendees_list"]:
                flag = False
                for old_attendee_dict in old_dict["attendees_list"]:
                    if old_attendee_dict["id"] == new_attendee_dict["id"] and old_attendee_dict["email"] == new_attendee_dict["email"] and old_attendee_dict["start_time"] == new_attendee_dict["start_time"]:
                        print old_attendee_dict["id"], new_attendee_dict["id"]
                        print old_attendee_dict["email"], new_attendee_dict["email"]
                        print old_attendee_dict["start_time"], new_attendee_dict["start_time"]
                        flag = True
                        break
                if not flag:
                    mod_dict["attendees_list"].append(new_attendee_dict)

            mod_dict["attendees_list"].sort(key=lambda x:x['start_time'])
        except Exception as e:
            print "\n Error in updateEvents : ", traceback.format_exc()
        return mod_dict

    def checkForUpdate(self, user_email, dicti):
        calendar_data = {}
        calendar_data["user_calendar"] = dicti
        calendar_data["collection_name"] = "tata_calender"
        calendar_data["user_email"] = user_email
        calendar_data["perform_task"] = "READ"
        #Pummeling Mongo ::: if mongo have data for current email_id then just upgrade it by merging with new one
        response = self.mongo_obj.duplexCalendarDB(calendar_data)
        if response:
            calendar_data["user_calendar"] = self.updateEvents(user_email,response, dicti)
        calendar_data["perform_task"] = "STORE"
        self.mongo_obj.duplexCalendarDB(calendar_data)

    def checkNameEmail(self, name, email):
        try:
            print "inside checkNameEmail"
            flag = False
            if name == email:
                flag = True
        except Exception as e:
            print "\n Error in checkNameEmail : ", traceback.format_exc()
        return flag

    def duplex_database(self,domain_name,perform_task,company_details):
        crawled_timestamp = 0
        contented = False
        company_name = city = country = ""
        plea = {}
        plea["perform_task"] = perform_task
        plea["collection_name"] = "tata_calendar_comp_info"
        plea["company_domian"] = domain_name
        plea["company_details"] = company_details
        company_details_flag = True
        response = self.mongo_obj.duplexCalendarDomainDB(plea)
        if response:
            print "Got The Company Name From DataBase"
            company_name,city,country,company_details = response["company_name"],response["city"],response["country"],response.get('company_details',{})
            crawled_timestamp = response.get("crawled_timestamp",0)
            if (crawled_timestamp - time.time()) > 5260000:#60.88 Day(s)
                contented = False
            else:
                contented = True
            if "company_details_flag" in response:company_details_flag = response.get("company_details_flag")

        return company_name,city,country,contented,company_details,company_details_flag,crawled_timestamp

    def getCompanyName(self, mail_id = ""):
        try:
            crawled_timestamp=0
            company_name = ""
            city = ""
            country = ""
            domain_name = ""
            company_details={}
            company_details_flag=""
            if "@" in mail_id:
                domain_name = mail_id.split("@")[1:]
                if len(domain_name) > 0:
                    domain_name = domain_name[0]
            if domain_name:
                print "Searching Company Name In DataBase"
                company_name,city,country,contented,company_details,company_details_flag,crawled_timestamp =  self.duplex_database(domain_name,"READ",{})
                if contented:
                    print "Selected DataBase Data"
                else:
                    print "Call To API"
                    company_name,city,country = self.company_api.companyAPI(domain_name)
                    company_details = {
                        "company_name" : company_name,
                        "city" : city,
                        "country" : country,
                        "company_domian" : domain_name,
                        "crawled_timestamp" : 0
                        # "crawled_timestamp" : time.time()
                        # "crawled_timestamp" : (time.time() + 691200)
                    }
                    print "Storing In DataBase"
                    self.duplex_database(domain_name,"STORE",company_details)
            # details = pythonwhois.get_whois(domain_name)
            # if "contacts" in details and details["contacts"]:
            #     for key in details["contacts"]:
            #         if isinstance(details["contacts"][key], dict):
            #             if 'city' in details["contacts"][key] and details["contacts"][key]['city']:
            #                 city = details["contacts"][key]['city']
            #             if 'country' in details["contacts"][key] and details["contacts"][key]['country']:
            #                 country = details["contacts"][key]['country']
            #             if "organization" in details["contacts"][key] and details["contacts"][key]["organization"]:
            #                 company_name = details["contacts"][key]['organization']
            #                 break
            # if not company_name:
            #     company_name_list = check_company_name("http://www." + domain_name) #call sparql
            #     if company_name_list:
            #         if "company_name" in company_name_list[0] and company_name_list[0]["company_name"]:
            #             company_name = company_name_list[0]["company_name"]
            #         if "city" in company_name_list[0] and company_name_list[0]["city"]:
            #             city = company_name_list[0]["city"]
            #         if "country" in company_name_list[0] and company_name_list[0]["country"]:
            #             country = company_name_list[0]["country"]
        except Exception as e:
            print "\n Error in namefromMail : ", traceback.format_exc()
        return company_name,city,country,company_details,domain_name,company_details_flag,crawled_timestamp

    def main(self, json_data):
        print "Inside Setter Calendar ............"
        try:
            ans_dict = {"attendees_list" : [], "user_email" : json_data["user_email"], "asked_company_name" : [], "asked_id" : []}
            attendees_list = []
            for di in json_data["events"]:
                created = di.get("created","")
                if "attendees" in di and di["attendees"]:
                    for attendee_dict in di["attendees"]:
                        if attendee_dict["emailAddress"]["address"] != json_data["user_email"]:
                            corrected_dict  = {}
                            image_url=""
                            company_name, city, country, company_details,domain_name,company_details_flag,crawled_timestamp = self.getCompanyName(attendee_dict["emailAddress"]["address"])
                            if isinstance(company_details,dict) : company_id = company_details.get("id","")
                            else : company_id=""
                            if domain_name : image_url =  self.logo_crawler.image_link(domain_name)
                            if image_url:
                                # image_url = self.server_path + image_url
                                image_url = image_url.split('/')[1]
                            corrected_dict = {"name" : attendee_dict["emailAddress"]["name"], "email" : attendee_dict["emailAddress"]["address"], "company_name" : company_name, "city" : city, "country" : country,"company_id":company_id,"company_details":company_details,"domain_name":domain_name,"company_details_flag":company_details_flag,'crawled_timestamp':crawled_timestamp,"image_url":image_url,"created":created}
                            if corrected_dict:
                                corrected_dict["old_timezone"] = di["start"]["timeZone"]
                                corrected_dict["id"] = di["id"]
                                corrected_dict["start_time"] = datetime.datetime.strptime(di["start"]["dateTime"].replace('T',' ').split('.')[0],"%Y-%m-%d %H:%M:%S")
                                corrected_dict["sent_notify"] = False
                                corrected_dict["data_present"] = False
                                ans_dict["attendees_list"].append(corrected_dict)
            for val in ans_dict["attendees_list"]:
                val['start_time'] = datetime.datetime.strftime(val['start_time'],"%Y-%m-%d %H:%M:%S")
            self.checkForUpdate(ans_dict["user_email"], ans_dict)
        except Exception as e:
            print "\n Error in TcsCalendar main : ", traceback.format_exc()
        return "information received"

    def convertTimezone(self, date, original, new):
        original = pytz.timezone("EST")
        new_timezone = pytz.timezone(new)
        date = date.replace('T',' ').split('.')[0]
        date = datetime.datetime.strptime(date,"%Y-%m-%d %H:%M:%S")
        date = original.localize(date).astimezone(new_timezone)
        return date, new  #datetime object


if __name__ == "__main__":
    print "This is not a worker"
