from collections import OrderedDict
import pymongo
import pandas as pd
import traceback
from tqdm import tqdm
class MarketingExcel(object):
       def __init__(self):
               self.client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
       def FormatMarketingDependence(self,):
              try:
                  source_collection = self.client["tata_sfdc_data"]["marketing_dependence"]
                  mongo_data = list(source_collection.find({}))
                  final_list = []
                  excel_data = []
                  account_data = []
                  product_mapping_list = []
                  if mongo_data:
                     for index, records in enumerate(tqdm(mongo_data)):
                            grp_name = records['group_level_account_name']
                            each_acc = records.get('company_data',{})
                            accounts_list = each_acc.get('accounts',{})
                            for acc in accounts_list:
                                   acc_dict = OrderedDict()
                                   acc_dict['Gropu Level Account Name'] = grp_name
                                   acc_dict['Account Id'] = acc['sfdc_id']
                                   acc_dict['Account Name'] = acc['sfdc_name']
                                   account_data.append(acc_dict)
                            temp = OrderedDict()
                            temp['Group Level Account Name'] = grp_name
                            temp['Radius(sum of total_fy20)'] = each_acc.get('radius','')
                            temp['Number of 4\'s'] = each_acc['no_of_4']
                            temp['Sum (ICP Fitment * SFDC Score)'] = each_acc['sum_icp_fitment_and_sdfc_score']
                            temp['Count of Products with ICP and Projection'] = each_acc['products_with_icp_and_projection']
                            temp['Marketing Dependency Index'] = each_acc['final_score']
                            final_list.append(temp)
                            for region_dict in each_acc["data"]:
                                for prod_dict in region_dict["products"]:
                                   pro_dict = OrderedDict()
                                   pro_dict['Group Level Account Name'] = grp_name
                                   pro_dict["opp_owner_region"] = region_dict["opp_owner_region"]
                                   pro_dict['Correct Projection Name'] = prod_dict['correct_projection_name']
                                   pro_dict['SFDC Product Name'] = ",".join(prod_dict['sfdc_product_name'])
                                   pro_dict['Selected Stage'] =  prod_dict['selected_stage']
                                   pro_dict['SFDC Score'] =  prod_dict['sfdc_score']
                                   pro_dict['Projection Score'] =  prod_dict['projection_score']
                                   pro_dict['Projection fy_20'] =  prod_dict['projection_fy_20']
                                   pro_dict['ICP Fitment'] =  prod_dict['icp_fitment']
                                   pro_dict['Sum (ICP Fitment * SFDC Score)'] =  prod_dict['icp_fit_and_sfdc_score']
                                   pro_dict['Count of Products with ICP and Projection'] =  prod_dict['icp_fit_and_projection']
                                   product_mapping_list.append(pro_dict)
                                   
                                   # account_dict = OrderedDict()
                                   # account_dict["group_account_name"] =  grp_name
                                   # # account_dict["account_id"] = each_acc["account_id"]
                                   # # account_dict["account_name"] = each_acc["account_name"]
                                   # account_dict["opp_owner_region"] = region_dict["opp_owner_region"]
                                   # # account_dict["sfdc_product_name"] = prod_dict["sfdc_product_name"]
                                   # account_dict["correct_projection_name"] = prod_dict["correct_projection_name"]
                                   # account_dict["selected_stage"] = prod_dict["selected_stage"]
                                   # account_dict["sfdc_score"] = prod_dict["sfdc_score"]
                                   # account_dict["icp_fitment"] = prod_dict["icp_fitment"]
                                   # account_dict["projection_score"] = prod_dict["projection_score"]
                                   # account_dict["projection_fy_20"] = str(prod_dict["projection_fy_20"].values()[0]) if isinstance(prod_dict["projection_fy_20"],dict) else str(prod_dict["projection_fy_20"])
                                   # # account_dict["icp_fit_and_sfdc_score"] = prod_dict["icp_fit_and_sfdc_score"]
                                   # # account_dict["icp_fit_and_projection"] = prod_dict["icp_fit_and_projection"]
                                   # excel_data.append(account_dict)
                  with pd.ExcelWriter("marketing_dependence/excel/Marketing_Dependecy_Index.xlsx") as writer:
                     if final_list : pd.DataFrame(final_list).to_excel(writer, sheet_name='Marketing Dependecy Index',index = False)
                     if product_mapping_list : pd.DataFrame(product_mapping_list).to_excel(writer, sheet_name='Marketing Dependecy Database',index = False)
                     if account_data : pd.DataFrame(account_data).to_excel(writer, sheet_name='Account Mapping',index = False)
                     # if excel_data : pd.DataFrame(excel_data).to_excel(writer, sheet_name='Marketing Dependecy Database',index = False)
              except Exception as e:
                     import pdb;pdb.set_trace()
                     print traceback.format_exc(),e

                     
if __name__ == '__main__':
       MarketingExcel().FormatMarketingDependence()
