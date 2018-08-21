import json, re,time
from pymongo import MongoClient
import traceback
import itertools
import Levenshtein
import many_stop_words
from itertools import chain
from fuzzywuzzy import fuzz
from fuzzywuzzy.fuzz import ratio as similarity_ratio
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk import word_tokenize

class PersonFinder():

	def __init__(self, comp_identifier_obj):
		with open("./web/config.json") as filename:
			self.config = json.load(filename)
		with open("tatabot/helper/key_ppl_comp.json", "r") as fr:
			self.celebrities = json.load(fr)
		with open("tatabot/helper/key_people_list.txt", "r") as fr:
			self.key_people_list = fr.readlines()
		if self.config["mongo_security_flag"]:
			self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
		else:
			self.mongo_client = MongoClient()

		self.lemmatizer = WordNetLemmatizer()
		self.manyStopWords = many_stop_words.get_stop_words()
		self.nltk_stopwords = stopwords.words('english')
		self.modified_stopwords = [stopword for stopword in self.nltk_stopwords if len(stopword)>1]
		list(self.manyStopWords).extend(self.nltk_stopwords)
		self.exclude_nouns = comp_identifier_obj.blacklist
		self.mongo_db = self.mongo_client["tata_comm"]
		self.billionaires_db = self.mongo_client["tata_company_data"]
		self.people_collection = self.mongo_db["tata_people_profile"]
		self.billionaires_collection = self.billionaires_db["tata_billionaires_collection"]
		self.sfdc_database = self.mongo_client["tata_sfdc_data"]
		self.deals_collection = self.sfdc_database["Deals"]
		self.person_keywords = ["education", "educational","qualification","study","studied","graduation","graduate", "graduated","bachelors","bachelor","masters","master","position","desg","designation","membership","members","member","skills","skill","talent","talents","email","mail","experience","worked","working","publication","publications","honor","honors","award","awards","interest","interests","biography", "achievements", "social media"]
		self.pronouns = ["who", "whom", "whose", "he", "his", "him", "himself", "she", "her", "hers", "herself"]

	def main(self, query):
		person_name = ""
		result = []
		query = query.strip().lower()
		# if self.identifyPersonQuery(query):
		person_name = self.getPersonName(query,{})
		if person_name:
			print "Person Name ==>", person_name
			result = self.getCompany(person_name)
		return result

	def get_req_grams(self, query):
		query_grams = []
		try:
			query_tokens = [i.strip() for i in re.split(r'\b(' + "|".join(self.modified_stopwords)+r')\b',query) if len(i.split())>1 and i.strip() not in self.modified_stopwords]
			query_grams = list(chain.from_iterable([self.getQueryGrams(substring,2,len(substring.split())) for substring in query_tokens]))
		except Exception as e:
			print "Error in get_req_grams:\n",traceback.format_exc(), e
		return query_grams

	def getPersonName(self, query, redis_data):
		print "inside getPersonName"
		query = re.sub(r'\s+',' ',query.lower().strip())
		person_name = ""
		company_name = []
		try:
			if redis_data.get("current_comp_found",[]):
				company_name.extend(redis_data["current_comp_found"])
			if redis_data.get("company_dict",[]):
				company_name.append(redis_data["company_dict"][0]["company_name"])
			# print "\tCompany Name: ", company_name

			cleaned_query = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',query.strip().lower()))
			splitted_query = [re.escape(i.lower()) for i in query.split()]

			query_grams = self.get_req_grams(query)

			# print "\tperson query grams: ", query_grams
			if query_grams and redis_data.get("company_dict",[]) and redis_data.get("fetched_data",{}).get("key_people_dict",{}):
				comp_key_peoples = list(itertools.chain.from_iterable(redis_data["fetched_data"]["key_people_dict"].values()))
				key_ppl_names = [{"name":each["fullName"].strip().lower()} for each in comp_key_peoples if "fullName" in each and each["fullName"]]
				person_name = self.matchPersonName(key_ppl_names, query_grams, cleaned_query, match_levenshtein=True)

			if query_grams and not person_name and company_name:
				regex_pattern = "|".join(company_name)
				current_comp_people = self.people_collection.find({"company":{"$regex": regex_pattern, "$options":"i"}},{"name":1})
				person_name = self.matchPersonName(current_comp_people, query_grams, cleaned_query, match_levenshtein=True)

			if query_grams and not person_name:
				billionaires_cursor = self.billionaires_collection.find({"name":{"$regex": "\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}},{"name":1})
				people_cursor = self.people_collection.find({"name":{"$regex":"\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}},{"name":1})
				person_name = self.matchPersonName(chain(billionaires_cursor, people_cursor), query_grams, cleaned_query)

			if query_grams and not person_name:
				manager_cursor = list(self.deals_collection.find({"Account_Owner__c":{"$regex": "\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}},{"Account_Owner__c":1, "Opportunity_Owner_Name__c":1}))
				result = [[record["Account_Owner__c"], record["Opportunity_Owner_Name__c"]] for record in manager_cursor if record.get("Account_Owner__c", "")]
				if result:
					account_owners, opportunity_owners = zip(*result)
					sfdc_names = [{"name": each} for each in set(account_owners + opportunity_owners)]
					person_name = self.matchPersonName(sfdc_names, query_grams, cleaned_query)

			if not person_name:
				filter_words = list(set(cleaned_query.split() + query.split()))
				key_peoples = [each.lower().strip() for each in self.key_people_list if each.strip() and re.search(r'|'.join(filter_words), each.lower().strip())]
				celebrities = [each["name"].lower().strip() for each in self.celebrities if "name" in each and each["name"].strip() and re.search(r'|'.join(filter_words), each["name"].lower().strip())]
				people_names = list(set(key_peoples + celebrities))
				for each in people_names:
					clened_person_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',each))
					if each and re.findall(r'\b(' + re.escape(each) + r')\b',query):
						person_name = each
						break
					elif clened_person_name and re.findall(r'\b(' + re.escape(clened_person_name) + r')\b',cleaned_query):
						person_name = each
						break

		except Exception, e:
			print "Error in getPersonName:\n", traceback.format_exc(), e
		return person_name

	def matchPersonName(self, names_dict, query_grams, cleaned_query, match_levenshtein=False):
		person_name = ""
		names_to_check = {}
		partial_match_names = []
		for each in names_dict:
			if each.get("name",""):
				db_name = each["name"]
				db_name = db_name.strip().lower()
				cleaned_db_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',db_name))
				names_to_check[db_name] = db_name
				short_clean_name = " ".join([i for i in cleaned_db_name.split() if len(i)>1])
				if cleaned_db_name and db_name != cleaned_db_name:
					names_to_check[cleaned_db_name] = db_name
				if short_clean_name and db_name != short_clean_name:
					names_to_check[short_clean_name] = db_name

		sorted_check_names_list = names_to_check.keys()
		sorted_check_names_list.sort(key=lambda x:len(x.split()), reverse= True)

		for db_name in sorted_check_names_list:
			for each_gram in query_grams:
				diff_len = sum(map(lambda x:len(x),set(db_name.split()) - set(each_gram.split())))
				if each_gram == db_name:
					person_name = names_to_check[db_name]
				elif set(each_gram.split()) <= set(db_name.split()) and diff_len <=1 and db_name.startswith(each_gram.split()[0]):
					partial_match_names.append(names_to_check[db_name])
					break
			if person_name:
				break

		if partial_match_names and not person_name:
			person_name = partial_match_names[0]

		# for db_name in sorted_check_names_list:
		# 	if db_name and re.findall(r'\b(' + re.escape(db_name) + r')\b',query):
		# 		person_name = names_to_check[db_name]
		# 		break
		# 	elif db_name and re.findall(r'\b(' + re.escape(db_name) + r')\b',cleaned_query):
		# 		person_name = names_to_check[db_name]
		# 		break

		# query_without_stopwords = " ".join([word for word in cleaned_query.split() if word not in self.manyStopWords])
		if not person_name and sorted_check_names_list and match_levenshtein:
			# query_grams = self.getGrams(query_without_stopwords, 2, len(sorted_check_names_list[0]))
			for db_name in sorted_check_names_list:
				for gram in query_grams:
					# "a" is added because it doesn't match by word boundry
					partial_token_sort_ratio = similarity_ratio(gram, db_name)
					# token_set_ratio = fuzz.token_set_ratio("a "+ gram+ " a", "a "+db_name+" a")
					if partial_token_sort_ratio > 90:
						str_distance = Levenshtein.distance(str(gram), str(db_name))
						if str_distance<=2 and db_name.startswith(gram[:2]):
							person_name = names_to_check[db_name]
							print "Matched in Levenshtein distance"
							break
					# elif token_set_ratio == 100:
					# 	person_name = names_to_check[db_name]
					# 	break
				if person_name:
					break
		return person_name

	def identifyPersonQuery(self, query):
		flag = False
		if any(map(lambda x: x in query.split(), self.person_keywords)):
			flag = True
		if any(map(lambda x: x in query.split(), self.pronouns)):
			flag = True
		print "Person type query: ", flag
		return flag

	def getCompany(self, person_name):
		output = []
		special_person_flag = False
		person_name = person_name.strip().lower()
		special_person_flag, search_res = self.findCelebrity(person_name, special_person_flag)
		if not search_res:
			search_res = self.findPerson(person_name)
		for each in search_res:
			data = {
				"name": each["db_name"],
				"company": each["db_company"],
				"linkedin_id": "",
				"special_person": special_person_flag
			}
			if "linkedin" in each and each["linkedin"]:
				data["linkedin_id"] = each["linkedin"].strip("/").strip()
			output.append(data)
		if not output:
			output = [{"name": person_name, "company":"","linkedin_id":"", "special_person": special_person_flag}]
		return output

	def findCelebrity(self, person_name, special_person_flag):
		print "in findCelebrity"
		try:
			person_name = person_name.strip().lower()
			search_res = [ { "db_name": each["name"].lower().strip(), "db_company": each["company"], "linkedin": each["linkedin"]} for each in self.celebrities if person_name == each["name"].strip().lower() and each["company"].strip() and each["linkedin"].strip()]
			if not search_res:
				print "searching in Billionaires db"
				search_res = []
				cursor = self.billionaires_collection.find({"name" : {'$regex': '^'+ person_name + '$',"$options":'i'}}, {"company":1,"name":1})
				count = cursor.count()
				if not count:
					cursor = self.billionaires_collection.find({"name" : person_name }, {"company":1, "name":1})
				search_res = [ { "db_name": each["name"].lower().strip(), "db_company": each["company"]} for each in cursor if each["company"].strip() ]
			if search_res:
				special_person_flag = True
		except Exception,e:
			print "Error in findCelebrity: \n", traceback.format_exc()
		return special_person_flag, search_res

	def findPerson(self, person_name):
		print "in findPerson"
		try:
			search_res = []
			cursor = self.people_collection.find({"name" : {'$regex': '^'+ re.escape(person_name) + '$',"$options":'i'}}, {"company":1, "name":1, "info.contact.linkedin": 1 })
			count = cursor.count()
			if not count:
				cursor = self.people_collection.find({"name" : person_name }, {"company":1, "name":1, "info.contact.linkedin": 1})
			# search_res = [ { "db_name": each["name"].lower().strip(), "db_company": each["company"], "linkedin": each["info"]["contact"]["linkedin"] } for each in cursor if each["company"].strip() and each["info"]["contact"]["linkedin"].strip() ]
			for each in cursor:
				each_res = {
					"db_name": each["name"].lower().strip(),
					"db_company":"",
					"linkedin": ""
				}
				if each["company"].strip():
					each_res["db_company"] = each["company"]
				if each["info"]["contact"]["linkedin"].strip():
					each_res["linkedin"] = each["info"]["contact"]["linkedin"]
				search_res.append(each_res)
		except Exception,e:
			print "Error in findPerson: \n", traceback.format_exc()
		return search_res

	def find_ngrams(self, input_list, n):
		return zip(*[input_list[i:] for i in range(n)])

	def getGrams(self, query, min_g, max_g):
		query = str(query).lower()
		filter_gram_list = []
		for i in range(min_g, (max_g+ 1)):
			ngrams_list = self.find_ngrams(query.split(), i)
			for _tuple in ngrams_list:
				if _tuple and _tuple[0] not in self.manyStopWords and _tuple[-1] not in self.manyStopWords:
					filter_gram_list.append(" ".join(_tuple))
		filter_gram_list = list(set(sorted(filter_gram_list)))
		filter_gram_list.sort(key=lambda x:len(x.split()), reverse= True)
		return filter_gram_list

	def getQueryGrams(self, query, min_g, max_g):
		query = str(query).lower()
		filter_gram_list = []
		for i in range(min_g, (max_g+ 1)):
			ngrams_list = self.find_ngrams(query.split(), i)
			for _tuple in ngrams_list:
				# if _tuple and _tuple[0] not in self.manyStopWords and _tuple[-1] not in self.manyStopWords:
				if not all(map(lambda x:len(x)==1,_tuple)): #to filter out all single letter grams like 'h p', 't c s'
					filter_gram_list.append(" ".join(_tuple))
		filter_gram_list = list(set(sorted(filter_gram_list)))
		filter_gram_list.sort(key=lambda x:len(x.split()), reverse= True)
		return filter_gram_list

	def replace_catched_person(self, query, redis_data):
		"""Added this to modify user_query when we catch person name from query by matching partially or by using Levenshtein distance."""
		redis_person = redis_data['person_name']
		partial_match_name = ""
		try:
			if redis_person and not re.search(r'\b' + redis_person + r'\b',query, flags=re.I):
				query_grams = self.get_req_grams(query)
				for each_gram in query_grams:
					diff_len = len(set(redis_person.split()) - set(each_gram.split()))
					partial_token_sort_ratio = similarity_ratio(each_gram, redis_person)
					if set(each_gram.split()) <= set(redis_person.split()) and diff_len <=1 and redis_person.startswith(each_gram.split()[0]):
						partial_match_name = redis_person
					elif partial_token_sort_ratio > 90:
						str_distance = Levenshtein.distance(str(each_gram), str(redis_person))
						if str_distance <= 2 and redis_person.startswith(each_gram[:2]):
							partial_match_name = redis_person
			if partial_match_name:
				query = re.sub(r'\b' + each_gram + r'\b', redis_person, query, flags=re.I)
				print "\t### User query modified.. bcoz person name catched partially"
		except Exception as e:
			print "Error in replace_catched_person:\n", traceback.format_exc(), e
		return query

if __name__ == '__main__':
	obj = PersonFinder("a")
	# while True:
	# 	name = raw_input("Enter query: ")
	# 	res = obj.getPersonName(name)
	# 	print json.dumps(res, indent=4)
	# 	print "-----"*10
