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
								  "news":"<b>Latest News details are</b>:  <br>",
								  "twitter_id":"<b>Twitter ID is</b>:  <br>",
								  "twitter_name":"<b>Twitter name is</b>:  <br>",
								  "influencer":"<b>Linkedin influencer</b>:  <br>",
								  "tweet":"<b>Latest tweets available are</b>: <br>",
								  "mobile":"<b>Mobile Number: </b>",
								  "phone": "<b>Phone Number: </b>",
								  "fax": "<b>Fax Number: </b>",
								  "address":"<b>Address: </b>",
								  "contact":"<b>Contact Details are: </b>"}
				
	def getInfo(self, gearman_job, gearman_data):
	# def getInfo(self, query, json_data):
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
		people_id = "not_found"
		button_htm = """
				<div class="like-btn">
						<a href="" class="up-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='"""+people_id+"""' data-type='"""+people_id+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a>
						<a href=""class="down-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='"""+people_id+"""' data-type='"""+people_id+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a>
				</div>
					"""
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

if __name__ == '__main__':
	get_obj = getLinkedData()
	print "waiting for call..."
	get_obj.gm_worker.work()
# 	data = {
# 		"info" : {
# 			"profile" : {
# 				"name" : "Keshav Dubal",
# 				"company" : "Beumer Technology Private Limited",
# 				"exec_summary" : "8+ years of IT experience in Agile, development, management & training. Currently working with Beumer Technology India Pvt. Ltd. as Sr. SQL Developer, areas of skill Microsoft Technologies -SQL Server, SSRS , SSIS ,Java Core/Advance,.",
# 				"influencer" : 0,
# 				"position" : "Manager - IT (Automation Engineering Center)",
# 				"img_url" : ""
# 			},
# 			"interests" : {
# 				"schools" : [],
# 				"companies" : [ 
# 					{
# 						"link" : "/company-beta/1539/",
# 						"name" : "Amdocs"
# 					}, 
# 					{
# 						"link" : "/company-beta/1900/",
# 						"name" : "McKesson"
# 					}, 
# 					{
# 						"link" : "/company-beta/2703/",
# 						"name" : "NIIT Limited"
# 					}, 
# 					{
# 						"link" : "/company-beta/7190/",
# 						"name" : "ITC Infotech"
# 					}, 
# 					{
# 						"link" : "/company-beta/11902/",
# 						"name" : "Nagarro"
# 					}, 
# 					{
# 						"link" : "/company-beta/28480/",
# 						"name" : "TRS Staffing Solutions"
# 					}, 
# 					{
# 						"link" : "/company-beta/40783/",
# 						"name" : "Inceed"
# 					}, 
# 					{
# 						"link" : "/company-beta/47391/",
# 						"name" : "Overture Partners"
# 					}, 
# 					{
# 						"link" : "/company-beta/53994/",
# 						"name" : "Advanced Legal Inc."
# 					}, 
# 					{
# 						"link" : "/company-beta/165058/",
# 						"name" : "MSI International"
# 					}
# 				],
# 				"groups" : [],
# 				"influencers" : []
# 			},
# 			"existing_customer" : False,
# 			"skills" : [ 
# 				"Microsoft SQL Server", 
# 				"SSRS", 
# 				"SSIS", 
# 				"T-SQL", 
# 				"Core Java", 
# 				"XML", 
# 				".NET", 
# 				"Advance Java", 
# 				"Employee Training", 
# 				"Team Management"
# 			],
# 			"company_overview" : {},
# 			"excel_info" : {
# 				"account_id" : "",
# 				"rtm" : "Direct",
# 				"region" : "",
# 				"contact_owner" : "",
# 				"contact_id" : "",
# 				"salutation" : "Mr.",
# 				"department" : "",
# 				"segment" : "",
# 				"decision_making_role" : ""
# 			},
# 			"experience" : [ 
# 				{
# 					"position" : "Manager Automation -IT",
# 					"company" : "BEUMER Corporation",
# 					"period" : "3 yrs 4 mos",
# 					"year" : "Apr 2014 - Present"
# 				}, 
# 				{
# 					"position" : "Sr. Executive",
# 					"company" : "BEUMER Corporation",
# 					"period" : "1 yrs 10 mos",
# 					"year" : "Jun 2012 - Apr 2014"
# 				}, 
# 				{
# 					"position" : "Assistant Manager",
# 					"company" : "NIIT Limited",
# 					"period" : "1 yrs 2 mos",
# 					"year" : "Feb 2011 - Apr 2012"
# 				}, 
# 				{
# 					"position" : "South Ex",
# 					"company" : "NIIT Limited",
# 					"period" : "1 yrs 10 mos",
# 					"year" : "Apr 2008 - Feb 2010"
# 				}, 
# 				{
# 					"position" : "Freelancer Software Developer",
# 					"company" : "Freelancer Software Developer",
# 					"period" : "3 yrs 2 mos",
# 					"year" : "Mar 2005 - May 2008"
# 				}
# 			],
# 			"membership" : [],
# 			"contact" : {
# 				"website" : [ 
# 					"www.beumergroup.com"
# 				],
# 				"fax" : [],
# 				"address_dict" : {
# 					"building" : "Plot No 52, Batra House",
# 					"city" : "Gurgaon",
# 					"zip" : "122001",
# 					"locality" : "Sector - 32",
# 					"country" : "India",
# 					"state" : "Haryana",
# 					"street" : ""
# 				},
# 				"mobile" : [ 
# 					"9899384722"
# 				],
# 				"twitter_id" : [],
# 				"linkedin" : "keshav-dubal-0924443a",
# 				"phone" : [ 
# 					"020-24512582"
# 				],
# 				"address" : "Plot No 52, Batra House, Sector - 32, Gurgaon, Haryana, 122001, India",
# 				"email" : [ 
# 					"ke.du@beumergroup.com"
# 				]
# 			},
# 			"twitter_details" : {},
# 			"news" : [],
# 			"education" : [ 
# 				{
# 					"institute" : "Kuvempu University",
# 					"specialization" : "Information Technology",
# 					"degree" : "Master's Degree",
# 					"year" : "2008 - 2010"
# 				}, 
# 				{
# 					"institute" : "LBS, R.K.Puram",
# 					"specialization" : "",
# 					"degree" : "High School",
# 					"year" : "1983 - 1995"
# 				}
# 			],
# 			"honors" : [ 
# 				{
# 					"date" : "Nov, 2010",
# 					"source" : "NIIT Ltd.",
# 					"description" : "",
# 					"title" : "Power2NIIT"
# 				}, 
# 				{
# 					"date" : "Jan, 2009",
# 					"source" : "NIIT Ltd",
# 					"description" : "",
# 					"title" : "Power2NIIT"
# 				}
# 			],
# 			"publications" : []
# 		},
# 		"name" : "Keshav Dubal",
# 		"company" : "Beumer Technology Private Limited"
# 		}
# #
# 
# 	get_obj.getInfo('show me his contact details', data)
# # 	get_obj.getInfo('tell me about sachin bansal and his twitter name  and about membership details and study and some latest news', data)
# # 	