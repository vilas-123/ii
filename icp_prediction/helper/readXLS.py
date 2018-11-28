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
		df = pd.read_excel('Quest_Account Level_05Nov18.xlsx', sheet_name='Database')
		columns = list(df.columns)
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
					
					tempData[column.lower()] = value
				dataDict.append(tempData)
		except Exception as e:
			print(e)
		self.saveInMongo(dataDict)
			
	def saveInMongo(self,dataDict):
		source_col = self.sfdc_db["icp_5000_accounts"]
		source_col.insert_many(dataDict)
		
		
			
		

if __name__ == '__main__':
	try:
		obj = icpDataReader()
		obj.readPredictionData()
	except Exception :
		print(traceback.format_exc())