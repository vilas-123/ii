import re
import os
import json
import traceback
from openpyxl import Workbook

book = Workbook()
sheet = book.active

def write_contacts(company_name="bot_generated", contact_list=[]):
    xlsx_name = ""
    excel_path = "web/docs/contacts"
    if not os.path.exists(excel_path): os.makedirs(excel_path)
    rows_list= []
    try:
        if len(contact_list) >= 1:
            headings = sorted(contact_list[0].keys())
            headings = ["name","position", "mobile","email", "phone","address","fax" ]
            rows_list.append(list(map(lambda x: x.title(), headings)))
            for i in contact_list:
                tmp_headings = sorted(i)
                rows_list.append([i[tmp_heading] for tmp_heading in tmp_headings])
            # print rows_list 
            for row in rows_list:
                sheet.append(row)
            
            company_name = company_name.lower()
            company_name = re.sub(r"\W+", "_", company_name)
            xlsx_name = "contacts_" + company_name + ".xlsx"
            book.save(excel_path + "/" +  xlsx_name)
    except:
        print "Error in xl reader"
        print traceback.format_exc()
    return xlsx_name
    
if __name__ == '__main__':
    company_name = "Oracle corporation's"
    contact_list = json.load(open("contact_list.json"))
    xlsx_name = write_contacts(company_name, contact_list)
    print "xlsx_name-->", xlsx_name
