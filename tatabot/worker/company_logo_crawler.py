import json
import requests
import glob

class LogoCrawler():
    def __init__(self):
        pass
    def exists_locally(self,company_domain):
        try:
            return "logo_images/"+company_domain+".png" if glob.glob("../web/logo_images/"+company_domain+".png") else ""
        except Exception:
            return ""
    
    def store_locally(self,logo_dict):
        image_path = "../web/logo_images"
        try:
            if "logo" in logo_dict and logo_dict["logo"]:
                image = requests.get(logo_dict["logo"])
                if image.status_code == 200:
                    download_path = image_path + '/' + str(logo_dict["domain"]).lower()+".png"
                    with open(download_path, 'wb') as imageFile:imageFile.write(image.content)
        except Exception as e:
            print e
    
    def image_crawler(self,company_domain):
        image_link = ""
        data_found = False
        try:
            response_list = requests.get("https://autocomplete.clearbit.com/v1/companies/suggest?query="+company_domain).json()
        except Exception:
            response_list = []
        if response_list:
            for logo_dict in response_list:
                self.store_locally(logo_dict)
                if logo_dict["domain"] == company_domain:
                    image_link = "logo_images/"+str(logo_dict["domain"]).lower()+".png"
                    break
        return image_link
    
    def image_link(self,company_domain):
        company_domain = company_domain.lower()
        image_link = self.exists_locally(company_domain)
        if not image_link : image_link = self.image_crawler(company_domain)
        print "image_link ----------------", image_link
        return image_link
 



   
if __name__ == '__main__':
    while True:LogoCrawler().image_link(raw_input("-----enter domain----"))
    
    