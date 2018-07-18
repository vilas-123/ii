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
import pickle
import redis
# import dateutil.parser
from dateutil.parser import parse

socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CronCalendarNotification(object):

    def __init__(self):
        self.fmt = '%Y-%m-%d %H:%M:%S'
        self.mongo_obj = MongoGetStore()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])        
        self.redis_obj_comp_list = redis.StrictRedis(host='localhost', port=6379, db=9)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.req_obj_discover = pickle.dumps("")
        self.req_obj_iv = pickle.dumps("")
        self.req_obj_kable = pickle.dumps("")
        self.req_obj_agent3 = pickle.dumps("")
        self.req_objects={}
        if self.redis_obj_comp_list :
            login_obj = json.loads(self.redis_obj_comp_list.get("LOGIN_REQ_OBJECTS"))
            if login_obj:
                self.req_obj_discover = pickle.loads(self.getPickleDumpsVal(login_obj.get("discover","")))
                self.req_obj_iv = pickle.loads(self.getPickleDumpsVal(login_obj.get("iv","")))
                self.req_obj_kable = pickle.loads(self.getPickleDumpsVal(login_obj.get("kable","")))
                self.req_obj_agent3 = pickle.loads(self.getPickleDumpsVal(login_obj.get("agent3","")))
        self.req_objects["req_obj_discover"] = pickle.dumps(self.req_obj_discover)
        self.req_objects["req_obj_iv"] = pickle.dumps(self.req_obj_iv)
        self.req_objects["req_obj_kable"] = pickle.dumps(self.req_obj_kable)
        self.req_objects["req_obj_agent3"] = pickle.dumps(self.req_obj_agent3)
    
    def getPickleDumpsVal(self, value):
        if not value:
            value = pickle.dumps("")
        return value
    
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
            # import pdb;pdb.set_trace()
            print "notification is sent out periodically to update members ......."
            self.updateCalendarDB()
            all_database_calendar = self.getSetCalendarDB("","ALL_DATA",{})
            event_company_list=list()
            
            for each_user in all_database_calendar:                    
                asked_company_name = filter(None,each_user.get("asked_company_name",[]))                
                asked_id = filter(None,each_user.get("asked_id",[]))
                mapped_email = each_user.get('user_email',"")
                
                print("For ______________"+mapped_email)                         
                attendees_list = [attendee_dict for attendee_dict in each_user.get("attendees_list",[]) if (attendee_dict.get("company_name","") or attendee_dict.get("name","")) and not attendee_dict.get("sent_notify",False) and not attendee_dict.get("data_present",False) and (attendee_dict.get("id","") not in asked_id or attendee_dict.get("company_name","") not in asked_company_name)]                
                for attendee_dict in attendees_list:                    
                    event_id = attendee_dict.get("id","")                    
                    company_name = attendee_dict.get("company_name","")
                    name = attendee_dict.get("name","")
                    company_id = attendee_dict.get("company_id","")
                    company_details = attendee_dict.get('company_details',{})
                    crawled_timestamp = attendee_dict.get('crawled_timestamp',0)
                    company_details_flag = attendee_dict.get('company_details_flag',True)                    
                    event_company_list_element = [event_id,company_name]
                    terminate_operation = False
                    time_flag = False                     
                                          
                    if attendee_dict.get("start_time",''):
                        old_timezone = attendee_dict.get("old_timezone","")
                        event_time = datetime.datetime.strptime(attendee_dict["start_time"].replace('T',' ').split('.')[0], self.fmt)
                        current_time = datetime.datetime.now(pytz.timezone('Asia/Kolkata'))
                        event_time_ts = time.mktime(event_time.timetuple())
                        current_time_ts = time.mktime(current_time.timetuple())
                        time_diff_min = int(event_time_ts - current_time_ts) / 60
                        if current_time.hour == 7 and time_diff_min <= 1020 and time_diff_min >= 0:
                            time_flag = True
                            # print("************************** CRON FOR 7 AM **************************")
                        elif time_diff_min <= 60 and time_diff_min >= 0:                            
                            time_flag = True
                            # print("************************** CRON FOR 1 Hour **************************")
                    
                    print("_________"+name+"__________"),
                    # if company_name=="Outlook.com":crawled_timestamp = crawled_timestamp+691200
                    if event_company_list_element[1] in [each[1] for each in event_company_list] : terminate_operation = True
                    if not company_id and company_details_flag and not terminate_operation and time_flag and (crawled_timestamp == 0 or (crawled_timestamp - time.time()) > 604800):    # 604800 = 7days
                        print(" Updating company details for ++++++"+company_name+"++++++"), 
                        self.gm_client.submit_job(
                            str(self.worker_names["outlook_company_information_worker"]),
                            json.dumps({"query":company_name,"company_name":[company_name],"channel":"outlook_notification","uId":mapped_email,"returnResult":{},"req_objects":self.req_objects,"timestamp":str(time.time()),"search_flag":True,"update_flag":False,"company_domian":attendee_dict.get('domain_name',"")}),
                            background = True
                        )
                    else:
                        print "*"*6 ,"IGNORING updating company details", "*"*6,
                                        
                    if time_flag :
                        terminate_operation = False
                        if event_company_list_element in event_company_list : terminate_operation = True
                        message = ''
                        channel = 'Calendar'
                        query = "report on " + company_name
                        data_present_flag = False
                        data_dict = {"timestamp" : str(time.time()), "company_name": company_name , "city" : attendee_dict.get("city","") , "country": attendee_dict.get("country","") ,"channel": channel, "query" : query, "uId": mapped_email,  "data_present_flag" : data_present_flag}
                        created = attendee_dict.get('created',"")
                        if created:
                            # timezone = dateutil.parser.parse(created)
                            timezone = parse(created)
                            if timezone: timezone =" ("+ str(timezone.tzname()) +")"
                        else : timezone= ""
                        if company_name and company_id :
                            message = "Hi! I see that you have a meeting coming up at " + event_time.strftime("%I:%M %p") +timezone+ " on " + event_time.strftime('%d-%B') + " with " + company_name + '. You can try searching for ' + company_name + ' to get more details.'
                        elif name and not company_id:
                            message = "Hi! I see that you have a meeting coming up at " + event_time.strftime("%I:%M %p") +timezone+ " on " + event_time.strftime('%d-%B') + " with " + name + ". Sorry, I can't recognise the attendee's company name. please specify the name of the company to get more details."            
                        
                        if not (str(attendee_dict['email']).endswith("@tatacommunications.com") and str(mapped_email).endswith("@tatacommunications.com")):
                            if mapped_email not in dataToSend: dataToSend[mapped_email] = []
                            if message and message not in [d.get('message',"") for d in dataToSend[mapped_email]] and not terminate_operation:
                                dataToSend[mapped_email].append({'user_email':mapped_email,'response_text':message,'company_name':company_name,'name':name,'company_id':company_id,"image_url":attendee_dict.get('image_url',""),"created":attendee_dict.get('created',"")} )
                            attendee_dict["sent_notify"] = True                            
                            event_company_list.append(event_company_list_element)
                        else:
                            print "*"*10 ,"IGNORING EMIT", "*"*10
                            
                        if company_name and company_name not in asked_company_name :
                            each_user["asked_company_name"].append(company_name)
                            each_user["asked_company_name"] = list(set(each_user["asked_company_name"]))
                        if event_id and event_id not in asked_id :
                            each_user["asked_id"].append(event_id)
                            each_user["asked_id"] = list(set(each_user["asked_id"]))
                        self.getSetCalendarDB(each_user['user_email'],"STORE",each_user)    
                    else:
                            print ("*"*10 ,"not in time limit", "*"*10)
                            # break
                                                   
                            
            # for events_dict in all_database_calendar:
            #     for attendee_dict in events_dict["attendees_list"]:
            #         terminate_operation = False
            #         event_company_list_element = [attendee_dict["id"],attendee_dict["company_name"]]
            #         if event_company_list_element in event_company_list : terminate_operation = True
            #         
            #         if "start_time" in attendee_dict and attendee_dict["start_time"]:
            #             event_time = datetime.datetime.strptime(attendee_dict["start_time"].replace('T',' ').split('.')[0], self.fmt)
            #             current_time = datetime.datetime.now(pytz.timezone('Asia/Kolkata'))
            #             event_time_ts = time.mktime(event_time.timetuple())
            #             current_time_ts = time.mktime(current_time.timetuple())
            #             time_diff_min = int(event_time_ts - current_time_ts) / 60
            #             # print "time_diff_min", time_diff_min, current_time , event_time
            #             if time_diff_min <= 60 and time_diff_min >= 0:
            #                 message = ''
            #                 if not attendee_dict["data_present"] and not attendee_dict["sent_notify"]:
            #                     mapped_email = ''
            #                     mapped_email = events_dict['user_email'] #<-----
            #                     company_id = attendee_dict.get("company_id","")
            #                     if (attendee_dict["company_name"] or attendee_dict['name']) and  (attendee_dict["company_name"] not in events_dict["asked_company_name"] or attendee_dict["id"] not in events_dict["asked_id"]):
            #                         
            #                         channel = 'Calendar'
            #                         query = "report on " + attendee_dict["company_name"]
            #                         data_present_flag = False
            #                         data_dict = {"timestamp" : str(time.time()), "company_name": attendee_dict["company_name"] , "city" : attendee_dict["city"] , "country": attendee_dict["country"] ,"channel": channel, "query" : query, "uId": mapped_email,  "data_present_flag" : data_present_flag}
            #                         # print "in data not present", time_diff_min ,event_time , current_time
            #                                                              
            #                         company_details = attendee_dict.get('company_details',{})
            #                         company_details_flag = company_details.get('company_details_flag',True)
            #                         if not company_id and company_details_flag:
            #                             print ("Call to outlook_company_information_worker for............."+attendee_dict["company_name"]) 
            #                             self.gm_client.submit_job(
            #                                 str(self.worker_names["outlook_company_information_worker"]),
            #                                 json.dumps({
            #                                     "query":attendee_dict["company_name"],
            #                                     "company_name":[attendee_dict["company_name"]],
            #                                     "channel":"outlook_notification",
            #                                     "uId":mapped_email,
            #                                     "returnResult":{},
            #                                     "req_objects":self.req_objects,
            #                                     "timestamp":str(time.time()),
            #                                     "search_flag":True,
            #                                     "update_flag":False,
            #                                     "company_domian":attendee_dict.get('domain_name',"")
            #                                     }                                               
            #                                 ),
            #                                 background = True)
            #                             
            #                         if attendee_dict["company_name"] and company_id :
            #                             message = "Hi! I see that you have a meeting coming up at " + event_time.strftime("%I:%M %p") + " on " + event_time.strftime('%d-%B') + " with " + attendee_dict['company_name'] + '. You can try searching for ' + attendee_dict['company_name'] + ' to get more deatils.'
            #                         elif attendee_dict['name'] and not company_id:
            #                             message = "Hi! I see that you have a meeting coming up at " + event_time.strftime("%I:%M %p") + " on " + event_time.strftime('%d-%B') + " with " + attendee_dict['name'] + ". Sorry, I can't recognise the attendee's company name. please specify the name of the company to get more details."
            #                         
            #                         if not (str(attendee_dict['email']).endswith("@tatacommunications.com") and str(events_dict['user_email']).endswith("@tatacommunications.com")) and not terminate_operation:
            #                             if events_dict['user_email'] not in dataToSend: dataToSend[events_dict['user_email']] =[]
            #                             if message and message not in [d.get('message',"") for d in dataToSend[events_dict['user_email']]]:
            #                                 dataToSend[events_dict['user_email']].append({'user_email':events_dict['user_email'],'response_text':message, 'company_name': attendee_dict['company_name'], 'name' : attendee_dict['name'],'company_id':company_id} )
            #                             attendee_dict["sent_notify"] = True
            #                             terminate_operation = True
            #                             event_company_list.append(event_company_list_element)
            #                         else:
            #                             print "*"*10 ,"IGNORING EMIT", "*"*10
            #                         if attendee_dict["company_name"] not in events_dict["asked_company_name"] :
            #                             events_dict["asked_company_name"].append(attendee_dict["company_name"])
            #                         if attendee_dict["id"] not in events_dict["asked_id"] :
            #                             events_dict["asked_id"].append(attendee_dict["id"])
            #                         self.getSetCalendarDB(events_dict['user_email'],"STORE",events_dict)
            #                         # if terminate_operation: break
            #             else:
            #                 print "in data present "
            #                 # break
                                
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        
        if dataToSend:
                socketIO.emit('tata_calender_resp', dataToSend)
                print (json.dumps(dataToSend))
        else:
            print "No Data To Emit"

if __name__ == "__main__":
    obj = CronCalendarNotification()
    obj.main()
