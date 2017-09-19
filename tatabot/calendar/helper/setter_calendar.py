import gearman
import traceback
import json
import os
import pythonwhois
# from helper.getCompanyNameBySqarql import check_company_name
import datetime
import pytz
import shutil
from copy import deepcopy
from helper.company_api import CompanyAPI

class TcsCalendar(object):

    def __init__(self):
        print "\n Inside Calendar Worker....."
        # self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        # self.gearman_worker.register_task("tcs_calendar", self.main)
        # self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.company_api = CompanyAPI()

    def writeJson(self, filename, dicti):
        try:
            with open(filename, "w") as wj:
                json.dump(dicti, wj, indent = 4)
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc()

    def updateEvents(self, filename, new_dict):
        try:

            with open(filename + ".json") as rj:
                old_dict = json.load(rj)
                mod_dict = deepcopy(old_dict)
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
            self.writeJson(filename + ".json", mod_dict)
        except Exception as e:
            print "\n Error in updateEvents : ", traceback.format_exc()

    def checkForUpdate(self, filename, dicti):
        try:
            print "\n inside checkForUpdate : "
            if not os.path.exists(self.data_path):
                print "\n inside os.path.exists : "
                if os.path.exists("./data"):
                    shutil.rmtree('./data')
                print "\n clean data folder : "
                os.makedirs("./data")
                print "\n create data folder : "
                os.makedirs(self.data_path)
                print "\n create date folder : "

            print self.data_path+ "/" + filename
            if not os.path.exists(self.data_path+ "/" + filename + ".json"):
                print "\n create date file : "
                self.writeJson(self.data_path+ "/" + filename + '.json', dicti)
                # with open(self.data_path+ "/" + filename + '.json', "w") as wj:
                #     json.dump(dicti, wj, indent = 4)
            else:
                self.updateEvents(self.data_path+ "/" + filename, dicti)
        except Exception as e:
            print "\n Error in checkForUpdate : ", traceback.format_exc()

    def checkNameEmail(self, name, email):
        try:
            print "inside checkNameEmail"
            flag = False
            if name == email:
                flag = True
        except Exception as e:
            print "\n Error in checkNameEmail : ", traceback.format_exc()
        return flag

    def getNameFromDesc(self):
        try:
            pass
        except Exception as e:
            print "\n Error in getNameFromDesc : ", traceback.format_exc()

    def getCompanyName(self, mail_id = ""):
        try:
            company_name = ""
            city = ""
            country = ""
            domain_name = ""
            if "@" in mail_id:
                domain_name = mail_id.split("@")[1:]
                if len(domain_name) > 0:
                    domain_name = domain_name[0]
            company_name,city,country = self.company_api.companyAPI(domain_name)
            print "--------------------",company_name,city,country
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
        return company_name,city,country

    def main(self, json_data):
        print "Inside Setter Calendar ............"
        try:
            self.data_path = './data/'+ datetime.datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%m_%d_%Y')
            # json_data = json.loads(gearman_job.data)
            ans_dict = {"attendees_list" : [], "user_email" : json_data["user_email"], "asked_company_name" : [], "asked_id" : []}
            attendees_list = []
            for di in json_data["events"]:
                if "attendees" in di and di["attendees"]:
                    for attendee_dict in di["attendees"]:
                        if attendee_dict["EmailAddress"]["Address"] != json_data["user_email"]:
                            corrected_dict  = {}
                            if self.checkNameEmail(attendee_dict["EmailAddress"]["Name"], attendee_dict["EmailAddress"]["Address"]):
                                pass
                                #call Extract Name
                                # attendees_list =  self.getNameFromDesc(di["body"])
                                # corrected_dict = json.loads(completed_job_request.result)
                            else:
                                company_name, city, country = self.getCompanyName(attendee_dict["EmailAddress"]["Address"])
                                corrected_dict = {"name" : attendee_dict["EmailAddress"]["Name"], "email" : attendee_dict["EmailAddress"]["Address"], "company_name" : company_name, "city" : city, "country" : country}
                                if corrected_dict:
                                    corrected_dict["old_timezone"] = di["start"]["TimeZone"]
                                    corrected_dict["id"] = di["id"]
                                    # corrected_dict["start_time"],corrected_dict["new_timezone"] = self.convertTimezone(di["start"]["DateTime"],di["start"]["TimeZone"],'UTC')
                                    corrected_dict["start_time"] = datetime.datetime.strptime(di["start"]["DateTime"].replace('T',' ').split('.')[0],"%Y-%m-%d %H:%M:%S")
                                    corrected_dict["sent_notify"] = False
                                    corrected_dict["data_present"] = False
                                    ans_dict["attendees_list"].append(corrected_dict)
            # ans_dict["attendees_list"].sort(key=lambda x:x['start_time'])
            # ans_dict["attendees_list"] = map(lambda x: datetime.datetime.strftime(x["start_time"], "%Y-%m-%d %H:%M:%S"), ans_dict["attendees_list"])
            for val in ans_dict["attendees_list"]:
                val['start_time'] = datetime.datetime.strftime(val['start_time'],"%Y-%m-%d %H:%M:%S")
            self.checkForUpdate(ans_dict["user_email"], ans_dict)
        except Exception as e:
            print "\n Error in TcsCalendar main : ", traceback.format_exc()
        print "answer >>>> ",ans_dict
        return "information received"

    def convertTimezone(self, date, original, new):
        # original = pytz.timezone(self.timezone_mapping[original])
        original = pytz.timezone("EST")
        new_timezone = pytz.timezone(new)
        date = date.replace('T',' ').split('.')[0]
        date = datetime.datetime.strptime(date,"%Y-%m-%d %H:%M:%S")
        date = original.localize(date).astimezone(new_timezone)
        return date, new  #datetime object


if __name__ == "__main__":
    # TcsCalendar().gearman_worker.work()
    print "This is not a worker"


# if not di["is_organizer"]:
#     corrected_dict = {}
#     if self.checkNameEmail(di["organizer_name"], di["organizer_email"]):
#         pass:
#         print "inside checkNameEmail else"
#         corrected_dict = {"name" : di["organizer_name"], "email" : di["organizer_email"], "company_name" : self.getCompanyName(di["organizer_email"])}
#     if corrected_dict:
#         #call Extract Name
#         # attendees_list = self.getNameFromDesc(di["body"])
#         # corrected_dict = json.loads(completed_job_request.result)
#     else
#         print "ans_list in organizer ",corrected_dict
#         ans_dict["attendees_list"].append(corrected_dict)

# mail_id = mail_id.lower()
# name = re.search(r'.*\@(.*)\.(?:com|co.in|in)', mail_id)
# if name and name.groups()[0]:
#     print name.groups()[0]
    # company_name = name.groups()[0]
