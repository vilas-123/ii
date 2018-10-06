import xlrd
import traceback
from pymongo import MongoClient

class FirmographicsSync(object):

    def __init__(self):
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.sfdc_firmographics_collection = self.sfdc_database["Firmographics"]
    
    def main(self):
        file_path = './ASMI_Internal/Firmographics, Domain, Intent/DA_Account Firmographics_4000.xlsx'
        book = xlrd.open_workbook(file_path)
        worksheet = book.sheet_by_name('Accounts available in SFDC')
        key_list = [key.value for key in worksheet.row(0)]
        record_list = [[cell.value for cell in worksheet.row(j)] for j in range(1, worksheet.nrows)]
        for each in record_list:
            data_dict = {}
            for key, value in zip(key_list, each):
                if key == 'S.No':
                    data_dict['Serial No'] = value if value else None
                elif value == 0:
                    data_dict[key.strip()] = 0
                else:
                    data_dict[key.strip()] = value if value else None
            self.sfdc_firmographics_collection.insert_one(data_dict)


if __name__ == '__main__':
    obj = FirmographicsSync()
    obj.main()