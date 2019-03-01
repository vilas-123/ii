import re
import json
import logging
import multiprocessing
from flask import Flask
from gearman import GearmanClient
from flask_ask import Ask, question,context,request,session,statement
import random

app = Flask(__name__)
ask = Ask(app, "/alexa_marketing_insight")
logging.getLogger("flask_ask").setLevel(logging.DEBUG)
gm_client = GearmanClient(["localhost:4730"])
prefix ="ASMI"
def getRequestHandler():
    try:
        details = {
            # "alexa_requestType" : request.type,
            "alexa_requestTimestamp" : request.timestamp,
            "alexa_requestID" : request.requestId,
            # "alexa_session_New" : session.new,
            "alexa_sessionID" : session.sessionId,
            # "alexa_accessToken" : context.System.apiAccessToken,
            # "alexa_apiEndpoint" : context.System.apiEndpoint,
            "alexa_userID" : context.System.user.userId,
            # "alexa_permissions" : context.System.user.permissions,
            "alexa_deviceID" : context.System.device.deviceId
            # "alexa_consent_Token" : context.System.user.permissions.consentToken if context.System.user.permissions is not None else ""
        }
    except Exception as e:
        print e
    details= {k:str(v) if v not in [True,False,None] else v for k,v in details.items()}
    # print json.dumps(details,indent=4)
    return details

def storeInRedis(alex_details,asmi_details,):
    try:
        data_to_redis = {
            "key" : "alexa_"+alex_details["alexa_sessionID"],
            "operation" : "storeAlexaData","module_name":"Alexa"
        }
        data_to_redis["data"] = {k:v for k,v in alex_details.items()}
        data_to_redis["data"].update(asmi_details)        
        redis_data = json.loads(gm_client.submit_job('redis_writer', json.dumps(data_to_redis),background = False).result)
        if redis_data:
            print ("SAVED IN REDIS")
            data_to_redis = {
                "key" : data_to_redis["data"]["asmi_connectingCode"],
                "operation" : "deleteCode","module_name":"Alexa"
            }
            status = gm_client.submit_job('redis_writer', json.dumps(data_to_redis),background = False).result
            if status: print ("DELETED CONNECTING CODE FROM REDIS")
            else : print ("FAILED TO DELETE CONNECTING CODE FROM REDIS")
        else:
            print ("FAILED TO SAVE IN REDIS")
    except Exception as e:
        print (e)
        
def redis_interface(redis_key):
    redis_data={}
    try:
        redis_data = json.loads(gm_client.submit_job('redis_reader',json.dumps({"operation":"getTabData","redis_key":redis_key}),background = False).result)
    except Exception as e:
        print (e)
    return redis_data

@app.route('/')
def homepage():
    return "Hi there, how ya doing?"
 
@ask.launch
def start_skill():
    # welcome_message = 'Hello there, how may I help you?'
    welcome_message = 'Hello there! Please share your connecting code from Alexa Response page.'
    return question(welcome_message).reprompt("Please share yor connecting code for further procesing.")

def connectingCodecheck(query):
    x = re.search("^"+prefix+"\d{4}$", query.upper())
    connecting_code_status = True if x else False
    return connecting_code_status

def connectionEstabliment(query,details):
    connecting_code_status = connectingCodecheck(query)
    if connecting_code_status:
        query = query.upper()
        asmi_details = redis_interface(query)      
        if asmi_details:
            redis_data = storeInRedis(details,asmi_details)
            name = asmi_details.get('asmi_username',"")
            if name : name = " "+name.title()
            response = "Thanks for connecting"+ name+". How may I help you?"
        else :
            response = "Invalid connecting code. Please check on Alexa Response page"        
    else :
        msg = ["Its not connecting code from Alexa Response page, please share it first.", "Please first share your connecting code for further procesing.","Please provide connecting code from Alexa Response page."]
        response = random.choice(msg)
        if len(query) == 8:response ="Please check you enterd connecting code correctly."
    return response

@ask.intent("ask",convert={'query':str})
def share_answer(query):
    print "call received"
    details = getRequestHandler()
    alexa_session_data = redis_interface("alexa_"+details["alexa_sessionID"]) if details.get("alexa_sessionID","") else {}
    if not alexa_session_data or not alexa_session_data.get("asmi_socketID",""):
        response = connectionEstabliment(prefix+query,details)
    else :
        response = "Hmm, I don't know that one. Please rephrase your query."
        user_email = alexa_session_data.get("asmi_userEmail","")
        asmi_sessionID = alexa_session_data.get("asmi_socketID","")
        response = get_alice_ans(query)
        if not response:
            data_to_send={"query": query}
            data_to_send["socket_id"] = alexa_session_data.get("asmi_socketID","")
            gm_client.submit_job("get_horizontal_results", json.dumps(data_to_send), background=True)
            response = "We are processing your query. Keep an eye on Alexa Response page for results."
    return statement(response)

def callAlice(query, return_dict):
    result = ""
    hi_words = ["hi","hii","hiii","hai","hey","hello","hay","heyy","hellllo","helllloo","helooo"]
    query = re.sub("\!", "", query)
    query = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]',' ',query.strip().lower()))
    if re.search(r'^('+r'|'.join(hi_words)+r')\b',query) and len(query.split())<=3:
        query = "hi"
    user_data = {'query':query, 'topic': "unknown"}
    job_request = gm_client.submit_job("tata_comms", json.dumps(user_data))
    if job_request and job_request.complete:
        result = job_request.result
    if result and result not in ["0","AIML"]:
        return_dict[query] = result
    return return_dict

def get_alice_ans(query):
    response = ""
    manager = multiprocessing.Manager()
    return_dict = manager.dict()
    p = multiprocessing.Process(target=callAlice, name="Alice", args=(query,return_dict))
    p.start()
    p.join(5)
    if p.is_alive():
        print "Alice is running... let's kill it..."
        p.terminate()
        p.join()
    if return_dict.values():
        response = return_dict.values()[0]
    return response

if __name__ == '__main__':
    app.run(debug=True)
