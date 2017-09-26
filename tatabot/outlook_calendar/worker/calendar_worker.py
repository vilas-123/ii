import requests
import uuid
import json
import traceback
import datetime
from pytz import timezone
import gearman
from copy import deepcopy
from socketIO_client import SocketIO
from tatabot.outlook_calendar.helper.setter_calendar import TcsCalendar
from pymongo import MongoClient
from common.mongo_get_store import MongoGetStore
from common.get_proxy import GetProxyClass
socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class RenewAccessToken(object):

    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.config_dict = self.readJson("./tatabot/outlook_calendar/node-tutorial-outlook-api/config.json")
        self.scopes = self.config_dict["scopes"]
        self.redirect_uri = self.config_dict["webapp_ip"] + ":" + self.config_dict["webapp_port"] + "/authorize"
        self.outlook_endpoint = self.config_dict["api_endpoint"] + "{0}"
        self.authority = 'https://login.microsoftonline.com'
        self.token_url = '{0}{1}'.format(self.authority, '/common/oauth2/v2.0/token')
        self.client_id = self.config_dict["client_id"]
        self.client_secret = self.config_dict["client_secret"]
        # self.get_messages_url = self.outlook_endpoint.format('/me/calendarview?startDateTime=2017-06-21T15:00:00&endDateTime=2017-06-22T15:00:00')
        self.get_messages_url = self.outlook_endpoint.format("/me/events?")
        # 2017-06-21T17:00:00
        # 2017-06-22T17:00:00
        self.query_parameters = {
                                    "$filter" : "Start/DateTime gt \'{0}\' and Start/DateTime lt \'{1}\'".format(datetime.datetime.now().isoformat(),(datetime.datetime.now() + datetime.timedelta(days = 1)).isoformat())
                                    # '$top': '10',
                                    # '$select': 'receivedDateTime,subject,from',
                                    # '$orderby': 'receivedDateTime DESC'
                                }
        # self.query_parameters = {
        #                             'StartDateTime' : datetime.datetime.now().isoformat(),
        #                             'EndDateTime' : (datetime.datetime.now() + datetime.timedelta(days = 1)).isoformat()
        #                         }
        self.timezone = "India Standard Time"
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gearman_worker.register_task("tcs_calendar", self.main)
        
        with open("./web/config.json") as filename:
            self.momgo_config = json.load(filename)
        
        self.tcs_calender = TcsCalendar()
        self.mongo_obj = MongoGetStore()
    
    def readJson(self, filename):
        try:
            dicti = {}
            with open(filename, "r") as rj:
                dicti = json.load(rj)
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc()
        return dicti
    
    def accepter(self,response_json):
        if_any = filter(lambda key: key in ['error_description', 'error', 'error_codes'] ,response_json.keys())
        accepted_as = True if not if_any else False
        return accepted_as

    def getTokenFromRefreshToken(self, refresh_token):
        try:
            response_json = {}
            # Build the post form for the token request
            post_data = {
                            'grant_type': 'refresh_token',
                            'refresh_token': refresh_token,
                            'redirect_uri': self.redirect_uri,
                            'scope': ' '.join(str(i) for i in self.scopes),
                            'client_id': self.client_id,
                            'client_secret': self.client_secret
                        }
            response = requests.post(self.token_url, data = post_data)
            response_json = response.json()
            # print "refresh post data : ", response_json
            # access_token = response_json["access_token"]
        except:
            print '\n Error retrieving token: {0} - {1}'.format(response.status_code, response.text)
        return response_json

    def makeApiCall(self, method, url, token, user_email, payload = None, parameters = None):
        try:
            # Send these headers with all API calls
            headers = {
                            'User-Agent' : 'python_tutorial/1.0',
                            'Authorization' : 'Bearer {0}'.format(token),
                            'Accept' : 'application/json',
                            'X-AnchorMailbox' : user_email,
                            'Prefer' : 'outlook.timezone=\"{0}\"'.format(self.timezone)
                        }
            
            request_id = str(uuid.uuid4())
            instrumentation = {
                                    'client-request-id' : request_id,
                                    'return-client-request-id' : 'true'
                                }

            headers.update(instrumentation)
            
            response = None
            if (method.upper() == 'GET'):
                response = requests.get(url, headers = headers, params = parameters, proxies = self.proxy_dict)
            elif (method.upper() == 'DELETE'):
                response = requests.delete(url, headers = headers, params = parameters, proxies = self.proxy_dict)
            elif (method.upper() == 'PATCH'):
                headers.update({ 'Content-Type' : 'application/json' })
                response = requests.patch(url, headers = headers, data = json.dumps(payload), params = parameters, proxies = self.proxy_dict)
            elif (method.upper() == 'POST'):
                headers.update({ 'Content-Type' : 'application/json' })
                response = requests.post(url, headers = headers, data = json.dumps(payload), params = parameters, proxies = self.proxy_dict)
        except Exception as e:
            print "\n Error in makeApiCall" , traceback.format_exc()
        return response

    def getEvents(self, access_token, user_email):
        try:
            response  = self.makeApiCall('GET', self.get_messages_url, access_token, user_email, parameters = self.query_parameters)
            if (response.status_code == requests.codes.ok):
                events_json = response.json()
            else:
                events_json = {}
        except Exception as e:
            print "\n Error in getEvents :", traceback.format_exc()
        return events_json

    def formatEventsJson(self, events_json, email, access_token):
        try:
            formatted_events_json = {}
            formatted_events_json["user_email"] = email
            formatted_events_json["access_token"] = access_token
            formatted_events_json["events"] = []
            for val in events_json["value"]:
                tmp_dict = {}
                tmp_dict["subject"] = val["Subject"]
                tmp_dict["body"] = val["BodyPreview"]
                tmp_dict["is_organizer"] = val["IsOrganizer"]
                tmp_dict["start"] = val["Start"]
                tmp_dict["created"] = val["CreatedDateTime"]
                tmp_dict["original_timezone"] = val["OriginalStartTimeZone"]
                tmp_dict["start_date"] = val["Start"]["DateTime"]
                tmp_dict["timezone"] = val["Start"]["TimeZone"]
                tmp_dict["end"] = val["End"]
                tmp_dict["organizer_name"] = val["Organizer"]["EmailAddress"]["Name"]
                tmp_dict["organizer_email"] = val["Organizer"]["EmailAddress"]["Address"]
                tmp_dict["attendees"] = val["Attendees"]
                tmp_dict["id"] = val["Id"]
                if tmp_dict:
                    formatted_events_json["events"].append(tmp_dict)
            print "formatted events json : ", json.dumps(formatted_events_json, indent = 4)
        except Exception as e:
            print "\n Error in formatEventsJson :", traceback.format_exc()
        return formatted_events_json

    def renewAccessToken(self,cookies_dict):
        current_time_obj = datetime.datetime.now().replace(tzinfo=timezone('Asia/Kolkata'))
        current_time_obj = current_time_obj.strftime("%a %b %d %Y %H:%M:%S GMT+0530 (%Z)")
        if "expiry_date" in cookies_dict:
            try:
                expiration_time_obj = datetime.datetime.strptime(cookies_dict["expiry_date"], "%a %b %d %Y %H:%M:%S GMT+0530 (%Z)")
            except Exception:
                expiration_time_obj = datetime.datetime.strptime(cookies_dict["expiry_date"], "%a %b %d %Y %H:%M:%S GMT+0530 (LMT)")
            mod_current_time_obj = datetime.datetime.strptime(current_time_obj, "%a %b %d %Y %H:%M:%S GMT+0530 (LMT)")
            mod_expiration_time_obj = expiration_time_obj - datetime.timedelta(minutes = 05)
            print "mod_expiration_time_obj ",mod_expiration_time_obj," and ","mod_current_time_obj ",mod_current_time_obj
            elapsedTime = mod_current_time_obj - mod_expiration_time_obj
            diff_min_sec = divmod(elapsedTime.total_seconds(), 60)
            diff_min = diff_min_sec[0] if diff_min_sec else 60
            if diff_min > 58:
                print "Access Token Renew"
                dictToSend = deepcopy(cookies_dict)
                socketIO.emit('tata_calender_renew_access_token', dictToSend)
                cookies_dict["access_token"] = ""
            else: print "Token is in active state"
        else:
            print "First Call"
            cookies_dict["expiry_date"] = current_time_obj
        return cookies_dict
    
    # def main(self, gearman_job):
    def main(self, job, gearman_job):
        response_json = {}
        events_json = {}
        formatted_events_json = {}
        cookies_dict = json.loads(gearman_job.data)
        # cookies_dict = gearman_job
        try:
            if cookies_dict and self.accepter(cookies_dict):
                email_id = cookies_dict["email"]
                updated_cookies_dict = self.renewAccessToken(cookies_dict)
                cookies_dict.update(updated_cookies_dict)
                if cookies_dict and "access_token" in cookies_dict and cookies_dict["access_token"]:
                    events_json = self.getEvents(cookies_dict["access_token"], email_id)
                    print "events json : ", json.dumps(events_json, indent = 4)     
                    if events_json:
                        formatted_events_json = self.formatEventsJson(events_json, email_id, cookies_dict["access_token"])
                        print "got formatted json"
                        if formatted_events_json:
                            print "Going to setter calender for ::: ",email_id," :::::"
                            update_response = self.tcs_calender.main(formatted_events_json)
                            if update_response:
                                print "job completed : updated response"
                    cookies_dict["email"] = email_id
                self.mongo_obj.setCalendarCredentials(email_id,cookies_dict)
            else:
                print "Token Not Received"
        except Exception:
            print "Exception In Main :", traceback.format_exc()
        return "information received"

