import json, gearman, re
import traceback
from people.constructTree import ConstructTree
from people.discoverPeople import KeyPeopleDiscover
from copy import deepcopy
from socketIO_client import SocketIO
from pprint import pprint

socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class PeopleSender(object):
	def __init__(self):
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		with open("./common/worker_name.config") as worker_names:
			self.worker_names = json.load(worker_names)
		# with open("./people/department_list.json") as f:
		# 	self.department_list = json.load(f)
		self.make_tree = ConstructTree()
		self.discover_obj = KeyPeopleDiscover()
		self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.worker_names["people_sender"]), self.peopleSender)
		self.dept_map = {
			"tedd" : "TEDD",
			"sales" : "Sales",
			"marketing" : "Marketing",
			"finance" : "Finance",
			"human_resources" : "Human Resources",
			"engineering_and_research" : "Engineering and Research",
			"operations_and_administration" : "Operations and administration",
			"information_technology" : "Information Technology"
		}
		
	
	def getDeptPeople(self, people_list, dept_name):
		output = []
		try:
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
		# [item.update({"fullName": re.sub(r'@#@.+','',item["fullName"])}) for item in employees_from_new_source]
		# [item.update({"fullName": item["fullName"].lower().strip()}) for item in employees_from_new_source]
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
					employees_from_new_source.pop(index)
				except Exception:
					print traceback.format_exc()
		# print pprint(name_index_new)
		# print "new>>>>>>",pprint(name_index_new)
		# raw_input("----")
		# print "old>>>>>>>",pprint(name_old)
		# raw_input("----")
		
		# for emp_dict in employees_from_new_source:
		return employees_from_new_source
	
	def addNetResult(self, employee_list):
		try:
			for emp in employee_list:
				name_split = emp["fullName"].split("@#@")[1:]
				name_split = [i.split(":") for i in name_split]
				vote_dict = {}
				for item in name_split:
					if item[0] != "id":
						vote_dict[item[0]] = float(item[1])
					else:
						vote_dict[item[0]] = item[1]
				
				emp.update(vote_dict)
				
				
				
		except Exception:
			print traceback.format_exc()
		return employee_list

	def sortData(self, dept_data):
		try:
			for dept, employees in dept_data.iteritems():
				dept_data[dept] = self.addNetResult(dept_data[dept])
				dept_data[dept].sort(key=lambda x:x["net_result"], reverse = True)
		except Exception:
			print "ERROR, Data not sorted\n\n",traceback.format_exc()
		return dept_data

	def prepareDeptwiseData(self, crawled_data):
		dept_people = {}
		try:
			print ">>>>", crawled_data.keys()
			source_priority = ["discover", "insideview", "kable", "bloomberg", "zaubacorp"]
			# print json.dumps(crawled_data["insideview"]["company_data"], indent=4)
			roots = []
			for key in source_priority:
				if key in crawled_data:
					company_data = crawled_data[key].get("company_data", [])
					root = next((i for i in company_data if "root" in i), None)
					if root:
						roots.append(root)
					company_data = [i for i in company_data if "root" not in i] #remove root company node
					for dept_key,dept_name in self.dept_map.iteritems():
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
								"city": "London",
								"reportsToId": None,
								"title": "",
								"country": "United Kingdom",
								"twitterHandle": "",
								"email": "",
								"source": "discover",
								"linkedInUrl": "",
								"contact": "",
								"image_url": "images/company1.jpg",
								"country_code": "GB",
								"address": "99 City Road, London, United Kingdom",
								"department": "",
								"fullName": "Inmarsat plc",
								"root": True,
								"geography": "Europe",
								"children":[]
					}
					if dept == "information_technology":
						json.dumps(emp[0], indent = 4)
					dept_people[dept] = self.constructTree(root, emp, dept)
					
				# with open("output.json", "w") as f:
				# 	json.dump(dept_people, f, indent = 4)
		except Exception:
			print "\nError in prepareDeptwiseData\n", traceback.format_exc()
						
		return dept_people
		
	def constructTree(self, root_node, people_list, dept):
		data = {}
		try :
			no_of_children = 3
			# print "discover",crawled_data["discover"]
			if people_list:
				source_link = ""
				[item.update({"fullName": re.sub(r'@.+','',item["fullName"])}) for item in people_list]
				tree = self.make_tree.start(people_list, no_of_children)
				tree = self.discover_obj.processTree(tree, people_list)
				root_node["children"] = tree
				data["company_data"] = [root_node]
		except Exception:
			print "ERROR in constructTree", traceback.format_exc()
		return data
			# discover_data["replica"] = self.createReplica(people_list, source_link)
			# data_to_node = {'people_data': discover_data, "sId" : data_dict["socket_id"]}

	def peopleSender(self, gearman_job, job):
		print "call received"
		data_dict = json.loads(job.data)
		company_name = data_dict["data"].get("company_name", "")
		company_id =  data_dict["data"].get("company_id", "")
		data_to_node = {
			'people_data': {
				"company_name" : company_name,
				"company_id" : company_id
							},
			"sId" : data_dict["socket_id"]}
		dept_people = {}
		replica = {}
		try:
			unique_id = data_dict.get("unique_id", "")
			crawled_data = data_dict.get(unique_id, {})
			company_data = []
			if crawled_data:
				people_list = []
				for source, emp_list in crawled_data.iteritems():
					data = emp_list.get("company_data", [])
					people_list.extend(data)
				people_list = [emp for emp in people_list if "root" not in emp]
				source_link = [] 					#change this before pushing
				replica = self.createReplica(people_list, source_link)
				data_to_node['people_data']['replica'] = replica
				dept_people = self.prepareDeptwiseData(crawled_data)
				
				data_to_node = self.createDataForUI(dept_people, data_to_node)
			# with open("output.json", "w") as f:
			# 	json.dump(data_to_node, f, indent = 4)
		except Exception:
			print "ERROR in peopleSender", traceback.format_exc()
		print json.dumps(data_to_node, indent = 4)
		socketIO.emit('tata_people', json.dumps(data_to_node))
		print "emitting to ui"
		return json.dumps({})

	def createDataForUI(self, dept_people, data_to_node):
		try:
			company_data = {}
			for k,v in dept_people.iteritems():
				if dept_people[k]["company_data"]:
					company_data[k] = dept_people[k]["company_data"][0]
			data_to_node["people_data"]["company_data"] = company_data
			
		except Exception:
			print "ERROR in createDataForUI\n", traceback.format_exc()
		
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
		if "bloomberg" in source_link:
			source_name = "bloomberg"
		elif "discover" in source_link:
			source_name = "discover"
		elif "kable" in source_link:
			source_name = "kable"
		elif "insideview" in source_link:
			source_name = "iv"
		elif "zauba" in source_link:
			source_name = "zauba"
	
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
				"source_link": [source_link],
				"tab_name" : "people"
			}
		return replica
				
if __name__ == '__main__':
	obj = PeopleSender()
	PeopleSender().gm_worker.work()