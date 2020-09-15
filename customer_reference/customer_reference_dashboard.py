import os
import json
import time
import shutil
import pandas as pd
from copy import deepcopy
from itertools import islice
from datetime import datetime
from pymongo import MongoClient
from common.logger import Logger
from gearman import GearmanWorker
from collections import OrderedDict
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CustRefDashboard():

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.cust_ref_collection = mongo_conn["tata_sfdc_data"]["customer_references_dashboard"]
        self.directory = "./web/docs/customer_reference_dashboard/"
        with open("customer_reference/filter_data.json") as f:
            self.filter_data = json.load(f)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("customer_reference_dashboard", self.main)

    def update_filter_values(self, match_condition):
        filters_dict = OrderedDict({})
        try:
            filter_keys = sum(map(lambda x:x["filter_keys"], self.filter_data["filter_section"]),[])
            for each_key in filter_keys:
                filters_dict[each_key] = sorted(filter(None,self.cust_ref_collection.distinct(each_key, self.filter_keys(each_key, match_condition))))
        except Exception as e:
            self.logger.error("Error in update_contact_filters: {}".format(e), exc_info=True)
        return filters_dict

    def filter_keys(self, key_name, filters_inputs):
        return dict(filter(lambda x:x[0] != key_name, filters_inputs.items()))

    def handle_filters(self, json_data, default_yes_no_filters):
        input_filters = dict(default_yes_no_filters, **json_data.get("filters",{}))
        input_filters = dict(filter(lambda x:x[1], input_filters.items()))
        multiselect_filters = dict(filter(lambda x:x[0] not in default_yes_no_filters.keys(), input_filters.items()))
        self.logger.info("Multi select: {}".format(multiselect_filters))
        return input_filters, multiselect_filters

    def modify_selected_filters(self, default_yes_no_filters, input_filters):
        selected_filters = dict(default_yes_no_filters, **input_filters)
        valid_keys = sum(map(lambda x:x["filter_keys"], self.filter_data["filter_section"]),[]) + default_yes_no_filters.keys()
        selected_filters = OrderedDict(map(lambda x:(x,selected_filters[x]), filter(lambda k:k in selected_filters, valid_keys)))
        return selected_filters

    def process_ref_list(self, data, export=False):
        data = sorted(data, key=lambda x:(-x.get("Financial Year",0), x.get("Customer Name","")))
        ordered_columns = ["Customer Name","Description","Assets","Region","Product/Solution","Industry","Top 1100","Case Study Website Links","Case Study Chase Links","Account Manager","Service Manager","Country"]
        if export:
            data = map(lambda x: OrderedDict(sorted(x.items(), key=lambda x: ordered_columns.index(x[0]) if x[0] in ordered_columns else len(ordered_columns))), data)
        else:
            data = map(lambda x:OrderedDict(map(lambda k:(k, x[k]),ordered_columns)), data)
        return data

    def export_excel(self, json_data, data):
        excel_path = ""
        sheet_name = "Customer References"
        try:
            self.logger.info("Generating excel..")
            email = json_data["email"]
            timestamp = datetime.now().strftime("%s")
            directory_path = self.directory + email

            sep = "\n"
            columns_to_join = ["Case Study Website Links","Case Study Chase Links","Frequency of participation"]
            data = self.join_list_fields(data, columns_to_join, sep)

            if data:
                df = pd.DataFrame(data)
                df = df.fillna('')
                if not os.path.exists(directory_path):
                    os.makedirs(directory_path)

                path_to_save = os.path.join(directory_path, timestamp + ".xlsx")
                clean_name_path = os.path.join(directory_path, sheet_name + ".xlsx")

                writer_obj = pd.ExcelWriter(path_to_save, engine='xlsxwriter')
                df.to_excel(writer_obj, index=False, sheet_name=sheet_name)
                writer_obj.save()

                shutil.copy(path_to_save, clean_name_path)
                excel_path = "../../" + clean_name_path.lstrip("./web")
                self.logger.info("Excel File genrated Succesfully")
        except Exception as e:
            self.logger.error("Error in export_excel: {}".format(e), exc_info=True)
        return excel_path

    def sampling(self, data_list, limit, offset):
        offset = offset * limit
        return list(islice(islice(data_list, offset, None), limit))

    def get_match_query(self, input_filters, multiselect_filters):
        multiselect_query = {k:{"$in":v} for k,v in multiselect_filters.items()}
        match_condition = deepcopy(input_filters)
        match_condition.update(multiselect_query)
        return match_condition
    
    def get_counts(self, data_list):
        count_data = []
        try:
            all_assets = list(map(lambda x: x["Assets"], data_list))
            total_assets = len(all_assets)
            unique_assets = len(set(all_assets))
            unique_customers = len(set(map(lambda x: x["Customer Name"], data_list)))
            count_data = [
                {"heading":"Total No. of Customer Reference Assets", "value": total_assets},
                {"heading":"Total No. of Unique Customer Reference Assets", "value": unique_assets},
                {"heading":"Total No. of Unique Customers", "value": unique_customers},
            ]
        except Exception as e:
            self.logger.error("Error in get_counts: {}".format(e), exc_info=True)
        return count_data

    def join_list_fields(self, data_list, columns_to_join, sep):
        for each in data_list:
            for col in columns_to_join:
                each[col] = sep.join(sorted(each[col]))
        return data_list
    
    def main(self, gjob, gdata):
        start_time = time.time()
        self.logger.info("Call received..!!")
        json_data = json.loads(gdata.data)
        data_to_send = {
            "customer_reference_dashboard":{},
            "sId": json_data["uId"]
            }
        print(json.dumps(json_data, indent=4))
        try:
            cust_ref_data = {}
            #default_yes_no_filters = self.filter_data["default_yes_no_filters"]
            default_yes_no_filters = {}
            input_filters, multiselect_filters = self.handle_filters(json_data, default_yes_no_filters)
            match_condition = self.get_match_query(input_filters, multiselect_filters)
            ref_list = list(self.cust_ref_collection.aggregate([
                {"$match": match_condition},
                {"$project":{"_id":0}}
                ], allowDiskUse=True))
            
            sep = ", "
            columns_to_join = ['Product/Solution','SFDC_Product']
            ref_list = self.join_list_fields(ref_list, columns_to_join, sep)

            cust_ref_data["filters"] = self.update_filter_values(match_condition)
            cust_ref_data["selected_filters"] = self.modify_selected_filters(default_yes_no_filters, input_filters)
            cust_ref_data["filter_section"] = self.filter_data["filter_section"]

            view_limit = 10
            offset = json_data.get("offset",0)
            modified_list = self.process_ref_list(self.sampling(ref_list, view_limit, offset))
            cust_ref_data["table_view"] = {
                "ref_list": modified_list,
                "total_count": len(ref_list),
                "limit": view_limit,
                "top_columns": modified_list[0].keys()[:6] if modified_list else []
                }
            cust_ref_data["counts"] = self.get_counts(ref_list)

            if json_data.get("export", False):
                ref_list = self.process_ref_list(ref_list, True)
                cust_ref_data["excel_path"] = self.export_excel(json_data, ref_list)

            data_to_send["customer_reference_dashboard"] = cust_ref_data 
        except Exception as e:
            self.logger.error("Error in main: {}".format(e), exc_info=True)
        socketIO.emit("cust_ref_dashboard", data_to_send)
        self.logger.info("Data send to ui")
        self.logger.info("Total Time: " + str(time.time() - start_time) + " seconds")
        print "----"*30
        return json.dumps({})

if __name__=="__main__":
    obj = CustRefDashboard()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
