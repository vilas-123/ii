import json
import xlrd
from pymongo import MongoClient


class InstallBaseSync(object):

    def __init__(self):
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.sfdc_install_base_collection = self.sfdc_database["PivotalInstallBase"]


    def saveDatainMongo(self, row_dict):
        self.sfdc_install_base_collection.insert_one(row_dict)


    def dumpTempCollections(self, collection, row_dict):
        if collection == "temp_ptal_sfdc":
            del row_dict["S.No"]
        self.sfdc_database[collection].insert_one(row_dict)


    def readWorkbooks(self, sheet):
        path = "ASMI_Internal/Pivotal Install Base/"
        wb = xlrd.open_workbook(path + sheet)
        sh = wb.sheet_by_index(0)
        headers = sh.row_values(0)
        pivotal_data = []
        for rownum in range(1, sh.nrows):
            pivotal_dict1 = {}
            row_values = sh.row_values(rownum)
            for colnum in range(0,sh.ncols):
                pivotal_dict1[headers[colnum]] = row_values[colnum]
            pivotal_data.append(pivotal_dict1)
        return pivotal_data


    def getData(self,):
        temp_collection_dict = {
            "temp_ptal_sfdc" : "Pivotal - 3078 Accounts PTAL ID SFDC Mapping.XLSX",
            "temp_install_view" : "Pivotal - Tata 3000 InstallView.xlsx",
            "temp_product_code" : "Pivotal Product Code and GlobalData ICT Spend mapping (2).xlsx"
        }
        for collection , sheet in temp_collection_dict.items():
            data = self.readWorkbooks(sheet)
            if data:
                map(lambda d: self.dumpTempCollections(collection,d),data)


    def getPivotalIds(self):
        pivotal_id = []
        pivotal_id += self.sfdc_database["temp_ptal_sfdc"].distinct("PTAL ID")
        pivotal_id += self.sfdc_database["temp_install_view"].distinct("pivotal_id")
        return list(set(pivotal_id))


    def getProductLob(self, pivotal_product_id):
        prod_lob = ""
        asmi_statement = []
        if pivotal_product_id:
            records = self.sfdc_database["temp_product_code"].find({"pivotal-product-id": int(pivotal_product_id)})
            for record in records:
                prod_lob = record["Mapping with TCL's LOB's"]
                keys = ["ASMI Statement 1", "ASMI Statement 2", "ASMI Statement 3","ASMI Statement 4"]
                for key in keys:
                    if key in record and record[key]:
                        asmi_statement.append(record[key])
        return prod_lob, asmi_statement


    def mergeTempCollections(self, ptal_id):
        records = self.sfdc_database["temp_ptal_sfdc"].find({"PTAL ID": ptal_id})
        temp_sfdc_name = []
        if records:
            for record in records:
                temp_sfdc_name.append(record["SFDC Names"])
        install_records = self.sfdc_database["temp_install_view"].find({"pivotal_id": ptal_id})
        temp_data = []
        if install_records:
            for record in install_records:
                del record["_id"]
                record["sfdc_names"] = temp_sfdc_name
                prod_lob, asmi_statements = self.getProductLob(record["product_id"])
                record["product_lob"] = prod_lob
                record["asmi_statements"] = asmi_statements
                temp_data.append(record)
        if temp_data:
            map(lambda d: self.saveDatainMongo(d),temp_data)


    def deleteTempCollections(self):
        self.sfdc_database["temp_ptal_sfdc"].drop()
        self.sfdc_database["temp_install_view"].drop()
        self.sfdc_database["temp_product_code"].drop()


    def main(self):
        self.getData()
        ptal_id = self.getPivotalIds()
        map(lambda d: self.mergeTempCollections(d),ptal_id)
        self.deleteTempCollections()
        print "done"


if __name__ == '__main__':
    obj = InstallBaseSync()
    obj.main()
