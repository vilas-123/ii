import json
import re
import redis
import traceback
import requests
from socketIO_client import SocketIO
from unidecode import unidecode
from gearman import GearmanClient, GearmanWorker
from unidecode import unidecode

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
			'twitter_details' : 'Twitter Details'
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
		self.pattern_responder = {"education": "<b>Education details </b>:  <br>",
								  "membership": "<b>Membership details </b>:  <br>",
								  "profile": "<b>Profile details </b>:  <br>",
								  "skills": "<b>Skill details </b>: <br>",
								  "website": "<b>Website </b>:  <br>",
								  "honors": "<b>Honors </b>:  <br>",
								  "publications": "<b>Publications </b>:  <br>",
								  "friends_count": "<b>Total friends in twitter </b>:  <br>",
								  "linkedin":"<b>Linkedin id </b>:  <br>",
								  "experience": "<b>Experience </b>:  <br>",
								  "email": "<b>Email id </b>:  <br>",
								  "followers_count":"<b>Total followers in twitter are</b>: <br>",
								  "exec_summary":"<b>Executive Summary is</b>:  <br>",
								  "tweets":"<b>Latest tweets are</b>:  <br>",
								  "position":"<b>Designation is</b>:  <br>",
								  "twitter_details":"<b>Twitter details are</b>:  <br>",
								  "news":"<b>Latest NEWS details are</b>:  <br>",
								  "twitter_id":"<b>Twitter ID is</b>:  <br>",
								  "twitter_name":"<b>Twitter name is</b>:  <br>",
								  "influencer":"<b>Linkedin influencer</b>:  <br>",
								  "tweet":"<b>Latest tweets available are</b>: <br>"}
				
	def getInfo(self, gearman_job, gearman_data):
	# def getInfo(self, query, json_data):
		print "call received"
		gearman_json_data = json.loads(gearman_data.data)
		self.catched_keys = []
		self.pattern_keys= []
		self.matched_syn = {}
		to_remove = ['company_overview', 'name', 'description', 'company', 'img_url', 'twitter']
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
		with open('linked_in_syn.json', 'r') as fr:
			syn_data = json.load(fr)
			self.verify_keys = [ new_val for key in syn_data if key != "profile" for new_val in syn_data[key]]
		try:
			if redis_data["person_name"] and str(redis_data["person_name"]).strip().lower() == str(query).strip().lower():
				query = "details of " + query
			if json_data and 'info' in json_data:
				flatten_data = self.flattenDict(json_data['info'])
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
					keyz = list(set(keyz) - set(to_remove))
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

			for key in temp_to_send:
				if temp_to_send[key] and key in to_send_key:
					al = ""
					if key in self.pattern_responder:
						al = self.pattern_responder[key] + ' ' + temp_to_send[key]
					if not al:
						new_key = key.replace('_',' ')
						query =  new_key.upper() + ' ' + temp_to_send[key]
						query = query.replace('!','.')
						al = self.callAlice(str(query), topic = 'key_people')
					if not al.strip().startswith("0"):
						alice_reply.append(al)
			for key in alice_dict:
				if alice_dict[key] and key in to_send_key:
					alice_reply.append(alice_dict[key])
			empty_key = [any_key for any_key in self.catched_keys if any_key not in self.pattern_keys and any_key not in temp_to_send]
			# print "self.catched_keys: ",self.catched_keys
			empty_key = list(set(empty_key))
			for key in empty_key:
				new_key = key.replace('_',' ')
				alice_reply.append('Sorry no information available for {0}.'.format(new_key))
			
		except Exception:
			print "Exception in getInfo", traceback.format_exc()
			print traceback.format_exc()
		# print "\n"
		print '\n\n'.join(alice_reply)
		self.emitToUi(alice_reply, session_id, json_data, query_details, redis_data)
		return json.dumps({"dummy_reply":alice_reply})

	def emitToUi(self, alice_reply, session_id, json_data, query_details, redis_data):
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
				response_text = "Showing you result for <b>" + json_data["company"] + "</b>: " + not_this_company_button + "<br><br>" + response_text

		elif "".join(alice_reply) and not "".join(alice_reply).startswith("Sorry") and json_data:
			heading = "The information about "+'<b>'+str(json_data["name"]).title()+'</b>' + " of "+ '<b>' +  str(json_data['company']).title() + '</b>' +" is as follows :  "
			if redis_data["show_not_this_company"]:
				response_text = heading + not_this_company_button + "<br><br> "+" <br><br> ".join(alice_reply)
			else:
				response_text = heading + "<br><br> "+" <br><br> ".join(alice_reply)
		else:
			response_text = "".join(alice_reply)
		if not response_text:
			response_text = "Sorry, no data found for your search criteria. Please rephrase your criteria."
		if not redis_data["query_context"] : redis_data["query_context"] = query
		query_details["response_text"] = response_text
		response_text = self.patternCleaner(query_details)
		# response = dict( response_text = response_text, sessionId = session_id )
		print "Response:\n",response_text
		# print json.dumps(redis_data, indent=4)
		redis_data["query_details"] = query_details
		self.redis_obj.setex(session_id, self.ttl, json.dumps(redis_data))
		self.gm_client.submit_job(str(self.worker_name_config["decider"]), json.dumps(query_details), background = True)
		print "------"*10
		# socketIO = SocketIO('localhost', "8077")
		# socketIO.emit("send_prsn_answer", query_details)
		# socketIO.disconnect()
		# del socketIO

	def directAlice(self, query, key, keyz, flatten_data):
		return_flag = False
		temp_resp = []
		reply = ""
		try:
			for check_key in keyz:
				pattern = ""
				if bool(re.search(r'\b' + str(check_key.lower()) + r'\b', query.lower())):
					self.matched_syn[key] = check_key
					if key == "education" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2 :
							self.pattern_keys.append(key)
							education_keys = [ "degree" ,"specialization" ,"institute" ,"year" ]
							return_flag = True
							for ed_val in flatten_data[key]:
								catched_education_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in education_keys if check_val in ed_val and ed_val[check_val] ]
								pattern = " ".join(catched_education_keys)
								reply = self.callAlice(pattern, topic = 'key_people')
								if not reply.strip().startswith('0'):
									temp_resp.append(reply)
					elif key == "experience" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2 : 
							self.pattern_keys.append(key)
							return_flag = True
							experience_keys = [ "position" ,"company" ,"period" ,"year" ]
							for ed_val in flatten_data[key]:
								if 'year' in ed_val and ed_val['year'] and bool(re.search(r'present', ed_val['year'].lower())):
									catched_experience_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in experience_keys if check_val in ed_val and ed_val[check_val] ]
									pattern = " ".join(catched_experience_keys)
									pattern = 'PRESENT' + ' ' + pattern
								else:
									catched_experience_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in experience_keys if check_val in ed_val and ed_val[check_val] ]
									pattern = " ".join(catched_experience_keys)
								reply = self.callAlice(pattern, topic = 'key_people')
								if not reply.strip().startswith('0'):
									temp_resp.append(reply)
					elif key == "news" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2:
							self.pattern_keys.append(key)
							return_flag = True
							news_keys = [ "heading" ,"publish_date" ,"link" ]
							for ed_val in flatten_data[key]:
								catched_news_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in news_keys if check_val in ed_val and ed_val[check_val] ]
								pattern = " ".join(catched_news_keys)
								reply = self.callAlice(pattern, topic = 'key_people')
								if not reply.strip().startswith('0'):
									temp_resp.append(reply)
					elif key == "tweets" and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], list):
						if len(flatten_data[key]) <=2:
							self.pattern_keys.append(key)
							return_flag = True
							tweets_keys = [ "tweet" ,"time" ]
							for ed_val in flatten_data[key]:
								catched_tweets_keys = [ check_val.upper() + " " + ed_val[check_val] for check_val in tweets_keys if check_val in ed_val and ed_val[check_val] ]
								pattern = " ".join(catched_tweets_keys)
								reply = self.callAlice(pattern, topic = 'key_people')
								if not reply.strip().startswith('0'):
									temp_resp.append(reply)
		except Exception:
			print "Exception in directAliceMatch", traceback.format_exc()
			print traceback.format_exc()
		return return_flag, temp_resp
		
	def synMatch(self, query, key, keyz, flatten_data):
		to_send = ""
		try:
			for check_key in keyz:
				if bool(re.search(r'\b' + str(check_key.lower()) + r'\b', query.lower())):
					if key == "profile":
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
					img_url_div = ""
					if not to_send and key in flatten_data and flatten_data[key] and isinstance(flatten_data[key], dict):
						for k,v in flatten_data[key].iteritems():
							if v and isinstance(v, list) and all(isinstance(x, str) for x in v):
								if k in self.key_syn:
									to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   '
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   '
								for val in v:
									to_send += str(unidecode(val)) + ','
								if to_send:
									to_send += ' <br><br>'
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
						# break
					if key in flatten_data and flatten_data[key] and not to_send and isinstance(flatten_data[key], list) and isinstance(flatten_data[key][0], dict):
						for val in flatten_data[key]:
							for k,v in val.iteritems():
								if v and k in self.key_syn:
									to_send += '<b>' + str(unidecode(self.key_syn[k])) + '</b>:   ' + str(unidecode(v)) + ' <br>'
								else:
									to_send += '<b>' + str(unidecode(k.title())) + '</b>:   ' + str(unidecode(v)) + ' <br>'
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

