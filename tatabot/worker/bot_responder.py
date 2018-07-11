import json
import traceback
import redis
from gearman import GearmanClient, GearmanWorker
from tatabot.worker.common_scripts import CommonScripts
from common.platform_redis import PlatfromCacheDb
from heatmap.sfdc_authentication import checkAccess
from tatabot.proactive_feature.proactive_questions import SuggestQuest
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

class BotResponder(object):

	def __init__(self):
		self.ttl = 80000
		with open("./web/config.json","r") as config_file:
			self.config = json.load(config_file)
		with open("tatabot/worker_name.config","r") as config_file:
			self.worker_name_config = json.load(config_file)
		self.debug = 1
		self.proactive_obj = SuggestQuest()
		self.common_scripts = CommonScripts()
		self.cache_obj = PlatfromCacheDb()
		self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
		self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.config["bot_responder"]), self.botResponder)
		self.telegram_alarm = TelegramAlarm()

	def telegramAlert(self,error):
		error_dict = {"worker_name" : str(self.config["bot_responder"]), "error_desc" : str(error)}
		if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)

	def botResponder(self, gjob, gdata):
		print "inside botResponder"
		bot_json = json.loads(gdata.data)
		send_to_ui = False
		data = bot_json["data"]
		tab_name = bot_json["tab_name"]
		socket_id = bot_json["socket_id"]
		channel = bot_json.get("channel","")
		if bot_json.get("query", "") == "downvote_feedback_call":
			send_to_ui = True
		if data.get("update_profile",False) and bot_json.get("old_data",{}):
			send_to_ui = True
		redis_data = self.getRedisData(socket_id)
		comp_data = redis_data["company_dict"]
		# query_details = redis_data["query_details"]
		# print json.dumps(bot_json["query_details"],indent=4)
		if not bot_json["query_details"]: print "####### ERROR ###### Not receiving query details from sender"
		query_details = bot_json["query_details"] #getting query details in flow
		query_details["data_json"] = bot_json["data"]
		query_details["replica_data"] = bot_json["replica_data"]
		query_details["company_id"] = bot_json["company_id"]
		user_query = query_details["query"] if "query" in query_details else bot_json["query"]
		# user_query = redis_data["query_context"]
		print "\nChannel: ", channel
		print "Query: ", user_query
		print "Tab Name: ", tab_name
		response_text = ""

		company_id = ""
		if comp_data:
			company_id = comp_data[0]["id"]

		if "person_ppt_call" in bot_json and bot_json["person_ppt_call"]:
			data_to_send = {
				"name": redis_data.get("person_name",""),
				"user_type":bot_json.get("user_type", "analyst"),
				"company": comp_data[0].get("company_name",""),
				"query": redis_data["query_details"],
				"session_id" : socket_id,
				"company_id" : comp_data[0].get("id",""),
				"background" : True,
				"person_ppt_call": True,
				"channel": channel
			}
			print "Name: ", data_to_send["name"]
			print "Company: ",data_to_send["company"]
			print "Calling profile_finder_active to get person_ppt..."
			self.gm_client.submit_job(str(self.worker_name_config["person_2"]), json.dumps(data_to_send), background = True)

		else:
			try:
				if tab_name in self.common_scripts.callFeatureFunc:
					if "user_id" not in query_details: "******IMPORTANT****** Not getting user_id, handled error but need to make changes in " + tab_name + " sender"
					addition_needs = {"channel":channel,"sfdc_authentication":checkAccess(query_details.get('user_id',0))}
					if tab_name == "person_profile":
						response_text, catched_keywords, redis_data["query_details"]["attributes"], _ = self.common_scripts.callFeatureFunc[tab_name](user_query, redis_data, data)
						if data.get("update_profile", False):
							response_text, redis_data = self.common_scripts.person_feature_obj.get_updated_profile_response(bot_json, response_text, redis_data)
						redis_data = self.proactive_obj.proactiveFeatures(tab_name, company_id, comp_data, catched_keywords, "",redis_data,addition_needs)
					elif tab_name == "people":
						if redis_data["company_dict"]:
							response_text, redis_data, catched_keywords, query_details["data_json"], query_details["attributes"] = self.common_scripts.callFeatureFunc[tab_name](data, redis_data, user_query, socket_id,addition_needs)
							redis_data = self.proactive_obj.proactiveFeatures(tab_name, company_id, comp_data, catched_keywords, socket_id, redis_data,addition_needs)
							tab_name = query_details["attributes"]["json_type"] #tab_name might changes to person_profile

					elif tab_name in ["geographic","recent_development","heatmap"]:
						# redis_data["fetched_data"][tab_name] = data
						response_text, query_details["attributes"], catched_keywords, query_details["data_json"] = self.common_scripts.callFeatureFunc[tab_name](data, user_query, comp_data,addition_needs)
						redis_data = self.proactive_obj.proactiveFeatures(tab_name, company_id, comp_data, catched_keywords, "" ,redis_data,addition_needs)

					else:
						# redis_data["fetched_data"][tab_name] = data
						response_text, query_details["attributes"], catched_keywords = self.common_scripts.callFeatureFunc[tab_name](data, user_query, comp_data,addition_needs)
						redis_data = self.proactive_obj.proactiveFeatures(tab_name, company_id, comp_data, catched_keywords, "" ,redis_data,addition_needs)

				query_details["proactive_questions"] = redis_data["proactive_questions"]
				query_details["person_name"] = redis_data["person_name"]
				query_details["company_name"] = redis_data["company_name"]
				query_details["send_to_ui"] = send_to_ui
				# redis_data["query_details"] = query_details

				if redis_data["show_not_this_company"] and not data.get("update_profile",False):  # update_profile is used when person profile in mongo needs updation. And in this case, we have already shown NOT THIS COMPANY button to user
					not_this_company_button = '''<input class= 'company_list'  id= ' ''' +str("NOT THIS COMPANY")+ ''' ' comp-data= ' '''+str("NOT THIS COMPANY")+ ''' ' selection-type= 'not_this_company'  comp-name= ' ''' +str("Not This Company") + ''' ' type="button" value = 'Not This Company'/><br>'''
					not_this_comp_btn_resp = "Showing you result for <b>" + redis_data["company_name"] + "</b> " + not_this_company_button
					query_details["not_this_comp_btn_resp"] = not_this_comp_btn_resp
					if response_text and not response_text.startswith("DONT_SEND_TO_DECIDER") and not send_to_ui:
						# response_text = not_this_comp_btn_resp + response_text
						query_details["suggestions"] = True

				if not response_text == "DONT_SEND_TO_DECIDER":
					query_details["response_text"] = response_text
					query_details["classifier"] = tab_name
					query_details["tab_name"] = tab_name
					if response_text and query_details["classifier"] == "recent_development":
						redis_data, query_details = self.common_scripts.askNewsletterSub(redis_data, query_details, query_details["user_id"])
					# print json.dumps(query_details, indent=4)
					print "Submitting background job to decider.."

					self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(query_details), background = True)

			except Exception as e:
				print "Error in bot_responder:\n", traceback.format_exc()
				self.telegramAlert(e)
				query_details["response_text"] = ""
				self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(query_details), background = True)

		self.redis_obj.setex(socket_id, self.ttl, json.dumps(redis_data))
		print "Response: ", response_text
		print "---------------"*10
		return json.dumps({})

	def readRedisJson(self):
		with open("tatabot/db/redis_config_bot.json", "r") as f:
			return json.load(f)

	def getRedisData(self, session_id):
		redis_data = self.readRedisJson()
		redis_keys = self.redis_obj.keys(pattern = session_id)
		if session_id not in redis_keys:
			self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
		else:
			redis_data = json.loads(self.redis_obj.get(session_id))
		return redis_data

if __name__ == '__main__':

	print "waiting for call.."
	BotResponder().gm_worker.work()
