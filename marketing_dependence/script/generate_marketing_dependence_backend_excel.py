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
                  mongo_data = source_collection.find_one({"user_id":"4"})
                  final_list = []
                  excel_data = []
                  account_data = []
                  product_mapping_list = []
                  if mongo_data:
                     for index, record in enumerate(tqdm(mongo_data["marketing_dependence"])):
                            for acc in record.get('accounts',{}):
                                   acc_dict = OrderedDict()
                                   acc_dict['Gropu Level Account Name'] = record['group_level_account_name']
                                   acc_dict['Account Id'] = acc['sfdc_id']
                                   acc_dict['Account Name'] = acc['sfdc_name']
                                   account_data.append(acc_dict)
                            for region_dict in record["projection_sfdc_data"]:
                                for prod_dict in region_dict["products"]:
                                   pro_dict = OrderedDict()
                                   pro_dict['Group Level Account Name'] = record['group_level_account_name']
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
                            temp = OrderedDict()
                            temp['Group Level Account Name'] = record['group_level_account_name']
                            temp['Radius(sum of total_fy20)'] = record['marketing_dependence_calculation']['radius']
                            temp['Number of 4\'s'] = record['marketing_dependence_calculation']['no_of_4']
                            temp['Sum (ICP Fitment * SFDC Score)'] = record['marketing_dependence_calculation']['sum_icp_fitment_and_sfdc_score']
                            temp['Count of Products with ICP and Projection'] = record['marketing_dependence_calculation']['products_with_icp_and_projection']
                            temp['Marketing Dependency Index'] = record['marketing_dependence_calculation']['marketing_dependence_index']
                            temp["intent_status"] = record['marketing_dependence_calculation']["intent_status"]
                            final_list.append(temp)
                  with pd.ExcelWriter("marketing_dependence/excel/Marketing_Dependecy_Index.xlsx") as writer:
                     if final_list : pd.DataFrame(final_list).to_excel(writer, sheet_name='Marketing Dependecy Index',index = False)
                     if product_mapping_list : pd.DataFrame(product_mapping_list).to_excel(writer, sheet_name='Marketing Dependecy Database',index = False)
                     if account_data : pd.DataFrame(account_data).to_excel(writer, sheet_name='Account Mapping',index = False)
                     # if excel_data : pd.DataFrame(excel_data).to_excel(writer, sheet_name='Marketing Dependecy Database',index = False)
              except Exception as e:
                     print traceback.format_exc(),e

                     
if __name__ == '__main__':
       MarketingExcel().FormatMarketingDependence()
