import re
import os
import json
import traceback
import xlsxwriter

def get_excel_file(company_dict, results=[]):
    excel_link = ""
    excel_path = "web/docs/contacts"
    if not os.path.exists(excel_path): os.makedirs(excel_path)
    try:
        account_name = company_dict["SFAccounts_Name"]
        account_id = company_dict["SFAccounts_Id"]
        excel_path = excel_path + '/{name}_{id}.xlsx'.format(name=account_name,id=account_id)
        excel_link = excel_path if os.path.exists(excel_path) else ""

        if not excel_link and results:
            print "\tGenerating excel.."
            workbook = xlsxwriter.Workbook(excel_path)
            worksheet = workbook.add_worksheet()
            ordered_keys = ["Name","Email","Title","Description"]
            heading_format = workbook.add_format({
                'bold': 1,
                'border': 1,
                'align': 'center',
                'valign': 'vcenter',
                'bg_color': '#0080FF',
                'font_color': '#FFFFFF'
                })
            for index,heading in enumerate(ordered_keys):
                alpha = str(chr(65+index))
                worksheet.merge_range(alpha+"1:"+alpha+"2", heading.replace("_"," ").title(), heading_format)
            excel_data = getExcelRows(results,ordered_keys)
            for row_num, each_row in enumerate(excel_data):
                worksheet.write_row(row_num+2,0,each_row)
            columnn_width = [20,35,40,50]
            for col_num,col_width in enumerate(columnn_width):
                worksheet.set_column(col_num, col_num, col_width)
            workbook.close()
        if excel_link:
            excel_link = "../../" + excel_link.lstrip("web")
    except Exception as e:
        print "Error in write_horizontal_results:\n",traceback.format_exc(),e
    return excel_link

def getExcelRows(data, ordered_keys):
    final_data = []
    try:
        for document in data:
            row_data = map(lambda x:",".join(document.get(x,"")) if isinstance(document.get(x,""),list) else document.get(x,""),ordered_keys)
            final_data.append(row_data)
    except Exception as e:
        print "Error in getExcelRows:\n",traceback.format_exc(),e
    return final_data

if __name__ == '__main__':
    res = json.load(open("hor_test.json"))
    xlsx_name = write_horizontal_results( res)
    print "xlsx_name-->", xlsx_name
