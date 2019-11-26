"""The Scripts Accepts Dictionary of Account Names and SFDC IDs and returns a excel
containing sheets Firmographics Data,ICT Breakdown,Deals Data,ICP Data and Vendor Details for given Accounts"""

import pandas as pd
import re
import traceback
from tqdm import tqdm
import json
import time
from unidecode import unidecode
from collections import OrderedDict
import urllib
import gearman
import multiprocessing
from numpy import array_split,percentile
from pymongo import MongoClient
from opportunity.vendor_insights_worker import VendorInsights
from opportunity.geography_insights import GeoInsights
from asmi_data_request.script.asmi_data_request_io import IO_Operation
from gearman.errors import ConnectionError, ExceededConnectionAttempts, ServerUnavailable,InvalidClientState,InvalidAdminClientState


class SFDCExcelCreator(IO_Operation):
    def __init__(self):
        super(SFDCExcelCreator, self).__init__()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("excel_creation_worker", self.interface)
        with open("propensity/data/intent_mapping.json","r") as rf:
           self.intent_mapping = json.load(rf)
        client = self.getMongoConnection()
        self.lob_mapping = client["tata_sfdc_data"]["lob_mapping"].find({},{"_id":0})
        self.disconnectMongoConnection(client)
        # self.geo_insights_obj = GeoInsights()
        # self.vendor_insights = VendorInsights()
        self.pro_list = []
        self.stage_mapping = {
            'qualified opportunity'        : 'opportunities in pipelines',
            'closed duplicate'             : 'closed duplicate',
            'closed dropped'               : 'closed dropped',
            'short listed'                 : 'opportunities in pipelines',
            'identified opportunity'       : 'opportunities in pipelines',
            'verbal agreement'             : 'opportunities in pipelines',
            'proposal sent'                :'opportunities in pipelines',
            'closed won - order accepted'  : 'closed won',
            'closed lost'                  : 'closed dropped',
            'closed won- cof received'     : 'closed won',
            'closed won - order accepted'  : 'closed won',
            'closed won - cof received'    : 'closed won',
            'closed won - order processing': 'closed won',
            'shortlisted'                  : 'opportunities in pipelines',
            'closed drop'                  : 'closed dropped',
        }
        self.sheet_name_to_function = {
            "Opportunities Details"         : self.OpportunitiesDetails,
            "ICT Breakdown Details"         : self.ICTBreakdownDetails,
            "ICP Products Details"          : self.ICPProductsDetails,
            "Vendor Details"                : self.VendorDetails,
            "Relationship Summary Details"  : self.RelationshipSummaryDetails,
            "Firmographics Data"            : self.FirmographicsData,
            "Contacts Data"                 : self.ContactsData,
            "Blended Intent"                : self.BlendedIntent
        }
        self.operation_mapping = {
        "add_deals_data" : self.AddDealsData
        }
        print ("LOADED SFDCExcelCreator")

    def getMongoConnection(self):
        active = True
        while active:
            try:
                client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db",connect = False)
            except Exception:
                print (traceback.format_exc())
            if client:
                active = False
        return client

    def disconnectMongoConnection(self,client):
        try:
            client.close()
        except Exception:
            print (traceback.format_exc())

    def getUserMongoData(self, instant):
        mongo_data = {}
        client = self.getMongoConnection()
        mongo_data = client["coverage_status"]["asmi_user_request_collection"].find_one({"unique_id":instant["unique_id"]},{"_id":0})
        self.disconnectMongoConnection(client)
        return mongo_data

    def storeInMongo(self, instant, path, uploaded_file_name):
        data_to_update = {
                          "asmi_report_path": path,
                          "task_status" : "ReportGenerated",
                          "asmi_report_name" : uploaded_file_name
                        }
        client = self.getMongoConnection()
        client["coverage_status"]["asmi_user_request_collection"].update({"unique_id" : instant["unique_id"]},{"$set": data_to_update})
        print "Updated Status in Mongo"
        self.disconnectMongoConnection(client)

    def asmi_data_request_status(self, mongo_data):
        data_to_send = {
            "username": mongo_data["username"],
            "user_id": mongo_data["user_id"],
            "user_specific": True,
            "socket_id": mongo_data["socket_id"],
            "request_type": "status",
            "timestamp": str(int(time.time()*1000)),
            "email": mongo_data["user_email"],
            "backend_job" : True,
            "client_name" : "excel_generator"
        }
        self.gearman_job_handler(data_to_send, "asmi_data_request")
        print ("STATUS CALL SENT ON ASMI_DATA_REQUEST")

    def email_interface(self, mongo_data, path):
        data_to_email={
            "recipient_email" :  mongo_data['recipient_email'],
            "path":path,
            "username" : mongo_data['username'],
            "uploaded_file_name":mongo_data['uploaded_sheet_name']
        }
        self.gm_client.submit_job('excel_email_responder',json.dumps(data_to_email),background = True)
        print "Call to Email Responder------------->",data_to_email

    def get_coverage_ids(self, mongo_data):
        covergae_icp_data = coverage_data = [{'account_name':d['SFAccounts_Name'],'account_id':d['SFAccounts_Id']} for d in mongo_data.get('SFAccounts',[])+mongo_data.get('ASMIAccounts',[])]
        return covergae_icp_data

    def add_firmographics(self,sfdc_dict, client):
        try:
            icp_fitment_collection = client['tata_sfdc_data']['icp_fitment']
            icp_fitment_backend_collection = client['tata_sfdc_data']['icp_fitment_backend']
            firmographics_data = {}
            each_acc_data = OrderedDict()
            for collection in [icp_fitment_collection, icp_fitment_backend_collection]:
                mongo_doc = list(collection.aggregate([
                {"$match":{"sfdc_id":sfdc_dict['account_id']}},
                {"$replaceRoot":{"newRoot":"$icp_data"}},
                {"$project":{
                    '_id':0,
                    'account_rtm': 1,
                    'employees': 1,
                    'hq_region': 1,
                    'industry': 1,
                    'americas_region_presence_no_of_offices': 1,
                    'apac_region_presence_no_of_offices': 1,
                    'europe_region_presence_no_of_offices': 1,
                    'no_of_countries': 1,
                    'no_of_offices_in_australia': 1,
                    'no_of_offices_in_france': 1,
                    'no_of_offices_in_germany': 1,
                    'no_of_offices_in_hongkong': 1,
                    'no_of_offices_in_india': 1,
                    'no_of_offices_in_japan': 1,
                    'no_of_offices_in_mecaa_region': 1,
                    'no_of_offices_in_nordics': 1,
                    'no_of_offices_in_north_america': 1,
                    'no_of_offices_in_rest_of_apac': 1,
                    'no_of_offices_in_rest_of_europe': 1,
                    'no_of_offices_in_singapore': 1,
                    'no_of_offices_in_south_america': 1,
                    'no_of_offices_in_uk': 1,
                    'total_no_of_offices': 1,
                    'turnover_mn': 1,
                    'ict_spending__mn':1,
                    'segment': 1
                    }}]))
                if mongo_doc: break
            if mongo_doc:firmographics_data = mongo_doc[0]
            each_acc_data["Account Name"] = sfdc_dict["account_name"]
            each_acc_data["Account Id"] = sfdc_dict.get("account_id","")
            each_acc_data.update(firmographics_data)
        except Exception as e:
            print traceback.format_exc(e)
        return each_acc_data

    def prepareICTdata(self, ict_data_final, data_ict, column_mapping):
        for segment in  ["byFunction","byChannel"]:
            for function_dict in data_ict.get(segment,[]):
                if function_dict["name"] == "Total ICT Expenditure":
                    if not function_dict.get("value",""): continue
                    column_tuple = ("Total ICT Expenditure", "")
                    ict_data_key = "Total ICT Expenditure"
                else:
                    column_tuple = (segment, function_dict["name"])
                    ict_data_key = segment + "___" + function_dict["name"]
                if column_tuple not in column_mapping: column_mapping.append(column_tuple)
                ict_data_final[ict_data_key] = function_dict.get("value","")

        if "bySegment" in data_ict:
            segment = "bySegment"
            for function_name, function_dict in data_ict[segment].items():
                ict_data_key = segment + "___" + function_name
                subSegment=function_dict.get('subSegment',[])
                if subSegment:
                    total_function_name = "Total "+function_name
                    column_tuple = (segment, function_name,total_function_name)
                    if column_tuple not in column_mapping: column_mapping.append(column_tuple)
                    ict_data_final[ict_data_key+ "___" +total_function_name] = function_dict.get("value", "")
                    for each in subSegment:
                        subSegment_name = each.get('name','')
                        subSegment_value = each.get('value','')
                        if subSegment_name and subSegment_value:
                            column_tuple = (segment, function_name, subSegment_name)
                            if column_tuple not in column_mapping: column_mapping.append(column_tuple)
                            ict_data_final[ict_data_key+ "___" + subSegment_name] = subSegment_value
                else:
                    column_tuple = (segment, function_name)
                    if column_tuple not in column_mapping: column_mapping.append(column_tuple)
                    ict_data_final[ict_data_key] = function_dict.get("value", "")

    def getICTdata(self, sfdc_dict, company_id, column_mapping, client):
        try:
            ict_data_final = OrderedDict()
            ict_data_final['Account Name'] = sfdc_dict['account_name']
            ict_data_final['Account Id'] = sfdc_dict['account_id']
            data_ict = {}
            ict_data = list(client["tata_company_data"]['tata_ict_collection'].find({"company_id":company_id},{"_id":0}))
            if ict_data:
                kable_data =[ d for d in ict_data if d['source_name']=="kable"]
                pivotal_data = [ d for d in ict_data if d['source_name']=="pivotal"]
                kable_data = kable_data[0] if kable_data else {}
                pivotal_data = pivotal_data[0] if pivotal_data else {}
                for each_source_data in [kable_data,pivotal_data]:
                    if each_source_data and each_source_data["company_data"]:
                        ict_feedback_key = each_source_data["company_data"].keys()[0]
                        data_ict  =  dict(filter(lambda (k,v) :k not in ["source_link"], each_source_data["company_data"][ict_feedback_key].items()))
                        if data_ict and any(data_ict.values()): self.prepareICTdata(ict_data_final, data_ict, column_mapping)
                        else: data_ict = {}
                    if data_ict:  break
            if not data_ict : ict_data_final = OrderedDict()
        except Exception:
            ict_data_final = OrderedDict()
            print traceback.format_exc()
        return ict_data_final

    def get_updated_lob(self,product_dict):
        product_type, product_lob = product_dict.get("Product_Type__c",""),product_dict.get("Product_Line_of_Business__c",""),
        lob_name = ""
        mongo_doc = []
        partial_match = []
        try:
            if product_type:
                for each_dict in self.lob_mapping:
                    if (product_type and product_lob) and (each_dict["product_service_type"].lower() == product_type.lower() and each_dict["sfdc_lob"].lower() ==  product_lob.lower()):
                        lob_name = each_dict["updated_lob"]
                        break
                    elif product_type and each_dict["product_service_type"].lower() == product_type.lower():
                        lob_name = each_dict["updated_lob"]
                        break
            # if product_type and product_lob:
            #     mongo_doc = self.lob_mapping_collection.find_one({
            #         "product_service_type":{"$regex":r"^" + re.escape(product_type) + r'$', "$options":"i"},
            #         "sfdc_lob":{"$regex":r"^" + re.escape(product_lob) + r'$', "$options":"i"}
            #         })
            #     if mongo_doc: lob_name = mongo_doc["updated_lob"]
            # elif product_type:
            #     partial_match = self.lob_mapping_collection.find_one({"product_service_type":{"$regex":r"^" + re.escape(product_type) + r'$', "$options":"i"}})
            #     if partial_match:
            #         lob_name = partial_match["updated_lob"]
            # if lob_name in ["-"]:
            #     lob_name = ""
        except Exception as e:
            print "Error in get_updated_lob:\n", traceback.format_exc(), e
        return lob_name, product_type

    def getOverviewData(self,company_id, client):
        source_priority = ['sfdc']
        employees_,website,tier,global_footprint = '','','',''
        try:
            overview_data = client["tata_company_data"]["overview_collection"].find({"company_id":company_id})
            if overview_data:
                for source_ in source_priority:
                    data = [d for d in overview_data if d['source_name'] == source_]
                    if data:
                        data = data[0]
                        if data.get('company_data',{}).get('overview',{}):
                            for key,val in  data.get('company_data',{}).get('overview',{}).items():
                                if key.startswith('employees') and val:
                                    if not employees_:
                                        employees_ = val
                                elif key.startswith('website') and val:
                                    if not website:
                                        website = val
                                elif key.startswith('tier') and val:
                                    if not tier:
                                        tier = val
                                elif ke.startswith('global_footprint') and val:
                                    if not global_footprint:
                                        global_footprint = val
                    if website and employees_ and tier and global_footprint:break
        except Exception as e:
            print e
        return employees_,website,tier,global_footprint

    def AddICPData(self, final_data_icp, missing_grid, fitment_data_not_present, each, column_mapping_icp, client, company_id = ''):
        try:
            icp_accounts_dict = {}
            icp_accounts_dict = list(client['tata_sfdc_data']['icp_fitment'].find({"sfdc_id":each['account_id']},{"_id":0}))
            if not icp_accounts_dict:icp_accounts_dict = list(client['tata_sfdc_data']['icp_fitment_backend'].find({"sfdc_id":each['account_id']},{"_id":0}))
            if icp_accounts_dict:
                icp_accounts_dict = icp_accounts_dict[0]
                icp_data_flag = False
                icp_dict = icp_accounts_dict["icp_data"]
                if icp_accounts_dict["response"]["product_propensity_grid"]:
                    grid_dict = icp_accounts_dict["response"]["product_propensity_grid"]
                    icp_data_flag = True
                    final_data_icp = self.prepareICPdata(icp_data_flag, final_data_icp, icp_dict, icp_accounts_dict, column_mapping_icp, client, grid_dict, company_id)
                else:
                    final_data_icp = self.prepareICPdata(icp_data_flag, final_data_icp, icp_dict, icp_accounts_dict, column_mapping_icp, client)
            else:
                fitment_data_not_present.append(each['account_name'])
        except Exception as e:
            print traceback.format_exc(e)
        return final_data_icp, missing_grid, fitment_data_not_present

    def prepareICPdata(self, icp_data_flag, data_list, icp_dict, account, column_mapping_icp, client, grid_dict={}, company_id = ''):
        try:
            employees_,website_,tier,global_foot = self.getOverviewData(company_id, client)
            website = account.get("response",{}).get("overview_header",{}).get('website','')
            temp_data = OrderedDict()
            temp_data["Account Name"] = account["sfdc_name"]
            temp_data["Account Id"] = account["sfdc_id"]
            temp_data["Segment"] = account["segment"]
            temp_data["Industry"] = icp_dict["industry"]
            temp_data["HQ Region"] =  icp_dict["hq_region"]
            temp_data["HQ Country"] = icp_dict["hq_country"]
            temp_data["Account RTM"] = icp_dict["account_rtm"]
            temp_data["Turnover(mn)"] = icp_dict["turnover_mn"]
            temp_data["Employees"] = icp_dict["employees"]
            temp_data["No of Countries"] = icp_dict["no_of_countries"]
            temp_data["Total no of Offices"] = icp_dict["total_no_of_offices"]
            temp_data["No of Countries"] = icp_dict["no_of_countries"]
            temp_data["Website"] = website if website else website_
            if icp_data_flag:
                for product,p_dict in grid_dict.items():
                        if product not in self.pro_list : self.pro_list.append(str(product))
                        if (product,"Fitment Rating") not in column_mapping_icp:column_mapping_icp.append((product,"Fitment Rating"))
                        if(product,"Engagment Rating") not in column_mapping_icp:column_mapping_icp.append((product,"Engagment Rating"))
                        if account["execution_type"] == "SUGGESTED FITMENT":
                            temp_data[product+"___Fitment Rating"] = "0" if p_dict["color"] == "red" else "1"
                        else:
                            temp_data[product+"___Fitment Rating"] = p_dict["icp_rating"]
                        temp_data[product+"___Engagment Rating"] = p_dict["engagment_rating"]
                data_list.append(temp_data)
        except Exception as e:
            print traceback.format_exc(e)
        return data_list

    def addVendorData(self, sfdc_dict, vendor_insights):
        temp_vendor_data = []
        try:
            vendor_data = vendor_insights.get_vendor_data({"company_data":[{"SFAccounts_Name":sfdc_dict['account_name']}]})
            if vendor_data:
                for key,value in vendor_data.items():
                    for each in value['accounts_info']:
                        for pro in each['products_list']:
                            temp_dict = OrderedDict()
                            temp_dict['Account Name'] = sfdc_dict['account_name']
                            temp_dict["Account Id"] = sfdc_dict['account_id']
                            pro['insights'] = ",".join(pro.get("insights",[]))
                            pro.update(temp_dict)
                            temp_vendor_data.append(pro)
        except Exception as e:
            print traceback.format_exc(e)
        return temp_vendor_data

    def addRelationshipSummary(self, sfdc_dict, geo_insights_obj):
        try:
            relationship_data_list = []
            account_id = sfdc_dict["account_id"]
            relationship_data_list = geo_insights_obj.get_products_data(account_id, True).get("product_list",[])
            final_relationship_list = []
            for product_dict in relationship_data_list:
                temp_prod_dict = OrderedDict()
                temp_prod_dict["Account Name"] = sfdc_dict["account_name"]
                temp_prod_dict["Account Id"] = sfdc_dict["account_id"]
                temp_prod_dict.update(product_dict)
                product_dict["Product_Type__c"] = product_dict["product"]
                lob_name,product_type = self.get_updated_lob(product_dict)
                # if lob_name.lower() == "security":
                if "mrc" in temp_prod_dict: del temp_prod_dict["mrc"]
                final_relationship_list.append(temp_prod_dict)
        except Exception as e:
            print traceback.format_exc(e)

        return final_relationship_list

    def multiprocessing_interface(self, coverage_data, operation_name, additional_data = {}):
        print ("MULTIPROCESSING JOB NAME :",operation_name)
        return_data = []
        coverage_data_list = multiprocessing.Manager().list()
        coverage_data_chuncks = list(map(lambda i: i.tolist(),array_split(coverage_data,multiprocessing.cpu_count()*3.5)))
        proc_time = int(time.time())
        procs = []
        for i,c_d__chuncks in enumerate(coverage_data_chuncks):
            proc = multiprocessing.Process(target = self.operation_mapping[operation_name], args=(i, {}, c_d__chuncks, coverage_data_list, additional_data))
            if "daemon" in additional_data: proc.daemon = additional_data["daemon"]
            procs.append(proc)
            proc.start()
        for proc in tqdm(procs,total=len(procs)) if "daemon" not in additional_data else procs:
            proc.join()
        # # FOR TESTING
        # mp_data_list = []
        # if "group_level_account_name" in mongo_data[0]: mongo_data = filter(lambda d : d["group_level_account_name"] in ["HUL","Tata Consultancy Services"] , mongo_data)
        # print "mongo_data_lenght :" ,len(mongo_data)
        # self.operation_mapping[operation_name](1,instant,mongo_data,mp_data_list,additional_data)
        # # # ###############
        return_data = list(coverage_data_list)
        print("COMPLETED JOB IN :",int(time.time()) - proc_time," SECONDS")
        return return_data

    def AddDealsData(self, i, instant, c_d__chuncks, coverage_data_list, additional_data):
        try:
            client = self.getMongoConnection()
            for sfdc_dict in c_d__chuncks:
                temp_dict = {
                    "closed_won" : {},
                    "opportunities_in_pipelines" : {},
                    "closed_dropped" : {}
                    }
                # closed_won  = OrderedDict()
                # opportunities_in_pipelines = OrderedDict()
                # closed_dropped = OrderedDict()
                deals_data = list(client['tata_sfdc_data']['SFDeals'].find({"AccountId":sfdc_dict["account_id"]},{"_id":0}))
                # deals_data =  [x for x in deals_data if x is not None]
                # if not deals_data: deals_data_not_present.append({"account_name":sfdc_dict["account_name"],"account_id":sfdc_dict["account_id"]})
                if deals_data:
                    for each_deals_data in deals_data:
                        product_dict = {}
                        if each_deals_data.get('Products_Services__r',{}):
                            if each_deals_data['Products_Services__r'].get("records",[]):
                                product_data = each_deals_data['Products_Services__r']["records"]
                                stage_name = self.stage_mapping[unidecode(each_deals_data["StageName"].strip().lower())].replace(" ","_")
                                if stage_name == "closed_won":
                                    temp_dict["closed_won"] = self.processDicts(product_data, temp_dict["closed_won"])

                                elif stage_name == "opportunities_in_pipelines":
                                    temp_dict["opportunities_in_pipelines"] = self.processDicts(product_data, temp_dict["opportunities_in_pipelines"])

                                elif stage_name == "closed_dropped":
                                    temp_dict["closed_dropped"] = self.processDicts(product_data, temp_dict["closed_dropped"])

                    for opp_stage, stage_dict in temp_dict.items():
                        account_dict = OrderedDict()
                        account_dict["Account Name"] = sfdc_dict["account_name"]
                        account_dict["Account Id"] = sfdc_dict["account_id"]
                        for key, value in stage_dict.items():
                            account_dict[key] = ','.join(list(set(value)))
                        coverage_data_list.append((opp_stage, account_dict))

        except Exception as e:
            print("Exception in AddDealsData",traceback.format_exc(e))
        self.disconnectMongoConnection(client)
        return coverage_data_list

    def processDicts(self, each_deals_data, product_dict):
        try:
            for each_record in each_deals_data:
                lob, product_type = self.get_updated_lob(each_record)
                if lob:
                    if lob not in product_dict: product_dict[lob] =[]
                    product_dict[lob].append(str(product_type))
        except Exception as e:
            print traceback.format_exc(e)
        return product_dict

    def create_contacts_data(self, mongo_data, sfdc_dict):
        temp_dict = OrderedDict()
        try:
            temp_dict["SFDC Account ID"] = sfdc_dict["account_id"]
            temp_dict["SFDC Account Name"] = sfdc_dict["account_name"]
            temp_dict["Segments"] = mongo_data.get("Segments","")
            temp_dict["Prefix"] = mongo_data.get("PrefixDesc","")
            temp_dict["First Name"] = mongo_data.get("FirstName","")
            temp_dict["Middle Name"] = mongo_data.get("MiddleName","")
            temp_dict["Last Name"] =  mongo_data.get("LastName","")
            temp_dict["Designation"] = mongo_data.get("Designation","")
            temp_dict["Designation Level"] = mongo_data.get("Desig_Level","")
            temp_dict["Function Name"] = mongo_data.get("FunctionName","")
            temp_dict["Email ID"] = mongo_data.get("Email ID","")
            temp_dict["Building No"] = mongo_data.get("BuildingNo","")
            temp_dict["Building Name"] = mongo_data.get("BuildingName","")
            temp_dict["Street Name"] = mongo_data.get("StreetName","")
            temp_dict["Locality"] = mongo_data.get("Locality","")
            temp_dict["Pincode"] = mongo_data.get("PINCode","")
            temp_dict["City"] = mongo_data.get("CityDesc","")
            temp_dict["State"] = mongo_data.get("StateDesc","")
            temp_dict["Country"] = mongo_data.get("Country","")
            temp_dict["Region"] = mongo_data.get("Region","")
            temp_dict["Mobile No"] = mongo_data.get("MobileNo","")
            temp_dict["STD Access No"] = mongo_data.get("STDAccessNo","")
            temp_dict["Office Direct Tel No"] = mongo_data.get("OfficeDirectTelNo","")
            temp_dict["Tel 1"] = mongo_data.get("Tel1","")
            temp_dict["Tel 2"] = mongo_data.get("Tel2","")
            temp_dict["Tel 3"] = mongo_data.get("Tel3","")
            temp_dict["Tel 4"] = mongo_data.get("Tel4","")
            temp_dict["Tel 5"] = mongo_data.get("Tel5","")
        except Exception:
            print traceback.format_exc()
        return temp_dict

    def get_party_intent(self, intent_data):
        final_status = first_party = third_party = "NO"
        temp_intent_mapping = {
               "Qualifying" : "Qualifying (High)",
               "Engaging" : "Engaging (High)",
               "Researching" : "Researching (High)",
               "Focusing" : "Focusing (High)"
               }
        if intent_data:
           for each_data in intent_data:
               if each_data["Final_Category"] in ["Qualifying", "Engaging","Researching", "Focusing"]:
                   each_data["Final_Category"] = temp_intent_mapping[each_data["Final_Category"]]
               first_party = self.intent_mapping[each_data["Final_Category"]]["engagment_on_tcl_website"].title()
               third_party = self.intent_mapping[each_data["Final_Category"]]["engagment_on_other websites/journals/review portals"].title()
               final_status = each_data["Final_Category"]
        #return final_status, first_party, third_party
        return final_status

    def get_product_lob_and_topic(self, sf_id, client):
        product_intent_data = []
        icp_fitment_data = client['tata_sfdc_data']['icp_fitment'].find_one({"sfdc_id" : sf_id},{"_id":0})
        if icp_fitment_data:
           intent_data = icp_fitment_data["response"]["blended_intent"]["intent_data"]
           for product_lob,product_data in intent_data.items():
               for intent_topic,intent_data in product_data.items():
                   temp_data = OrderedDict()
                   temp_data["SFDC Account Name"] = icp_fitment_data["sfdc_name"]
                   temp_data["Account Id"] = icp_fitment_data["sfdc_id"]
                   temp_data["Product / LoB"] = product_lob
                   temp_data["Topic"] = intent_topic
                   temp_data["Status"] = self.get_party_intent(intent_data)
                   #temp_data["First Party Intent (Yes / No)"], temp_data["3rd Party Intent (Yes / No)"] = self.get_party_intent(intent_data)
                   product_intent_data.append(temp_data)

        return product_intent_data

    def FirmographicsData(self, coverage_data, writer):
        """
        This Function Adds Firmographics Data sheet To Excel
        """
        client = self.getMongoConnection()
        final_firmographics_data = []
        for sfdc_dict in tqdm(coverage_data):
            final_firmographics_data.append(self.add_firmographics(sfdc_dict, client))
        ## Save data to Excel
        self.disconnectMongoConnection(client)
        if final_firmographics_data:
            pd.DataFrame(final_firmographics_data).fillna(value = "").to_excel(writer,sheet_name = 'Firmographics Data',index = False)
            print "Firmographics Data Saved To Excel"
        else:
            print "Data Not Found"

    def ICTBreakdownDetails(self, coverage_data, writer):
        client = self.getMongoConnection()
        final_ict_data = []
        column_mapping =  [('', 'Account Name'),
                           ('', 'Account Id')]
        for sfdc_dict in tqdm(coverage_data):
            company_id = ""
            company_dict = {}
            if sfdc_dict["account_id"]: company_dict = client["tata_company_data"]['tata_company_search_sfdc'].find_one({"SFAccounts_Id":sfdc_dict['account_id']})
            if company_dict: company_id = company_dict.get('id','')
            if company_id: final_ict_data.append(self.getICTdata(sfdc_dict, company_id, column_mapping, client))
        final_ict_data =  filter(lambda d: d,final_ict_data)
        self.disconnectMongoConnection(client)
        if final_ict_data:
            rearrange_column_mapping = []
            ict_df = pd.DataFrame(final_ict_data)
            ict_df = ict_df[sorted(ict_df.columns.tolist(), key = lambda a: a.split("___")[0])]

            for col_name in ict_df.columns.tolist():
                if "___" in col_name: 
                    column_to_add = col_name.split("___")
                    if len(column_to_add)==2:column_to_add.append('')
                    column_to_add = tuple(column_to_add)
                else: column_to_add = ("","",col_name)
                rearrange_column_mapping.append(column_to_add)
            ict_df.columns = pd.MultiIndex.from_tuples(rearrange_column_mapping)
            ict_df = ict_df.fillna(value="")
            ict_df.sort_index(axis=1, inplace=True)
            ict_df.to_excel(writer,sheet_name = 'ICT Breakdown')
            print "ICT Breakdown saved to Excel"

    def ICPProductsDetails(self,coverage_data, writer):
        client = self.getMongoConnection()
        column_mapping_icp = [('', 'Account Name'),
                              ('', 'Account Id'),
                              ('','Segment'),
                              ('','Industry'),
                              ('','HQ Region'),
                              ('','HQ Country'),
                              ('','Account RTM'),
                              ('','Turnover(mn)'),
                              ('','Employees'),
                              ('', 'No of Countries'),
                              ('','Total no of Offices'),
                              ('','Website')]

        final_data_icp, missing_grid, fitment_data_not_present = [], [], []
        for sfdc_dict in tqdm(coverage_data):
            company_id = ""
            company_dict = {}
            if sfdc_dict["account_id"]: company_dict = client["tata_company_data"]['tata_company_search_sfdc'].find_one({"SFAccounts_Id":sfdc_dict['account_id']},{"_id":0})
            if company_dict: company_id = company_dict.get('id','')
            if company_id: final_data_icp, missing_grid, fitment_data_not_present = self.AddICPData(final_data_icp, missing_grid, fitment_data_not_present, sfdc_dict, column_mapping_icp, client, company_id)
        final_data_icp = filter(lambda d: d, final_data_icp)
        self.disconnectMongoConnection(client)
        if final_data_icp:
            rearrange_column_mapping = []
            final_data_icp_df = pd.DataFrame(final_data_icp)
            for col_name in final_data_icp_df.columns.tolist():
                if "___" in col_name: column_to_add = tuple(col_name.split("___"))
                else: column_to_add = ("",col_name)
                rearrange_column_mapping.append(column_to_add)

            final_data_icp_df.columns = pd.MultiIndex.from_tuples(rearrange_column_mapping)
            # level1_column_mapping_ = dict(zip(final_data_icp_df.columns.levels[1], final_data_icp_df.columns.levels[1].map(lambda x: x.split(".")[-1])))
            # final_data_icp_df = final_data_icp_df.rename(columns=level1_column_mapping_, level=1)
            final_data_icp_df = final_data_icp_df.fillna(value="")
            final_data_icp_df.to_excel(writer,sheet_name = "ICP Data")
            print "ICP Data Saved to excel"

    def VendorDetails(self, coverage_data, writer):
        # client = self.getMongoConnection()
        vendor_insights = VendorInsights()
        final_vendor_data = []
        for sfdc_dict in tqdm(coverage_data):
            final_vendor_data.extend(self.addVendorData(sfdc_dict, vendor_insights))
        # self.disconnectMongoConnection(client)
        if final_vendor_data:
            pd.DataFrame(final_vendor_data).fillna(value = "").to_excel(writer,sheet_name = 'Vendor Data',index = False)
            print "Vendor Details Saved to Excel"

    def RelationshipSummaryDetails(self, coverage_data, writer):
        relation_summary_data = []
        geo_insights_obj = GeoInsights()
        for sfdc_dict in tqdm(coverage_data):
            relation_summary_data.extend(self.addRelationshipSummary(sfdc_dict, geo_insights_obj))
        if relation_summary_data:
            pd.DataFrame(relation_summary_data).fillna(value = "").to_excel(writer,sheet_name = 'Relationship Summary',index=False)
            print "Replationship Summary Saved to Excel"

    def OpportunitiesDetails(self, coverage_data, writer):
        opps_in_pipeline_data, closed_opp_data, opps_drop_data, deals_data_not_present = [], [], [], []
        operation_name = "add_deals_data"
        opportunities_data = self.multiprocessing_interface(coverage_data, operation_name)
        # print json.dumps(opportunities_data)
        for opp_stage, opp_data_dict in opportunities_data:
            if opp_stage == "closed_won":
                closed_opp_data.append(opp_data_dict)
            elif opp_stage == "opportunities_in_pipelines":
                opps_in_pipeline_data.append(opp_data_dict)
            elif opp_stage == "closed_dropped":
                opps_drop_data.append(opp_data_dict)
        # for sfdc_dict in tqdm(coverage_data):
            # opps_in_pipeline_data, closed_opp_data, opps_drop_data = self.AddDealsData(sfdc_dict, opps_in_pipeline_data, closed_opp_data, opps_drop_data)

        if closed_opp_data : pd.DataFrame(closed_opp_data).fillna(value="").to_excel(writer, sheet_name='Opportunities - Closed Won',index = False)
        if opps_in_pipeline_data : pd.DataFrame(opps_in_pipeline_data).fillna(value="").to_excel(writer, sheet_name='Opportunities - Pipeline',index = False)
        if opps_drop_data:pd.DataFrame(opps_drop_data).fillna(value = "").to_excel(writer,sheet_name='Opportunities - Dropped',index = False)
        print "Opportunities Details Saved to Excel"

    def ContactsData(self, coverage_data, writer):
        client = self.getMongoConnection()
        final_contacts_data = []
        for sfdc_dict in tqdm(coverage_data):
            sfdc_name = sfdc_dict["account_name"]
            for field_name in ["SFDC Account Name", "Company Name"]:
                mongo_data = client["tata_sfdc_data"]["ContactsMasterData"].find_one({field_name : sfdc_name},{"_id":0,"Company Name":0, "SFDC Account Name":0})
                if mongo_data:
                    final_contacts_data.append(self.create_contacts_data(mongo_data, sfdc_dict))
                    break
        if final_contacts_data : pd.DataFrame(final_contacts_data).fillna(value="").to_excel(writer, sheet_name='Contacts Data',index = False)
        self.disconnectMongoConnection(client)
        print "Contacts Sheet Saved in excel"

    def BlendedIntent(self, coverage_data, writer):
        client = self.getMongoConnection()
        blended_intent_data = []
        for sfdc_dict in tqdm(coverage_data):
            sf_id = sfdc_dict["account_id"]
            blended_intent_data.extend(self.get_product_lob_and_topic(sf_id, client))
        if blended_intent_data : pd.DataFrame(blended_intent_data).fillna(value="").to_excel(writer, sheet_name='Blended Intent Data',index = False)
        self.disconnectMongoConnection(client)
        print "Contacts Sheet Saved in excel"

    def generateExcel(self, instant):
        try:
            firmographics_data = []
            mongo_data = self.getUserMongoData(instant)
            self.asmi_data_request_status(mongo_data)
            uploaded_file_name = mongo_data["uploaded_sheet_name"].split(".")[0] + "_ASMI_Report.xlsx" if mongo_data["uploaded_sheet_name"] else "ASMI_DATA_ENRICHEMNT_REPORT.xlsx"
            ## Step 1 - Get the user data from Mongo
            path = mongo_data.get('uploaded_sheet_path','').replace('input','output')
            sheets_required = mongo_data["sheets_in_report"]

            ## Step 2 - Get SFAccounts and ASMIAccounts from Mongo Data and filter ICP Fitment IDs
            coverage_data = [{'account_name':d['SFAccounts_Name'],'account_id':d['SFAccounts_Id']} for d in mongo_data.get('SFAccounts',[])+mongo_data.get('ASMIAccounts',[])]

            #STEP 3 - Loop Over All Sheets and call the respective function for data
            # Also Passing Excel writer object so each sheet can be written individually
            with pd.ExcelWriter(path) as writer:
                for sheet_name in tqdm(sheets_required):
                    # print sheet_name
                    self.sheet_name_to_function[sheet_name](coverage_data, writer)

            ## Step 4 - Store status as Generated in Mongo
            self.storeInMongo(instant, path, uploaded_file_name)

            ### Asmi data request status call ######
            self.asmi_data_request_status(mongo_data)
            #Step 5 Email the file to recipient
            self.email_interface(mongo_data, path)

        except Exception:
            print traceback.format_exc()

    def interface(self,gjob,gdata):
        print ("Call Recieved----->")
        unquie_ids = json.loads(gdata.data)
        for each_unique_id in unquie_ids: self.generateExcel({"unique_id":each_unique_id})
        return json.dumps({})

if __name__ == '__main__':
    SFDCExcelCreator().gm_worker.work()
    # SFDCExcelCreator().generateExcel({"unique_id":"eMVfHqaT-kYVcthhAAAC__4__1568356701382"})
