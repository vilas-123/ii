import pandas as pd
import json
import traceback
import gearman
import re
from pymongo import MongoClient

class icpDataReader(object):
	def __init__(self):
		try:
			self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
			self.sfdc_db = self.client["tata_sfdc_data"]
		except Exception :
			print(traceback.format_exc())

	def readPredictionData(self):
		df = pd.read_excel('Quest_Account Level_Segment Mapped_03122018_Revised.xlsx', sheet_name='Database')
		columns = list(df.columns)
		aaaaa = []
		try:
			dataDict = []
			for i in df.index:
				tempData = {}
				for col in columns:
					column = re.sub(r'\s+', '_', col)
					column = re.sub(r'\/+', '_', column)
					column = re.sub(r'\W+', '', column)
					value = df[col][i]
					if pd.isna(value):
						if column.lower() in ["et500_yes_no","global_250"]:
							value = "No"
						else:
							value = ""
					if value == "-" or value == "--":
						value = ""
					# if column.lower() in ["apac_region_presence_no_of_offices" , "total_no_of_offices","no_of_countries","no_of_offices_in_india","no_of_offices_in_mecaa_region","no_of_offices_in_rest_of_apac","no_of_offices_in_rest_of_europe"]:
					if column.lower() in ["turnover_mn"]:
						try:
							if isinstance(value,unicode):
								value = value.encode('ascii', 'ignore').decode('ascii')
							else:
								value = str(value)
							value = re.sub(r'[^\d\.\+\-]','',value)
							if value == "5.35.3":
								value = "5.3"
						except Exception:
							print traceback.format_exc()
							
					if column.lower() in ["employees"]:
						try:
							if isinstance(value,unicode):
								value = value.encode('ascii', 'ignore').decode('ascii')
							else:
								value = str(value)
							value = re.sub(r'[^\d\.\+\-]','',value)
						except Exception:
							print traceback.format_exc()
					
					if column.lower() in [
									 'no_of_offices_in_india',
									 'americas_region_presence_no_of_offices',
									 'no_of_offices_in_australia',
									 'no_of_offices_in_singapore',
									 'no_of_offices_in_france',
									 'total_no_of_offices',
									 'no_of_offices_in_japan',
									 'no_of_countries',
									 'no_of_offices_in_south_america',
									 'no_of_offices_in_rest_of_europe',
									 'no_of_offices_in_hongkong',
									 'apac_region_presence_no_of_offices',
									 'europe_region_presence_no_of_offices',
									 'no_of_offices_in_mecaa_region',
									 'no_of_offices_in_nordics',
									 'no_of_offices_in_uk',
									 'no_of_offices_in_rest_of_apac',
									 'no_of_offices_in_north_america',
									 'no_of_offices_in_germany'
								]:
						try:
							# print "---->",value
							if "+" in str(value):
								value = str(re.sub(r"\+", "", value)).strip()
							if "," in str(value):
								value = str(re.sub(r"\,", "", value)).strip()
							if value in [" ",' ']: value = ""
							if column.lower() in ["total_no_of_offices"]:
								v_ = value
								value = str(re.sub(r"\s+", "", value)).strip()
								# if v_ != value :
								# 	print ">>>>>>",value
							value = str(int(float(value or 0 )))
							# print value
						except Exception:
							print traceback.format_exc()
					# if column.lower() in ["turnover_mn"]:
					# 	if value not in aaaaa:
					# 		aaaaa.append(value)

						# if re.compile(r"\d+\+").search(value):
						# 	value = str(re.sub(r"\+", "", value)).strip()

					tempData[column.lower()] = value
				dataDict.append(tempData)
			# print json.dumps(aaaaa,indent = 4)
			# for each in aaaaa:
			# 	try:
			# 		float(each)
			# 	except Exception:
			# 		print each
		except Exception as e:
			print(e)
		self.saveInMongo(dataDict)

	def saveInMongo(self,dataDict):
		source_col = self.sfdc_db["icp_5000_accounts_dump"]
		source_col.insert_many(dataDict)





if __name__ == '__main__':
	try:
		obj = icpDataReader()
		obj.readPredictionData()
	except Exception :
		print(traceback.format_exc())
