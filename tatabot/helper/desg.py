from bs4 import BeautifulSoup
import requests
import json
import os
import re
from get_proxy import GetProxyClass

class Acronyms(object):
	def __init__(self):
		self.proxy_dict = GetProxyClass().getProxy()
		
	
	def getsynonyms(self, acr):
		pg_no = 1
		to_send = []
		check = self.checkVal(acr)
		if not check:
			while True:
				link = 'https://www.allacronyms.com/{0}/{1}'.format(acr, pg_no)
				response = requests.get(link, proxies = self.proxy_dict)
				# with open('a.html', 'w') as fr:
					# fr.write(response.content)
				# response = requests.get('https://www.allacronyms.com/'+ str(acr) +'/' + str(pg_no))
				if response.content:
					temp_list = []
					soup = BeautifulSoup(response.content,"lxml")
					resp_result = soup.find('div', { 'class' : 'abbreviated-separator'})
					if resp_result:
						match = re.search(r'stands for', resp_result.text)
					if match:
						needed_result = resp_result.next_sibling
						result = needed_result.find_all('div', {'class' : 'pairDef'})
					if result and isinstance(result, list):
						for val in result:
							temp_list.append(val.text.lower())
						# print "\npage no:", pg_no
						# print temp_list
						if len(set(to_send) & set(temp_list)) == 0:
							for val in result:
								if val not in to_send:
									to_send.append(val.text.lower())
							pg_no += 1
						else:
							break
					else:
						break
		if to_send:
			to_send.append(acr.lower())
			self.dumpToJson(acr, to_send)
		# print to_send
		return to_send	

	def dumpToJson(self, acr, syn_list):
		temp_data = {}
		temp_list = []
		if not os.path.isfile('./helper/accr_synonyms.json'):
			temp_data[acr] = syn_list
			with open('./helper/accr_synonyms.json', 'w') as fw:
				temp_list.append(temp_data)
				json.dump(temp_list, fw, indent = 4)
		else:
			with open('./helper/accr_synonyms.json', 'r') as fr:
				temp_list = json.load(fr)
				if temp_list:
					temp_data[acr] = syn_list
					temp_list.append(temp_data)
				else:
					temp_data[acr] = syn_list
					temp_list.append(temp_data)
				with open('./helper/accr_synonyms.json', 'w') as fw:
					json.dump(temp_list, fw, indent = 4)
	
	def getFullForm(self, acr):
		check = self.checkVal(acr)
		to_send = []
		if check:
			to_send = check
		else:
			to_send = self.getsynonyms(acr)
		print to_send
		return to_send

	def checkVal(self, acr):
		acr = acr.lower()
		to_send = []
		if os.path.isfile('./helper/accr_synonyms.json'):
			temp_data = []
			with open('./helper/accr_synonyms.json', 'r') as fr:
				temp_data = json.load(fr)
			for val in temp_data:
				if acr in val.keys():
					to_send = val
					break
			if not to_send:
				for val in temp_data:
					if acr in val.values()[0]:
						to_send = val
						break
			# if [True for val in temp_data if acr in val]:
			# 	to_send = [val for val in temp_data if acr in val.keys()][0]
			# elif [True for val in temp_data if acr in val.values()[0]][0]:
			# 	to_send = [val for val in temp_data if acr in val.values()[0]][0]
		# print to_send
		# print len(to_send)
		return to_send
	
if __name__ == '__main__':
	acr_obj = Acronyms()
	acr_obj.getFullForm('chief executive officer')
	# acr_obj.getsynonyms('engr')
	# synonyms_list = [ 'cio', 'ceo', 'cfo']
	# for syn in synonyms_list:
	# 	acr_obj.getsynonyms(syn)
	