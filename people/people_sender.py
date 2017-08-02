import json, gearman, re
import traceback
from people.constructTree import ConstructTree
from people.discoverPeople import KeyPeopleDiscover
from copy import deepcopy
from socketIO_client import SocketIO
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
	
	def getDeptPeople(self, people_list, dept_name):
		output = []
		try:
			output = [d for d in people_list if d["department"] == dept_name]
		except Exception:
			print "ERROR in getDeptPeople : \n",traceback.format_exc()
		return output
	
	def peopleSender(self, gearman_job, job):
		print "call received"
		data_dict = json.loads(job.data)
		channel = data_dict.get("channel","")
		data_to_node = {'people_data': {}, "sId" : data_dict.get("socket_id","")}
		bot_data_dict = {"timestamp": data_dict.get("timestamp",""),
						 "company_name" :data_dict["data"].get("company_name",""),
						 "data" : [],
						 "tab_name" : "people",
						 "socket_id" : data_dict.get("socket_id","")}
		try:
			unique_id = data_dict.get("unique_id", "")
			crawled_data = data_dict.get(unique_id, {})
			company_data = []
			if crawled_data:
				if "discover" in crawled_data:
					no_of_children = 3
					# print "discover",crawled_data["discover"]
					discover_data = crawled_data["discover"]
					company_data = discover_data.get("company_data", [])
					if company_data:
						print "Got data from discover"
						root_node = [ i for i in company_data if "root" in i and i["root"]][0]
						# people_list = [ i for i in company_data if "root" not in i]
						source_link = discover_data["source_link"][0]
						it_people = deepcopy(self.getDeptPeople(company_data, "Information Technology"))
						people_list = deepcopy(it_people)
						[item.update({"fullName": re.sub(r'@.+','',item["fullName"])}) for item in it_people]
						tree = self.make_tree.start(it_people, no_of_children)
						tree = self.discover_obj.processTree(tree, it_people)
						root_node["children"] = tree
						discover_data["company_data"] = [root_node]
						discover_data["replica"] = self.createReplica(people_list, source_link)
						data_to_node = {'people_data': discover_data, "sId" : data_dict["socket_id"]}

				if not company_data and "insideview" in crawled_data:
					insideview_data = crawled_data["insideview"]
					company_data = insideview_data.get("company_data", [])
					if company_data:
						data_to_node = self.createDataForUI(company_data, insideview_data, data_dict)

				if not company_data and "kable" in crawled_data:
					print "kable", crawled_data["kable"]
					kable_data = crawled_data["kable"]
					company_data = kable_data.get("company_data", [])
					if company_data:
						print "Got data from kable"
						data_to_node = self.createDataForUI(company_data, kable_data, data_dict)
					
				if not company_data and "bloomberg" in crawled_data:
					print "bloomberg", crawled_data["bloomberg"]
					bloomberg_data = crawled_data["bloomberg"]
					company_data = bloomberg_data.get("company_data", [])
					if company_data:
						print "Got data from bloomberg"
						data_to_node = self.createDataForUI(company_data, bloomberg_data, data_dict)
					
				if not company_data and "zaubacorp" in crawled_data:
					print "zaubacorp", crawled_data["zaubacorp"]
					zauba_data = crawled_data["zaubacorp"]
					company_data = zauba_data.get("company_data", [])
					if company_data:
						print "Got data from zaubacorp"
						data_to_node = self.createDataForUI(company_data, zauba_data, data_dict)

		except Exception:
			print "ERROR in peopleSender", traceback.format_exc()

		if channel.strip().lower() == "ui":
			socketIO.emit('tata_people', json.dumps(data_to_node))
			print "emitting to ui"
		elif channel.strip().lower() == "sfb":
			socketIO_bot = SocketIO('localhost', 8077, transports=['websocket'])
			company_data_bot = data_to_node["people_data"].get("company_data",[])
			bot_data_dict["data"] = company_data_bot
			socketIO_bot.emit('platform_tab_data_bot', bot_data_dict)
			del socketIO_bot
			print "emitting to bot"
		
		return json.dumps({})

	def createDataForUI(self, company_data, source_data, data_dict):
		source_link = source_data["source_link"][0]
		employee_list = deepcopy(company_data)
		[item.update({"fullName": re.sub(r'@.+','',item["fullName"])}) for item in employee_list]
		source_data["company_data"] = self.createTreeOthers(employee_list)
		company_data = [i for i in company_data if "root" not in i]
		source_data["replica"] = self.createReplica(company_data, source_link)
		data_to_send = {'people_data': source_data, "sId" : data_dict["socket_id"]}
		return data_to_send

	def createTreeOthers(self, emp_list):
		root = next(i for i in emp_list if "root" in i)
		final_output = [root]
		employees = [i for i in emp_list if "root" not in i]
		employees = employees[:10]
		final_output[0]["children"] = employees
		return final_output

	def createReplica(self, person_list, source_link):
		replica = {}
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
	
			replica[name] = {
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