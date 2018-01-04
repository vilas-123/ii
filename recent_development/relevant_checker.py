import requests,re
import urllib
from base64 import b64decode
import time 
import traceback,json
import sys  
reload(sys)  
sys.setdefaultencoding('utf8')


with open("./tatabot/extractor/company_abbreviations.json") as abbr:
    comp_abbr = json.load(abbr)

def getRelevantNews(query, company):
    # query = query.title()
    
    relevant_flag = False
    print "in getAnswer"
    ts = str(int(time.time()*1000))
    PRIMARYCODEX = "aHR0cHM6Ly93d3cud29sZnJhbWFscGhhLmNvbS9pbnB1d"
    CODEX1 = PRIMARYCODEX + "C9hcGkvdjEvY29kZQ=="
    CODEX2 = PRIMARYCODEX + "C9qc29uLmpzcA=="
    CODEX3 = PRIMARYCODEX + "C8/"
    CODEX4 = "d3d3LndvbGZyYW1hbHBoYS5jb20="
    HOSTCODEX = b64decode(CODEX4)
    CODEX_REQUEST = b64decode(CODEX1)
    CODEX_REQUEST2 = b64decode(CODEX2)
    CODEX_REFER =  b64decode(CODEX3)
    payload = dict(ts = ts)
    result = requests.get(CODEX_REQUEST,params = payload)
    if result.status_code ==200 and result and result.text: 
        json_out = json.loads(result.text)
        code = json_out["code"]
        print "#"*10
        print code
        print "#"*10
        payload=dict(ts=ts,
            async=True,
            banners="raw",
            debuggingdata=False,
            format="image,plaintext,imagemap,sound,minput,moutput",
            formattimeout=8,
            input=query,
            output="JSON",
            parsetimeout=5,
            podinfosasync=True,
            proxycode=code,
            recalcscheme="parallel",
            sbsdetails=True,
            scantimeout=0.5,
            sponsorcategories=True,
            statemethod="deploybutton",
            storesubpodexprs=True)
        refer_dict = dict(i = query)
        payload_refer = urllib.urlencode(refer_dict)
        refer_url = CODEX_REFER + payload_refer
        headers = {
                    "Host": HOSTCODEX,
                    "Referer":refer_url
                   }
        result = requests.get(CODEX_REQUEST2, params = payload, headers = headers)
        
        result_dict =  json.loads(result.text)
        if result_dict :
            result_dict = result_dict.get("queryresult", {})
            result_dict = result_dict.get("didyoumeans", [])
        if isinstance(result_dict , list):
            verify_news_subjects = [ i["val"] for i in result_dict if i.get("val", "")]
        elif isinstance(result_dict, dict):
             if result_dict.get("val", ""):
                verify_news_subjects = [result_dict["val"]]
        print verify_news_subjects
        for i in verify_news_subjects:
            if company in i:   
                relevant_flag = True
                break
        print relevant_flag
    return relevant_flag
    
    
# Filter Revelant News
def filterNews(final_json,company_name):
    output = {}
    try:
        for k,v in final_json.iteritems():
            if k.isdigit():
                temp = {}
                if k not in temp:
                    temp[k] = []
                    
                for news in v:                    
                    news_heading = str(news.split("Source :")[0].encode('utf-8'))
                    date_obj = re.search("\(\d{2,4}\/\d{2,4}\/\d{2,4}\)", news_heading)
                    date = ""
                    if date_obj : date = date_obj.group()
                    
                    news_heading = re.sub("\(\d{2,4}\/\d{2,4}\/\d{2,4}\)","",news_heading)
                    print news_heading
                    # news_heading = news_heading
                    splitted_news_heading = [i.strip() for i in news_heading.split()]
                    splitted_news_heading = [comp_abbr[token.lower()].title() if token.lower() in comp_abbr else token for token in splitted_news_heading ]
                    modified_news_heading = " ".join(splitted_news_heading)
                    print "\n\n\n\n\n",news
                    print "\n\n",news_heading
                    print "\n\n >>>>",modified_news_heading
                    print date
                    print "----------->",company_name
                    if getRelevantNews(modified_news_heading, company_name):
                        temp[k].append(news)
                output = temp
    except Exception:
        print traceback.format_exc()
    return output