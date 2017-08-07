from desg import Acronyms
import json
import re
import traceback
import sys
reload(sys)
sys.setdefaultencoding('utf-8')

class GetAbbrValue(object):
	def __init__(self):
		self.data = []
		self.acr_obj = Acronyms()		
	
	def directMatch(self, query, desg, json_data):
		print "inside direct"
		data = json_data
		query = query.lower()
		to_send = []
		try:
			if desg:
				desg = desg.lower()
				for val in data:
					val_title = val['title'].lower()
					if bool(re.search(r'\b' + str(desg) + r'\b', val_title.lower())) and val not in to_send:
						to_send.append(val)
					# if flag:bool(re.search(r'\b' + str(title.lower()) + r'\b', query.lower())
						# to_send.append(val)
			if not to_send:
				for val in data:
					val_title = val['title'].lower()
					# flag = [True for title in titles if title.strip() in query]
					if bool(re.search(r'\b' + str(val_title.lower()) + r'\b', query.lower())) and val not in to_send:
						to_send.append(val)
					# if flag:
						# to_send.append(val)
			# print to_send
			# raw_input('??')
		except:
			print "Exception in directMatch", traceback.format_exc()
		return to_send
	
	def acronymMatch(self, query, desg, json_data):
		print "inside accronym"
		data = json_data
		to_send = []
		try:
			if not desg:
				to_send = []
			else:
				acr_data = self.acr_obj.getFullForm(desg)
				# print acr_data	
				# raw_input('??')
				if not acr_data:
					to_send = []
				else:
					acr_vals = acr_data.values()[0]
					for val in data:
						val_title = val['title'].lower()
						val_title = val_title.replace('&',',')
						titles = val_title.split(',')
						for value in acr_vals:
							# print acr_vals
							# raw_input('??')
							for title in titles:
								if value in title.strip() and val not in to_send:
									to_send.append(val)
			# print to_send
		except:
			print "Exception in acronymMatch", traceback.format_exc()
		return to_send
	
	def synonymMatch(self, query, json_data):
		print "inside synonym"
		query = query
		data = json_data
		to_send = []
		with open('./helper/syn.json', 'r') as fr:
			fr_data = json.load(fr)
		for val in data:
			val_title = val['title'].lower()
			for key in fr_data:
				for value in key.values()[0]:
					if bool(re.search(r'\b' + str(value.lower()) + r'\b', query.lower())):
						for valz in key.values()[0]:	
							if bool(re.search(r'\b' + str(valz.lower()) + r'\b', val_title.lower())):
								to_send.append(val)
		return to_send
			
			
	def checkValue(self, query, json_data):
		print "inside check value"
		to_send = []
		for val in json_data:
			temp_dict = {}
			val_name = val['fullName'].lower()
			if bool(re.search(r'\b' + str(val_name) + r'\b', query.lower())):
				print 'yess'
				temp_dict['fullName'] =  val['fullName']
				temp_dict['title'] = val['title']
				to_send.append(temp_dict)
		if not to_send:
			n_gram = []
			for val in json_data:
				val_name = val['fullName'].lower()
				val_list = val_name.split()
				if bool(re.search(r'\b' + '|'.join(val_list) + r'\b', query.lower())):
					temp_dict['fullName'] =  val['fullName']
					temp_dict['title'] = val['title']
					to_send.append(temp_dict)
		return to_send
		
	def find_ngrams(self, name, n):
		input_list = name.split()
		ngram_list = zip(*[input_list[i:] for i in range(n)])
		ngram_list = [' '.join(i) for i in ngram_list]
		return ngram_list
	
	def callAll(self, query, desg, json_data):
		try:
			print "json_data", json_data
			to_send = []
			final_to_send = []
			try:
				to_send = self.directMatch(query, desg, json_data)
				if not to_send:
					print "inside 1"
					to_send = self.acronymMatch(query, desg, json_data)
				if not to_send:
					to_send = self.synonymMatch(query, json_data)
					for emp in to_send:
						final_to_send.append(str(emp.get("fullName", "")) + " ( " + str(emp.get("title", "")) + " )")
				if not to_send:
					to_send = self.checkValue(query, json_data)
					for emp in to_send:
						final_to_send.append(str(emp.get("fullName", "")) + " ( " + str(emp.get("title", "")) + " )")
			except:
				print "Exception in callAll"
			
			print to_send
		except:
			print traceback.format_exc()
		return ",\n".join(final_to_send)
			
