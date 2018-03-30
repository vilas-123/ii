from bs4 import BeautifulSoup as bs
import json
import re
import pickle, gearman
from helper.cleaner import Cleaner
from helper.country_abbr import nameChanger
from common.get_proxy import GetProxyClass
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from copy import deepcopy

class IV():
	def __init__(self):
		with open("web/config.json") as filename:
			self.config = json.load(filename)
		with open("./common/worker_name.config") as worker_names:
			self.worker_names = json.load(worker_names)
		with open("./common/empty_comp_dict.json") as f:
			self.empty_comp_dict = json.load(f)
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.config["iv_login"]),self.run)
		self.proxy_dict = GetProxyClass().getProxy()
		self.telegram_alarm = TelegramAlarm()

	def telegramAlert(self,error):
		error_dict = {"worker_name" : str(self.config["iv_login"]), "error_desc" : str(error)}
		if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

	def run(self, gearman_job, job):
		print "Inside IinsideviewLogin"
		data = json.loads(job.data)
		output = deepcopy(data["results"])

		try:
			if not output:
				print "Data from worker to Iinsideview Login"
				request_obj = pickle.loads(data["req_objects"]["req_obj_iv"])
				if request_obj:
					company_name_list = data["company_name"]
					print "\ncompany_list: ", company_name_list
					for company_name in company_name_list:
						intermediate_results = self.ivCall(request_obj,company_name)
						output.extend(intermediate_results)
					output = sorted(output, key=lambda x: (len(x['company_name']),x["company_name"]))
					print "printing first 10 search results..."
					print json.dumps(map(lambda x:x["company_name"],output)[:10], indent=4)
		except Exception,e:
			import traceback
			print "Error in Iv :: ", traceback.format_exc()
			self.telegramAlert(e)
		data["search_resources"]["iv"] = output
		self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
		print "Data sent"
		print "------"*20
		return json.dumps({})

	def ivCall(self, req_obj, query):
		cln_obj = Cleaner()
		response = req_obj.get('https://my.insideview.com/iv/simplesearch.do?allCompanies=true&methodName=executeSearch&pageNum=1&searchTarget=COMPANY&gs_searchString=' + query, proxies = self.proxy_dict)
		soup = bs(response.content,'lxml')
		to_search = soup.find("div",{"id" : "company_results_table"})
		companies_list = []
		if to_search:
			for link in to_search.find_all('a',class_= "comp_name_class bluefont company-hover"):
				temp_dict = deepcopy(self.empty_comp_dict)
				company_name = link.text.strip()
				company_id = link.get('name').split('_')[1]
				iv_link = 'https://my.insideview.com' + link.get('href')
				hoover_response = req_obj.get('https://my.insideview.com/iv/getCompanyHoverInfo.iv?id=' + company_id, proxies = self.proxy_dict)
				temp_data = json.loads(hoover_response.content)
				hoover_data = {}
				if "data" in temp_data:
					hoover_data = temp_data['data']
				if "companyUrl" in hoover_data and hoover_data["companyUrl"]:
					temp_dict["company_url"] = str(hoover_data["companyUrl"].encode("utf-8"))
					temp_dict["stripped_url"] = self.transformURL(str(hoover_data["companyUrl"].encode("utf-8")))
				if "address" in hoover_data and hoover_data["address"]:
					temp_dict["address"] = str(hoover_data["address"].encode("utf-8"))
				if "ticker" in hoover_data and hoover_data["ticker"]:
					temp_dict["ticker"] = str(hoover_data["ticker"].encode("utf-8"))
				if "city" in hoover_data and hoover_data["city"]:
					temp_dict["city"] = str(hoover_data["city"].encode("utf-8"))
				if "country" in hoover_data and hoover_data["country"]:
					temp_dict["country"] = str(hoover_data["country"].encode("utf-8"))
					temp_dict["stripped_country"] = nameChanger(temp_dict["country"])
				temp_dict["company_name"] = str(company_name.encode("utf-8"))
				temp_dict["stripped_name"] = cln_obj.synonymsMatch(str(temp_dict["company_name"]), True)
				iv_link = str(iv_link.encode("utf-8"))
				if iv_link: temp_dict["site_link"]["iv"] = iv_link
				companies_list.append(temp_dict)
		return companies_list

	def getFinancialData(self, req_obj, company_dict):
		iv_response = req_obj.get(proxies = self.proxy_dict)

	def transformURL(self, url):
		corrected_url = url
		if url:
			regexp = re.compile(r'(?:https?://)?(?:www\.)?(.+)')
			match = re.search(regexp,url)
			if match:
				corrected_url = match.group(1).rstrip('/')
		return corrected_url
if __name__ == '__main__':
	obj = IV()
	obj.gm_worker.work()
