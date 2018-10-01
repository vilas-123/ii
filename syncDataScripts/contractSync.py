import xlrd
import pandas as pd
import json
import pdb
from pymongo import MongoClient

class ContractSync(object):
    
    def __init__(self):
        # with open("./web/config.json") as filename :
            # self.config = json.load(filename)
        # if self.config["mongo_security_flag"] :
            # uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)

        self.sfdc_database = self.client.tata_sfdc_data
        
        #Temp collections
        self.temp_telecom_contracts = self.sfdc_database['temp_telecom_contracts']
        self.temp_it_contracts = self.sfdc_database['temp_it_contracts']
        self.temp_iot_development_companies = self.sfdc_database['temp_iot_development_companies']
        
        
        self.sfdc_database_weekly = self.client.tata_sfdc_data_weekly
        # self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        # self.gm_worker.register_task("syncDbCollections",self.run)
    
    def fetchAllAccounts(self):
        accounts = []
        accounts += self.temp_iot_development_companies.distinct("Deploying Organisation")
        accounts += self.temp_it_contracts.distinct("Client name")
        accounts += self.temp_telecom_contracts.distinct("Client Name")
        return list(set(accounts))
    
    def getRecords(self, collection, search_key,account_name):
        temp = []
        records = self.sfdc_database[collection].find({search_key: account_name})
        for record  in records:
            del record["_id"]
            temp.append(record)
        return temp
        
    def getAllContracts(self, account_name):
        temp_dict = { "account_name" : account_name, "iot_deployment": [],
                "it_contracts": [], "telecom_contracts": []}
        temp_dict["iot_deployment"] =  self.getRecords("temp_iot_development_companies", "Deploying Organisation", account_name)
        temp_dict["it_contracts"] =  self.getRecords("temp_it_contracts", "Client name", account_name)
        temp_dict["telecom_contracts"] =  self.getRecords("temp_telecom_contracts", "Client Name", account_name)
        return temp_dict
        
    def insertContractRecord(self, record):
        result = self.sfdc_database["ContractsData"].insert(record)
    
    def convertTelecomContracts(self):
        file_path = './ASMI_Internal/Contracts_IOT_Globaldata/Telecom_contract.xlsx'
        book = xlrd.open_workbook(file_path)
        # book.sheet_names()
        worksheet = book.sheet_by_name('Sheet1')
        key_list = [key.value for key in worksheet.row(0)]
        record_list = [[cell.value for cell in worksheet.row(j)] for j in range(1, worksheet.nrows)]
        datecolumns = ["Announcement Date","End Date"]
        for each in record_list:
            data_dict = {}
            for key, value in zip(key_list, each):
                if key in datecolumns:
                    value = int(value)
                    data_dict[key.strip()] = xlrd.xldate.xldate_as_datetime(value, book.datemode)
                elif value == 0:
                    data_dict[key.strip()] = 0
                else:
                    data_dict[key.strip()] = value if value else None
            self.temp_telecom_contracts.insert_one(data_dict)
    
    def convertITContracts(self):
        file_path = './ASMI_Internal/Contracts_IOT_Globaldata/ITContracts_sample.xls'
        book = xlrd.open_workbook(file_path)
        book.sheet_names()
        worksheet = book.sheet_by_name('Contracts')
        key_list = [key.value for key in worksheet.row(0) if key.value!='']
        record_list = [[cell.value for cell in worksheet.row(j)] for j in range(1, worksheet.nrows)]
        datecolumns = ["Start date","Announcement date","Signing date","End date"]
        convertToStr = ["Client Duns number","Vendor SIC code","Vendor Duns number","Client SIC code","Client NAICS code","Vendor NAICS code"]
        for each in record_list:
            data_dict = {}
            for key, value in zip(key_list, each):
                if value == 'N/A' or value == '':
                    data_dict[key.strip()] = None
                elif value == 0:
                    data_dict[key.strip()] = 0
                elif key in convertToStr and isinstance(value, float):
                    data_dict[key.strip()] = str(int(value)) if value else None
                elif key in datecolumns:
                    value = int(value)
                    data_dict[key.strip()] = xlrd.xldate.xldate_as_datetime(value, book.datemode)
                else:
                    data_dict[key.strip()] = value if value else None
            self.temp_it_contracts.insert_one(data_dict)

    def convertIOTDeploymentCompanies(self):
        file_path = './ASMI_Internal/Contracts_IOT_Globaldata/IOT_Deployment_companies.csv'
        df = pd.read_csv(file_path)
        key_list = df.columns.tolist()
        for i in range(len(df)):
            d = {}
            for key in key_list:
                d[key.replace(":", "")] = df.iloc[i][key]
            self.temp_iot_development_companies.insert_one(d)
    
    def convertExcelToTempCollections(self):
        self.convertITContracts()
        self.convertTelecomContracts()
        self.convertIOTDeploymentCompanies()
        
    def deleteTempCollections(self):
        self.temp_telecom_contracts.drop()
        self.temp_it_contracts.drop()
        self.temp_iot_development_companies.drop()

    def main(self):
        update_collection = []
        self.convertExcelToTempCollections()
        account_list = self.fetchAllAccounts()
        for account in account_list:
            record = self.getAllContracts(account)
            self.insertContractRecord(record)
        print ("done")
        print (len(account_list))
        self.deleteTempCollections()
        
if __name__ == '__main__':
    obj = ContractSync()
    obj.main()