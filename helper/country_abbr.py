import re
import pycountry
import sys
import traceback

def nameChanger(country_name):
	returnvalue = country_name
	try:
		country_name = country_name.lower()
		for country in pycountry.countries:
			country_match = re.findall(r'\'([a-zA-Z. ]+?)\'', str(country).lower())
			if country_match and country_name in country_match:
				# print country_name, ':', country_match, country_match[0]
				returnvalue =  country_match[0]
	except:
		print "some error occurred"
		print traceback.format_exc()
	return returnvalue.upper()
		
							
# if __name__ == '__main__':
# 	new_dct = {}
# 	dct = {u'Europe': [u'Italy', u'Germany', u'Montenegro'], u'South America': [u'Brazil'], u'Australia Oceania': [u'Australia', u'New Zealand'], u'Other': [u'ME', u'SE Asia'], u'Asia': [u'India', u'China']}
# 	print dct
# 	for c, con in dct.items():
# 		if isinstance(con, list):
# 			count_code = []
# 			for coun in con:
# 				count_code.append(nameChanger(coun))
# 			new_dct[c] = count_code
# 	print new_dct
