import xlrd
import re
import json
from helper.cleaner import Cleaner
import sys
reload(sys)
sys.setdefaultencoding('utf-8')

class XLtoJSON(object):
    
    def __init__(self, ):
        self.cleaner_obj = Cleaner()
    
    def modifyHeader(self, headers):
        final_header = []
        for header_name in headers:
            header_name = re.sub('[^A-Za-z#0-9]+', ' ', header_name.lower())
            header_name = re.sub(' +', ' ', header_name.strip())
            header_name = re.sub(' ', '_', header_name)
            final_header.append(header_name)
        return final_header

    
    def createJSON(self):
        book = xlrd.open_workbook("./common/Rev_File_Sample.xlsx")
        companies_list = []
        
        for sheet in book.sheets():
            import pdb
            # pdb.set_trace()
            sheet_name = sheet.name.lower()
            headers = self.modifyHeader(sheet.row_values(0))
            # print headers, len(headers)
            
            for row_num in range(1, sheet.nrows):
                row = sheet.row_values(row_num)
                companies_dict = {}

                for header, header_val in zip(headers, row):
                    if header in ["account_name"]:
                        header_val = self.cleaner_obj.synonymsMatch(str(header_val), True)
                    companies_dict[header] = header_val
                    
                companies_list.append(companies_dict)
                # print json.dumps(companies_list, indent = 4)
                # raw_input("==")

        with open("companies_list.json", "w") as f:
            f.write(json.dumps(companies_list, indent = 4))
        
                
                
if __name__ == '__main__':
    
    XLtoJSON().createJSON()
    