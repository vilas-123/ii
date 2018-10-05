import glob
import traceback
from common.network_IO_requests import Helper
from common.mongo_get_store import MongoGetStore

class LogoCrawler(Helper):
    def __init__(self):
        super(LogoCrawler,self).__init__()
        self.mongo_obj = MongoGetStore()
        self.image_directory = "./web/logo_images/"

    def exists_locally(self,company_domain):
        image_link = ""
        try:
            image_link = "logo_images/" + company_domain + ".png" if glob.glob(self.image_directory + company_domain + ".png") else ""
        except Exception:
            print "Error while check in Local"
        return image_link

    def store_locally(self,logo_dict):
        pummelled_status = False
        try:
            if "logo" in logo_dict and logo_dict["logo"]:
                _, status_code, image = self.requestHandler("clearbit", logo_dict["logo"], timeout=15)
                if status_code == 200:
                    download_path = self.image_directory + str(logo_dict["domain"]) + ".png"
                    with open(download_path, 'wb') as imageFile:imageFile.write(image)
                    pummelled_status = True
        except Exception as e:
            print "Error in store_locally:\n", traceback.format_exc(),e
        return pummelled_status

    def postman(self,company_domain):
        response_list = []
        try:
            current_url = "https://autocomplete.clearbit.com/v1/companies/suggest?query=" + company_domain
            _, status_code, response = self.requestHandler("clearbit", current_url, type_json=True)
            if status_code == 200:
                response_list = response
        except Exception:
            print "Error in logo_cralwer"
        return response_list

    def image_crawler(self,company_domain):
        image_link = ""
        response_list = self.postman(company_domain)
        if response_list:
            for logo_dict in response_list:
                if logo_dict["domain"] == company_domain:
                    if self.store_locally(logo_dict):
                        image_link = "logo_images/" + str(logo_dict["domain"]) + ".png"
                    break
        return image_link

    def get_image_link(self,company_dict):
        image_link = ""
        company_domain = company_dict.get("stripped_url","")
        if company_domain:
            image_link = self.exists_locally(company_domain)
            if not image_link:
                image_link = self.image_crawler(company_domain)
        if not image_link and company_dict.get("stripped_url", ""):
            image_link = self.get_from_discover(company_dict)
        if image_link: print "::--> image_link ---------------->", image_link
        if not image_link:
            image_link = "logo_images/company.jpg"
        image_link = "../../../" + image_link
        return image_link

    def get_from_discover(self, company_dict):
        image_link = ""
        try:
            discover_link = str(company_dict.get("site_link",{}).get("discover",""))
            discover_id = discover_link.split("/")[-1]
            discover_id = discover_id if discover_id.isdigit() else ""
            mongo_doc = self.mongo_obj.get_discover_raw_data(discover_id)
            discover_logo_url = mongo_doc.get("raw_data",{}).get("main_data",{}).get("logoFilename","")
            if discover_logo_url:
                prefix = "https://cdn1.aws.discoverydb.com/"
                _, status_code, image = self.requestHandler("discover", prefix + discover_logo_url, timeout=15, session_obj_needed=True)
                if status_code == 200:
                    download_path = self.image_directory + str(company_dict["stripped_url"]) + ".png"
                    with open(download_path, 'wb') as imageFile:imageFile.write(image)
        except Exception as e:
            print "Error in get_from_discover:\n", traceback.format_exc(),e
        return image_link

if __name__ == '__main__':
    while True:LogoCrawler().image_link(raw_input("-----enter domain----"))
