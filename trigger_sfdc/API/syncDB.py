import os
import sys
import json
import Cookie
import gearman
import requests
import operator
import datetime
import traceback
from functools import reduce
from querystring_parser import parser
sys.path.insert(0,'../../')

def application(environ, start_response):
    obj = syncDB()
    return obj.application(environ, start_response)

class syncDB(object):
    def __init__(self):        
        self.request_json = {
            "collection":["collection"],
            "data":["data"],
            "type" : ["type"]
        }
        
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        
    def getFromDict(self, dataDict, mapList):
        return reduce(operator.getitem, mapList, dataDict)
    
    def logRequest(self, request):
        todays_date = datetime.datetime.now().strftime("%d%m%Y")
        print "logRequest ->>", request
        file_path = str(todays_date) + "_intent_logs.txt"

        request = "\n\n" + str(request) + "\n\n" + "="*100
        with open(file_path, 'a') as f:
            f.write(request)
    
    def sendResponse(self, request):
        msg_dict = {}
        for key, val in self.request_json.iteritems():
            try:
                msg_dict[key] = self.getFromDict(request, val)
            except KeyError as e:
                print e
                return {"status" : "Invalid request, missing key : " + str(e),
                                "statusCode":400}

        if msg_dict:
            job_request = self.gm_client.submit_job('syncDbCollections', json.dumps(msg_dict))
            if job_request and job_request.complete:
                result = job_request.result
            if result:
                print "Sync successful"
                data = { "status" : "Sync successfully", "statusCode" : 200}
            else:
                print "Error in Sync"
                data = { "status" : "Error in Sync", "statusCode" : 400}
            # self.logRequest(request)        
        return data
        
    def application(self, environ, start_response):
        print "=-=" * 10
        print "Method", environ["REQUEST_METHOD"]
        print "environ --> ", environ
        if environ["REQUEST_METHOD"] == "POST":
            try:
                request_body_size = int(environ.get('CONTENT_LENGTH', 0))
            except (ValueError):
                request_body_size = 0
            request = json.loads(environ['wsgi.input'].read(request_body_size))
            data = self.sendResponse(request)
        else:
            data = {"statusCode":405, "status": "invalid method type"}
            
        print "Final Result :: ", data
        status_code = data["statusCode"]
        start_response(str(status_code), [('Content-Type', 'application/json')])
        return json.dumps(data)