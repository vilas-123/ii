from pymongo import MongoClient
import json
from tqdm import tqdm

client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
db = client['tata_sfdc_data']
collection = db['icp_5000_accounts']

filtered_accounts = list(collection.find({},{"_id":0,"account_id":1,"account_name":1,"segment":1}))

icp_account_names = []
for account in tqdm(filtered_accounts):
    if account["segment"] != "GVS":
        icp_account_names.append(account["account_name"])

with open("input/icp_5000_account_names.json","w") as wf:
    json.dump(icp_account_names,wf,indent = 4)

with open("input/icp_5000_accounts_Name_Id_Segment.json","w") as wf2:
    json.dump(filtered_accounts,wf2,indent = 4)
