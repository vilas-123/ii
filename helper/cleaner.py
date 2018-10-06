from nltk.corpus import stopwords
import traceback
import itertools
import regex
import json
import re

class Cleaner(object):
	def __init__(self):
		self.stopwords = filter(lambda x: len(x) > 1,stopwords.words('english'))
		with open("helper/domain_names.json","r") as f:
			domain_dict = json.load(f)
			if "brand_top_level_domains" in domain_dict: del domain_dict["brand_top_level_domains"]
			self.domain_names = list(set(itertools.chain.from_iterable(domain_dict.values())))
		with open('helper/sysnonyms.json', 'r') as words:
			self.synonym_list = json.load(words)
		with open("helper/company_types_abbr.json") as f:
			company_types_abbr = map(lambda x:x["abbr_cleaned"],json.load(f))
			self.company_types_abbr = list(set(company_types_abbr) - set(sum(self.synonym_list.values(),[])))
		self.country_list = self.get_countries()
		self.common_company_words = list(set(sum(self.synonym_list.values(),[]) + self.company_types_abbr))

	def get_countries(self):
		country_list = []
		with open('helper/country_db.json', 'r') as data:
			country_names = json.load(data)
			temp_list = country_names["country"]
			for i in temp_list.values():
				country_list.extend(map(lambda x:x.strip().lower(), i))
		return country_list

	def synonymsMatch(self, comp_name, flag = False, country_flag = True):
		try:
			keys = self.synonym_list.keys() + self.company_types_abbr
			###################################################################
			#  to handle co.pvt.ltd names
			#  regex_expr:  (?<=co|pvt)\.(?=ltd|limited)
			#  intentionally used regex package instaed or re.. because re was giving errors for lookbehind, lookahead operators
			regex_pattern = regex.compile('(?<=' + '|'.join(self.synonym_list["private"] + ["p"] + self.synonym_list["company"]) + ')\.(?=' + '|'.join(self.synonym_list["limited"] + ["l$"]) + ')')
			comp_name = regex.sub(regex_pattern, ' ', comp_name.lower())
			regex_pattern = '(?<=' + '|'.join(self.synonym_list["company"]) + ')\.(?=' + '|'.join(self.synonym_list["private"] + ["p"]) + ')'
			comp_name = regex.sub(regex_pattern, ' ', comp_name.lower())
			###################################################################

			comp_name = re.sub(r'\b' + r'\b|\b'.join(map(lambda x:re.escape(x),self.domain_names)) + r'\b',' ',comp_name.lower())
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
			clean_comp_name = comp_name
			for key in keys:
				exp = self.regexList(key)
				valid_match = self.extra_validation(exp, comp_name)
				if flag:
					splitted_comp_name = comp_name.split()
					# comp_name = re.sub(r''.join(exp), '', comp_name)
					###### to remove all words after blacklisted word ########
					intermediate_clean_comp_name = re.sub(r''.join(exp), '', comp_name) if valid_match else comp_name
					removed_words_indexes = map(lambda x:splitted_comp_name.index(x),set(splitted_comp_name) - set(intermediate_clean_comp_name.split()))
					end_index = min(removed_words_indexes) if removed_words_indexes else len(splitted_comp_name)
					comp_name = " ".join(splitted_comp_name[:end_index])
				else:
					comp_name = re.sub(r''.join(exp), ' ' + key + ' ', comp_name) if valid_match else comp_name

			if flag:
				new_comp_name = ""
				list_comp_name = comp_name.split()
				if country_flag:
					if list_comp_name and list_comp_name[-1] in self.country_list:
						list_comp_name[-1] = ""
						new_comp_name = " ".join(list_comp_name)
						new_comp_name = new_comp_name.strip()
						comp_name = new_comp_name

				####### to add next word in case clean names ends with stopword ######
				if comp_name.split() and comp_name.split()[-1] in self.stopwords:
					stopword_index = clean_comp_name.split().index(comp_name.split()[-1])
					comp_name = " ".join(clean_comp_name.split()[:stopword_index+2])
			comp_name = re.sub(r'\s+', ' ', comp_name)
			comp_name = comp_name.strip()
			# print "leaving syn match", comp_name
		except Exception as e:
			print "Error in synonymsMatch:\n", traceback.format_exc(), e
		return comp_name

	def regexList(self, abbr):
		if abbr in self.synonym_list:
			list_name = self.synonym_list[abbr]
			exp = '(\\b' + '\\b|\\b'.join(list_name) + '\\b' + ')'
		elif abbr in self.company_types_abbr:
			exp = '(?<=\\w)\\b\\s*' + abbr + '\\s*\\b$'
		return exp

	def extra_validation(self, re_pattern, company_name):
		flag = False
		try:
			check_exp = re_pattern + "(?P<next>$|\\s*.+?\\b)"
			check_match = re.search(r''.join(check_exp), company_name)
			check_str = check_match.groupdict().get("next","").strip() if check_match else ""
			flag = bool(check_match and (not check_str or check_str in self.common_company_words))
		except Exception as e:
			print "Error in extra_validation: \n", traceback.format_exc(),e
		return flag


if __name__ == '__main__':
	clean_obj = Cleaner()
	# clean_obj.synonymsMatch("india light information systems private limited", True)
	while True:
		company_name = raw_input("\nName: ")
		print "==stripped_name==>", clean_obj.synonymsMatch(company_name, True)
		print "==company_name==>", clean_obj.synonymsMatch(company_name)
