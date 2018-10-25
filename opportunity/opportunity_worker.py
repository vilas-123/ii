import re
import json
import traceback
from copy import deepcopy
from bs4 import BeautifulSoup
from datetime import datetime
from pymongo import MongoClient
from unidecode import unidecode
from initial_platform import InitialPlatform
from gearman import GearmanClient, GearmanWorker
from common.mongo_get_store import MongoGetStore
from helper.company_logo_crawler import LogoCrawler
from opportunity.generate_excel import get_excel_file
from tatabot.extractor.add_new_sfdc_companies import AddResolution

class Opportunity(object):

    def __init__(self):
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        if self.config["mongo_security_flag"]:
            mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_conn = MongoClient()
        self.logo_crawler = LogoCrawler()
        self.platform_obj = InitialPlatform()
        self.mongo_obj = MongoGetStore()
        self.resolution_obj = AddResolution()
        self.sfdeals_collection = mongo_conn["tata_sfdc_data"]["SFDeals"]
        self.sfaccounts_collection = mongo_conn["tata_sfdc_data"]["SFAccounts"]
        self.lob_mapping_collection = mongo_conn["tata_sfdc_data"]["lob_mapping"]
        self.chase_content_collection = mongo_conn["tata_sfdc_data"]["ChaseContent"]
        self.cust_reference_collection = mongo_conn["tata_sfdc_data"]["CustomerRefrences"]
        self.contracts_collection = mongo_conn["tata_sfdc_data"]["ContractsData"]
        self.maroon_scores_collections = mongo_conn["tata_sfdc_data"]["maroonScore"]
        # self.heatmap_collection = mongo_conn["tata_company_data"]["tata_heatmap_excel_collection"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("opportunity_page_call",self.main)
        with open("opportunity/region_mapping.json") as f:
            self.region_mapping = json.load(f)

    # def main(self, json_data):

    def main(self,gjob,gdata):
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        json_data["opportunity_data"] = {}
        opp_data = {}
        try:
            email_id = json_data["email_id"]
            account_id = json_data["account_id"]
            company_dict = self.mongo_obj.get_company_dict(json_data["account_id"])
            opportunity_id = json_data.get("opportunity_id","")
            account_opportunities, insights_data = self.get_opportunities(account_id, email_id)
            if not opportunity_id:
                opportunity_id = account_opportunities[0]["opportunity_id"]
            opp_data = self.get_opp_data(opportunity_id)
            opp_data["opportunities_list"] = account_opportunities
            # opp_data["insights"] = insights_data
            opp_data["opportunity_id"] = opportunity_id
            opp_data["account_id"] = account_id
            opp_data["logo_path"] = self.logo_crawler.get_image_link(company_dict)
            if not opp_data["logo_path"]:
                opp_data["logo_path"] = "logo_images/company.jpg"
            opp_data["logo_path"] = "../../../" + opp_data["logo_path"]

            ########### widgets section ###################
            opp_data["contacts"] = self.get_contacts(account_id, company_dict)
            opp_data["contracts_renewal"] = self.get_contract_renewal(account_id, company_dict)
            opp_data["chase_content"] = self.get_chase_content(opp_data)
            # opp_data["revenue_analysis"] = self.get_revenue(company_dict)
            opp_data["case_studies"] = self.get_case_studies(opp_data)
            opp_data["contracts_info"] = self.get_contracts(company_dict)
            opp_data["predictive_data"] = self.get_predictive_data(company_dict)
            ########## widget section ends ################
            print json.dumps({x: opp_data[x] for x in opp_data if x not in ["opportunities_list","contacts","contracts_info","predictive_data"]}, indent=4)
            self.call_workers(json_data, company_dict, opp_data)
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e

        json_data["opportunity_data"]["sfdc_widgets"] = opp_data
        self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(json_data), background=True)
        print "Call to opportunity_accumulator"
        print "------"*15
        return json.dumps({})

    def call_workers(self, json_data, company_dict, opp_data):
        try:
            data_for_intent = deepcopy(json_data)
            data_for_intent["company_dict"] = company_dict
            self.gm_client.submit_job("get_blended_intent", json.dumps(data_for_intent), background=True)
            print "Call to blended_intent"

            data_to_send = {
                "user_id":json_data.get("user_id",1),
                "company_data": [company_dict],
                "socket_id": json_data["uId"],
                "channel":json_data["channel"],
                "timestamp": str(json_data["timestamp"]),
                "ppt_found": False,
                "feedback_flag": json_data.get("feedback_flag", False),
                "query": json_data.get("query",""),
                "opportunity_page_data": opp_data,
                "opportunity_page_call": True
                }
            self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background=True)
            self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background=True)
            self.gm_client.submit_job(str(self.worker_names["ict"]), json.dumps(data_to_send), background=True)
            self.gm_client.submit_job("vendor_insights", json.dumps(data_to_send), background=True)
            print "Call to recent_development, ict_insights receiver"
        except Exception as e:
            print "Error in call_workers:\n", traceback.format_exc(),e

    def get_opportunities(self, account_id, email_id):
        opportunity_list = []
        user_opportunities = []
        other_opportunities = []
        account_deals = list(self.sfdeals_collection.aggregate([
                {"$match":{"AccountId":account_id}},
                {"$project":{
                    "opportunity_name":"$Name",
                    "stage_name":"$StageName",
                    "mrc": {"$ifNull":["$Total_MRC__c",0]},
                    "owner_name": "$Opportunity_Owner_Name__c",
                    "owner_email": "$Opportunity_Owner_Email__c",
                    "modified_date":"$LastModifiedDate",
                    "opportunity_id":"$Id",
                    "_id":0,
                    }
                }
            ]))
        # account_deals = account_deals[:20]
        for each in account_deals:
            each["stage_name"] = self.platform_obj.get_updated_stage(each["stage_name"])
            if each["owner_email"] == email_id:
                user_opportunities.append(each)
            else:
                other_opportunities.append(each)
        user_opportunities = sorted(user_opportunities, key = lambda x:(x["stage_name"],x["modified_date"], x["mrc"]), reverse= True)
        other_opportunities = sorted(other_opportunities, key = lambda x:(x["stage_name"],x["modified_date"], x["mrc"]), reverse= True)
        opportunity_list = user_opportunities + other_opportunities
        opportunity_list = filter(lambda x:x["stage_name"] == "opportunities_in_pipelines", opportunity_list)
        insights_data = {
            "total_count":len(opportunity_list),
            "total_mrc": round(sum(map(lambda x:x["mrc"], opportunity_list))/1000000,4),
            "user_opportunities_count": len(user_opportunities),
            "user_opportunities_mrc": round(sum(map(lambda x:x["mrc"],user_opportunities))/1000000,4)
            }
        opportunity_list = map(lambda x:dict(filter(lambda x:x[0] in ["opportunity_id","opportunity_name"], x.items())),opportunity_list)
        return opportunity_list, insights_data

    def get_opp_data(self, opportunity_id):
        product_info_list = []
        deals_data = self.sfdeals_collection.aggregate([
                {"$match":{"Id":opportunity_id}},
                {"$project":{
                    "bid_category": {"$ifNull":["$Order_Category__c",""]},
                    "db_region": {"$ifNull":["$Opportunity_Owner_s_Region__c",""]},
                    "db_stage_name": {"$ifNull":["$StageName",""]},
                    "owner_name": {"$ifNull":["$Opportunity_Owner_Name__c",""]},
                    "owner_email": {"$ifNull":["$Opportunity_Owner_Email__c",""]},
                    "total_mrc": {"$ifNull":["$Total_MRC__c",0]},
                    "opportunity_name": {"$ifNull":["$Name",""]},
                    "campaign": {"$ifNull":[{"$arrayElemAt":["$Campaign.records.Name",0]},""]},
                    "product_info_list":{"$ifNull": ["$Products_Services__r.records",[]]},
                    "service_info_list":{"$ifNull": ["$Service_Records__r.records",[]]},
                    "copf_info_list":{"$ifNull": ["$COPF_ID__r.records",[]]},
                    "_id":0
                    }
                }
            ])
        data_dict = list(deals_data)[0]
        data_dict["total_mrc"] = round(data_dict["total_mrc"]/1000000,4)
        data_dict.update({
            "region":self.region_mapping[data_dict["db_region"]],
            "stage_name_updated": self.platform_obj.get_updated_stage(data_dict["db_stage_name"]),
            "stage_name": self.get_clean_stagename(data_dict["db_stage_name"]),
            "product_names":[],
            "product_type": "",
            "product_lob": "",
            "service_type": "",
            "updated_lob": ""
            })
        for each in data_dict["product_info_list"]:
            product_dict = dict(filter(lambda x:x[1], each.items()))
            product_info_list.append({
                "product_type": product_dict.get("Product_Type__c",""),
                "product_lob": product_dict.get("Product_Line_of_Business__c",""),
                "service_type": product_dict.get("Service_Type__c",""),
                "updated_lob":self.get_updated_lob(product_dict)
                })
        if product_info_list:
            data_dict["product_names"] = map(lambda x:x["product_type"], product_info_list)
            data_dict.update(product_info_list[0])
        del data_dict["product_info_list"]
        del data_dict["service_info_list"]
        del data_dict["copf_info_list"]
        return data_dict

    def get_clean_stagename(self, stagename):
        clean_stagename = self.platform_obj.get_updated_stage(stagename)
        if clean_stagename == "opportunities_in_pipelines":
            if stagename.strip().lower() == "short listed":
                stagename = "shortlisted"
            clean_stagename = re.sub(r' \bopportunity\b','', stagename, flags=re.I).strip().lower()
        return clean_stagename

    def get_updated_lob(self, product_dict):
        product_type, product_lob = product_dict.get("Product_Type__c",""),product_dict.get("Product_Line_of_Business__c",""),
        lob_name = ""
        try:
            mongo_doc = self.lob_mapping_collection.find_one({
                "product_service_type":{"$regex":r"^"+ re.escape(product_type) + r'$', "$options":"i"},
                "sfdc_lob":{"$regex":r"^"+ re.escape(product_lob) + r'$', "$options":"i"}
                })
            if mongo_doc:
                lob_name = mongo_doc["updated_lob"]
            else:
                print "####### LOB NOT FOUND", product_type, product_lob
        except Exception as e:
            print "Error in get_updated_lob:\n", traceback.format_exc(), e
        return lob_name

    def get_contacts(self,account_id, company_dict):
        contacts_data = {}
        statement = ""
        contact_list = []
        try:
            mongo_doc = self.sfaccounts_collection.aggregate([
                {"$match":{"Id":account_id, "Contacts.records":{"$ne":None}}},
                {"$project":
                    {"contact_list":
                        {"$map":
                            {"input": "$Contacts.records",
                            "as": "contact_info",
                            "in": {
                                "Name": {"$ifNull":["$$contact_info.Name",""]},
                                "Id": {"$ifNull":["$$contact_info.Id",""]},
                                "Title": {"$ifNull":["$$contact_info.Title",""]},
                                "Email": {"$ifNull":["$$contact_info.Email",""]},
                                "Description": {"$ifNull":["$$contact_info.Description",""]}
                            }
                            }
                        }
                    }
                }
                ])
            mongo_doc = list(mongo_doc)
            if mongo_doc:
                contact_list = mongo_doc[0]["contact_list"]
                suffix = " It would be apt to get in touch with him/her for this opportunity if we are not connected to him/her already."
                if company_dict:
                    for each in contact_list:
                        if each["Name"] and each["Title"]:
                            statement = "{person_name} is the {desg} at {company_name}.".format(person_name=each["Name"],desg=each["Title"],company_name=company_dict["SFAccounts_Name"]) + suffix
                            break
                    else:
                        if contact_list:
                            statement = "{person_name} is working at {company_name}.".format(person_name=each["Name"],company_name=company_dict["SFAccounts_Name"]) + suffix
            if contact_list:
                contacts_data.update({
                    "count": len(contact_list),
                    "contacts_list": contact_list,
                    "excel_path": get_excel_file(company_dict, contact_list),
                    "statement": "We have found {number} contacts for {company_name}.".format(number=str(len(contact_list)), company_name=company_dict["SFAccounts_Name"])
                    # "statement": statement
                    })
        except Exception as e:
            print "Error in get_contacts:\n", traceback.format_exc(),e
        return contacts_data

    def get_contract_renewal(self, account_id, company_dict):
        data_dict = {}
        renewal_list = []
        try:
            if company_dict:
                company_name = company_dict["SFAccounts_Name"]
                contracts_data = list(self.sfdeals_collection.aggregate([
                    {"$match":{"AccountId":account_id,"Service_Records__r":{"$ne":None}}},
                    {"$project":{
                        "opportunity_id":"$Id",
                        "owner_name": {"$ifNull":["$Opportunity_Owner_Name__c",""]},
                        "owner_email": {"$ifNull":["$Opportunity_Owner_Email__c",""]},
                        "product_list": {"$map":
                            {
                               "input": "$Service_Records__r.records",
                               "as": "product_info",
                               "in": {
                                    "name":{"$ifNull":["$$product_info.Name",""]},
                                    "a_end_address":{"$ifNull":["$$product_info.A_End_Address__c",""]},
                                    "a_end_bso":{"$ifNull":["$$product_info.A_End_BSO__c",""]},
                                    "a_end_city":{"$ifNull":["$$product_info.A_End_City__c",""]},
                                    "b_end_address":{"$ifNull":["$$product_info.B_End_Address__c",""]},
                                    "b_end_bso":{"$ifNull":["$$product_info.B_End_BSO__c",""]},
                                    "b_end_city":{"$ifNull":["$$product_info.B_End_City__c",""]},
                                    "billing_status":{"$ifNull":["$$product_info.Billing_Status__c",""]},
                                    "commission_date":{"$ifNull":["$$product_info.Commission_Date__c",""]},
                                    "contract_expiry_status":{"$ifNull":["$$product_info.Contract_Expiry_Status__c",""]},
                                    "port_bandwidth":{"$ifNull":["$$product_info.Port_Bandwidth__c",""]},
                                    "service_option":{"$ifNull":["$$product_info.Service_Option__c",""]},
                                    "contract_expiry_date":{"$ifNull":["$$product_info.Contract_Expiry_Date__c",""]},
                                    "service_type":{"$ifNull":["$$product_info.Type_of_Service__c",""]},
                                    "service_status":{"$ifNull":["$$product_info.Service_Status__c",""]},
                               }
                            }
                        }}}
                    ]))
                for opportunity in contracts_data:
                    for contract in opportunity["product_list"]:
                        expiry_date = contract["contract_expiry_date"]
                        service_status = contract["service_status"]
                        if service_status and service_status != "Closed" and expiry_date and datetime.strptime(expiry_date, '%Y-%m-%d') - datetime.today():
                            days_diff = (datetime.strptime(expiry_date, '%Y-%m-%d') - datetime.today()).days
                            if days_diff in range(0,365):
                                contract.update({"remaining_days":days_diff})
                                if "attributes" in contract: del contract["attributes"]
                                contract["owner_email"] = opportunity["owner_email"]
                                renewal_list.append(contract)
                renewal_list = sorted(renewal_list, key=lambda x:x["remaining_days"])
                if renewal_list:
                    # data_dict["renewal_contracts"] = renewal_list
                    data_dict["statement"] = self.create_renewal_statement(renewal_list, company_name)
        except Exception as e:
            print "Error in get_contract_renewal:\n", traceback.format_exc(), e
        return data_dict

    def create_renewal_statement(self, contracts_list, company_name):
        asmi_statement = ""
        valid_lines = []
        try:
            contract_statement = "The contract for {service_name} with {company_name} are up for renewal over the next {period}."
            # bandwidth_statement = "The total bandwidth being supplied to {location_names} is {bandwidth} Mbps respectively"
            service_statement = "We are providing unmanaged service to {company_name} at {location_names}, however we have the capability to provide managed services in these locations."
            service_list = list(set(filter(None,map(lambda x:x["service_type"], contracts_list))))
            unmanaged_services = filter(lambda x:re.match(r"unmanaged",x["service_option"],flags=re.I),contracts_list)
            if service_list:
                period_line = "6-12 months."
                considering_services = service_list[:4]
                remaining_days = map(lambda x:x["remaining_days"], filter(lambda x:x["service_type"] in considering_services, contracts_list))
                if remaining_days:
                    near, far = min(remaining_days), max(remaining_days)
                    if near != far:
                        period_line = self.days_to_string(near) + " to " + self.days_to_string(far)
                        match = re.search(r'\d+\s(?P<time>months?|days?|weeks?)\sto\s\d+\s(\1)', period_line, flags=re.I)
                        if match and match.groupdict().get("time"):
                            time_val = match.groupdict()["time"]
                            period_line = re.sub(r' ' + time_val + r' to ',"-", period_line)
                    else:
                        period_line = self.days_to_string(near)
                service_names = self.join_list(considering_services)
                valid_lines.append(contract_statement.format(service_name=service_names, company_name=company_name, period=period_line))
            if unmanaged_services:
                location_names = list(set(map(lambda x:x["a_end_city"].strip().title(), unmanaged_services)))
                location_names = self.join_list(location_names[:4])
                if location_names:
                    valid_lines.append(service_statement.format(location_names=location_names, company_name=company_name))
            asmi_statement = " ".join(valid_lines)
        except Exception as e:
            print "Error in create_renewal_statement:\n", traceback.format_exc(), e
        return asmi_statement

    def days_to_string(self, day_num):
        day_str = str(day_num) + " days"
        if day_num in range(7,30):
            day_str = str(day_num/7) + " weeks"
        elif day_num >= 30:
            day_str = str(day_num/30) + " months"
        return day_str

    def get_chase_content(self, data_dict):
        chase_content = []
        try:
            product_type = data_dict["product_type"]
            stage_name = data_dict["stage_name"]
            db_content = self.chase_content_collection.find_one({"$or":[
                    {"product":{"$regex":r"^" + re.escape(product_type) + r"$", "$options":"i"}},
                    {"sfdc_product":{"$regex":r"^" + re.escape(product_type) + r"$", "$options":"i"}}
                ]},{"_id":0})
            if db_content:
                db_content = {k.strip().lower():v for k,v in db_content.items()}
                db_content = db_content[stage_name]
                db_content = filter(lambda x:x.get("link",""), db_content)
                chase_content.extend(db_content)
        except Exception as e:
            print "Error in get_chase_content:\n", traceback.format_exc(),e
        return chase_content

    # def get_revenue(self, company_dict):
    #     revenue_dict = {}
    #     try:
    #         matched_doc = self.heatmap_collection.find_one({"sfdc_name":company_dict["SFAccounts_Name"]})
    #         if matched_doc:
    #             revenue_dict = matched_doc.get("revenue_dist",{})
    #     except Exception as e:
    #         print "Error in get_revenue:\n", traceback.format_exc(),e
    #     return revenue_dict

    def get_case_studies(self, data_dict):
        case_studies = []
        try:
            if data_dict["region"] and data_dict["product_type"]:
                mongo_docs = list(self.cust_reference_collection.aggregate([
                    {"$match":{
                        'Region': {'$options': 'i', '$regex': '^'+ re.escape(data_dict["region"]) + r'$'},
                        'Products': {'$options': 'i', '$regex': '^'+ re.escape(data_dict["product_type"]) + r'$'},
                        'Links to case studies / testimonials':{"$ne":[]}
                        }},
                    {"$project":{
                        "customer_name":"$Customer",
                        "customer_quotes":"$Customer quote.Customer quote",
                        "case_studies_links":"$Links to case studies / testimonials",
                        "chase_links":"$Chase Links",
                        "_id":0
                        }}
                    ]))
                for study_doc in mongo_docs:
                    study_doc["text_quote"] = ""
                    study_doc["video_quote"] = ""
                    study_doc["chase_link"] = study_doc["chase_links"][0] if study_doc["chase_links"] else ""
                    for i in study_doc["customer_quotes"]:
                        if i.startswith("http"):
                            study_doc["video_quote"] = i
                        else:
                            study_doc["text_quote"] = i
                    del study_doc["customer_quotes"]
                    case_studies.append(study_doc)
        except Exception as e:
            print "Error in get_case_studies:\n", traceback.format_exc(), e
        return case_studies

    def get_contracts(self, company_dict):
        contract_data = {}
        try:
            contract_info = {}
            sfdc_name = company_dict["SFAccounts_Name"]
            company_name = company_dict["company_name"]
            stripped_name = company_dict["stripped_name"]
            direct_match = self.contracts_collection.find_one({"account_name":{"$regex":"^"+re.escape(sfdc_name)+"$","$options":"i"}},{"_id":0, "account_name":0})
            company_match = self.contracts_collection.find_one({"account_name":{"$regex":"^"+re.escape(company_name)+"$","$options":"i"}},{"_id":0, "account_name":0})
            stripped_match = self.contracts_collection.find_one({"account_name":{"$regex":"^"+re.escape(stripped_name)+"$","$options":"i"}},{"_id":0, "account_name":0})
            loose_match = list(self.contracts_collection.find({"account_name":{"$regex":re.escape(stripped_name),"$options":"i"}},{"_id":0, "account_name":0}))
            if not loose_match:
                loose_match = list(self.contracts_collection.find({"account_name":{"$regex":re.escape(company_name),"$options":"i"}},{"_id":0, "account_name":0}))
            if direct_match:
                contract_info = direct_match
            elif company_match:
                contract_info = company_match
            elif stripped_match:
                contract_info = stripped_match
            elif loose_match:
                company_mapping = self.get_comp_mapping(loose_match)
                for cleaned_name, info_dict in company_mapping.items():
                    if company_name == cleaned_name or stripped_name == cleaned_name:
                        contract_info = info_dict
                        break
            for section, c_list in contract_info.items():
                if section in ["it_contracts","iot_deployment","telecom_contracts"]:
                    for contract in c_list:
                        for key, val in contract.items():
                            if isinstance(val,datetime):
                                contract[key] = val.strftime("%d-%m-%Y")
                if c_list:
                    if section in ["it_contracts","telecom_contracts"]:
                        section = "contracts"
                        c_list = [dict(filter(lambda x:x[0].strip().lower() in ["client name","end date","primary vendor","primary it service type"], i.items())) for i in c_list]
                        c_list = [dict(map(lambda x:(x[0].title(),x[1]), i.items())) for i in c_list]
                    contract_data.setdefault(section,[]).extend(c_list)
        except Exception as e:
            print "Error in get_contracts:\n", traceback.format_exc(),e
        return contract_data

    def get_comp_mapping(self, companies_list):
        mapping_dict = {}
        try:
            for comp in companies_list:
                cleaned_name, _ = self.resolution_obj.process_bracket_text(unidecode(comp["account_name"]))
                cleaned_name = re.sub("\'s", " ", cleaned_name).strip()
                cleaned_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name)
                stripped_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name, True)
                mapping_dict[cleaned_name] = comp
                mapping_dict[stripped_name] = comp
        except Exception as e:
            print "Error in get_comp_mapping:\n", traceback.format_exc(), e
        return mapping_dict

    def get_predictive_data(self, company_dict):
        predictions = []
        try:
            mongo_doc = list(self.maroon_scores_collections.aggregate([
                {"$match":{"SFDC Id":company_dict["SFAccounts_Id"]}},
                {"$project":{
                    "products":{
                        "$filter":{
                            "input":"$$ROOT.products",
                            "as":"product_data",
                            "cond":{"$in":["$$product_data.maroonScore",["A","B","C"]]}
                            }}
                    }
                },
                {"$project":
                    {"product_list":
                        {"$map":{
                            "input": "$products",
                            "as": "products",
                            "in": {
                                "product_name": {"$ifNull":["$$products.ProductName",""]},
                                "score": {"$ifNull":["$$products.maroonScore",""]},
                                "insights": {
                                    "$filter":{
                                        'input': '$$products.insights',
                                        'as': 'statements',
                                        'cond': {'$in':["Green","$$statements"]}
                                    }}
                                }
                            }
                        }
                    }
                }
                ]))
            if mongo_doc:
                predictions = mongo_doc[0]["product_list"]
                for each in predictions:
                    each["insights"] = list(set(map(lambda x:x[1], each["insights"])))[:5]
                    each["insights"] = filter(None,map(lambda x:self.clean_html(x), each["insights"]))
                predictions = sorted(predictions, key=lambda x:x["score"])
        except Exception as e:
            print "Error in get_predictive_data:\n", traceback.format_exc(),e
        return predictions

    def clean_html(self, statement):
        clean_statement = ""
        try:
            soup_obj = BeautifulSoup(statement,"lxml")
            clean_statement = unidecode(soup_obj.text)
        except Exception as e:
            print "Error in clean_html:\n", traceback.format_exc(), e
        return clean_statement

    def join_list(self, str_list):
        plain_str = ""
        str_list = map(lambda x:' '.join([w.title() if w.islower() else w for w in str(x).split()]),str_list)
        if len(str_list)>2:
            plain_str = ", ".join(str_list[:len(str_list)-2]) + ", " + " and ".join(str_list[len(str_list)-2:])
        else:
            plain_str = " and ".join(str_list)
        plain_str = plain_str.replace("_"," ")
        return plain_str.strip()

if __name__ == '__main__':
    obj = Opportunity()
    # data = {"account_id": "0012000000CFgarAAD", "opportunity_id": "0062000000Z4aHeAAJ","uId":"TEST", "email_id": "anuj.grover@tatacommunications.com"}
    # data = {"account_id": "00120000013uX2zAAE", "opportunity_id": "0062000000YWBMsAAP","uId":"TEST", "email_id": "sme.sfdcteam@tatatel.co.in"}
    # obj.main(data)
    obj.gm_worker.work()
