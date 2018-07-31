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

restricted_keywords = filter(None,map(lambda x:x.strip().lower(), lob + stage))
all_keywords = filter(None,map(lambda x:x.strip().lower(), lob + stage + products + asked_data + region + account_rtm))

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
            r"opportunit(y|ies).+?(won|lost|duplicates?|dropped|drop)",
            r"(accounts?).+?(of|by)",
            r"opportunit(y|ies).+?(by|for|of)\s?\w*?\s?("+r'|'.join(map(lambda x:re.escape(x),account_owners))+r")\b",
            r"(products?|sold|(mrc|revenue)\s?\w*?\s?(won|generated)).+?(by|for|of)\s?\w*?\s?("+r'|'.join(map(lambda x:re.escape(x),account_owners))+r")\b",
            r"\b(mrc|usd|\$|dollars?|millions?|opportunit(y|ies)|accounts?|accounts? managers?|sold|(mrc|revenue)\s?\w*?\s?(won|generated)).+?(in|for)\s?\w*?\s?("+r"|".join(map(lambda x:re.escape(x),region + ["all","any","region"]))+r")\b",
            r"(won|open|lost|most|identified)\s?opportunit(y|ies)\b",
            r"(mrc|revenue|sell|sold|opportunit(y|ies))\s(in|for|of|by)\s?\w*?\s?("+r"|".join(map(lambda x:re.escape(x),products))+r")\b",
            r"\b("+r'|'.join(all_keywords + ["usd","million","\$","millions","dollar","dollars"])+r")\b.+?\b(months?|years?|quarters?|q\s?[1-4]|20[0-1][0-9])\b"
        ]
        matched_dict = map(lambda pattern: re.search(pattern,query,flags=re.I),re_patterns)
        if keywords_found or any(matched_dict):
            flag = True
    except Exception as e:
        print "Error in get_flag:\n", traceback.format_exc(), e
    return flag
