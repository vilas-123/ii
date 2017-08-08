import json
from querystring_parser import parser
import sys
import gearman
import operator
from functools import reduce

def application(environ, start_response):
    obj = Nginx()
    return obj.application(environ, start_response)

class Nginx(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        # self.request_json_format = {
        #     "lid" : ["lid"],
        #     "tid" : ["tid"],
        #     "timestamp" : ["timestamp"],
        #     "welcome_back" : ["welcome_back"]
        # }

    def logRequest(self, request):
        request = str(request) + "\n\n"
        with open('nginx_req_logs.txt','a') as f:
            f.write(request)

    def getFromDict(self, dataDict, mapList):
        return reduce(operator.getitem, mapList, dataDict)

    def sendResponse(self, request):
        print request
        # msg_dict = {}
        data = {"status" : 200}
        # for k,v in self.request_json_format.iteritems():
        #     try:
        #         msg_dict[k] = self.getFromDict(request, v)
        #     except KeyError as e:
        #         print e
        #         return {"status" : "invalid request, missing key : " + str(e),
        #                         "status_code":500}

        job_request = self.gm_client.submit_job("worker_name", json.dumps(request), background = True)

        return data

    def application(self, environ, start_response):
        #print environ
        print "=-=" * 10
        print "Method", environ["REQUEST_METHOD"]
        if environ["REQUEST_METHOD"] == "POST":
            try:
                request_body_size = int(environ.get('CONTENT_LENGTH', 0))
            except (ValueError):
                request_body_size = 0
            request = json.loads(environ['wsgi.input'].read(request_body_size))
            data = self.sendResponse(request)
        else:
            request = parser.parse(environ["QUERY_STRING"])
            data = self.sendResponse(request)
        self.logRequest(request)
        start_response('200 OK', [('Content-Type', 'application/json')])
        return json.dumps(data)

