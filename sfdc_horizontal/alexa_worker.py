import re
import json
import logging
import multiprocessing
from flask import Flask
from gearman import GearmanClient
from flask_ask import Ask, question

app = Flask(__name__)
ask = Ask(app, "/")
logging.getLogger("flask_ask").setLevel(logging.DEBUG)
gm_client = GearmanClient(["localhost:4730"])

@app.route('/')
def homepage():
    return "hi there, how ya doing?"

@ask.launch
def start_skill():
    welcome_message = 'Hello there, how may I help you?'
    return question(welcome_message)

@ask.intent("askLight",convert={'query':str})
def share_answer(query):
    print "call received"
    response = get_alice_ans(query)
    if not response:
        gm_client.submit_job("get_horizontal_results", json.dumps({"query":query}), background=True)
        response = "We are processing your query. Keep an eye on Alexa Response page for results."
    return question(response)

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
    app.run(host='192.168.1.186',debug=True)
