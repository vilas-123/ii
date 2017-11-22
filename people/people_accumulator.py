import json
import sys
from copy import deepcopy
import traceback
import redis
from gearman import GearmanWorker, GearmanClient

class PeopleAccumulator():
	
	def __init__(self):
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		with open("./common/worker_name.config") as worker_names:
			self.worker_name = json.load(worker_names)
			
		self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
		self.all_calls_data = {}
		self.total_sources = 7
		self.ttl = 80000
		self.redis_key = "tata_people"
		self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.worker_name["people_accumulator"]),self.peopleAccumulator)
	
	def peopleAccumulator(self, gearman_job, job):
		try:
			data_dict = json.loads(job.data)
			ppt_found_flag = data_dict.get("ppt_found", False)
			ppt_flag = data_dict.get("ppt_flag", False)
			data = data_dict["data"]
			data.update({"ppt_found" : ppt_found_flag})
			data.update({"ppt_flag" : ppt_flag})
			data.update({"fresh_data" : data_dict["fresh_data"]})
			total_calls = data_dict["total_calls"]
			self.total_sources = total_calls
			socket_id = data_dict["socket_id"]
			source = data["source_name"]
			print "Call Received For ::: ",source
			
			timestamp = data_dict["timestamp"]
			unique_id = str(socket_id) + "_" + str(timestamp)
			
			redis_data = self.getRedisData(unique_id)
			if unique_id not in self.all_calls_data: self.all_calls_data = redis_data
			if unique_id not in redis_data: redis_data[unique_id] = {}
			if unique_id not in self.all_calls_data:  self.all_calls_data[unique_id] = {}
	
			redis_data[unique_id][source] = data
			self.all_calls_data[unique_id][source] = data
			# print "unique_id---->", unique_id
			# print self.all_calls_data[unique_id].keys(), self.total_sources
			self.redis_obj.setex(self.redis_key, self.ttl, json.dumps(redis_data))
			# if len(self.all_calls_data[unique_id].keys()) == self.total_sources:
			data_dict[unique_id] = self.all_calls_data[unique_id]
			data_dict["unique_id"] = unique_id
				# print "*"*50
				# print json.dumps(data_dict, indent = 4)
				# print "*"*50
				
			data_dict.update({"call_from": "accumulator"})
			data_dict.update({"company_dict" : data_dict['company_dict']})
			data_dict.update({"worker_data" : data_dict.get("worker_data", {})})
			if "data" in data_dict: 	#removing redundent key before sending to sender
				del data_dict["data"]
			# print "call sent to ",str(self.worker_name["people_sender"]),"\n"
			if len(self.all_calls_data[unique_id].keys()) == self.total_sources:
				data_dict["endmost"] = True
				self.gm_client.submit_job(str(self.worker_name["people_sender"]), json.dumps(data_dict), background= True)
				print "::----ALL---->>"
				self.clearRedisData(unique_id)
			else:
				data_dict["endmost"] = False
				self.gm_client.submit_job(str(self.worker_name["people_sender"]), json.dumps(data_dict), background= True)
				print "pending ::----------->>",total_calls-len(self.all_calls_data[unique_id].keys())
		except Exception:
			print "ERROR in peopleAccumulator\n",traceback.format_exc()
		return json.dumps({})

	def clearRedisData(self, unique_id):
		self.all_calls_data = {}
		redis_data = self.getRedisData(unique_id)
		del redis_data[unique_id]
		self.redis_obj.setex(self.redis_key, self.ttl, json.dumps(redis_data))

	def getRedisData(self, key_in_redis):
		redis_data = {}
		if self.redis_obj.exists(self.redis_key):
			redis_data = json.loads(self.redis_obj.get(self.redis_key))
		return redis_data

if __name__ == '__main__':
	obj = PeopleAccumulator()
	PeopleAccumulator().gm_worker.work()
	