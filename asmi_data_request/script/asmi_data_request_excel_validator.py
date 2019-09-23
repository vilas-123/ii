import json
import gearman
import traceback
import pandas as pd
import multiprocessing
from numpy import array_split
from asmi_data_request.script.asmi_data_request_io import IO_Operation

class DataProcessing(IO_Operation):
    def __init__(self):
        super(DataProcessing,self).__init__()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("asmi_data_request_excel_validator", self.validateReport)
        print "AsmiDataRequestExcelValidator LOADED"

    def objectToExcel(self,instant,diary):
        try:
            file_name = diary["user_id"] + "_" + diary["timestamp"]
            sheet_path = "web/asmi_data_request/input/"+file_name+".xlsx"
            with open(sheet_path,"wb") as wf: wf.write(bytearray(instant["uploaded_sheet_object"]["data"]))
            diary["uploaded_sheet_path"] = sheet_path
        except Exception:
            print traceback.format_exc()

    def excelConversion(self, diary):
        diary["converted_data"] = []
        excel_data = []
        diary["status"] = "Invalid"
        try:
            xls_file = pd.ExcelFile(diary["uploaded_sheet_path"])
            df = xls_file.parse(str(xls_file.sheet_names[0]))
            df = df.fillna(value = "")
            excel_data = df.to_dict(orient = "records")
            mongo_data = []
            headers = ["_".join(h.strip().split()).lower() for h in list(df)]
            if "account_id" in headers:
                all_accounts_ids = []
                excel_data = [{"_".join(k.strip().split()).lower(): v for k, v in d.items() } for d in excel_data]
                account_ids = list(set([d['account_id'] for d in excel_data if d['account_id'] and str(d['account_id']).upper() not in ["NA","-","0",""] ]))
                account_id_chunks = list(map(lambda i: i.tolist(),array_split(account_ids,20)))
                for i, id_chunks in enumerate(account_id_chunks):
                    mongo_data = self.readData({"operation":"getSFAccountsEnrichment","id_chunks": id_chunks})
                    if mongo_data:break
                if mongo_data:
                    for account in excel_data:
                        if account['account_id'] and str(account['account_id']).upper() not in ["NA","-","0",""] and account["account_id"] not in all_accounts_ids:
                            all_accounts_ids.append(account["account_id"])
                            diary["converted_data"].append({
                                "account_id" : account["account_id"],
                                "account_name" : account["account_name"]
                            })
                print json.dumps(all_accounts_ids)
            if diary["converted_data"] : diary["status"] = "Valid"
            diary["error_message"] = ""
        except Exception:
            print traceback.format_exc()

    def validateReport(self,gjob,g_data):
        print "Call Received"
        data = json.loads(g_data.data)
        instant = data['instant']
        diary = data['diary']
        try:
            self.objectToExcel(instant,diary)
            self.excelConversion(diary)
            data_to_store = self.getADRData(instant,diary,operation_name= "get_initial_data")["return_data"]
            data_to_store["operation"] = "setAsmiRequestData"
            data_to_store["collection_name"] = "asmi_user_request_collection"
            data_to_store["request_type"] = "save_initial_status"
            self.storeData(instant,diary,data_to_store)
            self.fmtEmits(instant,diary,"","data_status")
        except Exception:
            print "Error in Validate Report\n",traceback.format_exc()

        return json.dumps({})

if __name__ == "__main__":
    DataProcessing().gm_worker.work()
