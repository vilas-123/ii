import os
import json
import traceback
import datetime
import time
import pytz
import glob
from socketIO_client import SocketIO
import gearman


# socketIO = SocketIO('localhost', 8054, transports=['websocket'])
class CronCalendarNotification(object):

    def __init__(self):
        print "init"
        self.fmt = '%Y-%m-%d %H:%M:%S'
        # with open('user_email_mapping.json', 'r') as file_obj:
        #     self.email_mapping = json.load(file_obj)
        # with open('sessions.json' , 'r') as file_obj1:
        #     self.session = json.load(file_obj1)
        self.data_path = './data/'+ datetime.datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%m_%d_%Y') + "/"
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.socketIO = SocketIO('localhost', 8054)

    def readJson(self, filename):
        # self.data_path = './data/'+ datetime.datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%m_%d_%Y') + "/"
        try:
            dicti = {}
            with open(self.data_path+filename, "r") as rj:
                dicti = json.load(rj)
        except Exception as e:
            print "\n Error in read Json : ", traceback.format_exc()
        return dicti

    def writeJson(self, filename, dicti):
        # self.data_path = './data/'+ datetime.datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%m_%d_%Y') + "/"
        try:
            with open(self.data_path+filename, "w") as rj:
                json.dump(dicti, rj)
        except Exception as e:
            print "\n Error in write Json : ", traceback.format_exc()
        # return dicti

    def main(self):
        try:
            print "inside cron"
            dataToSend = {}
            for file_name in os.listdir(self.data_path):
                events_dict = {}
                if file_name.endswith(".json"):
                    print "in file read"
                    events_dict = self.readJson(file_name)
                    for attendee_dict in events_dict["attendees_list"]:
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
                                    # session = {}
                                    # if events_dict['user_email'] in self.email_mapping and self.email_mapping[events_dict['user_email']]:
                                    mapped_email = events_dict['user_email'] #<-----
                                    # if mapped_email in self.session and self.session[mapped_email]:
                                    #     session = self.session[mapped_email]

                                    if attendee_dict["company_name"] and (attendee_dict["company_name"] not in events_dict["asked_company_name"] or attendee_dict["id"] not in events_dict["asked_id"]):
                                        channel = 'Calendar'
                                        query = "report on " + attendee_dict["company_name"]
                                        print "\n\n\n query ", query
                                        data_present_flag = False
                                        data_dict = {"timestamp" : str(time.time()), "company_name": attendee_dict["company_name"] , "city" : attendee_dict["city"] , "country": attendee_dict["country"] ,"channel": channel, "query" : query, "uId": mapped_email,  "data_present_flag" : data_present_flag}
                                        # some_node_data = self.gm_client.submit_job("check_data_flag", json.dumps(data_dict))
                                        # some_node_data = json.loads(some_node_data.result)
                                        # print "\n\n\n some_node_data", some_node_data
                                        # if some_node_data and some_node_data["data_present_flag"]:
                                            #getSession from mail id
                                            #send notification
                                        print "in data not present", time_diff_min ,event_time , current_time
                                        message = "Hi! I see that you have a meeting coming up at " + event_time.strftime("%I:%M %p") + " on " + event_time.strftime('%d-%B') + " with " + attendee_dict['company_name'] + '. Would you like some information on the same?'
                                        # message = "Hi! I see that you have a meeting coming up at " + datetime.datetime.strftime(event_time,'%Y-%m-%d %H:%M:%S') + " with " + attendee_dict['company_name'] + '. Would you like some information on the same?'
                                        dataToSend = {'user_email':events_dict['user_email'],'response_text':message, 'company_name': attendee_dict['company_name'], 'name' : attendee_dict['name']}  #need session id 
                                        print dataToSend
                                        self.socketIO.emit('tata_calender_resp', dataToSend)
                                        # self.gm_client.submit_job("test_session", json.dumps(dataToSend),background = True)
                                        print "============================================="
                                        attendee_dict["sent_notify"] = True
                                        events_dict["asked_company_name"].append(attendee_dict["company_name"])
                                        events_dict["asked_id"].append(attendee_dict["id"])
        
                                        self.writeJson(file_name, events_dict)
                                        break
                                    # elif attendee_dict["company_name"] and session and attendee_dict["company_name"] in events_dict["asked_company_name"] and attendee_dict["id"] not in events_dict["asked_id"]:
                            else:
                                print "in data present "
                                # break
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()

if __name__ == "__main__":
    obj = CronCalendarNotification()
    obj.main()
