import json, re
import pymongo
from itertools import chain
import traceback

class PersonFinder():
	
	def __init__(self):
		with open("tatabot/helper/key_ppl_comp.json", "r") as fr:
			self.celebrities = json.load(fr)
		with open("tatabot/helper/key_people_list.txt", "r") as fr:
			self.key_people_list = fr.readlines()
		self.mongo_client = pymongo.MongoClient("localhost", 27017)
		self.mongo_db = self.mongo_client["tata_comm"]
		self.billionaires_db = self.mongo_client["tata_company_data"]
		self.people_collection = self.mongo_db["tata_people_profile"]
		self.billionaires_collection = self.billionaires_db["tata_billionaires_collection"]
		self.person_keywords = ["education", "educational","qualification","study","studied","graduation","graduate", "graduated","bachelors","bachelor","masters","master","position","desg","designation","membership","members","member","skills","skill","talent","talents","email","mail","experience","worked","working","publication","publications","honor","honors","award","awards","interest","interests","biography", "achievements", "social media"]
		self.pronouns = ["who", "whom", "whose", "he", "his", "him", "himself", "she", "her", "hers", "herself"]

	def main(self, query):
		person_name = ""
		result = []
		query = query.strip().lower()
		# if self.identifyPersonQuery(query):
		person_name = self.getPersonName(query)
		if person_name:
			print "Person Name ==>", person_name
			result = self.getCompany(person_name)
		return result

	def getPersonName(self, query):
		query = query.lower().strip()
		person_name = ""
		try:
			cleaned_query = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',query.strip().lower()))
			splitted_query = [re.escape(i.lower()) for i in query.split()]
	
			billionaires_cursor = self.billionaires_collection.find({"name":{"$regex": "\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}},{"name":1})
			people_cursor = self.people_collection.find({"name":{"$regex":"\\b("+"|".join(splitted_query)+")\\b", "$options":"i"}},{"name":1})
			names_to_check = []
			clean_names_to_check= []
			for each in chain(billionaires_cursor, people_cursor):
				if "name" in each and each["name"]:
					db_name = each["name"]
					db_name = db_name.strip().lower()
					cleaned_db_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',db_name))
					names_to_check.append(db_name)
					clean_names_to_check.append(cleaned_db_name)
			
			names_to_check = list(set(names_to_check))
			names_to_check.sort(key=len, reverse= True)
			clean_names_to_check = list(set(clean_names_to_check))
			clean_names_to_check.sort(key=len, reverse= True)
	
			for db_name in names_to_check:
				if db_name and re.findall(r'\b(' + re.escape(db_name) + r')\b',query):
					person_name = db_name
					break
					
			if not person_name:
				for cleaned_db_name in clean_names_to_check:
					if cleaned_db_name and re.findall(r'\b(' + re.escape(cleaned_db_name) + r')\b',cleaned_query):
						person_name = db_name
						break
	
			if not person_name:
				key_peoples = [ each.lower().strip() for each in self.key_people_list if each.strip()]
				celebrities = [ each["name"].lower().strip() for each in self.celebrities if "name" in each and each["name"].strip() ]
				people_names = list(set( key_peoples + celebrities ))
				for each in people_names:
					clened_person_name = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',each))
					if each and re.findall(r'\b(' + re.escape(each) + r')\b',query):
						person_name = each
						break
					elif clened_person_name and re.findall(r'\b(' + re.escape(clened_person_name) + r')\b',cleaned_query):
						person_name = each
						break
		except Exception, e:
			print "Error in getPersonName:\n", traceback.format_exc()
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

if __name__ == '__main__':
	obj = PersonFinder()
	while True:
		name = raw_input("Enter query: ")
		res = obj.getCompany(name)
		print json.dumps(res, indent=4)
		print "-----"*10