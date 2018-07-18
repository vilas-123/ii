import json, gearman, re
import traceback, os
from people.constructTree import ConstructTree
from people.discoverPeople import KeyPeopleDiscover
from common.mongo_get_store import MongoGetStore
from common.platform_redis import PlatfromCacheDb
from copy import deepcopy
from socketIO_client import SocketIO
from pprint import pprint
from common.update_sourcelink import SourceLink
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class PeopleSender(object):
	def __init__(self):
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		with open("./common/worker_name.config") as worker_names:
			self.worker_names = json.load(worker_names)
		# with open("./people/department_list.json") as f:
		# 	self.department_list = json.load(f)
		self.make_tree = ConstructTree()
		self.mongo_obj = MongoGetStore()
		self.cache_obj = PlatfromCacheDb()
		self.discover_obj = KeyPeopleDiscover()
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.worker_names["people_sender"]), self.peopleSender)
		with open("ppt/department.json") as f:
			self.dept_map = json.load(f)
		self.telegram_alarm = TelegramAlarm()


	def telegramAlert(self,error):
		error_dict = {"worker_name" : str(self.worker_names["people_sender"]), "error_desc" : str(error)}
		if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

	def getDeptPeople(self, people_list, dept_name):
		output = []
		try:
			if dept_name == "C-suite":
				output = [d for d in people_list if d["cxo"]]
			else:
				output = [d for d in people_list if d["department"] == dept_name]
		except Exception:
			print "ERROR in getDeptPeople : \n",traceback.format_exc()
		return output

	def checkSamePerson(self,):
		pass

	def getNameNIndex(self, name_index):
		try:
			name_index = [[re.sub(r'@#@.+','',i[0]), i[1]] for i in name_index]
			name_index = [[i[0].lower().strip(), i[1]] for i in name_index]
			temp_name_index = deepcopy(name_index)
			for index, item in enumerate(temp_name_index):
				name = item[0]
				original_name = name
				name = name.split()
				if len(name) > 1:
					name = name[0] + " " + name[-1]  #whatever be the length of name we'll be picking first and last name
				else:
					name = original_name

				name_index[index] = [name, item[1]]
		except Exception:
			print traceback.format_exc()
		return name_index

	def removeDuplicates(self, employees_from_new_source, employees_from_previous_sources):
		# if dept == "c-suite":
		# 	print json.dumps(employees_from_new_source, indent = 4),"\n",len(employees_from_new_source)
		name_index_new = [[value["fullName"], index] for index,value in enumerate(employees_from_new_source)]
		name_index_new = [value for value in name_index_new if value[0]]
		name_index_new = self.getNameNIndex(name_index_new)

		name_index_old = [[value["fullName"], index] for index,value in enumerate(employees_from_previous_sources)]
		name_index_old = self.getNameNIndex(name_index_old)
		name_old = [i[0] for i in name_index_old]
		indices_to_remove = []
		for item in name_index_new:
			if item[0] in name_old:
				indices_to_remove.append(item[1])
		if indices_to_remove:
			for index in indices_to_remove:
				try:
					if index < len(employees_from_new_source):
						# employees_from_new_source.pop(index)
						employees_from_new_source[index]['remove'] = True
				except Exception:
					print traceback.format_exc()
			employees_from_new_source = [i for i in employees_from_new_source if 'remove' not in i]
		# if dept == "c-suite":
		# 	print json.dumps(employees_from_new_source, indent = 4),"\n",len(employees_from_new_source)
		return employees_from_new_source


	def addNetResult(self, employee_list):
		try:
			for emp in employee_list:
				name_split = emp["fullName"].split("@#@")[1:]
				name_split = [i.split(":") for i in name_split]
				vote_dict = {}
				for item in name_split:
					if item[0] != "id":
						vote_dict[item[0]] = int(item[1])
					else:
						vote_dict[item[0]] = item[1]
				emp.update(vote_dict)
		except Exception:
			print traceback.format_exc()
		return employee_list

	# def removeChildren(self, remove_ids, temp_emp_list):
	# 	print "remove ids",json.dumps(remove_ids, indent = 4)
	# 	print "temp_emp_list",json.dumps(temp_emp_list, indent = 4)
	# 	remove_emp_list = [emp for emp in temp_emp_list if emp["id"] in remove_ids]
	# 	remove_web_ids = [emp["web_id"] for emp in remove_emp_list]
	# 	remove_children = [emp for emp in temp_emp_list if emp["reportsToId"] and emp["reportsToId"] in remove_web_ids]
	# 	remove_children_ids = [emp["id"] for emp in remove_children]
	# 	temp_emp_list = [emp for emp in temp_emp_list if emp["id"] not in remove_ids]
	# 	if remove_children_ids:
	# 		remove_ids += remove_children_ids
	# 		self.remove_children_ids = deepcopy(remove_ids)
	# 		self.removeChildren(remove_ids, temp_emp_list)

	# def removeChildren(self, remove_ids, temp_emp_list):
	# 	remove_id_emp = [i for i in temp_emp_list if i["id"] in remove_ids]
	# 	new_list = []
	# 	for emp in remove_id_emp:
	# 		web_id = emp["web_id"]
	# 		children = [i for i in temp_emp_list if i["reportsToId"] == web_id]
	# 		children_ids = [i["id"] for i in children]
	# 		self.remove_children_ids.append(emp["id"])
	# 		self.remove_children_ids.extend(children_ids)
	# 		new_list = [i for i in temp_emp_list if i["id"] != emp["id"]] #remove parent whose children are found
	# 		new_list.extend(children) # add children of above removed parent then call function again
	# 		remove_ids = [i["id"] for i in new_list]
	# 		break
	# 	if remove_ids:
	# 		self.removeChildren(remove_ids, new_list)

	def removeChildren(self, remove_ids, temp_emp_list):
		all_children = []
		all_children_len = len(all_children)
		remove_emp = [emp for emp in temp_emp_list if emp["id"] in remove_ids]
		#level 1
		for emp in remove_emp:
			web_id = emp["web_id"]
			children = [i for i in temp_emp_list if i["reportsToId"] == web_id]
			all_children.extend(children)
		#level 2
		if all_children and len(all_children) > all_children_len :
			all_children_len = len(all_children)
			for emp in all_children:
				web_id = emp["web_id"]
				children = [i for i in temp_emp_list if i["reportsToId"] == web_id]
				all_children.extend(children)
		#level 3
		if all_children and len(all_children) > all_children_len :
			all_children_len = len(all_children)
			for emp in all_children:
				web_id = emp["web_id"]
				children = [i for i in temp_emp_list if i["reportsToId"] == web_id]
				all_children.extend(children)
		#level 4
		if all_children and len(all_children) > all_children_len :
			all_children_len = len(all_children)
			for emp in all_children:
				web_id = emp["web_id"]
				children = [i for i in temp_emp_list if i["reportsToId"] == web_id]
				all_children.extend(children)
		all_children_ids = [i["id"] for i in all_children]
		return all_children_ids

	def getChildren(self, emp_list, emp):
		children = []
		try:
			if emp["no_of_children"]:
				web_id = emp["web_id"]
				children = [i for i in emp_list if i["reportsToId"] == web_id]
		except Exception:
			print "ERROR in getChildren", traceback.format_exc()
		return children

	# def removeDownvotedCxoFromOtherDept(self, remove_emp ,emp_list):
	# 	output = deepcopy(remove_emp)
	# 	try:
	# 		duplicate_ids = []
	# 		for rem_emp in remove_emp:
	# 			counter = 0
	# 			for emp in emp_list:
	# 				if rem_emp["fullName"] == emp_list["fullName"]:
	# 					duplicate_ids.append(emp["id"])
	# 					counter += 1
	# 					if counter > 1: # at max there could be 2 duplicates
	# 						break
	# 	except Exception:
	# 		print "ERROR in removeDownvotedCxoFromOtherDept", traceback.format_exc()
	# 	return output

	def removeDownvotedEmp(self, emp_list):

		output = []
		all_remove_ids = []
		try:
			all_net_results = [emp["net_result"] for emp in emp_list]
			all_net_results = list(set(all_net_results))
			all_net_results.sort()
			most_downvoted_count = None
			if all_net_results and all_net_results[0] != 0:
				most_downvoted_count = all_net_results[0]
			remove_emp = [emp for emp in emp_list if emp["net_result"] == most_downvoted_count]

			all_remove_ids = [emp["id"] for emp in remove_emp]
			remove_emp_ids = [i["id"] for i in remove_emp if i["web_id"]] #only those ids which have non zero web_id, i.e. employyes from discover to be removed
			self.remove_children_ids = []
			tmp_emp_list = deepcopy(emp_list)
			self.remove_children_ids = self.removeChildren(remove_emp_ids, tmp_emp_list)
			remove_emp_ids.extend(self.remove_children_ids)
			all_remove_ids.extend(remove_emp_ids)
			all_remove_ids = list(set(all_remove_ids))
			# print "all remove ids ",json.dumps(all_remove_ids, indent = 4)

			emp_list = [emp for emp in emp_list if emp["id"] not in all_remove_ids]
			output = emp_list
			# print "emps to keep ",json.dumps(output, indent = 4),len(output)
		except Exception:
			print "ERROR in removeDownvotedEmp\n",traceback.format_exc()
		return output, all_remove_ids

	def getCleanName(self, name):
		try:
			if "@#@" in name:
				name = name.split("@#@")[0]
				name = name.lower().strip()
		except Exception:
			print "ERROR in getCleanName\n",traceback.format_exc()
		return name

	def sortData(self, dept_data):

		try:
			all_remove_names = []

			for dept, employees in dept_data.iteritems():
				dept_data[dept] = self.addNetResult(dept_data[dept])
				curr_dept_data = deepcopy(dept_data[dept])

				# dept_data[dept].sort(key=lambda x:x["net_result"], reverse = True)
				dept_data[dept], remove_dept_ids = self.removeDownvotedEmp(dept_data[dept])
				remove_names = []
				for i in employees:
					if i["id"] in remove_dept_ids:
						name = self.getCleanName(i['fullName'])
						remove_names.append(name)

				if not dept_data[dept]: #if all are downvoted restore whole data
					dept_data[dept] = curr_dept_data
					remove_names = []

				all_remove_names.extend(remove_names)

			if all_remove_names:
				for dept, employees in dept_data.iteritems():
					curr_dept_data = deepcopy(dept_data[dept])
					dept_data[dept] = [i for i in dept_data[dept] if self.getCleanName(i['fullName']) not in all_remove_names]

					if not dept_data[dept]: #if all are removed restore whole data
						dept_data[dept] = curr_dept_data

		except Exception:
			print "ERROR, Data not sorted\n\n",traceback.format_exc()
		return dept_data

	def prepareDeptwiseData(self, crawled_data, company_name):
		print "in prepareDeptwiseData ..."
		dept_people = {}
		try:
			print "data received from these sources : \n", crawled_data.keys()
			source_priority = ["discover", "official_website", "insideview", "kable", "agent3", "bloomberg", "zaubacorp" , "economics_times"] #change official_website priority to 2nd number
			# print json.dumps(crawled_data["insideview"]["company_data"], indent=4)
			roots = []
			for key in source_priority:
				if key in crawled_data:
					print "in prepareDeptwiseData source : ",key
					company_data = crawled_data[key].get("company_data", [])
					root = next((i for i in company_data if "root" in i), None)
					if root:
						roots.append(root)
					company_data = [i for i in company_data if "root" not in i] #remove root company node
					for dept_key, dept_name in self.dept_map.iteritems():
						dept_data = self.getDeptPeople(company_data, dept_name)
						if dept_data:
							if dept_key not in dept_people:
								dept_people[dept_key] = []
							employees_from_previous_sources = deepcopy(dept_people[dept_key])
							employees_from_new_source = deepcopy(dept_data)
							employees_from_new_source = self.removeDuplicates(employees_from_new_source, employees_from_previous_sources)
							dept_people[dept_key].extend(employees_from_new_source)

			dept_people = self.sortData(dept_people)

			temp_dept_people = deepcopy(dept_people)
			if temp_dept_people:
				for dept,emp in temp_dept_people.iteritems():
					root = {							#right now we have hard coded root for each dept, n every source
								"city": "",
								"reportsToId": None,
								"title": "",
								"country": "",
								"twitterHandle": "",
								"email": "",
								"source": "",
								"linkedInUrl": "",
								"contact": "",
								"image_url": "images/company1.jpg",
								"country_code": "",
								"address": "",
								"department": "",
								"fullName": company_name,
								"root": True,
								"geography": "",
								"children":[]
					}
					dept_people[dept] = self.constructTree(root, emp, dept)

				# with open("output.json", "w") as f:
				# 	json.dump(dept_people, f, indent = 4)
		except Exception:
			print "\nError in prepareDeptwiseData\n", traceback.format_exc()

		return dept_people

	def constructTree(self, root_node, people_list, dept):
		data = {}
		try :
			no_of_children = 6
			# print "discover",crawled_data["discover"]
			if people_list:
				[item.update({"fullName": re.sub(r'@.+','',item["fullName"])}) for item in people_list]
				level_1_no = 8
				tree = self.make_tree.start(people_list, no_of_children, level_1_no)
				# tree = self.discover_obj.processTree(tree, people_list)
				root_node["children"] = tree
				data["company_data"] = [root_node]
		except Exception:
			print "ERROR in constructTree", traceback.format_exc()
		return data


	def fetchLinks(self, crawled_data):
		output = []
		try:
			for source,data in crawled_data.iteritems():
				for link in data['source_link']:
					output.append([link])
		except Exception:
			print "ERROR in fetchLinks\n", traceback.format_exc()
		return output

	def pptCall(self, data_for_ppt):
		try:
			ppt_data = []
			# if not data_for_ppt["ppt_found"] and not data_for_ppt["ppt_flag"]:

			if 'data' in data_for_ppt and 'people' in data_for_ppt['data']:
				if not len(data_for_ppt['data'].keys()) == 1:
					del data_for_ppt['data']['people']
			print "\ncall to ppt worker sent ...\n"
			self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
		except Exception:
			print "ERROR in pptCall\n",traceback.format_exc()


	def heatMapData(self,data_to_node,unique_id, channel):
		keys_people = data_to_node["people_data"]["company_data"].keys()
		final_data=[]
		for key in keys_people:
			if key=="people":continue
			for each in data_to_node["people_data"]["company_data"][key]["children"]:
					tedd={}
					tedd["Name"] = each.get("fullName","")
					tedd["Email"] = each.get("email","")
					tedd["Title"] = each.get("title","")
					tedd["LinkedInUrl"] = each.get("linkedInUrl","")
					tedd["Phone_Number"] = each.get("mainPhoneNumber","")
					tedd["Image_url"] = each.get("image_url","")
					tedd["Description"] = each.get("department","")
					tedd["Id"] = each.get("id","")
					final_data.append(tedd)

		return final_data

	def createSourceWiseData(self, db_data):
		output = {}
		try:
			for item in db_data:
				output[item["source_name"]] = item
		except Exception:
			print "ERROR in createSourceWiseData\n",traceback.format_exc()
		return output

	def analyzer(self,stored_list,new_data):
		print "in analyzer !!!\n"
		crawled_dic = {}
		output = deepcopy(stored_list)
		is_diff  = False
		selected_data = {}
		try:
			worker_data_list =  filter(lambda key : "worker_data" in crawled_dic[key] and crawled_dic[key]["worker_data"] ,crawled_dic.keys())
			worker_data = worker_data_list[0] if worker_data_list else {}

			for k,v in new_data.iteritems():
				crawled_dic[k] = v["company_data"]
			parse,is_diff = (True,False) if stored_list and crawled_dic else (True,True) if stored_list else (False,True)
			if parse:
				for each_std_source in stored_list:
					source_name = each_std_source["source_name"]
					source_std_data = each_std_source["company_data"]
					if source_name and (source_name in crawled_dic) and crawled_dic[source_name]:
						if len(crawled_dic[source_name]) != len(source_std_data):
							is_diff = True

						for each_std_dic in source_std_data:
							got_fullName = False
							for index,each_crl_dic in enumerate(crawled_dic[source_name]):
								if 'department' in each_crl_dic and 'department' in each_std_dic and each_crl_dic['department'] == each_std_dic["department"]:
									if "fullName" in each_crl_dic and "fullName" in each_std_dic and (re.sub(r"@#@upvote.*$", "", each_crl_dic["fullName"] ) == re.sub(r"@#@upvote.*$", "", each_std_dic["fullName"])):
										got_fullName = True
										is_diff = True if (((list(set(each_crl_dic.keys()).difference(set(each_std_dic.keys())))) or (list(set(each_std_dic.keys()).difference(set(each_crl_dic.keys()))))) or not all(map(lambda key: True if ((key in each_std_dic) and ((re.sub(r"@#@upvote.*$", "", each_crl_dic[key] ) == re.sub(r"@#@upvote.*$", "", each_std_dic[key])) if key == "fullName" else (each_std_dic[key] == each_crl_dic[key]))) else False ,each_crl_dic.keys()))) else is_diff
										crawled_dic[source_name][index] = (each_crl_dic if (((list(set(each_crl_dic.keys()).difference(set(each_std_dic.keys())))) or (list(set(each_std_dic.keys()).difference(set(each_crl_dic.keys()))))) or not all(map(lambda key: True if ((key in each_std_dic) and ((re.sub(r"@#@upvote.*$", "", each_crl_dic[key] ) == re.sub(r"@#@upvote.*$", "", each_std_dic[key])) if key == "fullName" else (each_std_dic[key] == each_crl_dic[key]))) else False ,each_crl_dic.keys()))) else each_std_dic)
							if (not got_fullName) and ("fullName" in each_std_dic and each_std_dic["fullName"]):
								is_diff = True
								# crawled_dic[source_name].append(each_std_dic)
					elif source_name and (source_name in crawled_dic) and each_std_source:
						# is_diff = True
						print "WARNING : no data received from :",source_name, " so using old data from DB"
						crawled_dic[source_name] = source_std_data

					elif source_name and each_std_source:
						# is_diff = True
						print "WARNING : Source not working :",source_name, " so using old data from DB"
						crawled_dic[source_name] = each_std_source
			for source,val in crawled_dic.iteritems():
				if source in new_data:
					new_data[source]["company_data"] = val
				else:
					print "SOURCE NOT FOUND ",crawled_dic.keys(),"NEW",new_data.keys()
					new_data[source] = val
					new_data[source].update({"worker_data":worker_data,"fresh_data" : False})
			output = new_data
		except Exception:
			print "\nERROR in analyzer : \n",traceback.format_exc()
		return output,is_diff

	def jsonCorrector(self, company_data):
		output = company_data
		try:
			if isinstance(company_data, list):
				# print "company_data list len : ",len(company_data)
				return company_data
			else:
				# print "company_data keys : ",company_data.keys()
				output = self.jsonCorrector(company_data["company_data"])
		except Exception:
			print traceback.format_exc()
		return output

	def peopleSender(self, gearman_job, job):
		data_dict = json.loads(job.data)
		unique_id = data_dict.get("unique_id", "")

		crawled_data = data_dict.get(unique_id, {})
		print "Call Received ----:::",crawled_data.keys()
		fresh_data_flag = False
		is_diff = False
		crawled_timestamp_dict = {}
		received_timestamp = data_dict.get("timestamp", "")
		socket_id = data_dict.get("socket_id","")
		channel = data_dict.get("channel","")
		data_from_redis = data_dict.get("db_data_source",False)
		ppt_flag = data_dict.get("ppt_found", False)
		ppt_flag_bot = data_dict.get("ppt_flag", False)
		acmlr_endmost_call = data_dict.get("endmost", True)
		skip_call = data_dict.get("skip_call", False)
		new_company_flag = False
		dept_people = {}
		replica = {}
		feedback_flag = False
		if "worker_data" in data_dict:
			feedback_flag = data_dict["worker_data"].get("feedback_flag", False)
		try:
			company_name = data_dict["company_dict"][0]["company_name"]
			company_id =  data_dict["company_dict"][0]["id"]
			call_from = data_dict["call_from"]

			# --- get ppt flag start---
			# ppt_found_flag = False
			# if unique_id:
			# 	for source in data_dict[unique_id].keys():
			# 		ppt_found_flag = data_dict[unique_id][source].get('ppt_found', False)
			# 		if ppt_found_flag:
			# 			break
			# --- get ppt flag end---

			bot_data_dict = {
								"timestamp": data_dict.get("timestamp",""),
								"company_name" :company_name,
								"data" : [],
								"tab_name" : "people",
								"socket_id" : socket_id,
								"replica_data": replica,
								"company_id" : company_id,
								"query": data_dict.get("worker_data",{}).get("query",""),
								"channel" :channel,
								"query_details": data_dict.get("query_details",{})
							}

			data_for_ppt = {
								"data" : {},
								"company_data": data_dict["company_dict"],
								"ppt_name" : received_timestamp,
								"tab_label" : "key_people",
								"channel" : channel,
								"socket_id" : socket_id,
								"ppt_found" : ppt_flag,
								"ppt_flag": ppt_flag_bot,
                                                                "query_details": data_dict.get("query_details",{})
							}


			if data_from_redis == "redis":

				print "Data received from redis !!!"
				data_to_node = data_dict[unique_id]["company_data"]
				data_to_node["sId"] = socket_id
				print "ppt flag : ",ppt_flag,
				if "people_data" in data_to_node and not ppt_flag:
					data_for_ppt["data"] = data_to_node["people_data"].get("company_data", {})
					data_for_ppt.update({
						"feedback_flag" : feedback_flag,
						"update_flag" : False
										 })
					self.pptCall(data_for_ppt)

			else:
				for source, val in data_dict[unique_id].iteritems():
					crawled_timestamp_dict[source] = str(val['crawled_timestamp'])

				for source in crawled_data.iterkeys():
					if crawled_data[source]["fresh_data"]:
						fresh_data_flag = True
						break
				if fresh_data_flag:
					db_data = self.mongo_obj.getAllPeopleData({
							"collection_name" : self.config["people_collection"],
							"company_id" : company_id,
							})
					##### Handling new source in crawled data ########
					new_source_data = {}
					if len(db_data) < len(crawled_data.keys()):
						mongo_sources = map(lambda source_dict: source_dict["source_name"],db_data)
						crawled_sources = crawled_data.keys()
						new_source =  (list(set(crawled_sources).difference(set(mongo_sources))))
						new_source_data = dict(list(map(lambda source : (source,crawled_data[source]),new_source)))
						crawled_data = dict(list(filter(lambda combo: combo[0] not in new_source,crawled_data.items())))
					##### Handling new source in crawled data ########
					if db_data:
						crawled_data,is_diff = self.analyzer(db_data, crawled_data)
					else:
						new_company_flag = True

					if new_source_data:
						crawled_data.update(new_source_data)
						is_diff = True
					if is_diff or new_company_flag:


						for source,data in crawled_data.iteritems():
							# if data_dict["call_from"] != "receiver":
							if "fresh_data" in data:
								del data['fresh_data']
							self.mongo_obj.storeCompanyDataWithSource(data)

				source_link = []

				data_to_node = {
					'people_data': {
						"company_name" : company_name,
						"company_id" : company_id,
						"source_link" : source_link
									},
					"sId" : socket_id}

				data_for_ppt = {
										"data" : {},
										"company_data": data_dict["company_dict"],
										"ppt_name" : received_timestamp,
										"tab_label" : "key_people",
										"channel" : channel,
										"socket_id" : socket_id,
										"ppt_found" : ppt_flag,
										"ppt_flag": ppt_flag_bot,
										"feedback_flag" : feedback_flag,
										"update_flag" : is_diff,
										"crawler_name":"key_people"
								}

				company_data = []

				if crawled_data:
					source_link = self.fetchLinks(crawled_data)
					data_to_node['people_data']['source_link'] = source_link
					people_list = []

					for source, emp_list in crawled_data.iteritems():
						data = emp_list.get("company_data", [])
						people_list.extend(data)
					people_list = [emp for emp in people_list if "root" not in emp]
					replica = self.createReplica(people_list, source_link)
					data_to_node['people_data']['replica'] = replica
					dept_people = self.prepareDeptwiseData(crawled_data, company_name)
					data_to_node = self.createDataForUI(dept_people, data_to_node)

					if "people_data" in data_to_node:
						data_for_ppt["data"] = data_to_node["people_data"].get("company_data", {})

					if ((call_from == "receiver" and not ppt_flag) or (call_from == "accumulator" and is_diff) or new_company_flag) and acmlr_endmost_call:
						self.pptCall(data_for_ppt)

					if 'people_data' in data_to_node and 'company_data' in data_to_node['people_data'] and 'people' in data_to_node['people_data']['company_data']:
						if not len(data_to_node['people_data']['company_data'].keys()) == 1:
							del data_to_node['people_data']['company_data']['people']

				redis_data = self.cache_obj.getTabData("people", company_id)
				if (call_from == "receiver") or (call_from == "accumulator" and is_diff) or not redis_data:
					print "saving data in redis ..."
					data_to_node["source_list"] = crawled_data.keys()
					self.cache_obj.storeTabData("people", company_id, data_to_node, replica, crawled_timestamp_dict)

		except Exception:
			print "ERROR in peopleSender", traceback.format_exc()
		
		data_status = False
		if data_to_node.get('people_data',{}) :
			if filter(lambda x:x[1], data_to_node['people_data'].get('company_data',{}).items()): data_status = True
			# print json.dumps(data_to_node['people_data'])
			source_link_list = data_to_node['people_data'].get('source_link',[])
			# print [[SourceLink(link) for link in link_lists] for link_lists in source_link_list]
			if source_link_list : data_to_node['people_data']['source_link'] = [[SourceLink(link) for link in link_lists] for link_lists in source_link_list]
			if not self.config["source_link"]:
				print "Removing source link"
				data_to_node['people_data']['source_link'] = []

		if channel.strip().lower() == "ui":
			if (call_from == "receiver") or (call_from == "accumulator" and is_diff) or new_company_flag:
				socketIO.emit('tata_people', json.dumps(data_to_node))
				print "emitting to ui"
		# elif channel.strip().lower() == "sfb":
		elif channel in ["SFB","sfb_online"]:
			if ppt_flag_bot:
				company_data_bot = data_to_node["people_data"].get("company_data",[])
				bot_data_dict["data"] = company_data_bot
				bot_data_dict["replica_data"] = replica
				socketIO.emit('platform_tab_data_bot', bot_data_dict)
				print "emitting to bot"

		if acmlr_endmost_call and not skip_call:
			final_data = self.heatMapData(data_to_node,unique_id, channel)
			data_for_heatmap = deepcopy(data_dict)
			data_for_heatmap['data'] = final_data
			data_for_heatmap['company_data'] = data_dict["company_dict"]
			data_for_heatmap['tab_label'] = "key_people"
			data_for_heatmap['crawler_name'] = "key_people"
			data_for_heatmap['query'] = data_dict.get("worker_data",{}).get("query","")
			to_delete_keys = [data_dict.get('unique_id',''),'call_from','total_calls','db_data_source','worker_data','company_dict','from_db']
			for rm_key in to_delete_keys:
				if rm_key in data_for_heatmap: del data_for_heatmap[rm_key]
			self.gm_client.submit_job("tata_heatmap_accumulator",json.dumps(data_for_heatmap), background= True)
		
		if acmlr_endmost_call and not skip_call and company_id and  channel =='ui' :
			# coverage_channel = 'ui'
			# if data_dict.get('company_coverage',False) : coverage_channel='coverage'
			# if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,'company_name': company_name,'tab':'people','data_status': data_status,'channel' : coverage_channel}), background= True)
			# if not data_dict.get('query',''):
			# 	print "SKIP COVERAGE"
			
			coverage_data = {'query':data_dict.get('query',''),'company_id': company_id,'company_name': company_name,'tab':'people','data_status': data_status,'channel' : 'ui'}
			if data_dict.get('company_coverage',False) :
				coverage_data['channel'] ='coverage'
				coverage_data['source_file_name'] = data_dict.get("source_file_name","")
			self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
			
		return json.dumps({})

	def createDataForUI(self, dept_people, data_to_node):
		try:
			company_data = {}
			for k,v in dept_people.iteritems():
				if dept_people[k]["company_data"]:
					company_data[k] = dept_people[k]["company_data"][0]
			data_to_node["people_data"]["company_data"] = company_data

		except Exception as e:
			print "ERROR in createDataForUI\n", traceback.format_exc()
			self.telegramAlert(e)

		return data_to_node

	def createTreeOthers(self, emp_list):
		root = next(i for i in emp_list if "root" in i)
		final_output = [root]
		employees = [i for i in emp_list if "root" not in i]
		employees = employees[:10]
		final_output[0]["children"] = employees
		return final_output

	def createReplica(self, person_list, source_link):
		replica = {}
		source_name = ""
		# if "bloomberg" in source_link:
		# 	source_name = "bloomberg"
		# elif "discover" in source_link:
		# 	source_name = "discover"
		# elif "kable" in source_link:
		# 	source_name = "kable"
		# elif "insideview" in source_link:
		# 	source_name = "iv"
		# elif "zauba" in source_link:
		# 	source_name = "zauba"

		for person_dict in person_list:
			keys = person_dict["fullName"].split("@#@")
			name = keys[0]

			upvote = int(keys[1].split(":")[-1])
			downvote = int(keys[2].split(":")[-1])
			net_result = int(keys[3].split(":")[-1])
			curr_id = keys[4].split(":")[-1]

			replica[curr_id] = {
				"id" : curr_id,
				"net_result" : net_result,
				"downvote": downvote,
				"upvote": upvote,
				"source_name": source_name,
				"source_link": source_link,
				"tab_name" : "people"
			}
		return replica

if __name__ == '__main__':
	obj = PeopleSender()
	PeopleSender().gm_worker.work()
