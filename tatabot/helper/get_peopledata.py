import json
import re
import redis
import traceback
import requests
import random
from socketIO_client import SocketIO
from unidecode import unidecode
from gearman import GearmanClient, GearmanWorker
from unidecode import unidecode
from fuzzywuzzy import fuzz

class getLinkedData():
	def __init__(self):
		self.ttl = 80000
		self.gm_client = GearmanClient(["localhost:4730"])
		self.catched_keys = []
		self.pattern_keys= []
		self.matched_syn = {}
		self.key_syn = {
			'exec_summary' : 'Executive Summary',
			'img_url' : 'Image link',
			'linkedin' : 'Linkedin Id',
			'twitter_id' : 'Twitter id',
			'followers_count' : 'Followers count',
			'twitter_name' : 'Twitter Name',
			'twitter_details' : 'Twitter Details',
			'company_industry' : 'Industry',
			'birth_date': 'Birth Date',
			'birth_place': 'Birth Place',
			'birth_name': 'Birth Name',
			"issue_date": "Issue Date"
		}
		with open("../../web/config.json","r") as config_file:
			self.config = json.load(config_file)
		with open("../worker_name.config","r") as config_file:
			self.worker_name_config = json.load(config_file)
		self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=11)
		self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
		self.gm_worker.register_task(str(self.worker_name_config["person_features"]) , self.getInfo)
		self.verify_keys = []
		self.pattern_responder = {"education": "<b>Education details: </b>  <br>",
								  "membership": "<b>Membership details: </b>  <br>",
								  "profile": "<b>Profile details: </b>  <br>",
								  "skills": "<b>Skill details: </b> <br>",
								  "website": "<b>Website: </b>  <br>",
								  "honors": "<b>Honors: </b>  <br>",
								  "publications": "<b>Publications: </b>  <br>",
								  "friends_count": "<b>Total friends in twitter: </b>  <br>",
								  "linkedin":"<b>Linkedin id: </b>  <br>",
								  "experience": "<b>Experience: </b>  <br>",
								  "email": "<b>Email id: </b>  <br>",
								  "followers_count":"<b>Total followers in twitter: </b> <br>",
								  "exec_summary":"<b>Executive Summary: </b>  <br>",
								  "tweets":"<b>Latest tweets: </b>  <br>",
								  "position":"<b>Designation: </b>  <br>",
								  "twitter_details":"<b>Twitter details: </b>  <br>",
								  "news":"<b>Latest News details: </b>  <br>",
								  "twitter_id":"<b>Twitter ID: </b>  <br>",
								  "twitter_name":"<b>Twitter name: </b>  <br>",
								  "influencer":"<b>Linkedin influencer: </b>  <br>",
								  "tweet":"<b>Latest tweets available: </b> <br>",
								  "tweets":"<b>Latest tweets available: </b> <br>",
								  "mobile":"<b>Mobile Number: </b>",
								  "phone": "<b>Phone Number: </b>",
								  "fax": "<b>Fax Number: </b>",
								  "address":"<b>Address: </b>",
								  "contact":"<b>Contact Details: </b>",
								  "personal_details": "<b>Personal details: </b>",
								  "patents": "<b>Patent details: </b>",
								  "volunteer_experience": "<b>Volunteer Experience: </b>",
								  "projects": "<b>Project details: </b>",
								  "languages": "<b>Languages: </b>",
								  "hobbies": "<b>Hobbies: </b>",
								  "certifications": "<b>Certifications: </b>"
								  # "hashtags_most_used":"<b>Most used hashtags are: </b>",
								  # "most_retweeted":"<b>Most retweeted twitter handles are: </b>",
								  # "word_cloud_link": "<b>Twitter Word Cloud: </b>"
								  }

	def getInfo(self, gearman_job, gearman_data):
	# def getInfo(self, query, json_data):
		attributes = {
			"json_type": "twitter_analysis",
			"attributes_data": {
				"inner_keys": []
			}
		}
		data_json = {}
		print "call received"
		gearman_json_data = json.loads(gearman_data.data)
		self.catched_keys = []
		self.pattern_keys= []
		self.matched_syn = {}
		to_remove = ['company_overview', 'name', 'description', 'company', 'img_url', 'twitter', 'address_dict']
		redis_data = gearman_json_data["redis_data"]
		session_id = gearman_json_data["session_id"]
		json_data = gearman_json_data["person_info"]
		redis_data["fetched_data"]["person_profile"] = json_data
		query_details = redis_data.get("query_details", {})
		query = query_details.get("query","")
		query_details["send_to_ui"] = gearman_json_data.get("send_to_ui", False)
		print "\n\nQuery: ", query
		query = query.lower()
		query = re.sub(r"[^a-z0-9' ]", ' ', query)
		query = re.sub(r'\s+', ' ', query)
		to_send = ""
		temp_to_send = {}
		alice_reply = []
		alice_dict = {}
		twitter_analysis_keys = ["hashtags_most_used", "most_retweeted", "word_cloud_link"]
		with open('linked_in_syn.json', 'r') as fr:
			syn_data = json.load(fr)
			self.verify_keys = [ new_val for key in syn_data if key not in ["profile","personal_details"] for new_val in syn_data[key]]
		try:
			if redis_data["person_name"]:
				redis_person_name = redis_data["person_name"]
				if str(redis_person_name).strip().lower() == str(query).strip().lower():
					query = "details of " + redis_person_name
				# elif fuzz.partial_token_sort_ratio(redis_person_name, query) > 90 or fuzz.token_set_ratio(redis_person_name, query) == 100:
				# 	query = "details of " + redis_person_name

			if json_data and 'info' in json_data:
				flatten_data = self.flattenDict(json_data['info'])
				flatten_data = self.modify_flatten_data(flatten_data)
				# print json.dumps(flatten_data, indent =4)
				with open('linked_in_syn.json', 'r') as fr:
					syn_data = json.load(fr)
				match_data = {}
				patterns = []
				temp_resp = ""
				for key in syn_data:
					temp_alice_resp = ""
					keyz = []
					temp_keyz = syn_data[key]
					for val in temp_keyz:
						val = re.sub(r"[^a-z0-9' ]", ' ', val)
						val = re.sub(r'\s+', ' ', val)
						keyz.append(val)
					# print json.dumps(keyz, indent=4)
					flag, temp_resp = self.directAlice(query, key, keyz, flatten_data)
					if flag and temp_resp:
						for val in temp_resp:
							temp_alice_resp += val + ' <br><br>'
						alice_dict[key] = temp_alice_resp
					if not flag:
						match_data  = self.synMatch(query, key, keyz, flatten_data)
						if match_data:
							temp_to_send[key] = match_data
	# 		[i for i in a if a[i] not in " ".join(set(a.values())-set([a[i]]))]
			to_send_key = [ key for key in self.matched_syn if not re.search(self.matched_syn[key] , " ".join(set(self.matched_syn.values()) - set([self.matched_syn[key]])))]

			if "twitter_details" in to_send_key:
				present_analysis_data = {k:flatten_data[k] for k in twitter_analysis_keys if k in flatten_data}
				to_send_key.extend(present_analysis_data.keys())
				temp_to_send.update(present_analysis_data)

			for key in temp_to_send:
				if temp_to_send[key] and key in to_send_key:
					al = ""
					if key in self.pattern_responder:
						al = self.pattern_responder[key] + ' ' + temp_to_send[key]
					if key in twitter_analysis_keys:
						attributes["attributes_data"]["inner_keys"].append(key)
						data_json[key] = flatten_data[key]

					# if not al:
					# 	new_key = key.replace('_',' ')
					# 	query =  new_key.upper() + ' ' + temp_to_send[key]
					# 	query = query.replace('!','.')
					# 	al = self.callAlice(str(query), topic = 'key_people')
					if al.strip():
						alice_reply.append(al)

			if not alice_reply and any(map(lambda x: x in twitter_analysis_keys, temp_to_send)):
				alice_reply.append("Here is the twitter analysis.")
			for key in alice_dict:
				if alice_dict[key] and key in to_send_key:
					alice_reply.append(alice_dict[key])
			empty_key = [any_key for any_key in self.catched_keys if any_key not in self.pattern_keys and any_key not in temp_to_send]
			# print "self.catched_keys: ",self.catched_keys
			empty_key = list(set(empty_key))
			if (set(["profile","personal_details"]) <= set(self.catched_keys) and set(empty_key) < set(["profile","personal_details"])) or (set(["experience","volunteer_experience"]) <= set(self.catched_keys) and set(empty_key) < set(["experience","volunteer_experience"])):
				empty_key = []
			for key in empty_key:
				new_key = key.replace('_',' ')
				alice_reply.append('Sorry no information available for {0}.'.format(new_key))

		except Exception:
			print "Exception in getInfo", traceback.format_exc()
			print traceback.format_exc()
		# print "\n"
		# print '\n\n'.join(alice_reply)
		self.emitToUi(alice_reply, session_id, json_data, query_details, redis_data, attributes, data_json)
		return json.dumps({"dummy_reply":alice_reply})

	def emitToUi(self, alice_reply, session_id, json_data, query_details, redis_data,  attributes, data_json):
		query = query_details.get("query","")
		query = query.lower()
		query = re.sub(r'\s+', ' ', query)
		query = query.strip()
		who_list = [ 'can you tell me who', 'tell me who', 'tell who', 'can you tell who']
		not_this_company_button = '''<input class= 'company_list'  id= ' ''' +str("NOT THIS COMPANY")+ ''' ' comp-data= ' '''+str("NOT THIS COMPANY")+ ''' ' selection-type= 'not_this_company'  comp-name= ' ''' +str("Not This Company") + ''' ' type="button" value = 'Not This Company'/><br>'''
		if (query.startswith('who') or re.search(r''+'|'.join(who_list), query)) and json_data and 'info' in json_data and json_data['info']['profile']["position"]:
			position = json_data['info']['profile']["position"]
			if re.findall(r'(.+)(?: at |,| of )',position):
				position = re.findall(r'(.+)(?: at |,| of )',position)[0]
			response_text = str(json_data["name"]).title() + " is " + position + ' of ' + str(json_data["company"]).title()
			if redis_data["show_not_this_company"]:
				response_text = "Showing you result for <b>" + json_data.get("company","") + "</b>: " + not_this_company_button + "<br><br>" + response_text

		elif "".join(alice_reply) and not "".join(alice_reply).startswith("Sorry") and json_data:
			heading = "Showing you the information about "+'<b>'+str(json_data.get("name","")).title()+'</b>' + " of "+ '<b>' +  str(json_data.get("company","")).title() + '</b> '
			if redis_data["show_not_this_company"]:
				response_text = heading + not_this_company_button + "<br><br> "+" <br><br> ".join(alice_reply)
			else:
				response_text = heading + "<br><br> "+" <br><br> ".join(alice_reply)
		else:
			response_text = "".join(alice_reply)
		if not response_text:
			response_text = "Sorry, no data found for your search criteria. Please rephrase your criteria."
			if redis_data["show_not_this_company"]:
				heading = "Showing you result for "+'<b>'+str(json_data.get("name","")).title()+'</b>' + " of "+ '<b>' +  str(json_data.get("company","")).title() + '</b> '
				response_text = heading + not_this_company_button + response_text
		if not redis_data["query_context"] : redis_data["query_context"] = query
		query_details["response_text"] = response_text
		response_text = self.patternCleaner(query_details)
		# response = dict( response_text = response_text, sessionId = session_id )
		print "Response:\n",response_text
		# print json.dumps(redis_data, indent=4)
		redis_data["query_details"] = query_details
		query_details["attributes"] = attributes
		query_details["data_json"] = data_json
		self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
		self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(query_details), background = True)
		print "------"*10
		# socketIO = SocketIO('localhost', "8077")
		# socketIO.emit("send_prsn_answer", query_details)
		# socketIO.disconnect()
		# del socketIO

	def responseGenerator(self, key, pattern, data_dict):
		pattern = pattern.strip().lower()
		function_dict = {
			"education": self.educationResp,
			"experience":self.experienceResp,
			"news":self.newsResp,
			"tweets":self.tweetsResp
		}
		response = function_dict[key](pattern)
		if response:
			try:
				if key == "experience" and pattern.startswith("present"):
					pattern = re.sub(r'\bpresent\b','', pattern)
					pattern = pattern.strip()
				keys_list = pattern.split()
				resp_values = [unidecode(data_dict[k]) for k in keys_list if k in data_dict]
				response = response.format(*resp_values)
			except Exception, e:
				print "Error in responseGenerator:\n", traceback.format_exc()
		return response

	def directAlice(self, query, key, keyz, flatten_data):
		return_flag = False
		temp_resp = []
		reply = ""
		try:
			for check_key in keyz:
				pattern = ""
				if bool(re.search(r'\b' + str(check_key.lower()) + r'\b', query.lower())):
					if key == "profile" and "personal" in query.lower(): key = "personal_details"
					if key == "personal_details" and "professional" in query.lower(): key = "profile"
					self.matched_syn[key] = check_key
					if key == "education" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2 :
							self.pattern_keys.append(key)
							education_keys = [ "degree" ,"specialization" ,"institute" ,"year" ]
							return_flag = True
							for ed_val in flatten_data[key]:
								# catched_education_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in education_keys if check_val in ed_val and ed_val[check_val] ]
								catched_education_keys = [ check_val for check_val in education_keys if check_val in ed_val and ed_val[check_val] ]
								pattern = " ".join(catched_education_keys)
								reply = self.responseGenerator(key, pattern, ed_val)
								if reply.strip():
									temp_resp.append(reply)
								# reply = self.callAlice(pattern, topic = 'key_people')
								# if not reply.strip().startswith('0'):
								# 	temp_resp.append(reply)
					elif key == "experience" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2 :
							self.pattern_keys.append(key)
							return_flag = True
							experience_keys = [ "position" ,"company" ,"period" ,"year" ]
							for ed_val in flatten_data[key]:
								# catched_experience_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in experience_keys if check_val in ed_val and ed_val[check_val] ]
								catched_experience_keys = [ check_val for check_val in experience_keys if check_val in ed_val and ed_val[check_val] ]
								if 'year' in ed_val and ed_val['year'] and bool(re.search(r'present', ed_val['year'].lower())):
									pattern = " ".join(catched_experience_keys)
									pattern = 'PRESENT' + ' ' + pattern
								else:
									pattern = " ".join(catched_experience_keys)
								reply = self.responseGenerator(key, pattern, ed_val)
								if reply.strip():
									temp_resp.append(reply)
								# reply = self.callAlice(pattern, topic = 'key_people')
								# if not reply.strip().startswith('0'):
								# 	temp_resp.append(reply)
					elif key == "news" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2:
							self.pattern_keys.append(key)
							return_flag = True
							news_keys = [ "heading" ,"publish_date" ,"link" ]
							for ed_val in flatten_data[key]:
								# catched_news_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in news_keys if check_val in ed_val and ed_val[check_val] ]
								catched_news_keys = [ check_val for check_val in news_keys if check_val in ed_val and ed_val[check_val] ]
								pattern = " ".join(catched_news_keys)
								reply = self.responseGenerator(key, pattern, ed_val)
								if reply.strip():
									temp_resp.append(reply)
								# reply = self.callAlice(pattern, topic = 'key_people')
								# if not reply.strip().startswith('0'):
								# 	temp_resp.append(reply)
					elif key == "tweets" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2:
							self.pattern_keys.append(key)
							return_flag = True
							tweets_keys = [ "tweet" ,"time" ]
							for ed_val in flatten_data[key]:
								# catched_tweets_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in tweets_keys if check_val in ed_val and ed_val[check_val] ]
								catched_tweets_keys = [ check_val for check_val in tweets_keys if check_val in ed_val and ed_val[check_val] ]
								pattern = " ".join(catched_tweets_keys)
								reply = self.responseGenerator(key, pattern, ed_val)
								if reply.strip():
									temp_resp.append(reply)
								# reply = self.callAlice(pattern, topic = 'key_people')
								# if not reply.strip().startswith('0'):
								# 	temp_resp.append(reply)
		except Exception:
			print "Exception in directAliceMatch", traceback.format_exc()
			print traceback.format_exc()
		return return_flag, temp_resp

	def synMatch(self, query, key, keyz, flatten_data):
		to_send = ""
		people_id = "not_found"
		button_htm = """
				<div class="like-btn">
						<a href="" class="up-btn" data-value="people" data-toggle="modal" data-target="#feedback_modal" data-key='"""+people_id+"""' data-type='"""+people_id+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a>
						<a href=""class="down-btn" data-value="people" data-toggle="modal" data-target="#feedback_modal" data-key='"""+people_id+"""' data-type='"""+people_id+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a>
				</div>
					"""
		try:
			for check_key in keyz:
				if bool(re.search(r'\b' + str(check_key.lower()) + r'\b', query.lower())):
					if key == "profile" and "personal" in query.lower(): key = "personal_details"
					if key == "personal_details" and "professional" in query.lower(): key = "profile"
					if key in ["profile","personal_details"] and not set(query.split()).intersection(["personal","professional"]):
						splitted_query = query.lower().split()
						index_range = range(len(splitted_query))
						index = splitted_query.index(check_key.lower())
						previous_index, next_index = index-1, index+1
						if ((previous_index in index_range and splitted_query[previous_index] in self.verify_keys) or (next_index in index_range and splitted_query[next_index] in self.verify_keys)):
							break
						elif ((previous_index in index_range and not splitted_query[previous_index] in self.verify_keys) or (next_index in index_range and not splitted_query[next_index] in self.verify_keys)) and 'and' not in splitted_query and bool(set(splitted_query) & set(self.verify_keys)):
							break
					self.matched_syn[key] = check_key
					self.catched_keys.append(key)
					if "influencer" in flatten_data and key == "influencer":
						if flatten_data["influencer"] == 0:
							to_send = "No"
						elif flatten_data["influencer"] == 1:
							to_send = "Yes"
					if "phone" not in flatten_data and key == "phone" and "mobile" in flatten_data:
						key = "mobile"
						to_send = "Phone number is not available. But mobile number is " + ", ".join(flatten_data[key])
					if "mobile" not in flatten_data and key == "mobile" and "phone" in flatten_data:
						key = "phone"
						to_send = "Mobile number is not available. But phone number is " + ", ".join(flatten_data[key])

					img_url_div = ""

					if not to_send and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], dict):
						if "address_dict" in flatten_data[key]:
							del flatten_data[key]["address_dict"]
						if "word_cloud_link" in flatten_data[key]:
							del flatten_data[key]["word_cloud_link"]
						if "most_retweeted" in flatten_data[key]:
							del flatten_data[key]["most_retweeted"]
						if "hashtags_most_used" in flatten_data[key]:
							del flatten_data[key]["hashtags_most_used"]

						for k,v in flatten_data[key].iteritems():
							if v and isinstance(v, list) and (all(isinstance(x, str) for x in v) or all(isinstance(x, unicode) for x in v)):
								if k in self.key_syn:
									to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   '
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   '
								# for val in v:
								to_send += ' , '.join([str(unidecode(val)) for val in v])
								if to_send:
									to_send += ' <br>'
							elif v and isinstance(v, list) and not all(isinstance(x, str) for x in v):
								if v and isinstance(v, list) and all(isinstance(x, dict) for x in v):
									for val in v:
										for k,temp_v in val.iteritems():
											if v and k in self.key_syn:
												to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   ' + str(unidecode(temp_v)) + ' <br>'
											else:
												to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(unidecode(temp_v)) + ' <br>'
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(v) + ' <br>'

							elif v and isinstance(v, dict):
								to_send += '<b>' + str(unidecode(k.title())) + '</b>:<br>'
								for key_name, value in v.iteritems():
									to_send += str(unidecode(key_name)) + ':   ' + str(value) + ' <br>'

							elif v and isinstance(v, int):
								to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(v) + ' <br>'
								# print to_send
							elif v:
								if k in self.key_syn:
									if k == "img_url":
										if v:
											img_url = v.rstrip('/')
											img_validate = requests.get(img_url)
											if img_validate.status_code == 200:
												img_url_div = '<a href="'+str(img_url)+'" target="_blank"><img src="'+str(img_url)+'" style="width:75px;height:75px;"></a>'
									else:
										to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   ' +  str(unidecode(v)) + ' <br>'
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(unidecode(v)) + ' <br>'

							if key == "twitter_details" and to_send:
								to_send += "<br>"
						# break
						if key == "profile":
							personal_attributes = flatten_data.get("personal_attributes",[])
							if personal_attributes: to_send += '''<b>Personal Attributes</b>: <ul style="margin:0;">''' + "".join(map(lambda x: "<li>"+x+"</li>",personal_attributes)) + "</ul><br>"

					if key in flatten_data and flatten_data[key] and not to_send and isinstance(flatten_data[key], list) and isinstance(flatten_data[key][0], dict):
						for val in flatten_data[key]:
							for k,v in val.iteritems():
								if v and isinstance(v,str) or isinstance(v,unicode):
									if k not in ["company_logo","institute_logo","description","authority_logo"]:
										if k in self.key_syn:
											to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   ' + str(unidecode(v)) + ' <br>'
										else:
											to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(unidecode(v)) + ' <br>'
								if v and isinstance(v, list) and (all(isinstance(x, str) for x in v) or all(isinstance(x, unicode) for x in v)):
									if k in self.key_syn:
										to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   '
									else:
										to_send += '<b>' + str(unidecode(k.title())) + '</b>:   '
									# for val in v:
									to_send += ' , '.join([str(unidecode(val)) for val in v])
									if to_send:
										to_send += ' <br>'
								# if v and k in ["company_logo","institute_logo"]:
								# 	img_url = v.rstrip('/')
								# 	img_validate = requests.get(img_url)
								# 	if img_validate.status_code == 200:
								# 		logo_div = '<a href="'+str(img_url)+'" target="_blank"><img src="'+str(img_url)+'" style="width:75px;height:75px;"></a>'
							if to_send:
								to_send += " <br>"
					if not to_send and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						for val in flatten_data[key]:
							to_send += str(unidecode(val)) + ' <br>'
						# break
					if not to_send and key in flatten_data and flatten_data[key] and (isinstance(flatten_data[key], str) or isinstance(flatten_data[key], unicode)):
						to_send += str(unidecode(flatten_data[key])) + ' <br>'
					if img_url_div:
						to_send = img_url_div + "<br>"+ to_send
					if to_send:
						to_send = button_htm + "<br>" + to_send
		except Exception:
			print "Exception in synMatch", traceback.format_exc()
			print traceback.format_exc()
		return to_send

	def flattenDict(self, dict_data):
		output = {}
		for each in dict_data:
			# print json.dumps(dict_data[each], indent = 4)
			output[each] = dict_data[each]
			if dict_data[each] and isinstance(dict_data[each], dict):
				for key in dict_data[each]:
					output[key] = dict_data[each][key]
		output = self.clean_empty(output)
		# with open('example.json', 'w') as fr:
		# 	json.dump(output, fr, indent = 4)
		# print json.dumps(output, indent = 4)
		return output

	def clean_empty(self, d):
		if not isinstance(d, (dict, list)):
			return d
		if isinstance(d, list):
			return [v for v in (self.clean_empty(v) for v in d) if v]
		return {k: v for k, v in ((k, self.clean_empty(v)) for k, v in d.items()) if v}

	def callAlice(self, query, topic = "unknown"):
		result = "0"
		user_data = {'query':unidecode(query), 'topic':topic}
		job_request = self.gm_client.submit_job(str(self.config["alice"]), json.dumps(user_data))
		if job_request and job_request.complete:
			result = job_request.result
		return result

	def patternCleaner(self, response, channel = "ui"):
		patternResponse = response["response_text"]
		patternResponse = patternResponse.replace('([(','<')
		patternResponse = patternResponse.replace(')])','>')
		if "@" not in response["sessionId"]:
			patternResponse = patternResponse.replace('\n', '<br>')
		else:
			patternResponse = patternResponse.replace('<br>','\n')
		return patternResponse

	def educationResp(self, pattern):
		resp = ""
		eduRespMap = {
			"degree institute year":[
				"The person is {0} from {1} in {2}",
				"The person has degree of {0} from {1} in {2}",
				"The degree of person is {0} from the {1} completed in {2}"
			],
			"specialization institute year":[
				"The person has specialization in {0} from {1} in {2}",
				"The area of specialization of person is {0} from {1} in {2}",
				"Specialization area of person is {0} from the {1} completed in {2}"
			],
			"degree year":[
				"The person is {0} passed in {1}",
				"The person has degree of {0} which is completed in {1}"
			],
			"degree specialization":[
				"The person is {0} in {1}",
				"The person is {0} has done specialization in {1}",
				"The person completed {0} with area of specialization in {1}",
				"The person has degree of {0} and specialization in {1}"
			],
			"degree specialization institute":[
				"The person is {0} in {1} from {2}.",
				"The person is {0} has done specialization in {1} from {2}.",
				"The person completed {0} with area of specialization in {1} from {2}.",
				"The person has degree of {0} and specialization in {1} from {2}."
			],
			"degree specialization institute year":[
				"The person is {0} in {1} from {2} in {3}.",
				"The person is {0} has done specialization in {1} from {2} in {3}.",
				"The person completed {0} with area of specialization in {1} from {2} in {3}.",
				"The person has degree of {0} and specialization in {1} from {2} in {3}."
			],
			"degree institute":[
				"The person has degree of {0} from {1}",
				"The degree information of the person is {0} from {1}",
				"The person is {0} from {1}"
			],
			"specialization institute":[
				"The person is specialized in {0} from {1}",
				"The person has specialization in {0} from {1}",
				"The person has done specialization in {0} from {1}",
				"The person's area of specialization in {0} from {1}"
			],
			"specialization year":[
				"The person specialized in {0} in {1}",
				"The person specialized in {0} completed in {1}",
				"The person specialization in {0} in the year of {1}",
				"The person has done specialization in {0} in {1}",
				"The person has done specialization in {0} in the year of{1}",
				"The area of specialization in {0} in {1}"
			],
			"institute year":[
				"The person educated from {0} in {1}",
				"Person is educated from {0} in the year {1}",
				"The person completed the education from {0} in {1}",
				"Person has attendend {0} in the year {1}"
			],
			"institute":[
				"The person educated from {0}",
				"Person has attendend {0}"
			]
		}
		if pattern in eduRespMap:
			resp = random.choice(eduRespMap[pattern])
		return resp

	def experienceResp(self, pattern):
		resp = ""
		expRespMap = {
			"position company period year":[
					"The person worked as {0} in {1} for {2} from {3}.",
					"The person worked at {1} as {0} for {2} from {3}.",
					"The person served as {0} for {3} in {1} from {2}.",
					"He has been working as {0} in {1} for {2} from {3}."
			],
			"position company period":[
					"The person worked as {0} in {1} for {2}.",
					"The person worked at {1} as {0} for {2}.",
					"The person served as {0} for {2} in {1}.",
					"The person has been working as {0} in {1} for {2}."
			],
			"position company year":[
					"The person worked as {0} in {1} from {2}.",
					"The person worked at {0} in {1} from {2}.",
					"The person served as {0} from {2} in {1}.",
					"The person has been working as {0} in {1} from {2}."
			],
			"position company":[
					"The person worked as {0} at {1}.",
					"The person worked at {1} as {0}.",
					"The person served as {0} in {1}.",
					"The person has been working as {0} in {1}."
			],
			"present position company period year":[
					"The person has been working as {0} in {1} for {2} from {3}.",
					"The person is working at {1} as {0} for {2} from {3}."
			],
			"present position company period":[
					"The person has been working as {0} in {1} for {2}.",
					"The person is working at {1} as {0} for {2}."
			],
			"present position company year":[
					"The person is working as {0} in {1} from {2}.",
					"The person has been working as {0} in {1} from {2}.",
					"The person is serving as {0} from {2} in {1}."
			],
			"present position company":[
					"The person is working as {0} at {1}.",
					"The person is working at {1} as {0}.",
					"The person has been working as {0} in {1}."
			]
		}
		if pattern in expRespMap:
			resp = random.choice(expRespMap[pattern])
		return resp

	def newsResp(self, pattern):
		resp = ""
		newsRespMap = {
			"heading publish_date link":[
				  "News: ([(br)]) {0} and is published in {1} and you can read more at {2}",
				  "Latest News regarding this person: ([(br)]){0} and is published in {1} and you can read more at {2}",
				  "Latest News invloving this person: ([(br)]){0} which is published in {1} read more at {2}",
				  "Latest News about this person: ([(br)]){0} published in {1} for more information {2}"
			],
			"heading publish_date":[
				  "News: ([(br)]) {0} and is published in {1}",
				  "Latest News regarding this person: ([(br)]){0} and is published in {1}",
				  "Latest News invloving this person: ([(br)]){0} which is published in {1}",
				  "Latest News about this person: ([(br)]){0} published in {1}"
			],
			"heading link":[
				  "News: ([(br)]) {0} and you can read more at {1}",
				  "Latest News regarding this person: ([(br)]){0} and you can read more at {1}",
				  "Latest News invloving this person: ([(br)]){0}  read more at {1}",
				  "Latest News about this person: ([(br)]){0}  for more information {1}"
			],
			"heading":[
				  "News: ([(br)]) {0}",
				  "Latest News regarding this person: ([(br)]){0}",
				  "Latest News invloving this person: ([(br)]){0}",
				  "Latest News about this person: ([(br)]){0}"
			]
		}
		if pattern in newsRespMap:
			resp = random.choice(newsRespMap[pattern])
		return resp

	def tweetsResp(self,pattern):
		resp = ""
		tweetsRespMap = {
			"tweet time":[
			"([(b)])Latest tweets available are([(/b)]): ([(br)]){0} and it was tweeted at {1}."
			],
			"tweet":[
			"([(b)])Following are the latest tweets([(/b)]): ([(br)]){0}"
			]
		}
		if pattern in tweetsRespMap:
			resp = random.choice(tweetsRespMap[pattern])
		return resp

	def modify_flatten_data(self, flatten_data):
		wikidata = flatten_data.get("infobox",{})
		hobbies = ", ".join(flatten_data.get("hobbies",[]))
		languages = flatten_data.get("languages",[])
		languages.extend(wikidata.get("languages","").split(","))
		languages = ", ".join(filter(None,[i.strip().lower() for i in languages]))
		personal_data = {k:v for k,v in wikidata.iteritems() if k in ["birth_date","birth_place","birth_name","nickname","spouse","children","religion","lifestyle","nationality"]}

		if hobbies: personal_data.update({"Hobbies & Interests": hobbies})
		if languages: personal_data.update({"languages": languages })

		if personal_data and len(personal_data.keys())>1:
			flatten_data.update({"personal_details": personal_data})
		return flatten_data

if __name__ == '__main__':
	get_obj = getLinkedData()
	print "waiting for call..."
	get_obj.gm_worker.work()
	# data = json.load(open("/home/shashank/projects/tcs_communication/tata/tatabot/helper/sample_person_profile.json"))
	# while True:
	# 	q = raw_input("\nEnter Query: ")
	# 	get_obj.getInfo(q, data)
