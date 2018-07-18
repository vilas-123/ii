import json
import gearman
import traceback
import os
from pymongo import MongoClient
import pandas as pd

class TaskForceExcelDump():
    def __init__(self):
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.taskforce_collection = self.client["tata_company_data"]["tata_taskforce"]
        self.excel_dir_list = ['OneDrive_1_4-16-2018']
    
    def columnToList(self,df_column):
        data_list = []
        data_list = df_column.tolist()
        data_list = set(data_list)
        data_list = list(data_list)           
        return data_list

    def cleanData(self,data):
        data = data.encode('utf-8').strip()
        return data
    
    def structerdData(self,df):
        final_dict = {'industry':'','region':''}
        if not df.empty:
            try:
                if 'industry' in df.columns.tolist() : final_dict['industry'] = self.cleanData(df["industry"][1]).lower()
                if 'region' in df.columns.tolist() : final_dict['region'] = self.cleanData(df["region"][1]).lower()
                if 'key_observation' in df.columns.tolist() : final_dict['key_observation'] = self.cleanData(df["key_observation"][1])
                if 'buying_behaviour' in df.columns.tolist() : final_dict['buying_behaviour'] = self.cleanData(df["buying_behaviour"][1])
                if 'key_decision_makers_attending_events' in df.columns.tolist() : final_dict['key_decision_makers_attending_events'] = self.cleanData(df["key_decision_makers_attending_events"][1])
                if 'macro_view_of_business' in df.columns.tolist() : final_dict['macro_view_of_business'] = self.cleanData(df["macro_view_of_business"][1])
                
                key_list = [key for key in ['key_trends_in_'+final_dict['region'].strip().lower(),'priority_of_products_(lobs)'] if key in df.columns.tolist()]
                sub_key_list = [key for key in ['consequences','challenges','tcl_offerings','conversation_pointers'] if key in df.columns.tolist()]
                selected_df_list = [key for key in ['customer_segment','evolving_needs'] if key in df.columns.tolist()]
                selected_df_list.extend(key_list)
                selected_df_list.extend(sub_key_list)
                selected_df = df[selected_df_list]
                
                customer_segment = []
                if 'customer_segment' in  selected_df_list :
                    customer_segment = self.columnToList(df['customer_segment'])
                    customer_segment.remove('Customer Segment')
                    customer_segment_list = []
                    
                for each in customer_segment:
                    data_dict = {'customer_segment':self.cleanData(each)}
                    selected_rows = selected_df.loc[df['customer_segment'] == each]                    
                    for key in key_list: data_dict[key] = self.cleanData(selected_rows.iloc[0][key])
                    
                    if 'evolving_needs' in  selected_df_list :
                        evolving_df_list = sub_key_list[:]
                        evolving_df_list.append('evolving_needs')
                        evolving_selected_df = selected_rows[evolving_df_list]                    
                        evolving_needs = self.columnToList(evolving_selected_df['evolving_needs'])
                        evolving_needs_list = []
                        for needs in evolving_needs:
                            evolving_dict = {'evolving_need': self.cleanData(needs)}                           
                            needs_selected_rows = evolving_selected_df.loc[selected_rows['evolving_needs'] == needs]
                            # if each.strip() == 'Retailers' and needs.strip()=='Digital Retailing Models': import pdb;pdb.set_trace()                           
                            if 'consequences' in sub_key_list:
                                conseq_selected_df = needs_selected_rows[sub_key_list[:]]
                                consequences = self.columnToList(conseq_selected_df['consequences'])
                                consequences_list = []
                                for conseq in consequences:
                                    conseq_dict = {'consequence': self.cleanData(conseq)}
                                    conseq_selected_rows = conseq_selected_df.loc[needs_selected_rows['consequences'] == conseq]
                                    if 'challenges' in sub_key_list:
                                        chall_selected_df = conseq_selected_rows[sub_key_list[1:]]
                                        challenges = self.columnToList(chall_selected_df['challenges'])
                                        challenges_list = []
                                        for chall in challenges:
                                            chall_dict = {'challenge': self.cleanData(chall)}
                                            chall_selected_rows = chall_selected_df.loc[conseq_selected_rows['challenges'] == chall]
                                            chall_dict = {'challenge': self.cleanData(chall)}
                                            for sub_key in [sub_key for sub_key in sub_key_list if sub_key in ['tcl_offerings','conversation_pointers']] :
                                                chall_dict[sub_key] = self.cleanData(chall_selected_rows.iloc[0][sub_key])
                                            challenges_list.append(chall_dict)
                                        conseq_dict['challenges'] = challenges_list
                                    consequences_list.append(conseq_dict)
                                evolving_dict['consequences'] = consequences_list     
                            evolving_needs_list.append(evolving_dict)                        
                        data_dict['evolving_needs'] = evolving_needs_list                   
                    customer_segment_list.append(data_dict)                                
                final_dict['customer_segments']=customer_segment_list
                
            except Exception as e:
                print traceback.format_exc()
        return final_dict

    def flattenData(self,df):
        list_of_dict = []
        if not df.empty:
            list_of_dict = df.T.to_dict().values()
            label_dict = list_of_dict[0]
            del list_of_dict[0]
        return list_of_dict
    
    def main(self,):        
        try:
            count = 0
            for directory in ['taskforce/'+directory for directory in self.excel_dir_list]:
                files_list = os.listdir(directory)
                for each_file in [ each for each in files_list if each.endswith('.xlsx')] :
                    document={}
                    xls_file = pd.ExcelFile(directory+'/'+each_file)
                    sheet_list = xls_file.sheet_names
                    df = xls_file.parse(str(sheet_list[0]))                                        
                    df = df.drop(df.columns[[0]], axis=1)
                    df = df.reset_index(drop=True)
                    df.columns = [each.encode('utf-8').strip().lower().replace(' ','_') for each in df.iloc[0]]
                    for column in df.columns:
                        df[[str(column)]] = df[[str(column)]].fillna(method='ffill')                    
                    
                    document = self.structerdData(df) # --------- "final_dict" Structered Data                  
                    if document and document.get('region','') and document.get('industry',''):
                        # self.taskforce_collection.insert_one(document)
                        query = {'$and':[{"region": document.get('region')},{"industry": document.get('industry')}]}
                        self.taskforce_collection.update(query, document, upsert=True)
                        print document.get('region','') ,'---------', document.get('industry','')
                        count += 1
                    # document_list = self.flattenData(df) #---------- "list_of_dict" Flatten data                                  
            print 'Total No of Document inerted = ', count  
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == '__main__':
    TaskForceExcelDump().main()
