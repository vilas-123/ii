import json
import requests
import glob
from common.get_proxy import GetProxyClass

class LogoCrawler():
    def __init__(self):
        self.proxy_dict = GetProxyClass().getProxy()
        self.previous_url = ""

    def exists_locally(self,company_domain):
        image_link = ""
        try:
            image_link = "logo_images/"+company_domain+".png" if glob.glob("./web/logo_images/"+company_domain+".png") else ""
        except Exception:
            print "Error while check in Local"
        return image_link

    def store_locally(self,logo_dict):
        image_path = "./web/logo_images"
        pummelled_status = False
        try:
            if "logo" in logo_dict and logo_dict["logo"]:
                image = requests.get(logo_dict["logo"], proxies = self.proxy_dict)
                if image.status_code == 200:
                    download_path = image_path + '/' + str(logo_dict["domain"])+".png"
                    with open(download_path, 'wb') as imageFile:imageFile.write(image.content)
                    pummelled_status = True
        except Exception as e:
            print "SF,DNFDSF",e
        return pummelled_status


    def postman(self,company_domain):
        response_list = []
        try:
            current_url = "https://autocomplete.clearbit.com/v1/companies/suggest?query="+company_domain
            if current_url != self.previous_url:
                # this is added to save time by not hitting same url if don't get logo for it
                response_list = requests.get(current_url, proxies = self.proxy_dict).json()
                self.previous_url = current_url
        except Exception:
            print "Error in logo_cralwer"
        return response_list

    def image_crawler(self,company_domain):
        image_link,data_found = "",False
        response_list = self.postman(company_domain)
        # if not response_list : "need to use logic"
        if response_list:
            for logo_dict in response_list:
                if logo_dict["domain"] == company_domain:
                    if self.store_locally(logo_dict):
                        image_link = "logo_images/"+str(logo_dict["domain"])+".png"
                    break
        return image_link

    def image_link(self,company_domain):
        image_link = self.exists_locally(company_domain)
        if not image_link : image_link = self.image_crawler(company_domain)
        print "::--> image_link ---------------->", image_link
        return image_link

if __name__ == '__main__':
    while True:LogoCrawler().image_link(raw_input("-----enter domain----"))
