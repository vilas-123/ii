import re
import json
import traceback
from pymongo import MongoClient

with open("web/config.json","r") as f:
    config_file = json.load(f)
if config_file["mongo_security_flag"]:
    mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
else:
    mongo_obj = MongoClient()

sfdc_collection = mongo_obj["tata_sfdc_data"]["Deals"]
sfaccounts_collection = mongo_obj["tata_sfdc_data"]["SFAccounts"]

account_owners = filter(None,sfdc_collection.distinct("Account_Owner__c"))
with open("tatabot/sfdc_data/product.json") as f:
    products = json.load(f)
    products = filter(None,map(lambda x:x.strip().lower(),sum(products.values(),[])))
# with open("tatabot/sfdc_data/lob.json") as f:
#     lob = json.load(f)
#     lob = filter(None,map(lambda x:x.strip().lower(),lob))
lob = ["lob","IPVPN","GMMS","Voice","GTS","Non TCL","GVS","Unified Communications","Wholesale","Fulfillment","Business Enablement","System Integration","GVG","NOC/SOC","Field Services","GVPN","TCBIL","Managed Security Services","New Technology Introduction","GNS","Service Request","Performance & SLA Management","NGN","Spares Management","IMS","Link Management"]
lob = filter(None,map(lambda x:x.strip().lower(),lob))
with open("tatabot/sfdc_data/stage.json") as f:
    stage = json.load(f)
    stage = filter(None,map(lambda x:x.strip().lower(),sum(stage.values(),[])))
with open("tatabot/sfdc_data/region.json") as f:
    region = json.load(f)
    region = filter(None,map(lambda x:x.strip().lower(),sum(region.values(),[])))

with open("tatabot/sfdc_data/asked_data.json") as f:
    asked_data = json.load(f)
    asked_data = filter(None,map(lambda x:x.strip().lower(),sum(asked_data.values(),[])))

with open("tatabot/sfdc_data/account_rtm.json") as f:
    account_rtm = json.load(f)
    account_rtm = filter(None,map(lambda x:x.strip().lower(),sum(account_rtm.values(),[])))

with open("tatabot/sfdc_data/industry.json") as f:
    industry = json.load(f)
    industry = sum(filter(None,map(lambda x:sum(industry[x].values(),[]),map(lambda x:x,industry.keys()))),[])
    industry = list(set(industry))

restricted_keywords = filter(None,map(lambda x:x.strip().lower(), lob + stage))
all_keywords = filter(None,map(lambda x:x.strip().lower(), lob + stage + products + region + account_rtm + industry))

def get_flag(query):
    query = query.strip().lower()
    flag = False
    try:
        keywords_found = re.findall(r'\b('+r'|'.join(restricted_keywords)+r')\b',query)
        re_patterns = [
            r"@sfdc",
            r"closed?\s(won|lost|duplicates?|dropped|drop)",
            r"(win|wining|winning|average|avg)\s?(ratio|rate)",
            r"(account|opportunit(?:y|ies))\s?owners?",
            r"opportunit(y|ies).+?(won|lost|duplicates?|dropped|drop|identif\w+|created?|pipeline(\w+)?|name)",
            r"(accounts?).+?(of|by)",
            r"(accounts?|regions?|products?|(account|opportunity)\s?owners?|revenue|sales?|mrc).+?(of|by|in)?.+?\b("+r'|'.join(map(lambda x:re.escape(x),industry))+r")\b",
            r"(operates?|function(\w+)?|handl(\w+)?).+?("+r'|'.join(map(lambda x:re.escape(x),industry))+r")\b",
            r"(accounts?|compan(\w+)?|opportunit(\w+)?).+?(in|of|for)\s?("+r'|'.join(map(lambda x:re.escape(x),region))+r")\b",
            r"(products?|compan(\w+)?|opportunit(\w+)?).+?(sold|sales?|profit)\s?(in|for|of)\s?("+r'|'.join(map(lambda x:re.escape(x),region))+r")\b",
            r"opportunit(y|ies).+?(by|for|of)\s?\w*?\s?("+r'|'.join(map(lambda x:re.escape(x),account_owners))+r")\b",
            r"(products?|sold|(mrc|revenue)\s?\w*?\s?(won|generated)).+?(by|for|of)\s?\w*?\s?("+r'|'.join(map(lambda x:re.escape(x),account_owners))+r")\b",
            r"\b(products?|company|companies)\b\s?.*(sold|sell|purchased?)|\b((mrc\s?\w*?\s?generated?)|(generated?\s?\w*?\s?mrc))\b|(handles?|operates?d?|manages?d?|generates?d?)\s(\w+)?\s?(accounts?|industry|industries)"
            r"\b(mrc|usd|\$|dollars?|millions?|opportunit(y|ies)|accounts?|accounts? managers?|sold|(mrc|revenue)\s?\w*?\s?(won|generated)).+?(in|for)\s?\w*?\s?("+r"|".join(map(lambda x:re.escape(x),region + ["all","any","region"]))+r")\b",
            r"(won|open|lost|most|identified)\s?opportunit(y|ies)\b",
            r"\b(accounts?\s?(owners?|managers?)?|products?)\b\s?.*\s?\b("+r'|'.join(map(lambda x:re.escape(x),industry))+r")\b|("+r'|'.join(map(lambda x:re.escape(x),products))+r")\b",
            r"\b(mrc|sales?|revenue|sell|sold|opportunit(y|ies))\b\s(in|for|of|by)?\s?\w*?\s?\b("+r"|".join(map(lambda x:re.escape(x),products))+r")\b",
            r"\b("+'|'.join(asked_data)+r")\b\s?(handles?|operates?d?|manages?d?|generates?d?|sell(\w+)?|sold)?\s?(\w+)?(of|for|by|belong(\w+)?|to|hav(\w+)|by)\s?\b("+'|'.join(all_keywords)+r")\b",
            r"\b(mrc|rtm|(account|opportunity)\s?owners?|line\s?of\s?business|lob|win(\w+)\s?(rate|ratio))\b"

        ]
        matched_dict = [re.search(pattern,query,flags=re.I) for pattern in re_patterns]
        if keywords_found or any(matched_dict):
            flag = True
    except Exception as e:
        print "Error in get_flag:\n", traceback.format_exc(), e
    return flag