if __name__ == '__main__':
    # obj = RenewAccessToken()
    # dd = {
    # "access_token" : "EwAQA+l3BAAUWm1xSeJRIJK6txKjBez4GzapzqMAARVy2eoc8XePzTSjCcqem3Zm6OECxuGZi0vef9SmMRVLkw4Co4pwbPvZzQI2THToynPqNhc0m15pw3OJOY6n6rTmbgYeh772Vij3Qphc+OogvThC/KQjLvajRRCKsTAiLucuEXegaN2mMNti7pjkhnzu9iwu+IMf9r+5tYwSoO6ycFc53AH9kylpeIHUlFeW3I0VwBW56TLYhoUS2Ker+oGiWBT60KTAPADLzLoHkPZu4uyRsyY8eU0A1tARoH7sND3cY/DfVMH9QulwlAjdH527HFAalfrVtPVANWz0L2hlhikP3OhVOJ7dZk5aFkVS70GAqdwY2Ljya77pTWayYtsDZgAACD7F+TMYUPDZ4AF1GwLUnw8BWDmWGJeq9+uaLE9OeI4amSZw+amIe0VhjJp1Yzkd+NyuKtp3UNuxWX8cLIH5+3LPbd13r5dG/jSg3Yy1xou/RGbNPKgObltr9/w2AOFDYn7l8xKGNuQuyb0etR+IGofdglghi+rGfoKaEiCZjnLysPSOfv8eT0GdmuvVicwYamLLILDhNqNz/AVBOhbl7JYjlD1/xACn7EFZsblW/LNmoeWHI2hbD6ZrqzxWxSbPJP1Y2GKUbhSACmY0dI/2Jh1XpnjYYbqWh7BwtjS9CE2fWIutAel+yWx8GwR4MtZtOaGVHxpE+RF6Etnd9Zq0g8M1yzqI7JcEWFC21OjBs1KOWVvafZdqtTj8x3ukhAsXIotZ0ZsVicR7usGe2m6et8vIVz6WzsCQjc59+gn4ZmvQ0emGi6J7tKntBmW5GKINU2As2K4y+v8FvhMlLTcA/+Ke2QeYoPtErpFnO9v6Woctxsv0ONkyaytAHYn7V7He5NhDWAE66Jo/mcW6yR+5b1JQvPLsQiupoY5jjLWPsCK2PiiFl5xlutY1tqDno72rOKPUsXwLhAeJQ4oNtremnDU3foJt/0+fXsaOf5q401KNeXm6d6R2svdohjY+lBPpDLWOAG7l82g6UtMVAg==",
    # "refresh_token" : "MCR1A4NfXvIGpiitHVrRhBMRTixxRDagszMWH7En7NzGUunUpc4HyDpNJsviePUgZniW!UgLeeZvCDGrwlxZXkftE*zQWddDZfO8e*3MgeXEIgXjYNs2baaKXc8jCyFdG8rLjGGxR!ssIRMR39g94!QFEDs!dyixUW7*LvcGR5!9iiKPSQV0zqbG2KDolb!ZnHUwP67FfIdyZRsZep1qwt*XCnd6grrxThSO98p5JaM0zUwFZQ7Uux0DQy!8yBeLQ*B30psRW!ZnBBFiNhgWeATxfh8ZZSZy1Q6pZKMtLfzEdPuCSNJYL9gfrBdCjzdz8EdVp02S8vktl1QglUpqdu6CV8cLYZQ6RyYF3cLwi1gapSAm6!gQZ7QF9XTDm6QAuedFGwBBKVoFFtVSeJuFxW3ZXNAh5uMQQIheJv9*WRbQswup6Zv6FGmc967K8Ljp*U6LdJwkBdu6MkvXiEWhHzOTz7*t2MoqaScnHCIT0ox!R",
    # "expiry_date" : "Tue Sep 19 2017 12:43:53 GMT+0530 (IST)",
    # "email" : "sonali147@outlook.com"
    # }
    # obj.main(dd)
    RenewAccessToken().gearman_worker.work()
