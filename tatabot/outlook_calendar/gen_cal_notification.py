import os
import json
import traceback
import datetime
import time
import pytz
import glob
from socketIO_client import SocketIO
from common.mongo_get_store import MongoGetStore
import gearman
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CronCalendarNotification(object):

    def __init__(self):
        self.fmt = '%Y-%m-%d %H:%M:%S'
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])

    def getSetCalendarDB(self, user_email,perform_task,user_calender):
        calendar_data = {}
        calendar_data["user_calendar"] = user_calender
        calendar_data["collection_name"] = "tata_calender"
        calendar_data["user_email"] = user_email
        calendar_data["perform_task"] = perform_task
        response = self.mongo_obj.duplexCalendarDB(calendar_data)
        return response

    def updateCalendarDB(self):
        reqst = {}
        reqst["collection_name"] = 'tata_calendar_credentials'
        response = self.mongo_obj.getCalendarCredentials(reqst)
        for each_credits in response:
            try:
                if each_credits and "access_token" in each_credits and each_credits["access_token"]:
                    self.gm_client.submit_job('tcs_calendar',json.dumps(each_credits), background = True)
                else:
                    print "Calendar Not Updated for ",each_credits["email"]
            except Exception:
                print "Exception in updateCalendarDB", traceback.format_exc()
                continue

    def main(self):
        dataToSend = {}
        try:
            print "notification is sent out periodically to update members ......."
            self.updateCalendarDB()
            all_database_calendar = self.getSetCalendarDB("","ALL_DATA",{})
            for events_dict in all_database_calendar:
                for attendee_dict in events_dict["attendees_list"]:
                    terminate_operation = False
                    if "start_time" in attendee_dict and attendee_dict["start_time"]:
                        event_time = datetime.datetime.strptime(attendee_dict["start_time"].replace('T',' ').split('.')[0], self.fmt)
                        current_time = datetime.datetime.now(pytz.timezone('Asia/Kolkata'))
                        event_time_ts = time.mktime(event_time.timetuple())
                        current_time_ts = time.mktime(current_time.timetuple())
                        time_diff_min = int(event_time_ts - current_time_ts) / 60
                        print "time_diff_min", time_diff_min, current_time , event_time
                        if time_diff_min <= 60 and time_diff_min >= 0:
                            message = ''
                            if not attendee_dict["data_present"] and not attendee_dict["sent_notify"]:
                                mapped_email = ''
                                mapped_email = events_dict['user_email'] #<-----
                                if (attendee_dict["company_name"] or attendee_dict['name']) and  (attendee_dict["company_name"] not in events_dict["asked_company_name"] or attendee_dict["id"] not in events_dict["asked_id"]):
                                    channel = 'Calendar'
                                    query = "report on " + attendee_dict["company_name"]
                                    data_present_flag = False
                                    data_dict = {"timestamp" : str(time.time()), "company_name": attendee_dict["company_name"] , "city" : attendee_dict["city"] , "country": attendee_dict["country"] ,"channel": channel, "query" : query, "uId": mapped_email,  "data_present_flag" : data_present_flag}
                                    print "in data not present", time_diff_min ,event_time , current_time
                                    if attendee_dict["company_name"]:
                                        message = "Hi! I see that you have a meeting coming up at " + event_time.strftime("%I:%M %p") + " on " + event_time.strftime('%d-%B') + " with " + attendee_dict['company_name'] + '. You can try searching for ' + attendee_dict['company_name'] + ' to get more deatils.'
                                    elif attendee_dict['name']:
                                        message = "Hi! I see that you have a meeting coming up at " + event_time.strftime("%I:%M %p") + " on " + event_time.strftime('%d-%B') + " with " + attendee_dict['name'] + ". Sorry, I can't recognise the attendee's company name. please specify the name of the company to get more details."
                                    if not (str(attendee_dict['email']).endswith("@tatacommunications.com") and str(events_dict['user_email']).endswith("@tatacommunications.com")):
                                        if events_dict['user_email'] not in dataToSend: dataToSend[events_dict['user_email']] =[]
                                        dataToSend[events_dict['user_email']].append({'user_email':events_dict['user_email'],'response_text':message, 'company_name': attendee_dict['company_name'], 'name' : attendee_dict['name']} )
                                        attendee_dict["sent_notify"] = True
                                        terminate_operation = True
                                    else:
                                        print "*"*10 ,"IGNORING EMIT", "*"*10
                                    events_dict["asked_company_name"].append(attendee_dict["company_name"])
                                    events_dict["asked_id"].append(attendee_dict["id"])
                                    self.getSetCalendarDB(events_dict['user_email'],"STORE",events_dict)
                                    if terminate_operation: break
                        else:
                            print "in data present "
                            # break

        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        if dataToSend:
                socketIO.emit('tata_calender_resp', dataToSend)
                print dataToSend
        else:
            print "No Data To Emit"

if __name__ == "__main__":
    obj = CronCalendarNotification()
    obj.main()
