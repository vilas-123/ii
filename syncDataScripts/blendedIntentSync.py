import os
import re
import xlrd
from pymongo import MongoClient
from datetime import datetime
import traceback

client = MongoClient()
db = client.tata_sfdc_data
blended_intent_collection = db['blended_intent']

def readExcel(file_path, from_date, to_date):
    try:

        book = xlrd.open_workbook(file_path)
        worksheet1 = book.sheet_by_name('Summary Data')
        summarydata_key_list = [key.value for key in worksheet1.row(1) if key.value != '']
        summarydata_record_list = [[cell.value for cell in worksheet1.row(j)] for j in range(2, worksheet1.nrows)]
        stringDateToDatetimeObj = lambda s: datetime.strptime(s, '%d-%m-%Y')
        for each in summarydata_record_list:
            del each[0]
            data_dict = {}
            for key, value in zip(summarydata_key_list, each):
                # if key == "1st Locations (city,  state,  country)":
                #     data_dict[key.strip()] = value.split(',') if value else None
                # elif key == "3rd Locations (city,  state,  country)":
                #     data_dict[key.strip()] = value.split('|') if value else None
                # else:
                data_dict[key.strip()] = value if value else None
            data_dict["from_date"] = stringDateToDatetimeObj(from_date)
            data_dict["to_date"] = stringDateToDatetimeObj(to_date)
            blended_intent_collection.insert_one(data_dict)
    except Exception as e:
        print "Exception in readExcel function",traceback.format_exc(),e

if __name__ == '__main__':
    month_mapping = {"Jan":"01","Feb":"02","Mar":"03","Apr":"04","May":"05","Jun":"06","Jul":"07","Aug":"08","Sep":"09","Oct":"10","Nov":"11","Dec":"12"}
    print "!!!! Caution: Blendend Intent Collection will be dropped..!!"
    folder_path = raw_input("Enter foler path: ")
    folder_path = "/home/shashank/Downloads/Blended Intent"

    if blended_intent_collection.find_one():
        blended_intent_collection.delete_many({})

    subfolders = os.listdir(folder_path.strip())
    for month_folder in subfolders:
        print "Month: ", month_folder
        subfolder_path = folder_path.rstrip("/") + "/" + month_folder
        files = [f for f in os.listdir(subfolder_path) if os.path.isfile(os.path.join(subfolder_path, f))]
        for filename in files:
            print "\tFile: ", filename
            match = re.search(r"(?P<from_date>\d+?)(?P<from_month>" + r"|".join(month_mapping.keys()) + r")\s?to\s?(?P<to_date>\d+?)(?P<to_month>" + r"|".join(month_mapping.keys()) + r").+(?P<year>\d{4})", filename)
            if match and match.groupdict():
                match = match.groupdict()
                from_date = match["from_date"] + "-" + month_mapping[match["from_month"]] + "-" + match["year"]
                to_date = match["to_date"] + "-" + month_mapping[match["to_month"]] + "-" + match["year"]
            else:
                from_date = raw_input("\t\tPlease enter the from date in DD-MM-YYYY format: ")
                to_date = raw_input("\t\tPlease entere the to date in DD-MM-YYYY format: ")
            if to_date and from_date:
                readExcel(subfolder_path + "/" + filename, from_date, to_date)
        print "------"*15