if __name__ == '__main__':
	get_obj = getLinkedData()
	print "waiting for call..."
	get_obj.gm_worker.work()
# 	data = {
# 		"info" : {
# 			"profile" : {
# 				"name" : "Greg Bisset",
# 				"company" : "",
# 				"exec_summary" : "Greg joined InvoCare as NSW Funerals General Manager in January 2008, was promoted to National Funerals General Manager in March 2009, and appointed COO Australia in January 2012.",
# 				"influencer" : 0,
# 				"position" : "Chief Operating Officer Australia at InvoCare Limited",
# 				"img_url" : "https://media.licdn.com/mpr/mpr/shrinknp_400_400/AAEAAQAAAAAAAAe8AAAAJGM1NjEwOGI5LWZiZGYtNDUwYS1iNzljLWM5ODY1MTZkNDFiYw.jpg"
# 			},
# 			"interests" : {
# 				"schools" : [ 
# 					{
# 						"link" : "/school/19873/?legacySchoolId=19873",
# 						"name" : "Stellenbosch University"
# 					}, 
# 					{
# 						"link" : "/school/19875/?legacySchoolId=19875",
# 						"name" : "University of Cape Town"
# 					}, 
# 					{
# 						"link" : "/school/19881/?legacySchoolId=19881",
# 						"name" : "University of South Africa/Universiteit van Suid-Afrika"
# 					}
# 				],
# 				"companies" : [ 
# 					{
# 						"link" : "/company-beta/82883/",
# 						"name" : "InvoCare"
# 					}, 
# 					{
# 						"link" : "/company-beta/819966/",
# 						"name" : "Trak Recruiting"
# 					}
# 				],
# 				"groups" : [ 
# 					{
# 						"link" : "/groups/60855",
# 						"name" : "Retail Industry Professionals Group"
# 					}, 
# 					{
# 						"link" : "/groups/86057",
# 						"name" : "Retail Industry Professionals Worldwide"
# 					}, 
# 					{
# 						"link" : "/groups/1775767",
# 						"name" : "Australasian Retail Professionals (Australia, New Zealand, Asia Pacific)"
# 					}
# 				],
# 				"influencers" : []
# 			},
# 			"skills" : [ 
# 				"Customer Service", 
# 				"People Management", 
# 				"Team Leadership", 
# 				"Executive Management", 
# 				"Operations Management", 
# 				"Change Leadership", 
# 				"Digital Strategy", 
# 				"Service Delivery", 
# 				"Corporate Branding", 
# 				"Organizational Change"
# 			],
# 			"company_overview" : {
# 				"website" : "www.invocare.com.au",
# 				"founded" : "",
# 				"description" : "InvoCare is a provider of funeral services. The company owns and operates private cemeteries and crematoria. InvoCare operates through several brands including Blackwell Funerals, Guardian Funerals, George Hartnett Funerals, Le Pine, Purslowe Funerals, Simplicity Funerals and White Lady Funerals. The company operates in Australia, Singapore, China, Hong Kong and New Zealand. It is headquartered in North Sydney, Australia.",
# 				"revenue" : "335",
# 				"employees" : "1,566",
# 				"headquarter" : "North Sydney, Australia",
# 				"summarized_description" : "InvoCare operates through several brands including Blackwell Funerals, Guardian Funerals, George Hartnett Funerals, Le Pine, Purslowe Funerals, Simplicity Funerals and White Lady Funerals. The company operates in Australia, Singapore, China, Hong Kong and New Zealand.",
# 				"address" : "Level 2, 40 Miller Street, North Sydney, Australia, 2060",
# 				"geographic_presence" : "Located in Australia",
# 				"industry_type" : "",
# 				"class" : ""
# 			},
# 			"experience" : [ 
# 				{
# 					"position" : "Chief Operating Officer",
# 					"company" : "InvoCare Ltd",
# 					"period" : "9 yrs 6 mos",
# 					"year" : "Jan 2008 - Present"
# 				}, 
# 				{
# 					"position" : "GM Northern District & NZ",
# 					"company" : "Country Road",
# 					"period" : "3 yrs 11 mos",
# 					"year" : "Jan 2004 - Dec 2007"
# 				}, 
# 				{
# 					"position" : "Senior Business Development Manager",
# 					"company" : "M. H. Alshaya Co.",
# 					"period" : "5 yrs",
# 					"year" : "Jul 1998 - Jul 2003"
# 				}, 
# 				{
# 					"position" : "Senior Manager Operations",
# 					"company" : "Woolworths Limited, South Africa",
# 					"period" : "13 yrs 4 mos",
# 					"year" : "Jan 1985 - May 1998"
# 				}
# 			],
# 			"contact" : {
# 				"website" : [],
# 				"twitter_id" : [ 
# 					"gregbisset"
# 				],
# 				"linkedin" : "gregbisset",
# 				"email" : ""
# 			},
# 			"membership" :  [ 
# 				{
# 					"position" : "Co-Chairman",
# 					"company" : "Bill & Melinda Gates Foundation Trust",
# 					"period" : "",
# 					"year" : " PRESENT"
# 				}, 
# 				{
# 					"position" : "Chairman",
# 					"company" : "Corbis Corp",
# 					"period" : "",
# 					"year" : " PRESENT"
# 				}, 
# 				{
# 					"position" : "Chairman",
# 					"company" : "Breakthrough Energy Ventures LLC",
# 					"period" : "",
# 					"year" : " PRESENT"
# 				}, 
# 				{
# 					"position" : "Board Member",
# 					"company" : "Microsoft Corp",
# 					"period" : "",
# 					"year" : " 2/2014-PRESENT"
# 				}, 
# 				{
# 					"position" : "Board Member",
# 					"company" : "Berkshire Hathaway Inc",
# 					"period" : "",
# 					"year" : " 2005-PRESENT"
# 				}, 
# 				{
# 					"position" : "Chairman",
# 					"company" : "Microsoft Corp",
# 					"period" : "",
# 					"year" : " 6/1981-2/2014"
# 				}, 
# 				{
# 					"position" : "Board Member",
# 					"company" : "Icos Corp",
# 					"period" : "",
# 					"year" : " 7/1990-1/2005"
# 				}, 
# 				{
# 					"position" : "Board Member",
# 					"company" : "Darwin Molecular Corp",
# 					"period" : "",
# 					"year" : " 5/1994-1996"
# 				}
# 			],
# 			"existing_customer" : [ 
# 				False
# 			],
# 			"twitter_details" : {
# 				"tweets" : [ 
# 					{
# 						"tweet" : "5 reasons why I think InvoCare Limited is the best defensive business on the ASX  https://t.co/PssZdOrI4l #investing #motleyfool",
# 						"time" : "2017-05-04 23:02:08"
# 					}, 
# 					{
# 						"tweet" : "#variety #SantaFunRun #whatagreatday @ Sydney Harbour https://t.co/yUsvQu5CH1",
# 						"time" : "2016-12-03 22:29:46"
# 					}, 
# 					{
# 						"tweet" : "I ran 11.26 km with @mapmyrun. Check out my route in Kirrawee, 02, Australia! https://t.co/RT2rP6j8r9 #run #running",
# 						"time" : "2016-07-23 23:07:41"
# 					}, 
# 					{
# 						"tweet" : "I ran 29:03 with @MapMyRun.  #run #running.   @GETWorkshop https://t.co/mSzwRTdI2P",
# 						"time" : "2016-07-11 21:32:36"
# 					}, 
# 					{
# 						"tweet" : "Sydney Harbour 10km done and dusted....  Beautiful scenery!   #run #running https://t.co/7vHlLFdUik",
# 						"time" : "2016-07-09 22:48:38"
# 					}
# 				],
# 				"followers_count" : "325",
# 				"location" : "Sydney",
# 				"friends_count" : "225",
# 				"twitter_name" : "Greg Bisset"
# 			},
# 			"news" : [],
# 			"education" : [ 
# 				{
# 					"institute" : "University of Cape Town",
# 					"specialization" : "Marketing",
# 					"degree" : "B. BusSc",
# 					"year" : "1978 - 1982"
# 				}, 
# 				{
# 					"institute" : "Stellenbosch University/Universiteit Stellenbosch",
# 					"specialization" : "Project Management, Economics, Marketing",
# 					"degree" : "MBA",
# 					"year" : "1995 - 1997"
# 				}, 
# 				{
# 					"institute" : "University of South Africa",
# 					"specialization" : "Economics",
# 					"degree" : "Hons B. Com",
# 					"year" : "1986 - 1987"
# 				}
# 			],
# 			"honors" : [ 
# 				{
# 					"date" : " 2012",
# 					"source" : "Asia Funeral Expo",
# 					"description" : "",
# 					"title" : "Asia Funeral Expo Innovation Award "
# 				}, 
# 				{
# 					"date" : " 2010",
# 					"source" : "Australian Lions Drug Awareness Foundation",
# 					"description" : "",
# 					"title" : "James McLardie Award "
# 				}
# 			],
# 			"publications" : [ 
# 				{
# 					"date" : " 1992",
# 					"publisher" : "University of Stellenbosch",
# 					"link" : "http://books.google.com.au/books?id=f_ICHAAACAAJ&dq=greg+bisset+project+management&hl=en&sa=X&ei=7Ft2UcqdEsWjiAfr_IDoCA&sqi=2&ved=0CDoQ6AEwAA",
# 					"title" : "The Implementation of Project Management Within a Retail Environment"
# 				}
# 			]
# 		},
# 		"company" : "invocare limited",
# 		"name" : "Greg Bisset"
# 	}
# 	
# 	get_obj.getInfo('give me latest tweets and time', data)
# # 	get_obj.getInfo('tell me about sachin bansal and his twitter name  and about membership details and study and some latest news', data)
# # 	