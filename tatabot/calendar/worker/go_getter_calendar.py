import requests
import uuid
import json
import traceback
import datetime
from pytz import timezone
import gearman
from helper.setter_calendar import TcsCalendar
from pymongo import MongoClient

class RenewAccessToken(object):

    def __init__(self):
        self.config_dict = self.readJson("./node-tutorial-outlook-api/config.json")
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
        
        with open("../../web/config.json") as filename:
            self.momgo_config = json.load(filename)
        self.client = MongoClient()
        self.source_db = self.client[str(self.momgo_config["mongo_data_dump_db"])]
        self.source_db = self.client["tata_company_data"]
        self.tcs_calender = TcsCalendar()


    def writeJson(self, filename, dicti = {}):
        try:
            with open(filename, "w") as wj:
                json.dump(dicti, wj, indent = 4)
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc()

    def readJson(self, filename):
        try:
            dicti = {}
            with open(filename, "r") as rj:
                dicti = json.load(rj)
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc()
        return dicti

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
            print "refresh post data : ", response_json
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
                response = requests.get(url, headers = headers, params = parameters)
            elif (method.upper() == 'DELETE'):
                response = requests.delete(url, headers = headers, params = parameters)
            elif (method.upper() == 'PATCH'):
                headers.update({ 'Content-Type' : 'application/json' })
                response = requests.patch(url, headers = headers, data = json.dumps(payload), params = parameters)
            elif (method.upper() == 'POST'):
                headers.update({ 'Content-Type' : 'application/json' })
                response = requests.post(url, headers = headers, data = json.dumps(payload), params = parameters)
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

    def updateCookies(self, email_id, response_json):
        try:
            print "-------------------------------",email_id,"+++++++++++++++++",response_json
            # cookies_dict = self.readJson("./cookies.json")
            # if email_id in cookies_dict:
            source_collection = self.source_db["callender"]
            # cookies_dict = source_collection.find_one({"email": email_id})
            # if cookies_dict:
            #     cookies_dict["access_token"] = response_json["access_token"]
            #     cookies_dict["refresh_token"] = response_json["refresh_token"]
            #     expiry_date = datetime.datetime.now() + datetime.timedelta(seconds = response_json["expires_in"])
            #     expiry_date_string = datetime.datetime.strftime(expiry_date,"%a %b %d %Y %H:%M:%S GMT+0530 (IST)")
            #     cookies_dict["expiry_date"] = expiry_date_string
            #     cookies_dict["email"] = email_id
            source_collection.update({"email" : email_id}, response_json, upsert = True)
                # self.writeJson("./cookies.json", cookies_dict)
        except Exception as e:
            print "\n Error in updateCookies :", traceback.format_exc()

    # def main(self, gearman_job):
    def main(self, job, gearman_job):
        response_json = {}
        events_json = {}
        formatted_events_json = {}
        cookies_dict = json.loads(gearman_job.data)
        # cookies_dict = gearman_job
        # source_collection = self.source_db["calender"]
        # all_cookies_dict = source_collection.find({})
        # for cookies_dict in all_cookies_dict:
        try:
            if cookies_dict:
                email_id = cookies_dict["email"]
                expiration_time_obj = datetime.datetime.strptime(cookies_dict["expiry_date"], "%a %b %d %Y %H:%M:%S GMT+0530 (%Z)")
                current_time_obj = datetime.datetime.now().replace(tzinfo=timezone('Asia/Kolkata'))
                current_time_obj = current_time_obj.strftime("%a %b %d %Y %H:%M:%S GMT+0530 (%Z)")
                mod_current_time_obj = datetime.datetime.strptime(current_time_obj, "%a %b %d %Y %H:%M:%S GMT+0530 (LMT)")    
                mod_expiration_time_obj = expiration_time_obj - datetime.timedelta(minutes = 05)
                print "mod_expiration_time_obj ",mod_expiration_time_obj," and ","mod_current_time_obj ",mod_current_time_obj
                if mod_expiration_time_obj < mod_current_time_obj:
                    print "in if condition=========="
                    response_json = self.getTokenFromRefreshToken(cookies_dict["refresh_token"])
                    if response_json and "access_token" in response_json:
                        events_json = self.getEvents(response_json["access_token"], email_id)
                        print "events json : ", json.dumps(events_json, indent = 4)     
                        if events_json:
                            formatted_events_json = self.formatEventsJson(events_json, email_id, response_json["access_token"])
                            print "got formatted json"
                            if formatted_events_json:
                                print "Going to setter calender for ::: ",email_id," :::::"
                                # update_response = self.gm_client.submit_job('tcs_calendar',json.dumps(formatted_events_json))
                                update_response = self.tcs_calender.main(formatted_events_json)
                                if update_response: #and update_response.result:
                                    print "job completed : updated response"
                        self.updateCookies(email_id, response_json)
        except Exception:
            print "Exception In Main :", traceback.format_exc()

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
