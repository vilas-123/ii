import json
import re

class Cleaner(object):
	def __init__(self):
		self.synonym_list = {}
		self.country_list = []

	def getsynonyms(self, country_flag):
		with open('helper/sysnonyms.json', 'r') as words:
			self.synonym_list = json.load(words)
		with open('helper/country_db.json', 'r') as data:
			country_names = json.load(data)
			temp_list = country_names["country"]
			if country_flag and not self.country_list:
				for i in temp_list.values():
					for j in i:
						self.country_list.append(j.lower())

	def synonymsMatch(self, comp_name, flag = False, country_flag = True):
		try:
			self.getsynonyms(country_flag)
			keys = self.synonym_list.keys()
			pipe_list = ""
			comp_name = re.sub(r'[()-]', ' ', comp_name.lower())
			comp_name = re.sub(r'[\\\/.]', '', comp_name.lower())
			# comp_name = re.sub(r'\(.*?\)', ' ', comp_name.lower())
			comp_name = re.sub(r'[^a-zA-Z0-9& ]', '', comp_name.lower())
			comp_name = re.sub(r'\s+', ' ', comp_name)
			# print comp_name

			##replaceing p with private that comes behind variations of limited
			#to replace l with limited when it comes at end of comp name
			comp_name = re.sub(r'\bl$','limited',comp_name)
			comp_name = re.sub(r'\b(p)\b\s(?='+r'|'.join(self.synonym_list["limited"])+r')','private ', comp_name)
			comp_name = re.sub(r'\s+', ' ', comp_name)

			for key in keys:
				temp_syn_list = self.synonym_list[key]
				exp = self.regexList(temp_syn_list)
				if flag:
					comp_name = re.sub(r''.join(exp), '', comp_name)
					comp_name = re.sub(r'&', '', comp_name)
				else:
					comp_name = re.sub(r''.join(exp), ' ' + key + ' ', comp_name)
			if flag:
				new_comp_name = ""
				list_comp_name = comp_name.split()
				if country_flag:
					if list_comp_name and list_comp_name[-1] in self.country_list:
						list_comp_name[-1] = ""
						new_comp_name = " ".join(list_comp_name)
						new_comp_name = new_comp_name.strip()
						comp_name = new_comp_name
			comp_name = re.sub(r'\s+', ' ', comp_name)
			comp_name = comp_name.strip()
			# print "leaving syn match", comp_name
		except Exception:
			import traceback
			print traceback.format_exc()
			print "synonyms func error"
		return comp_name

	def regexList(self, list_name):
		if all(map(lambda x:str(x).isalpha(),list_name)):
			exp = '(\\b' + '\\b|\\b'.join(list_name)+ '\\b' + ')'
		else:
			exp = '(\\b\\s*' + '\\s*\\b|\\b\\s*'.join(list_name)+ '\\s*\\b' + ')'
		return exp

if __name__ == '__main__':
	clean_obj = Cleaner()
	# clean_obj.synonymsMatch("india light information systems private limited", True)
	print clean_obj.synonymsMatch("bank of india corp", True)
