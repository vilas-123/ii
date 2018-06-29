import requests
import json, time
import traceback
import pickle
from copy import deepcopy
import time,datetime
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore
from gearman import GearmanWorker, GearmanClient

class KeyPeopleKable():

	def __init__(self):
		self.source_name = "kable"
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		with open("./common/worker_name.config") as worker_names:
			self.worker_names = json.load(worker_names)
		self.mongo_obj = MongoGetStore()
		self.proxy_dict = GetProxyClass().getProxy()
		self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.worker_names["people_kable"]), self.extractEmployee)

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

	def extractEmployee(self, gearman_job, job):
		print "call received"
		gearman_data = json.loads(job.data)
		ppt_found_flag = gearman_data.get("ppt_found", False)
		ppt_flag = gearman_data.get("ppt_flag", False)
		try:
			crawl_flag = True
			socket_id = gearman_data["socket_id"]
			company_dict = gearman_data["company_dict"]
			channel = gearman_data.get("channel","")
			session = pickle.loads(gearman_data["session"])
			url = company_dict[0]["site_link"]["kable"]
			company_name = company_dict[0]["company_name"]
			kable_source = "https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + str(company_name) + "&n=" + str(company_dict[0]["pid"])
			output = {
				"company_id": company_dict[0]["id"],
				"source_name" : self.source_name,
				"company_name" : company_name,
				"source_link" : [
					kable_source
				],
				"company_data" : [],
				"crawled_timestamp" : int(datetime.datetime.utcnow().strftime("%s")),
				"worker_data" : gearman_data.get("worker_data", {})
			}
			db_data = []
			if "db_data" in gearman_data and self.source_name in gearman_data["db_data"]:
				db_data = gearman_data["db_data"][self.source_name]
			if db_data:
				output = db_data
				print "Got data from ", self.config["people_collection"]
				last_crawl_time = output["crawled_timestamp"]
				# last_crawl_time = 1501686234 #epoch time of 2nd August, 2017
				time_now = int(time.time())
				time_diff = datetime.timedelta(seconds = time_now - last_crawl_time)
				time_diff = time_diff.days
				if time_diff <= 15:
					crawl_flag = False
					print " not going to crawl...\n"

			if crawl_flag:
				print "getting data.."
				try:
					company_data = []
					node_name = ""
					summary_link = "https://technology.globaldata.com/ict-client-prospector/Summary?Id="+url
					resp = session.get(summary_link, proxies = self.proxy_dict)
					if resp.status_code == 200 and "json" in dir(resp):
						summary_response = resp.json()
						if "KeyEmployees" in summary_response.keys() and summary_response["KeyEmployees"]:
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
									"cxo" : False
								}
							for each in keyEmp:
								counter += 1
								details = deepcopy(self.common_fields)
								# details["id"] = each["Id"]
								details["fullName"] = each["FullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(int(time.time())) + "_" + self.source_name + "_" + str(counter)
								details["title"] = each["JobTitle"]
								if each["BoardId"] == "1":
									details["cxo"] = True
								company_data.append(details)
					else:
						print "response code from kable : ",summary_response.status_code,":",summary_response.reason
					if company_data:
						company_data = self.replaceIdByPersonId(company_data)
						company_data = self.addRootCompany(company_data, summary_response)
						output["company_data"] = company_data
						output["crawled_timestamp"] = int(datetime.datetime.utcnow().strftime("%s"))
				except Exception:
					print "ERROR in crawl\n",traceback.format_exc()
			output["collection_name"] = self.config["people_collection"]
			print json.dumps(output, indent=4)
			# self.mongo_obj.storeCompanyDataWithSource(output)
			if "_id" in output:
				del output["_id"]
			data_to_send = {
				"socket_id": socket_id,
				"timestamp": gearman_data["timestamp"],
				"data": output,
				"total_calls": gearman_data["total_calls"],
				"channel" : channel,
				"ppt_found" : ppt_found_flag,
				"ppt_flag": ppt_flag,
				"fresh_data" : crawl_flag,
				"company_dict" : company_dict,
				"query_details": gearman_data.get("query_details",{})
			}
		except Exception:
			print "ERROR in extractEmployee()\n",traceback.format_exc()
			output = {
				'source_link': [],
				'source_name': 'kable',
				'company_data': [],
				'crawled_timestamp': int(datetime.datetime.utcnow().strftime("%s"))
			}
			total_calls = gearman_data.get("total_calls", "")
			socket_id = gearman_data.get("socket_id", "")
			time_stamp = gearman_data.get("timestamp", "")
			channel = gearman_data.get("channel","")
			data_to_send = {
				"socket_id": socket_id,
				"timestamp": time_stamp,
				"data": output,
				"total_calls": total_calls,
				"channel" : channel,
				"ppt_found" : ppt_found_flag,
				"ppt_flag": ppt_flag,
				"fresh_data" : crawl_flag,
				"company_dict" : company_dict,
				"query_details": gearman_data.get("query_details",{})
			}
		data_to_send['query'] = gearman_data.get("query","")
		if "company_coverage" in gearman_data:
			data_to_send['company_coverage'] = gearman_data.get('company_coverage',False)
			data_to_send['source_file_name'] = gearman_data.get("source_file_name","")
		print "call sent to people_accumulator ...\n"
		self.gm_client.submit_job(str(self.worker_names["people_accumulator"]), json.dumps(data_to_send), background = True)
		return json.dumps({})

if __name__ == '__main__':
	obj = KeyPeopleKable()
	print "waiting for call..."
	KeyPeopleKable().gm_worker.work()