if __name__ == '__main__':
	val_obj = GetAbbrValue()
	query = "who is the cio of oracle"
	json_data = [{'fullName': u'Mark Sunday', 'email': u'mark.sunday@oracle.com', 'title': u'Senior VP & Chief Information Officer'}, {'fullName': u'Campbell Webb', 'email': u'campbell.webb@oracle.com', 'title': u'Senior VP, Product Development IT'}, {'fullName': u'Jonathan Cohen', 'email': u'jonathan.cohen@oracle.com', 'title': u'Vice President, Cloud Operations'}, {'fullName': u'Bill Tarbox', 'email': u'bill.tarbox@oracle.com', 'title': u'Vice President, IT Business Operations'}, {'fullName': u'David Miller', 'email': u'david.miller@oracle.com', 'title': u'Senior Director, Product Development IT'}, {'fullName': u'Randall Wiley', 'email': u'randall.wiley@oracle.com', 'title': u'Senior Director, PMO Product Development IT'}, {'fullName': u'Paul Pellegrino', 'email': u'paul.pellegrino@oracle.com', 'title': u'Vice President, IT Product Development'}, {'fullName': u'David Kwan', 'email': u'david.kwan@oracle.com', 'title': u'Director, Global IT Field Support Operations - Americas'}, {'fullName': u'Steven Hom', 'email': u'steve.hom@oracle.com', 'title': u'Director, Global WAN Planning'}, {'fullName': u'Susan Villalon', 'email': u'susan.villalon@oracle.com', 'title': u'Director, Global IT Service Platforms'}, {'fullName': u'Wendy Pobirk', 'email': u'wendy.pobirk@oracle.com', 'title': u'Vice President, Strategic IT Planning'}, {'fullName': u'Anna Hoffman', 'email': u'anna.hoffman@oracle.com', 'title': u'Senior Manager, Global IT Strategy, Planning & Business Management'}, {'fullName': u'Brandon Gresham', 'email': u'brandon.gresham@oracle.com', 'title': u'Vice President, Cloud Operations (Planning & Scalability)'}, {'fullName': u'Michael McParland', 'email': u'michael.mcparland@oracle.com', 'title': u'Vice President, Employee Experience & Support'}, {'fullName': u'Ian Wilson', 'email': u'ian.wilson@oracle.com', 'title': u'Senior Director, Global Network Operations'}, {'fullName': u'Steve Wendt', 'email': u'steve.wendt@oracle.com', 'title': u'Senior Director, Global Systems Support'}, {'fullName': u'Derek Bray', 'email': u'derek.bray@oracle.com', 'title': u'Senior Director, Cloud Services'}, {'fullName': u'Steve Lowrey', 'email': u'steve.lowrey@oracle.com', 'title': u'Senior Director, Global IT Tooling & Automation'}, {'fullName': u"Jeremiah O'Shea", 'email': u'jeremiah.oshea@oracle.com', 'title': u'Vice President, Enterprise Network Services'}, {'fullName': u'Mark Larson', 'email': u'mark.larson@oracle.com', 'title': u'Director, Network & Security Operations'}, {'fullName': u'Shawn Jackson', 'email': u'shawn.jackson@oracle.com', 'title': u'Director, Communication Infrastructure Service Design'}, {'fullName': u'Candi Becerra', 'email': u'candi.becerra@oracle.com', 'title': u'Lead Manager, Global Wireline Procurement'}, {'fullName': u'Mike Horne', 'email': u'mike.horne@oracle.com', 'title': u'Senior Director, EMEA Global IT'}, {'fullName': u'Stephen Hammond', 'email': u'stephen.hammond@oracle.com', 'title': u'Director, IT Technical'}, {'fullName': u'Tarun Mittal', 'email': u'tarun.mittal@oracle.com', 'title': u'Project Director, Information Technology'}, {'fullName': u'Jay Upchurch', 'email': u'jay.upchurch@oracle.com', 'title': u'Chief Information Officer, Global Hosting & SaaS (Micros Systems)'}, {'fullName': u'Gerald Blalock', 'email': u'', 'title': u'DNS Engineer'}]
	# val_obj.acronymMatch(query,'ceo',json_data)
	print val_obj.callAll(query, '' ,json_data)