import json, time
import traceback
from copy import deepcopy
import time,datetime
from gearman import GearmanWorker, GearmanClient
from common.network_IO_requests import Helper

class KeyPeopleKable(Helper):
	
	def __init__(self):
		self.source_name = "kable"
		super(KeyPeopleKable,self).__init__()
		self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task("tata_people_kable", self.extractEmployee)
	
	def extractAddress(self, company_data):
		address = ""
		keys = ["AddressLine1","Country"]
		if all(map(lambda x: x in address and address[x], keys)):
			address = ", ".join([company_data["AddressLine1"],company_data["Country"]])
			if "City" in company_data and company_data["City"]:
				address = ", ".join([company_data["AddressLine1"],company_data["City"],company_data["Country"]])
		return address
	
	def addRootCompany(self, emp_list, summary_response):
		company_root = deepcopy(self.common_fields)
		if "TelephoneNumber" in summary_response:
			company_root["contact"] = summary_response["TelephoneNumber"]
		company_root["fullName"] = summary_response["Title"]
		company_root["image_url"] = "images/company1.jpg"
		company_root["address"] = self.extractAddress(summary_response)
		del company_root["id"]
		company_root["root"] = True
		company_root["source"] = self.source_name
		del company_root["cxo"]
		emp_list.insert(0, company_root)
		return emp_list
	
	def replaceIdByPersonId(self, flatten_data):
		try:
			for emp in flatten_data:
				curr_id = emp.get("id", None)
				emp.update({"web_id" : curr_id})
		except Exception:
			print "ERROR in replaceIdByPersonId\n", traceback.format_exc()
		return flatten_data

	
	def crawlKable(self,output,source_link,url):
		try:
			company_data = []
			node_name = ""
			summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+url
			_, status_code, summary_response = self.requestHandler("kable",summary_link, type_json=True,session_obj_needed=True)
			if summary_response and  "KeyEmployees" in summary_response.keys() and summary_response["KeyEmployees"]:
				keyEmp = summary_response["KeyEmployees"]
				counter = 0
				self.common_fields = {
						"id": 0,
						"reportsToId" : None,
						"title" : "",
						"email" : "",
						"contact" : "",
						"image_url" : "images/icon-person1.png",
						"address" : "",
						"department" : "People",
						"fullName" : "",
						"children" : [],
						"no_of_children" : 0,
						"geography" : "",
						"linkedInUrl":"",
						"twitterHandle":"",
						"city":"",
						"country":"",
						"country_code":"",
						"source" : self.source_name,
						"cxo" : False,
						"source_link" : source_link,
						"web_id" : 0
					}
				for each in keyEmp:
					counter += 1
					details = deepcopy(self.common_fields)
					details["fullName"] = each["FullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter)
					details["title"] = each["JobTitle"]
					if each["BoardId"] == "1":
						details["cxo"] = True 
					company_data.append(details)
			if company_data:
				company_data = self.replaceIdByPersonId(company_data)
				company_data = self.addRootCompany(company_data, summary_response)
				output["company_data"] = company_data
				output["source_link"] = [source_link]
		except Exception:	
			print "ERROR in crawl\n",traceback.format_exc()
		return output	
	
	def extractEmployee(self, gearman_job, job):
		print "call received"
		gearman_data = json.loads(job.data)
		gearman_data["source_name"] =  self.source_name
		company_name = gearman_data["company_name"]
		print "company_name : ",company_name
		output = {
			"company_id": gearman_data["company_id"],
			"source_name" : self.source_name,
			"company_name" : company_name,
			"source_link" : [],
			"company_data" : [],
			"crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),	}
		try:
			if gearman_data["site_link"].get("kable","") and gearman_data.get("pid",""):
				url = gearman_data["site_link"].get("kable","")
				kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + str(company_name) + "&n=" + str(gearman_data["pid"])
				output = self.crawlKable(output,kable_source,url)
				print "Count ::",len(output["company_data"])
		except Exception:
			print "ERROR in extractEmployee()\n",traceback.format_exc()
		gearman_data["data"] = output
		print "call sent to people_accumulator ...\n"
		self.gm_client.submit_job("tata_people_accumulator", json.dumps(gearman_data), background = True)
		return json.dumps({})


if __name__ == '__main__':
	obj = KeyPeopleKable()
	print "waiting for call..."
	KeyPeopleKable().gm_worker.work()
	
	
