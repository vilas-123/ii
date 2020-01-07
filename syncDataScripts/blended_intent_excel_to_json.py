import pandas as pd
import openpyxl
import xlrd
from pymongo import MongoClient
import re
import sys
import json
import traceback
reload(sys)
sys.setdefaultencoding('utf8')
from datetime import datetime, timedelta
import numpy as np
from tqdm import tqdm

class BlendedIntent(object):
    def __init__(self):
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.collection = self.client["tata_sfdc_data"]['blended_intent']
        self.re_pattern = '((\d{1,2})\s*(Jan(:?uary)?|Feb(:?ruary)?|Mar(:?ch)?|Apr(:?il)?|May|Jun(:?e)?|Jul(:?y)?|Aug(:?ust)?|Sep(:?tember)?|Oct(:?ober)?|Nov(:?ember)?|Dec(:?ember)?))(\s*(to|-)\s*)((\d{1,2})\s*(Jan(:?uary)?|Feb(:?ruary)?|Mar(:?ch)?|Apr(:?il)?|May|Jun(:?e)?|Jul(:?y)?|Aug(:?ust)?|Sep(:?tember)?|Oct(:?ober)?|Nov(:?ember)?|Dec(:?ember))?)'

    def getIntentMappingDict(self,file_name):
        workbook = xlrd.open_workbook(file_name)
        worksheet = workbook.sheet_by_name('Key')
        keys = [v.value for v in worksheet.row(0) if v.value!='']
        keys = keys[3:]
        row_data = {}

        for row_number in tqdm(range(3,worksheet.nrows+1), desc="\tAdding actions", ncols=80):
            values = worksheet.row(row_number-1)
            key_intent = str(values[1].value.strip()) if values[1].value!='' else ''
            decription = str(values[3].value.strip()) if values[3].value!='' else ''
            primary_action = str(values[4].value.strip()) if values[4].value!='' else ''
            supporting_action = str(values[5].value.strip()) if values[5].value!='' else ''
            row_data[key_intent] = {}
            row_data[key_intent]['description'] = decription+"."
            row_data[key_intent]['primary_action'] = primary_action+"."
            row_data[key_intent]['supporting_action'] = supporting_action+"."

        with open('intent_mapping.json','w') as f1:
            json.dump(row_data,f1,indent = 4)

        intent_dict = row_data
        return intent_dict


    def removeEmptyRowSColumns(self,df_search):
        df_search = df_search.dropna(axis='columns', how='all')
        df_search = df_search.dropna(axis='rows', how='all')
        return df_search

    def processDataframeToDict (self,df):
        df.columns = df.iloc[[0]].values.tolist()[0]
        df = df.loc[1:, :]
        df = df.to_dict('index')
        return df

    def columnSelect(self,df,column_name,count):
        if column_name and count:
            column_no = df.columns.get_loc(column_name)
            field_list = ['Unnamed: '+str(i) for i in range(column_no+1,column_no+count)]
            field_list.insert(0,column_name)
        else : field_list = []
        return field_list

    def getAllAccounts(self,xls_file):
        df_all_accounts = xls_file.parse("All Accounts",index_col=None)
        df_all_accounts = df_all_accounts.fillna('')
        df_all_accounts = self.removeEmptyRowSColumns(df_all_accounts)
        df_all_accounts = df_all_accounts[df_all_accounts['Unnamed: 2'] != '-']
        df_all_accounts['Unnamed: 2'].replace('', np.nan, inplace=True)
        df_all_accounts['Intent Accounts'].replace('', np.nan, inplace=True)
        df_all_accounts.dropna(subset=['Unnamed: 2','Intent Accounts'], inplace=True)
        df_all_accounts["index"]=range(0,len(df_all_accounts))
        df_all_accounts = df_all_accounts.set_index('index')
        df_all_accounts = df_all_accounts[["Intent Accounts","Unnamed: 1","Unnamed: 2","Unnamed: 3","Unnamed: 6","Unnamed: 5"]]
        # # checks duplicate Account
        # ids = df_all_accounts['Cleaned Account Name']
        # df_all_accounts[ids.isin(ids[ids.duplicated()])]
        All_Accounts = self.processDataframeToDict(df_all_accounts)
        return All_Accounts

    def get_week_list(self, start_date, last_date):
        try:
            week_list = []
            initial_date = start_date
            for i in range(1,5):
                end_date = initial_date + timedelta(days=6)
                period_str = datetime.strftime(initial_date,"%d-%b-%Y") + " to " + datetime.strftime(end_date,"%d-%b-%Y")
                week_list.append(period_str)
                initial_date += timedelta(days=7)
            if datetime.strptime(week_list[-1].split(' to ')[-1],"%d-%b-%Y") == last_date:
                print "week_list retrieved successfully..!!"
        except Exception as e:
            print "Error in get_week_list:\n", traceback.format_exc(),e
        return week_list

    def main(self,file_path):
        file_name = file_path.split("/")[-1]
        xls_file = pd.ExcelFile(file_path)
        df = xls_file.parse("Intent Report")
        df = xls_file.parse("Intent Report", skiprows=1)
        df = df.rename(columns=lambda x: x.strip())
        column_name_list = list(df.columns)
        week_list = []
        for col in column_name_list:
            date_str = re.search(self.re_pattern,str(col).strip())
            if date_str:
                weekly_field = str(col).strip()
                break
        if date_str:
            # delimiter = date_str.group(15)
            start_day = str(date_str.group(2))
            start_month = str(date_str.group(3))
            end_day = str((date_str.group(18)))
            end_month = str((date_str.group(19)))
            year_match = re.match(r".*?(?P<year>\d{4})\.xlsx?$", file_name)
            if year_match:
                end_date_year = year_match.groupdict()["year"]
            else:
                print "Assuming current year for end date.."
                end_date_year = datetime.today().year
            end_date = datetime.strptime(end_day+"-"+end_month+"-"+str(end_date_year), "%d-%b-%Y")
            start_date_year = (end_date - timedelta(days=28)).year
            start_date = datetime.strptime(start_day+"-"+start_month+"-"+str(start_date_year), "%d-%b-%Y")

            week_list = self.get_week_list(start_date,end_date)
        common_key = ["Account Name", "Domain", "Account ID", "Account RTM", "Region Owner", "HQ Country", "HQ Region", "Project ID", "Intent Category", "Intent Topic",'Category', 'Website Intent Locations (city,  state,  country)','B2B Intent Locations (city,  state,  country)']
        # ***************************        ***************************
        try:
            if week_list:
                start_date = week_list[0].split('to')[0].strip()
                end_date = week_list[-1].split('to')[-1].strip()
            else: start_date,end_date="",""

            df = df.fillna('')
            df = self.removeEmptyRowSColumns(df)
            update_weekly_field = self.columnSelect(df,weekly_field,4)
            for i,each in enumerate(update_weekly_field): df.iloc[0, df.columns.get_loc(each)] = week_list[i]

            # Website_field = self.columnSelect(df,'Website Intent',5)
            Website_field = self.columnSelect(df,'Website Intent',6)
            del Website_field[-2]
            df_Website = df[Website_field]

            df_Website.is_copy = False
            # for i,each in enumerate([x for x in reversed(Website_field)][0:4]):df_Website.iloc[0, df_Website.columns.get_loc(each)] = week_list[i]
            for i,each in enumerate([x for x in Website_field][0:4]):df_Website.iloc[0, df_Website.columns.get_loc(each)] = week_list[i]
            Website = self.processDataframeToDict(df_Website)

            # B2B_field = self.columnSelect(df,'B2B Intent',5)
            B2B_field = self.columnSelect(df,'B2B Intent',6)
            del B2B_field[-2]
            df_B2B = df[B2B_field]
            df_B2B.is_copy = False
            # for i,each in enumerate([x for x in reversed(B2B_field)][0:4]):df_B2B.iloc[0, df_B2B.columns.get_loc(each)] = week_list[i]
            for i,each in enumerate([x for x in B2B_field][0:4]):df_B2B.iloc[0, df_B2B.columns.get_loc(each)] = week_list[i]
            B2B = self.processDataframeToDict(df_B2B)

            df.columns = df.iloc[[0]].values.tolist()[0]
            df_main = df[common_key+week_list]
            df_main = df_main.loc[1:, :]

            update_key = {
                'Intent Category':'Intent_Category',
                'Intent Topic':'Intent_Topic',
                'Category':'Final_Category',
                'Account Name':'Account_Name',
                'Account ID':'ID',
                'Project ID': 'Project_ID',
                'B2B Intent Locations (city,  state,  country)': 'B2B_Intent_Locations',
                'Website Intent Locations (city,  state,  country)': 'Website_Intent_Locations'
                }
            df_main = df_main.rename(columns=update_key)

            df_Weekly = df_main[week_list]
            Weekly = df_Weekly.to_dict('index')

            df_Main = df_main[[update_key.get(each,each) for each in common_key]]
            Main = df_Main.to_dict('index')
            intent_dict = self.getIntentMappingDict(file_path)
            # All_Accounts = self.getAllAccounts(xls_file)
            for key,values in tqdm(Main.items(), desc="\tSaving intents", ncols=80):
                temp = values
                # all_accounts_temp = [v for k,v in All_Accounts.items() if v.get('Cleaned Account Name','').lower() == values.get('Account_Name','').lower()]
                # if all_accounts_temp :
                #     temp['Status'] = all_accounts_temp[0].get('Status','')
                #     temp['Intent'] = all_accounts_temp[0].get('Intent','')
                #     temp['ID'] = all_accounts_temp[0].get('ID','')
                # else : temp['Status'],temp['Intent'],temp['ID']='','',''
                temp['B2B Intent'] = B2B[key]
                temp['Website Intent'] = Website[key]
                temp['Weekly_Status'] = Weekly[key]
                temp['Response'] = intent_dict.get(values['Final_Category'].strip(),{})
                temp['start_date'] = start_date
                temp['end_date'] = end_date
                temp['file_name'] = file_name
                for each_category in values.get('Intent_Category','').split(','):
                    temp['Intent_Category'] = each_category
                    if '_id' in temp: del temp['_id']
                    self.collection.insert_one(temp)
                temp = {}
        except Exception as e:
            print  "Error", traceback.format_exc(),e
        print "Done"
        return ""


if __name__ == '__main__':
    BlendedIntent().main()
