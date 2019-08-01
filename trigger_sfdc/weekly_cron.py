import os
import json
import requests
import traceback
import subprocess
from common.logger import Logger
from export_v2_logs import V2Logs
from trigger_sfdc.check_database_cron import SFDCMongo
from trigger_sfdc.trigger_mailers import MailerTrigger
from trigger_sfdc.track_sfdc_fields import FieldTracker
from tatabot.extractor.add_new_sfdc_companies import AddResolution
from syncDataScripts.gdrive_intent_sync import GoogleDriveIntent

class WeeklyCron(object):

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.logger.info("loading..")
        self.v2_logs_obj = V2Logs()
        self.db_cron_obj = SFDCMongo()
        self.fields_tracker_obj = FieldTracker()
        self.trigger_mailer_obj = MailerTrigger()
        self.resolution_obj = AddResolution()
        self.gdrive_intent_obj = GoogleDriveIntent()

    def check_updates(self):
        self.db_cron_obj.main()
        self.logger.info("New documents saved Successfully..!!")
        self.fields_tracker_obj.main()
        self.logger.info("SFDCTriggerData updated Successfully..!!")
        self.update_databases()
        # self.trigger_mailer_obj.main()
        # self.logger.info("Trigger mailers sent..!!")

    def update_databases(self):
        new_accounts = []
        try:
            self.logger.info("Updating Blended Intent data | Google Drive")
            self.gdrive_intent_obj.main()

            self.logger.info("Deleting landing_page_data...")
            landing_page_collection = self.resolution_obj.mongo_db["tata_company_data"]["landing_page_data"]
            landing_page_collection.drop()
            self.logger.info("landing_page_data dropped successfully..!!")

            self.logger.info("Updating MongoDB..")
            sfdc_companies_ids = self.resolution_obj.sfdc_companies.distinct("SFAccounts_Id")
            autocomplete_file = "autocomplete_data.json"
            self.resolution_obj.main(new_accounts)
            sfaccounts_count = self.resolution_obj.sfaccounts_collection.count()

            if sfaccounts_count != len(sfdc_companies_ids):
                missing_comp_ids = self.resolution_obj.sfaccounts_collection.find({"Id":{"$nin":sfdc_companies_ids}})
                self.resolution_obj.main(missing_comp_ids)
            self.logger.info("tata_sfdc_companies updated Successfully..!!")

            self.logger.info("Updating SOLR data..")
            delete_resp = requests.post('http://localhost:8983/solr/asmi_v2/update?commit=true', headers={'Content-Type': 'text/xml'}, data='<delete><query>*:*</query></delete>')
            if delete_resp.status_code == 200:
                self.logger.info("Deleted all SOLR data : {}".format(delete_resp.content))
                autocomplete_data = list(self.resolution_obj.sfaccounts_collection.find({},{"Name": 1, "LastModifiedDate": 1, "Total_TCV_Closed__c": 1, "Count_Opportunity__c": 1, "Segment__c": 1, "CreatedDate": 1, "Id": 1, "_id":0}))
                with open(autocomplete_file,"w") as f:
                    json.dump(autocomplete_data,f,indent=4)
                solr_path = subprocess.check_output('locate solr.cmd', shell=True)
                solr_path = "/".join(solr_path.strip().split("/")[:-1]).rstrip("/")
                self.logger.info("SOLR PATH: " + solr_path)
                response = subprocess.check_output(solr_path + "/post -c asmi_v2 autocomplete_data.json -H 'Content-type:application/json'", shell=True)
                self.logger.info(response)
                if os.path.exists(autocomplete_file): os.remove(autocomplete_file)

            self.logger.info("Generating Usage Report based on V2 logs | Will send mail to Client if any activity exists")
            # self.v2_logs_obj.main(send_mail=True)
        except Exception as e:
            print "Error in update_databases:\n", traceback.format_exc(), e
        self.logger.info("------"*15)

if __name__ == '__main__':
    obj = WeeklyCron()
    # obj.check_updates()
    obj.update_databases()
