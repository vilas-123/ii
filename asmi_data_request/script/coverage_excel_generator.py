"""The Scripts Accepts Dictionary of Account Names and SFDC IDs and returns a excel
containing sheets Firmographics Data,ICT Breakdown,Deals Data,ICP Data and Vendor Details for given Accounts"""

import pandas as pd
import pymongo
import re
import traceback
import tqdm
import json
import time
from unidecode import unidecode
from collections import OrderedDict
import urllib
import gearman
from opportunity.vendor_insights_worker import VendorInsights
from opportunity.geography_insights import GeoInsights


class SFDCExcelCreator(object):
    def __init__(self):
        print ("Waiting for Call....")
        self.client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("excel_creation_worker", self.generateExcel)
        self.db = self.client["tata_company_data"]
        self.deals_collection =  self.client['tata_sfdc_data']['SFDeals']
        self.icp_fitment_backend_collection = self.client['tata_sfdc_data']['icp_fitment_backend']
        self.icp_fitment_collection = self.client['tata_sfdc_data']['icp_fitment']
        self.sf_accounts_coll = self.client['tata_sfdc_data']['SFAccounts']
        self.lob_mapping_collection = self.client["tata_sfdc_data"]["lob_mapping"]
        self.sfdc_search = self.db['tata_company_search_sfdc']
        self.ict_collection = self.db['tata_ict_collection']
        self.geo_insights_obj = GeoInsights()
        self.vendor_insights = VendorInsights()
        self.pro_list = []
        self.overview_collection = self.db['overview_collection']
        self.stage_mapping = {
            'qualified opportunity': 'opportunities in pipelines',
            'closed duplicate': 'closed duplicate',
            'closed dropped': 'closed dropped',
            'short listed': 'opportunities in pipelines',
            'identified opportunity': 'opportunities in pipelines',
            'verbal agreement': 'opportunities in pipelines',
            'proposal sent': 'opportunities in pipelines',
            'closed won - order accepted': 'closed won',
            'closed lost': 'closed dropped',
            'closed won- cof received': 'closed won',
            'closed won - order accepted': 'closed won',
            'closed won - cof received': 'closed won',
            'closed won - order processing': 'closed won',
            'shortlisted': 'opportunities in pipelines',
            'closed drop': 'closed dropped',
            }
        self.column_mapping =  [('', 'Account Name'),
                                ('', 'Account Id')
                                ]
        self.column_mapping_icp = [
                                ('', 'Account Name'),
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

    def AddDealsData(self,sf_id,sf_name,opps_in_pipeline_data,closed_opp_data,opps_drop_data,deals_data_not_present):
        try:
            deals_data = list(self.deals_collection.find({"AccountId":sf_id}))
            deals_data =  [x for x in deals_data if x is not None]
            if not deals_data: deals_data_not_present.append({"account_name":sf_name,"account_id":sf_id})

            closed_opps = filter(lambda x:self.get_updated_stage(x["StageName"]) == "closed_won", deals_data)
            product_dict_closed = self.processDicts(closed_opps,sf_name,sf_id)
            closed_opp_data.append(product_dict_closed)

            opps_in_pipeline = filter(lambda x:self.get_updated_stage(x["StageName"]) == "opportunities_in_pipelines", deals_data)
            product_dict  = self.processDicts(opps_in_pipeline,sf_name,sf_id)
            opps_in_pipeline_data.append(product_dict)

            closed_drop = filter(lambda x:self.get_updated_stage(x["StageName"]) == "closed_dropped",deals_data)
            product_dict_drop  = self.processDicts(closed_drop,sf_name,sf_id)
            opps_drop_data.append(product_dict_drop)

        except Exception as e:
            print("Exception in AddDealsData",traceback.format_exc(e))
        return opps_in_pipeline_data,closed_opp_data,opps_drop_data,deals_data_not_present

    def prepareICTdata(self,ict_data_final,data_ict):
        try:
            for seg in ['byFunction','byChannel']:
                for dict_ in data_ict.get(seg,[]):
                    if seg=='byChannel' and dict_['name']=='Total ICT Expenditure':
                        continue
                    if dict_['name'] in ict_data_final:dict_['name'] = seg+"_"+dict_['name']
                    if dict_['name']=='Total ICT Expenditure':tup_to_add = ('Total ICT Expenditure','')
                    else:tup_to_add = (seg,dict_['name'])
                    if tup_to_add==('byFunction','Hardware') or tup_to_add==('byFunction','Software'):dict_['name'] = "byFunction"+"_"+dict_['name']
                    if not tup_to_add in self.column_mapping: self.column_mapping.append(tup_to_add)
                    if not dict_['name']=='Total ICT Expenditure':ict_data_final[dict_['name']] = dict_.get('value','')
                    else:ict_data_final[dict_['name']] = dict_['y']
            #BySegment ICT Data
            for key_,value_ in data_ict.get('bySegment',{}).items():
                if key_ in ict_data_final:key_ = "bySegment"+"_"+key_
                tup_to_add = ('bySegment',key_)
                if not tup_to_add in self.column_mapping:self.column_mapping.append(tup_to_add)
                value_seg = value_.get('value','')
                ict_data_final[key_] = value_seg
        except Exception:
                print traceback.format_exc()
        return ict_data_final

    def getICTdata(self,all_data,sfdc_dict,company_id,ict_data_not_found):
        try:
            ict_data_final = OrderedDict()
            ict_data_final['Account Name'] = sfdc_dict['account_name']
            ict_data_final['Account Id'] = sfdc_dict.get('account_id','')
            data_ict = {}
            if company_id:
                ict_data = list(self.ict_collection.find({"company_id":company_id}))
                if not ict_data: ict_data_not_found.append(sfdc_dict)
                if ict_data:
                    kable_data =[ d for d in ict_data if d['source_name']=="kable"]
                    if kable_data:
                        kable_data = kable_data [0]
                        if kable_data['company_data']:
                            key = kable_data['company_data'].keys()[0]
                            if kable_data['company_data'][key]:
                                data_ict = kable_data['company_data'][key]
                                del data_ict['source_link']
                                ict_data_final = self.prepareICTdata(ict_data_final,data_ict)
                    if not data_ict:
                        pivotal_data = [ d for d in ict_data if d['source_name']=="pivotal"]
                        if pivotal_data:
                            pivotal_data = pivotal_data[0]
                            if pivotal_data['company_data']:
                                key = pivotal_data['company_data'].keys()[0]
                                if pivotal_data['company_data'][key]:
                                    data_ict  = pivotal_data['company_data'][key]
                                    del data_ict['source_link']
                                    ict_data_final = self.prepareICTdata(ict_data_final,data_ict)
        except Exception:
                print traceback.format_exc()
        all_data.append(ict_data_final)
        return all_data,ict_data_not_found

    def get_updated_lob(self,product_dict):
        product_type, product_lob = product_dict.get("Product_Type__c",""),product_dict.get("Product_Line_of_Business__c",""),
        lob_name = ""
        mongo_doc = []
        partial_match = []
        try:
            if  product_type and product_lob:
                mongo_doc = self.lob_mapping_collection.find_one({
                    "product_service_type":{"$regex":r"^" + re.escape(product_type) + r'$', "$options":"i"},
                    "sfdc_lob":{"$regex":r"^" + re.escape(product_lob) + r'$', "$options":"i"}
                    })
            elif product_type: partial_match = self.lob_mapping_collection.find_one({"product_service_type":{"$regex":r"^" + re.escape(product_type) + r'$', "$options":"i"}})
            if mongo_doc:
                lob_name = mongo_doc["updated_lob"]
            elif product_type and partial_match:
                lob_name = partial_match["updated_lob"]
            if lob_name in ["-"]:
                lob_name = ""
        except Exception as e:
            print "Error in get_updated_lob:\n", traceback.format_exc(), e
        return lob_name,product_type

    def get_updated_stage(self, stagename):
        stagename = unidecode(stagename.strip().lower())
        stagename = self.stage_mapping[stagename]
        stagename = stagename.replace(" ","_")
        return stagename

    def processDicts(self,deals_data,sf_name,sf_id):
        product_dict = OrderedDict()
        product_dict['Account Name'] = sf_name
        product_dict['Account Id'] = sf_id
        try:
            for each_deal in deals_data:
                pro_d = each_deal.get('Products_Services__r',{})
                if pro_d!=None:
                    product_d = pro_d.get('records',[])
                    if product_d:
                        for each_rec in product_d:
                            lob,product_type = self.get_updated_lob(each_rec)
                            if lob!="":
                                if lob not in product_dict:
                                    product_dict[lob] =[]
                                    product_dict[lob].append(str(product_type))
                                else:
                                    if not (str(product_type)) in product_dict[lob]:
                                        product_dict[lob].append(str(product_type))
        except Exception as e:
            print traceback.format_exc(e)
        for k,val in product_dict.items():
            if k not in['Account Name','Account Id']:product_dict[k] = ','.join(val)
        return product_dict

    def getOverviewData(self,company_id):
        source_priority = ['sfdc']
        employees_,website,tier,global_footprint = '','','',''
        try:
            overview_data = self.overview_collection.find({"company_id":company_id})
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

    def AddICPData(self,final_data_icp,missing_grid,fitment_data_not_present,each,company_id = ''):
        try:
            icp_accounts_dict = {}
            icp_accounts_dict = list(self.icp_fitment_collection.find({"sfdc_id":each['account_id']},{"_id":0}))
            if not icp_accounts_dict:icp_accounts_dict = list(self.icp_fitment_backend_collection.find({"sfdc_id":each['account_id']},{"_id":0}))
            if icp_accounts_dict:
                icp_accounts_dict = icp_accounts_dict[0]
                icp_data_flag = False
                icp_dict = icp_accounts_dict["icp_data"]
                if icp_accounts_dict["response"]["product_propensity_grid"]:
                    grid_dict = icp_accounts_dict["response"]["product_propensity_grid"]
                    icp_data_flag = True
                    final_data_icp = self.prepareICPdata(icp_data_flag,final_data_icp,icp_dict,icp_accounts_dict,grid_dict,company_id)
                else:
                    final_data_icp = self.prepareICPdata(icp_data_flag,final_data_icp,icp_dict,icp_accounts_dict)
            else:
                fitment_data_not_present.append(each['account_name'])
        except Exception as e:
            print traceback.format_exc(e)
        return final_data_icp,missing_grid,fitment_data_not_present


    def prepareICPdata(self,icp_data_flag,data_list,icp_dict,account,grid_dict={},company_id = ''):
        employees_,website_,tier,global_foot = self.getOverviewData(company_id)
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
        try:
            if icp_data_flag:
                for product,p_dict in grid_dict.items():
                        if product not in self.pro_list : self.pro_list.append(str(product))
                        if (product,"Fitment Rating") not in self.column_mapping_icp:self.column_mapping_icp.append((product,"Fitment Rating"))
                        if(product,"Engagment Rating") not in self.column_mapping_icp:self.column_mapping_icp.append((product,"Engagment Rating"))
                        if account["execution_type"] == "SUGGESTED FITMENT":
                            temp_data[product+"_Fitment Rating"] = "0" if p_dict["color"] == "red" else "1"
                        else:
                            temp_data[product+"_Fitment Rating"] = p_dict["icp_rating"]
                        temp_data[product+"_Engagment Rating"] = p_dict["engagment_rating"]
        except Exception as e:
                    print traceback.format_exc(e)
        data_list.append(temp_data)
        return data_list


    def addRelationshipSummary(self, sfdc_dict,relationship_summary,relation_data_not_found):
        try:
            relationship_data_list = []
            account_id = sfdc_dict["account_id"]
            relationship_data_list = self.geo_insights_obj.get_products_data(account_id, True).get("product_list",[])
            if not relationship_data_list:relation_data_not_found.append(sfdc_dict)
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
        relationship_summary.extend(final_relationship_list)
        return relationship_summary,relation_data_not_found


    def readData(self, job_data):
        response = []
        try:
            response = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps(job_data),background = False).result)
        except Exception as e:
            print "Exception in mongo interface: ",traceback.format_exc()
        return response


    def storeData(self,data_to_mongo):
        try:
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if stored_data:
                print ("SAVED IN MONGO")
            else:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            print traceback.format_exc()

    def addVendorData(self,sfdc_dict,vendor_data_final,vendor_data_not_found):
        try:
            vendor_data = self.vendor_insights.get_vendor_data({"company_data":[{"SFAccounts_Name":sfdc_dict['account_name']}]})
            if vendor_data:
                for key,value in vendor_data.items():
                    for each in value['accounts_info']:
                        for pro in each['products_list']:
                            temp_dict = OrderedDict()
                            temp_dict['Account Name'] = sfdc_dict['account_name']
                            temp_dict["Account Id"] = sfdc_dict['account_id']
                            pro['insights'] = ",".join(pro.get("insights",[]))
                            pro.update(temp_dict)
                            vendor_data_final.append(pro)
            else:
                vendor_data_not_found.append(sfdc_dict)
        except Exception as e:
            print traceback.format_exc(e)
        return vendor_data_final,vendor_data_not_found


    def add_firmographics(self,sfdc_dict,final_data):
        try:
            firmographics_data = {}
            for collection in [self.icp_fitment_collection,self.icp_fitment_backend_collection]:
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
            temp_acc = OrderedDict()
            temp_acc["Account Name"] = sfdc_dict["account_name"]
            temp_acc["Account Id"] = sfdc_dict.get("account_id","")
            temp_acc.update(firmographics_data)
            final_data.append(temp_acc)
        except Exception as e:
            print traceback.format_exc(e)
        return final_data

    def generateExcel(self,gjob,gdata):
        print ("Call Recieved----->")
        instant = json.loads(gdata.data)
        try:
            mongo_data = self.readData({
                "operation":"getAsmiRequestData",
                "user_id": instant["user_id"],
                "unique_id" :instant["unique_id"],
                "request_type" : "get_data",
                "collection_name":"asmi_user_request_collection"})
            uploaded_file_name = mongo_data["uploaded_file_name"].split(".")[0] + "_ASMI_Report.xlsx" if mongo_data["uploaded_file_name"] else "ASMI_DATA_ENRICHEMNT_REPORT.xlsx"
            path = mongo_data.get('upload_sheet','').replace('input','output')
            # sheets_required = instant.get('sheets_required',['ICP Products Details','Opportunities Details'])
            sheets_required = mongo_data["sheets_in_report"]
            final_list = mongo_data.get('SFAccounts',[])+mongo_data.get('ASMIAccounts',[])
            coverage_data = [{'account_name':d.get('SFAccounts_Name',''),'account_id':d.get('SFAccounts_Id',d.get('SFAccounts_Account_ID__c',''))} for d in final_list]
            coverage_data = filter(lambda d : d["account_id"] and d["account_id"] in mongo_data["ICP_Fitment_accounts"], coverage_data)
            opps_in_pipeline_data,closed_opp_data,opps_drop_data,deals_data_not_present = [],[],[],[]
            company_id_not_found,firmographics_data ,no_sfdc_data = [],[],[]
            ict_data,ict_data_not_present = [],[]
            final_data_icp,missing_grid,fitment_data_not_present = [],[],[]
            vendor_data_not_found,vendor_data_final = [],[]
            relationship_summary,relation_not_found = [],[]
            for sfdc_dict in tqdm.tqdm(coverage_data):
                company_id = ''
                try:
                    if not sfdc_dict.get('account_id',''):
                        account_dict = list(self.sf_accounts_coll.find({"Name":sfdc_dict.get('account_name','')}))
                    else:
                         account_dict = list(self.sf_accounts_coll.find({"Account_ID__c": sfdc_dict.get('account_id','')}))
                         if not account_dict: list(self.sf_accounts_coll.find({ "Id": sfdc_dict.get('account_id','')}))
                    if account_dict:sfdc_dict['account_id'] = account_dict[0]['Id']
                    if sfdc_dict.get('account_id',''):
                        company_dict = list(self.sfdc_search.find({"SFAccounts_Id":sfdc_dict.get('account_id','')}))
                        if company_dict:
                            company_id = company_dict[0].get('id','')
                        if not company_id: company_id_not_found.append(sfdc_dict)
                        sf_name = sfdc_dict['account_name']
                        sf_id = sfdc_dict.get('account_id','')
                        if 'Firmographics Data' in sheets_required:
                            firmographics_data = self.add_firmographics(sfdc_dict,firmographics_data)
                        if 'ICT Breakdown Details' in sheets_required:
                            ict_data,ict_data_not_present = self.getICTdata(ict_data,sfdc_dict,company_id,ict_data_not_present)
                        if 'ICP Products Details' in sheets_required:
                            final_data_icp,missing_grid,fitment_data_not_present = self.AddICPData(final_data_icp,missing_grid,fitment_data_not_present,sfdc_dict,company_id)
                        if 'Opportunities Details' in sheets_required:
                            opps_in_pipeline_data,closed_opp_data,opps_drop_data,deals_data_not_present = self.AddDealsData(sf_id,sf_name,opps_in_pipeline_data,closed_opp_data,opps_drop_data,deals_data_not_present)
                        if 'Vendor Details' in sheets_required:
                            vendor_data_final,vendor_data_not_found = self.addVendorData(sfdc_dict,vendor_data_final,vendor_data_not_found)
                        if "Relationship Summary Details" in sheets_required:
                            relationship_summary,relation_not_found = self.addRelationshipSummary(sfdc_dict,relationship_summary,relation_not_found)
                    else:
                        print"No SFDC ID for Account----->",sfdc_dict['account_name']
                        no_sfdc_data.append(sfdc_dict)
                except Exception as e:
                    print traceback.format_exc(e)
            try:
                closed_df = pd.DataFrame(closed_opp_data)
                closed_df = closed_df.fillna(value="")
                pipeline_df  = pd.DataFrame(opps_in_pipeline_data)
                pipeline_df = pipeline_df.fillna(value="")
                ict_df = pd.DataFrame(ict_data)
                if ict_data:
                    ict_df = pd.DataFrame(ict_data)
                    ict_df.columns = pd.MultiIndex.from_tuples(self.column_mapping)
                    level1_column_mapping = dict(zip(ict_df.columns.levels[1], ict_df.columns.levels[1].map(lambda x: x.split(".")[-1])))
                    ict_df = ict_df.rename(columns=level1_column_mapping, level=1)
                    ict_df = ict_df.fillna(value="")
                    ict_df.sort_index(axis=1, inplace=True)

                if final_data_icp:
                    final_data_icp_df = pd.DataFrame(final_data_icp)
                    final_data_icp_df.columns = pd.MultiIndex.from_tuples(self.column_mapping_icp)
                    level1_column_mapping_ = dict(zip(final_data_icp_df.columns.levels[1], final_data_icp_df.columns.levels[1].map(lambda x: x.split(".")[-1])))
                    final_data_icp_df = final_data_icp_df.rename(columns=level1_column_mapping_, level=1)
                    final_data_icp_df = final_data_icp_df.fillna(value="")

                with pd.ExcelWriter(path) as writer:
                    if closed_opp_data : closed_df.to_excel(writer, sheet_name='Opportunities - Closed Won',index = False)
                    if opps_in_pipeline_data : pipeline_df.to_excel(writer, sheet_name='Opportunities - Pipeline',index = False)
                    if opps_drop_data:pd.DataFrame(opps_drop_data).fillna(value = "").to_excel(writer,sheet_name='Opportunities - Dropped',index = False)
                    if final_data_icp: final_data_icp_df.to_excel(writer,sheet_name='ICP Data')
                    if missing_grid : pd.DataFrame(missing_grid).to_excel(writer, sheet_name='Missing Products',index = False)
                    if ict_data:ict_df.to_excel(writer,sheet_name = 'ICT Breakdown')
                    if vendor_data_final:pd.DataFrame(vendor_data_final).fillna(value = "").to_excel(writer,sheet_name = 'Vendor Data',index = False)
                    if firmographics_data: pd.DataFrame(firmographics_data).fillna(value = "").to_excel(writer,sheet_name = 'Firmographics Data',index = False)
                    if relationship_summary:pd.DataFrame(relationship_summary).fillna(value = "").to_excel(writer,sheet_name = 'Relationship Summary',index=False)
                    if no_sfdc_data:pd.DataFrame(no_sfdc_data).fillna(value="").to_excel(writer,sheet_name = 'SFDC ID Not Present',index = False)
            except Exception as e:
                    print traceback.format_exc(e)
            # print "no_sfdc_data",no_sfdc_data
            self.storeData({
                    "operation" : "setAsmiRequestData",
                    "collection_name" : "asmi_user_request_collection",
                    "request_type" : "add_excel_path",
                    "user_id" : instant["user_id"],
                    "unique_id" : instant["unique_id"],
                    "update_data":{"excel_path":path,"task_status":"ReportGenerated","generated_file_name":uploaded_file_name}
                })

            data_to_email={
                "recipient_email" :  mongo_data['recipient_email'],
                "path":path,
                "username" : mongo_data['username'],
                "uploaded_file_name":mongo_data['uploaded_file_name']
            }
            self.gm_client.submit_job('excel_email_responder',json.dumps(data_to_email),background = True)
            print "Call to Email Responder------------->",data_to_email
            if mongo_data:
                self.gm_client.submit_job('asmi_data_request',json.dumps({
                    "username": mongo_data["username"],
                    "user_id": mongo_data["user_id"],
                    "user_specific": True,
                    "socket_id": mongo_data["socket_id"],
                    "request_type": "status",
                    "timestamp": str(int(time.time()*1000)),
                    "email": mongo_data["user_email"],
                    "backend_job" : True,
                    "client_name" : "excel_generator"
                }),background = True)
                print ("Status Update For Socket ID :",mongo_data['socket_id'])
        except Exception:
            print traceback.format_exc()
        return json.dumps({})
        # return path,no_sfdc_data,fitment_data_not_present,missing_grid,deals_data_not_present,ict_data_not_present,vendor_data_not_found,relation_not_found

if __name__ == '__main__':
    SFDCExcelCreator().gm_worker.work()
    # with open('icp_700_accounts_Name_Id_Segment.json') as f:
    #     coverage_data = json.load(f)
    # # coverage_data = coverage_data[:200]
    # mapper = OrderedDict()
    # mapper["1"] = 'Opportunities Details'
    # mapper["2"] = 'ICT Breakdown Details'
    # mapper["3"] = 'ICP Products Details'
    # mapper["4"] = 'Vendor Details'
    # mapper["5"] = 'Relationship Summary Details'
    # mapper["6"] = 'Firmographics Data'
    # print(json.dumps(mapper,indent = 4))
    # items= [x for x in raw_input("Enter the number corresponding to sheets required!!(Seperated by comma):\n").split(',')]
    # sheets_required = [mapper[str(sheet)] for sheet in items]
    # path,no_sfdc_data,fitment_data_not_present,missing_grid,deals_data_not_present,ict_data_not_present,vendor_data_not_found,relation_not_found = SFDCExcelCreator().generateExcel(coverage_data,sheets_required)
    # print path
