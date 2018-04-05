import re
import os
import json
import traceback
import xlsxwriter

def write_horizontal_results(results=[]):
    excel_link = ""
    excel_path = "web/docs/horizontal_results"
    if not os.path.exists(excel_path): os.makedirs(excel_path)
    excel_path = excel_path + '/bot_generated_results.xlsx'
    workbook = xlsxwriter.Workbook(excel_path)
    worksheet = workbook.add_worksheet()
    try:
        if results:
            ordered_keys = ["account_name","sfdc_name","customer_names","sales_group_name","quest_sfdc_names","industry","hq_region","account_rtm","icp_products","global_footprint","client_sites","ict_spent","revenue_dist"]
            subordered_keys = ["Media","Network Services","MSS","Data Center Services","UCC","Mobility & IoT","Total Revenue"]
            heading_format = workbook.add_format({
                'bold': 1,
                'border': 1,
                'align': 'center',
                'valign': 'vcenter',
                'bg_color': '#0080FF',
                'font_color': '#FFFFFF'
                })
            subhead_format = workbook.add_format({
                'border': 1,
                'align': 'center',
                'valign': 'vcenter',
                'bg_color': '#00FFFF',
                'font_color': '#000000'
                })
            for index,heading in enumerate(ordered_keys):
                alpha = str(chr(65+index))
                if heading == "revenue_dist":
                    nextalpha = str(chr(65+index+len(subordered_keys)-1))
                    worksheet.merge_range(alpha+"1:"+nextalpha+"1", heading.replace("_"," ").title(), heading_format)
                    for subindex,subkey in enumerate(subordered_keys):
                        worksheet.write(str(chr(65+index+subindex))+"2",subkey.replace("_"," ").title(),subhead_format)
                else:
                    worksheet.merge_range(alpha+"1:"+alpha+"2", heading.replace("_"," ").title(), heading_format)

            excel_data = getExcelRows(results,ordered_keys,subordered_keys)
            for row_num, each_row in enumerate(excel_data):
                worksheet.write_row(row_num+2,0,each_row)
            workbook.close()
            excel_link = "bot_generated_results.xlsx"
    except Exception as e:
        print "Error in write_horizontal_results:\n",traceback.format_exc(),e
    return excel_link

def getExcelRows(data, ordered_keys,subordered_keys):
    final_data = []
    try:
        if "revenue_dist" in ordered_keys: ordered_keys.remove("revenue_dist")
        for document in data:
            row_data = map(lambda x:",".join(document.get(x,"")) if isinstance(document.get(x,""),list) else document.get(x,""),ordered_keys)
            revenue_row = map(lambda x:document.get("revenue_dist",{}).get(x,""),subordered_keys)
            row_data.extend(revenue_row)
            final_data.append(row_data)
    except Exception as e:
        print "Error in getExcelRows:\n",traceback.format_exc(),e
    return final_data

if __name__ == '__main__':
    res = json.load(open("hor_test.json"))
    xlsx_name = write_horizontal_results( res)
    print "xlsx_name-->", xlsx_name
