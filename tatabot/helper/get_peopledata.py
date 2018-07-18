import json
import re
import traceback
import requests
import random
from unidecode import unidecode
from copy import deepcopy

class getPersonFeatures():
	def __init__(self):
		self.catched_keys = []
		self.pattern_keys = []
		self.matched_syn = {}
		self.key_syn = {
			'exec_summary': 'Executive Summary',
			'img_url': 'Image link',
			'linkedin': 'Linkedin Id',
			'twitter_id': 'Twitter id',
			'followers_count': 'Followers count',
			'twitter_name': 'Twitter Name',
			'twitter_details': 'Twitter Details',
			'company_industry': 'Industry',
			'birth_date': 'Birth Date',
			'birth_place': 'Birth Place',
			'birth_name': 'Birth Name',
			"issue_date": "Issue Date"
		}
		self.feedback_btn = """<div class="like-btn"><a href="" class="up-btn" data-value="{tab_name}" data-toggle="modal" data-target="#feedback_modal" data-key='{data_key}' data-type='{data_type}'><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href=""class="down-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='{data_key}' data-type='{data_type}'><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>"""
		with open('tatabot/helper/linked_in_syn.json', 'r') as fr:
			self.syn_data = json.load(fr)
			self.verify_keys = [new_val for key in self.syn_data if key not in ["profile","personal_details"] for new_val in self.syn_data[key]]
		self.pattern_responder = {"education": "<b>Education details: </b>",
								  "membership": "<b>Membership details: </b>",
								  "profile": "<b>Profile details: </b>",
								  "skills": "<b>Skill details: </b>",
								  "website": "<b>Website: </b>",
								  "honors": "<b>Honors: </b>",
								  "publications": "<b>Publications: </b>",
								  "friends_count": "<b>Total friends in twitter: </b>",
								  "linkedin":"<b>Linkedin id: </b>",
								  "experience": "<b>Experience details: </b>",
								  "email": "<b>Email id: </b>",
								  "followers_count":"<b>Total followers in twitter: </b>",
								  "exec_summary":"<b>Executive Summary: </b>",
								  "tweets":"<b>Latest tweets: </b>",
								  "position":"<b>Designation: </b>",
								  "twitter_details":"<b>Twitter details: </b>",
								  "news":"<b>Latest News details: </b>",
								  "twitter_id":"<b>Twitter ID: </b>",
								  "twitter_name":"<b>Twitter name: </b>",
								  "influencer":"<b>Linkedin influencer: </b>",
								  "tweet":"<b>Latest tweets available: </b>",
								  "tweets":"<b>Latest tweets available: </b>",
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

	def getResponse(self, query, redis_data, json_data, proactive_flag=False):
		query = query.lower()
		query = re.sub(r"[^a-z0-9' ]", ' ', query)
		query = re.sub(r'\s+', ' ', query)
		self.catched_keys = []
		self.pattern_keys = []
		self.matched_syn = {}
		attributes = {
			"json_type": "person_profile",
			"attributes_data": {
				"inner_keys": []
			}
		}
		data_json = {}
		temp_to_send = {}
		alice_reply = []
		alice_dict = {}
		twitter_analysis_keys = ["hashtags_most_used", "most_retweeted", "word_cloud_link"]
		who_list = ['can you tell me who', 'tell me who', 'tell who', 'can you tell who']
		try:
			if redis_data["person_name"]:
				redis_person_name = re.sub(r'\s+', ' ',re.sub(r"[^a-z0-9' ]", ' ',redis_data["person_name"]))
				if str(redis_person_name).strip().lower() == str(query).strip().lower():
					query = "details of " + redis_person_name

			if json_data and json_data.get("info",{}):
				flatten_data = self.flattenDict(json_data['info'])
				flatten_data = self.modify_flatten_data(flatten_data)
				# print json.dumps(flatten_data, indent =4)
				match_data = {}
				temp_resp = ""
				for key in self.syn_data:
					temp_alice_resp = ""
					keyz = []
					temp_keyz = self.syn_data[key]
					for val in temp_keyz:
						val = re.sub(r"[^a-z0-9' ]", ' ', val)
						val = re.sub(r'\s+', ' ', val)
						keyz.append(val)
					# print json.dumps(keyz, indent=4)
					# flag, temp_resp = self.directAlice(query, key, keyz, flatten_data)
					# if flag and temp_resp:
					# 	for val in temp_resp:
					# 		temp_alice_resp += val + '<br><br>'
					# 	alice_dict[key] = temp_alice_resp
					flag = False
					if not flag:
						match_data = self.synMatch(query, key, keyz, flatten_data)
						if match_data:
							temp_to_send[key] = match_data

			to_send_key = [key for key in self.matched_syn if not re.search(self.matched_syn[key], " ".join(set(self.matched_syn.values()) - set([self.matched_syn[key]])))]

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
					if al.strip():
						alice_reply.append(al)

			if not alice_reply and any(map(lambda x: x in twitter_analysis_keys and x not in ["word_cloud_link"], temp_to_send)):
				alice_reply.append("Here is the twitter analysis.")
			for key in alice_dict:
				if alice_dict[key] and key in to_send_key:
					alice_reply.append(alice_dict[key])
			empty_key = [any_key for any_key in self.catched_keys if any_key not in self.pattern_keys and any_key not in temp_to_send]
			# print "self.catched_keys: ",self.catched_keys
			empty_key = list(set(empty_key))
			if (set(["profile","personal_details"]) <= set(self.catched_keys) and set(empty_key) < set(["profile","personal_details"])) or (set(["experience","volunteer_experience"]) <= set(self.catched_keys) and set(empty_key) < set(["experience","volunteer_experience"])):
				empty_key = []

			if (query.startswith('who') or re.search(r''+'|'.join(who_list), query)):
				self.catched_keys.append("position")
				if json_data and 'info' in json_data and json_data['info']['profile']["position"]:
					position = json_data['info']['profile']["position"]
					if re.findall(r'(.+)(?: at |,| of )',position):
						position = re.findall(r'(.+)(?: at |,| of )',position)[0]
					alice_reply.insert(0,(str(json_data["name"]).title() + " is " + position + ' of ' + str(json_data["company"]).title()))
				else:
					empty_key.append("position")

			if not proactive_flag and empty_key:
				if any(map(lambda x: x in twitter_analysis_keys,empty_key)): empty_key = list(set(empty_key) - set(twitter_analysis_keys)) + ["twitter_analysis"]
				empty_key = map(lambda x:x.replace('_',' ').title(), empty_key)
				alice_reply.append("Sorry, currently I don't have " + ", ".join(empty_key) + " details of " + json_data["name"].title())
		except Exception:
			print "Exception in getInfo", traceback.format_exc()
			print traceback.format_exc()

		data_keys = list(set(alice_dict.keys() + self.catched_keys))
		if any(map(lambda x: x in twitter_analysis_keys,data_keys)): data_keys = list(set(data_keys) - set(twitter_analysis_keys)) + ["twitter_analysis"]
		attributes["attributes_data"]["inner_keys"].extend(deepcopy(data_keys))
		response_text = "<br>".join(alice_reply)
		response_text = re.sub(r'^<br>|<br>$','',response_text)
		if response_text and not response_text.startswith("Sorry") and not redis_data["show_not_this_company"] and not json_data.get("update_profile", False):
			heading = "Showing you the information about "+'<b>'+str(json_data.get("name","")).title()+'</b>' + " of "+ '<b>' +  str(json_data.get("company","")).title() + '</b> '
			response_text = heading + "<br><br> " + response_text
		if not response_text and not proactive_flag:
			if redis_data["person_name"]:
				response_text = random.choice(["Sorry, I am not able to get the profile of {}","Sorry, I could not find the details of {}"]).format(redis_data["person_name"])
			else:
				response_text = "Sorry, no data found for your search criteria. Please rephrase your criteria."
		return response_text, data_keys, attributes, data_json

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
		except Exception:
			print "Exception in directAliceMatch", traceback.format_exc()
			print traceback.format_exc()
		return return_flag, temp_resp

	def synMatch(self, query, key, keyz, flatten_data):
		to_send = ""
		people_id = "not_found"
		previous_to_send = ""
		button_htm = self.feedback_btn.format(tab_name="people", data_key=people_id, data_type=people_id)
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
						if "friends_count" in flatten_data[key]:
							del flatten_data[key]["friends_count"]

						for k,v in flatten_data[key].iteritems():
							if v and isinstance(v, list) and (all(isinstance(x, str) for x in v) or all(isinstance(x, unicode) for x in v)):
								if k in self.key_syn:
									to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   '
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   '
								# for val in v:
								to_send += ' , '.join([str(unidecode(val)) for val in v])
								if to_send:
									to_send += '<br>'
							elif v and isinstance(v, list) and not all(isinstance(x, str) for x in v):
								if v and isinstance(v, list) and all(isinstance(x, dict) for x in v):
									if key == "twitter_details" and k == "tweets":
										to_send += "<br>" + self.pattern_responder["tweets"] + "<br>"
									for val in v:
										for k,temp_v in val.iteritems():
											if v and k in self.key_syn:
												to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   ' + str(unidecode(temp_v)) + '<br>'
											else:
												to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(unidecode(temp_v)) + '<br>'
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(v) + '<br>'

							elif v and isinstance(v, dict):
								to_send += '<b>' + str(unidecode(k.title())) + '</b>:<br>'
								for key_name, value in v.iteritems():
									to_send += str(unidecode(key_name)) + ':   ' + str(value) + '<br>'

							elif v and isinstance(v, int):
								to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(v) + '<br>'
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
										to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   ' +  str(unidecode(v)) + '<br>'
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(unidecode(v)) + '<br>'

							# if key == "twitter_details" and to_send:
							# 	to_send += "<br>"
						# break
						if key == "profile":
							personal_attributes = flatten_data.get("personal_attributes",[])
							if personal_attributes: to_send += '''<b>Personal Attributes</b>: <ul style="margin:0;">''' + "".join(map(lambda x: "<li>"+x+"</li>",personal_attributes)) + "</ul><br>"

					if key in flatten_data and flatten_data[key] and not to_send and isinstance(flatten_data[key], list) and isinstance(flatten_data[key][0], dict):
						for val in flatten_data[key]:
							for k,v in val.iteritems():
								if v and isinstance(v,str) or isinstance(v,unicode):
									if k not in ["company_logo","institute_logo","description","authority_logo","sort_date"]:
										if k in self.key_syn:
											to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   ' + str(unidecode(v)) + '<br>'
										else:
											to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(unidecode(v)) + '<br>'
								if v and isinstance(v, list) and (all(isinstance(x, str) for x in v) or all(isinstance(x, unicode) for x in v)):
									if k in self.key_syn:
										to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   '
									else:
										to_send += '<b>' + str(unidecode(k.title())) + '</b>:   '
									# for val in v:
									to_send += ' , '.join([str(unidecode(val)) for val in v])
									if to_send:
										to_send += '<br>'
								# if v and k in ["company_logo","institute_logo"]:
								# 	img_url = v.rstrip('/')
								# 	img_validate = requests.get(img_url)
								# 	if img_validate.status_code == 200:
								# 		logo_div = '<a href="'+str(img_url)+'" target="_blank"><img src="'+str(img_url)+'" style="width:75px;height:75px;"></a>'
							if to_send:
								to_send += "<br>"
					if not to_send and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						for val in flatten_data[key]:
							to_send += str(unidecode(val)) + '<br>'
						# break
					if not to_send and key in flatten_data and flatten_data[key] and (isinstance(flatten_data[key], str) or isinstance(flatten_data[key], unicode)):
						to_send += str(unidecode(flatten_data[key])) + '<br>'
					if img_url_div:
						to_send = img_url_div + "<br>" + to_send
					if to_send and previous_to_send != to_send:
						to_send = re.sub(r'^(?:\<br\/?\>){1,}|(?:\<br\/?\>){1,}$','',to_send.strip())
						to_send = '<div class="answer-div">' + to_send + button_htm + "</div>"
						previous_to_send = to_send
		except Exception:
			print "Exception in synMatch", traceback.format_exc()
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

	def get_updated_profile_response(self, bot_json, response_text, redis_data):
		if bot_json.get("old_data",{}):
			old_data = bot_json["old_data"]
			new_data = bot_json["data"]
			print "CHECKING NEW DATA"
			response_text, flag = self.check_new_data(old_data,new_data, redis_data)
			if flag:
				redis_data["proactive_selected_person"] = []
				redis_data["fetched_data"]["person_profile"] = {}
				redis_data["proactive_questions"] = dict(filter(lambda x:x[1]["attributes"]["json_type"] != "person_profile", redis_data["proactive_questions"].items()))
		else:
			response_text = "I have extracted following information based on currently available data.<br>" + response_text
		return response_text, redis_data

	def check_new_data(self, old_data, new_data, redis_data):
		flag = False
		response_text = ""
		ignore_keys = ["profile","contact","twitter_details","interests","influencers","given","linkedin_activity","comments","groups","word_cloud_link","received","companies","sort_date"]
		nonimp_keys_list = ["link","period","description","institute_logo","location","company_industry","company_logo","relationship","authority_logo","contributors","inventors","image_link","linkedin_link","num_likes","num_comments","num_shares","sort_date"]

		old_data = self.modify_flatten_data(self.flattenDict(old_data["info"]))
		old_data = {k:v for k,v in old_data.items() if k not in ignore_keys}

		new_data = self.modify_flatten_data(self.flattenDict(new_data["info"]))
		new_data = {k:v for k,v in new_data.items() if k not in ignore_keys}

		new_fields = {k:v for k,v in new_data.items() if k not in old_data.keys()}
		new_data = {k:v for k,v in new_data.items() if k in old_data.keys()}
		for key, value in old_data.items():
			if key in new_data:
				if isinstance(value,str) or isinstance(value,unicode) and value != new_data[key]:
					new_fields.update({key:new_data[key]})
				elif isinstance(value,list):
					if (isinstance(value[0],str) or isinstance(value[0],unicode)) and set(new_data[key]) - set(value):
						new_fields.update({key: list(set(new_data[key]) - set(value))})
					if isinstance(value[0],dict):
						old_data_keys = filter(lambda x:x not in nonimp_keys_list, value[0].keys())
						old_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in old_data[key]]
						new_compared_dicts = [{k:v for k,v in d.items() if k in old_data_keys} for d in new_data[key]]
						newly_crawled_dicts = filter(lambda x:x not in old_compared_dicts,new_compared_dicts)
						if newly_crawled_dicts:
							new_fields.update({key: newly_crawled_dicts})
				elif isinstance(value,dict):
					newly_crawled_keys = {k:v for k,v in new_data[key].items() if k not in value}
					if newly_crawled_keys:
						new_fields.update({key:newly_crawled_keys})
					for k,v in value.items():
						if new_data[key].get(k,{}):
							if isinstance(v,str) or isinstance(v,unicode) and v != new_data[key][k]:
								new_fields.update({key:{k:new_data[key][k]}})
							if isinstance(v,list) and (isinstance(v[0],str) or isinstance(v[0],unicode)) and set(new_data[key][k]) - set(v):
								new_fields.update({key:{k:list(set(new_data[key][k]) - set(v))}})

		if new_fields:
			new_fields = dict(filter(lambda x:x[0] in self.syn_data, new_fields.items()))
			json_data = {"info":new_fields, "name":redis_data["person_name"], "company":redis_data["company_name"]}
			query = " ".join(map(lambda x:random.choice(self.syn_data[x]),new_fields.keys()))
			response_text, _, _, _ = self.getResponse(query, redis_data, json_data, proactive_flag=True)
		if response_text:
			response_text = "Following details has been updated for {}<br>".format(redis_data["person_name"]) + response_text
			flag = True
		else:
			# response_text = "Tried to update profile of {} but nothing new information found.".format(redis_data["person_name"])
			response_text = "DONT_SEND_TO_DECIDER"
		return response_text, flag

if __name__ == '__main__':
	get_obj = getPersonFeatures()
	data = json.load(open("/home/shashank/projects/tcs_communication/tata/tatabot/helper/sample_person_profile.json"))
	redis_data = {"person_name":"julie woods-moss","show_not_this_company":False}
	while True:
		q = raw_input("\nEnter Query: ")
		get_obj.getResponse( q, redis_data, data, True)
