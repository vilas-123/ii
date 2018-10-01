import re
import time
import json
import xlrd
import openpyxl
import traceback
from pymongo import MongoClient

class ChaseSync(object):

    def __init__(self):
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.sfdc_chase_collection = self.sfdc_database["ChaseContent"]
        
    def saveDatainMongo(self, row_dict):
        self.sfdc_chase_collection.insert_one(row_dict)
        
    def readWorkbooks(self):
        file_name = './ASMI_Internal/Chase Content Mapping/Top 5 assets per stage for each product-updated.xlsx'
        workbook = xlrd.open_workbook(file_name)
        worksheet = workbook.sheet_by_name('Sheet1')
        wb = openpyxl.load_workbook(file_name)
        ws = wb['Sheet1']
        return workbook, worksheet, wb, ws
    
    def getData(self,workbook, worksheet, wb, ws):
        data = []
        re_pattern = '(?:(?:http?s?|ftp|file):\/\/)?[\w/\-?=%.]+\.[\w/\-?=%.]+'
        
        keys = [v.value for v in worksheet.row(0) if v.value!='']
        keys = keys[3:]
        
        for row_number in range(3,worksheet.nrows+1):
            row_data = {}
            values = worksheet.row(row_number-1)
            row_data['portfolio'] = values[0].value if values[0].value!='' else ''
            row_data['product'] = values[1].value if values[1].value!='' else ''
            row_data['sfdc_product'] = values[2].value if values[2].value!='' else ''
            row_data['spot_url'] = {}
            spot_url_text = ''
            spot_url_link = ''
            spot_url_text = ws.cell(row=row_number, column=29).value.encode('ascii', 'ignore').decode('ascii') if  ws.cell(row=row_number, column=29).value else ''
            if spot_url_text!='':
        
                match = re.search(re_pattern,spot_url_text)
                if match:
                    spot_url_link = match.group()
                else:
                    try:
                        spot_url_link = ws.cell(row=row_number, column=col).hyperlink.target
                    except Exception:
                        spot_url_link  = ''
        
                if str(spot_url_link) == (spot_url_text):spot_url_text = ''
        
            if  spot_url_link!='' or spot_url_text!='':
                row_data['spot_url']['link'] = spot_url_link
                row_data['spot_url']['title'] =  spot_url_text
        
            for key in keys:
                start,end =0,0
                if key=='Identified': start,end = 4,9
                if key=='Qualified':start,end = 9,14
                if key =='Proposal Sent':start,end = 14,19
                if key=='Shortlisted': start,end =  19,24
                if key == 'Verbal Agreement': start,end = 24,29
                count = 0
                row_data[key]=[]
                for col in range(start,end):
                    link_data = {}
                    asset_val_link = ''
                    asset_val_title = ''
                    count = count+1
                    asset = 'asset'+ str(count)
                    asset_val_title = ws.cell(row=row_number, column=col).value.encode('ascii', 'ignore').decode('ascii') if  ws.cell(row=row_number, column=col).value else ''
                    if asset_val_title!='':
                        match = re.search(re_pattern,asset_val_title)
                        if match:
                            asset_val_link = match.group()
                        else:
                            try:
                                asset_val_link = ws.cell(row=row_number, column=col).hyperlink.target
                            except Exception:
                                asset_val_link  = ''
                        if str((asset_val_link)) == str(asset_val_title):asset_val_title = ''
                    if asset_val_title!='' or asset_val_link!='':
                        link_data['link'] = asset_val_link
                        link_data['title'] = asset_val_title
                        row_data[key].append(link_data)
            data.append(row_data)
        return data

    def main(self):
        workbook, worksheet, wb, ws = self.readWorkbooks()
        data = self.getData(workbook, worksheet, wb, ws)
        map(lambda d: self.saveDatainMongo(d),data)


if __name__ == '__main__':
    obj = ChaseSync()
    obj.main()
