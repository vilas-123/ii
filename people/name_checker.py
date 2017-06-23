import json
import ngram
import traceback
from helper.cleaner import Cleaner

class GetCompany(object):
	def __init__(self):
		self.cleanobj = Cleaner()
		self.comp_list = []
	
	def getCompName(self, query, result):
		matched_name = ""
		if len(query.split()) <= 3:
			threshold = 0.66
		else:
			threshold = 0.75
		output = []
		for k,v in result.iteritems():
			if v >= threshold:
				output.append([k,v])
		# print "output :",output
		if output:
			output = sorted(output, key = lambda x: x[1])
			if len(output) > 1:
				if output[0][1] == output[1][1]:
					matched_name = ""
				else:
					matched_name = output[0][1]
			else:
				matched_name = output[0][0]
		return matched_name
	
	def getName(self, company_list, query):
		company_name = query.lower()
		temp_list = []
		temp_dict = {}
		
		for name in company_list:
			temp_list.append(name.lower())
		if company_name in temp_list:
			return query
		
		for name in company_list:
			temp_dict[name] = self.cleanobj.synonymsMatch(name.lower())
		mod_company_name = self.cleanobj.synonymsMatch(company_name)
		
		for name in temp_dict:
			if mod_company_name == temp_dict[name]:
				return name
		
		result1 = self.ngramMatch(company_name, temp_dict)
		result2 = self.fromNgramPackage(mod_company_name, temp_dict)
		# print "*"*50
		# print result1
		# print result2
		# print "*"*50
		matched_name = self.getCompName(query, result1)
		if not matched_name:
			matched_name = self.getCompName(query, result2)
		print "1st match: ", matched_name
		if matched_name:
			matched_name = self.finalValidation(company_name, matched_name)
		print "2nd match: ",matched_name
		return matched_name

	def finalValidation(self, company_name, matched_name):
		incorrect_match = False
		company_name_split = company_name.strip().lower().split()
		matched_name_split = matched_name.strip().lower().split()
		to_check_index = 0
		for word in company_name_split:
			if word in matched_name_split:
				word_index = matched_name_split.index( word )
				if word_index >= to_check_index:
					to_check_index = word_index
				else:
					incorrect_match = True
					break
		if incorrect_match:
			matched_name = ""
		return matched_name
		
	def ngramMatch(self, company_name, comp_dict):
		query_ngrams = {}
		suggestion_ngrams = {}
		query_ngrams[company_name] = self.gramSaver(self.cleanobj.synonymsMatch(company_name, True))
		for key in comp_dict:
			suggestion_ngrams[key] = self.gramSaver(self.cleanobj.synonymsMatch(key, True))
		max_val = []
		for key in query_ngrams[company_name].keys():
			max_val.append(int(key.split('_')[0]))

		for key in suggestion_ngrams:
			if len(suggestion_ngrams[key].keys()) == len(query_ngrams[company_name].keys()):
				if query_ngrams[company_name][str(max(max_val))+'_gram'] == suggestion_ngrams[key][str(max(max_val))+'_gram']:
					return {key:1}
		score_dict = {}
		reduced_suggestion = filter(lambda x: len(suggestion_ngrams[x].keys()) >= len(query_ngrams[company_name].keys())  ,suggestion_ngrams.keys())
		for key in reduced_suggestion:
			for query_grams in query_ngrams[company_name]:
				threshold = 0.0
				temp_threshold = 0.0
				count = len(set(suggestion_ngrams[key][query_grams]) & set(query_ngrams[company_name][query_grams]) )
				if count:
					threshold = float(count)/float(len(suggestion_ngrams[key][query_grams]))
				temp_threshold = threshold
				if key not in score_dict:
					score_dict[key] = threshold
				elif threshold > score_dict[key] :
					score_dict[key] = threshold
		# print "from ngrams",score_dict,"\n"
		return score_dict
		# if score_dict:
			
			# temp_name = max(score_dict, key = score_dict.get)
			# return [score_dict[temp_name], temp_name]
		# else:
		# 	print "no company found"
					
	def fromNgramPackage(self, company_name, comp_dict):
		limit = len(company_name.split())
		score = 0.0
		package_score_dict = {}
		temp_name = ""
		for val in comp_dict:
			score = ngram.NGram.compare(company_name, comp_dict[val], N=limit)
			package_score_dict[val] = score
		# print "from package:",package_score_dict
		return package_score_dict
		# if package_score_dict:
		# 	temp_name = max(package_score_dict, key = package_score_dict.get)
		# if temp_name:
		# 	return [package_score_dict[temp_name], temp_name]
		# else:
		# 	print "no company found"
		
	def gramSaver(self, value):
		ngrams = {}
		limit = len(value.split())
		for i in range(limit , 0, -1):
			key = str(i) + "_gram"
			val = self.find_ngrams(value, i)
			ngrams[key] = val
		return ngrams
			
	def find_ngrams(self, comp_name, n):
		input_list = comp_name.split()
		ngram_list = zip(*[input_list[i:] for i in range(n)])
		ngram_list = [' '.join(i) for i in ngram_list]
		return ngram_list
	
if __name__ == '__main__':
	obj = GetCompany()
	result = obj.getName( [ "MDA Information Systems","Mainline Information Systems","light information system",
						   "Global Information Systems","Key Information Systems","Zenith Information Systems"] ,'light' )
	print result