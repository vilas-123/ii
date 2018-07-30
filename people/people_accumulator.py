import json
import traceback
import redis
from gearman import GearmanWorker, GearmanClient
from copy import deepcopy

class PeopleAccumulator():

	def __init__(self):
		with open("./web/config.json") as filename:
			self.config = json.load(filename)

		self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=1)
		self.ttl = 80000
		self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task("tata_people_accumulator", self.peopleAccumulator)

	def peopleAccumulator(self, gearman_job, job):
		try:
			data_dict = json.loads(job.data)
			data = data_dict["data"]
			# data_dict["call_from"] = "accumulator"
			crawler_name = data_dict["crawler_name"]
			unique_id = data_dict["unique_id"]
			print "Call Received For ::: ", crawler_name
			redis_data = self.getRedisData(unique_id)
			redis_data[crawler_name] = data
			data_dict[unique_id]["data"] = redis_data
			total_sources = data_dict["people_sources"]

			if len(total_sources) - len(redis_data.keys()) == 0:
				data_dict["endmost"] = True

				self.gm_client.submit_job("tata_people_sender", json.dumps(data_dict), background= True)
				print "::----ALL---->>"
				self.redis_obj.delete(unique_id+"_tata_people")
			else:
				data_dict["endmost"] = False
				import pdb; pdb.set_trace()

				self.gm_client.submit_job("tata_people_sender", json.dumps(data_dict), background= True)
				self.redis_obj.setex(unique_id+"_tata_people", self.ttl, json.dumps(redis_data))

		except Exception:
			print "ERROR in peopleAccumulator\n",traceback.format_exc()
		return ""

	def getRedisData(self, key_in_redis):
		redis_data = {}
		if self.redis_obj.exists(key_in_redis+"_tata_people"):
			redis_data = json.loads(self.redis_obj.get(key_in_redis+"_tata_people"))
		return redis_data

if __name__ == '__main__':
	PeopleAccumulator().gm_worker.work()
