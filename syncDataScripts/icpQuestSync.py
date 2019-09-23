import pandas as pd
import json
import traceback
import gearman
import re
from pymongo import MongoClient
from copy import deepcopy
from tqdm import tqdm

class ExcelToJson():
	def __init__(self):
		self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
		self.collection = self.client["tata_sfdc_data"]

	def removeEmptyRowSColumns(self,df_search):
		df_search = df_search.dropna(axis='columns', how='all')
		df_search = df_search.dropna(axis='rows', how='all')
		return df_search

	def turnoverOperations(self,value):
		if value:
			# p_flag = True if value == "109,573" else False
			# if p_flag :print value,"*"*30
			try:
				if isinstance(value,unicode):
					value = value.encode('ascii', 'ignore').decode('ascii')
				else:
					value = str(value)
				value = re.sub(r'[^\d\.\+\-]','',value)
				if value == "5.35.3": value = "5.3"
			except Exception:
				print traceback.format_exc()
			# if p_flag : print value
		return value

	def employeesOperations(self,value):
		if value:
			try:
				if isinstance(value,unicode): value = value.encode('ascii', 'ignore').decode('ascii')
				else: value = str(value)
				value = re.sub(r'[^\d\.\+\-]','',value)
			except Exception:
				print traceback.format_exc()
		return value

	def totalCountriesOperations(self,value):
		try:
			if isinstance(value,unicode): value = value.encode('ascii', 'ignore').decode('ascii')
			else: value = str(value)
			value = value.replace(',',"").strip()
			if "http" in value or "www" in value: value = "0"
			if value in [""," ","  "]: value = "0"
		except Exception:
			print traceback.format_exc()
		return value

	def commonOperations(self,df,sheet_name):
		update_key ={
			"No of offices in HongKong": "no_of_offices_in_hongkong",
			"No of offices in Rest of APAC": "no_of_offices_in_rest_of_apac",
			"APAC Region Presence (No of Offices)": "apac_region_presence_no_of_offices",
			"ET500 (Yes/No)": "et500_yes_no",
			# "ETTop500" : "et500_yes_no",
			"No of offices in Japan": "no_of_offices_in_japan",
			"Account Name": "account_name",
			# "CompanyName" : "account_name",
			"Global 250": "global_250",
			"HQ_Region": "hq_region",
			"Total No of Offices": "total_no_of_offices",
			"No of offices in UK": "no_of_offices_in_uk",
			"HQ_Country": "hq_country",
			"No of Offices in India": "no_of_offices_in_india",
			"Remarks": "remarks",
			"Segment": "segment",
			"Industry": "industry",
			"Account ID": "account_id",
			"No of offices in France": "no_of_offices_in_france",
			"Employees": "employees",
			"No of offices in Rest of Europe": "no_of_offices_in_rest_of_europe",
			"No of Offices in South America": "no_of_offices_in_south_america",
			"No of offices in Nordics": "no_of_offices_in_nordics",
			"Account RTM": "account_rtm",
			"No of Countries": "no_of_countries",
			"Europe Region Presence (No of Offices)": "europe_region_presence_no_of_offices",
			"No of offices in Australia": "no_of_offices_in_australia",
			"ICT Spending ($ Mn)": "ict_spending__mn",
			"No of Offices in North America": "no_of_offices_in_north_america",
			"No of Offices in MECAA Region": "no_of_offices_in_mecaa_region",
			"No of offices in Singapore": "no_of_offices_in_singapore",
			"No of offices in Germany": "no_of_offices_in_germany",
			"Turnover_$Mn": "turnover_mn",
			# "Turnover_USDmn" : "turnover_mn",
			"Americas Region Presence (No of Offices)": "americas_region_presence_no_of_offices",
			"FileName": "filename",
			"Local_Region": "local_region",
			"SalesGroup": "salesgroup",
			"Local_Country": "local_country",
			"AM Region": "am_region"
			# "Website" :"website"
		}

		if sheet_name in ["SP-Telco"]:
			update_key.update({"Tier (SP)" : "tier_sp", "Account Owner: Region" : "account_owner_region"})


		df = df.replace(['-'],[""])
		df = df.replace(['--'],[""])
		df = df.rename(columns=update_key)

		key_selection = ['no_of_countries','total_no_of_offices', 'no_of_offices_in_france', 'no_of_offices_in_uk', 'no_of_offices_in_germany',
						'no_of_offices_in_nordics', 'no_of_offices_in_rest_of_europe', 'europe_region_presence_no_of_offices',
						'no_of_offices_in_singapore', 'no_of_offices_in_hongkong', 'no_of_offices_in_australia', 'no_of_offices_in_japan',
						'no_of_offices_in_rest_of_apac', 'apac_region_presence_no_of_offices', 'no_of_offices_in_india', 'no_of_offices_in_mecaa_region',
						'americas_region_presence_no_of_offices', 'no_of_offices_in_north_america', 'no_of_offices_in_south_america']
		#only for 243 Accounts
		# key_selection = ['no_of_countries', 'no_of_offices_in_france', 'no_of_offices_in_uk', 'no_of_offices_in_germany', 'no_of_offices_in_nordics',
		#  				'no_of_offices_in_rest_of_europe', 'no_of_offices_in_singapore', 'no_of_offices_in_hongkong', 'no_of_offices_in_australia',
		#  				'no_of_offices_in_japan', 'no_of_offices_in_rest_of_apac','no_of_offices_in_india', 'no_of_offices_in_mecaa_region',
		#  				'no_of_offices_in_north_america', 'no_of_offices_in_south_america']

		df[["et500_yes_no"]]      = df[["et500_yes_no"]].replace(['',"NO","no","Apollo Hospitals Enterprise Ltd.","Prism Johnson Ltd.","ICICI Bank Ltd.","MphasiS Ltd.","Blue Star Ltd."],["No","No","No","Yes","Yes","Yes","Yes","Yes"])
		df[["global_250"]]        = df[["global_250"]].replace(['',"Flex Ltd","BPCE SA","Industrial and Commercial Bank of China Ltd","Wal-Mart Stores Inc","Robert Bosch GmbH","Electricite de France SA","Anthem Inc","Carrefour SA","Bouygues SA","Lloyds Banking Group Plc","The Kroger Co","Auchan Holding S.A.","Quanta Computer Inc","The Procter & Gamble Co","Nissan Motor Co Ltd","Audi AG","F. Hoffmann-La Roche Ltd","TPG Capital LP","PetroChina Co Ltd","Glencore Plc","Chevron Corporation","United Parcel Service Inc","NTT DOCOMO, Inc.","America Movil, S.A.B. DE C.V.","T-Mobile US, Inc."],["No","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes","Yes"])
		df['turnover_mn']         = df['turnover_mn'].apply(self.turnoverOperations)
		df['employees']           = df['employees'].apply(self.employeesOperations)
		for each_key in key_selection: df[each_key]= df[each_key].apply(self.totalCountriesOperations)
		return df

	def addSuggestedProducts(self, df):
		columns = list(df.columns)
		try:
			data_list = []
			for i in df.index:
				tempData = {}
				for column in columns:
					value = df[column][i]

					if column in ["Mobile Core", "GSIP", "MOVE", "MMX", "MSS", "HOSTING", "GHCC", "GVPN", "DDOS", "Core Network Services"]:
						if "suggested_products" not in tempData: tempData["suggested_products"] = {}
						tempData["suggested_products"][column] = True if value.lower() == "yes" else False

					elif column in ["Remote Production", "Storage", "Video Connect", "Playout", "OTT", "Ultra Live"]:
						if "suggested_products" not in tempData: tempData["suggested_products"] = {}
						tempData["suggested_products"][column] = True if value.lower() == "yes" else False

					else:
						tempData[column] = value

				data_list.append(tempData)
		except Exception:
			print traceback.format_exc()
		return pd.DataFrame(data_list)

	def main(self):
		each_sheet_data = {}
		merged_data = []
		merged_data_account_id = []
		duplicate_data = []
		try:
			file_name = "propensity/sheets/Database for Integrate_25_apr_2019.xlsx"
			xls_file = pd.ExcelFile(file_name)
			self.collection["icp_10000_accounts_25_apr"].drop()
			self.collection["icp_10000_accounts_25_apr_duplicate"].drop()
			self.collection["icp_10000_accounts_25_apr_raw_dump"].drop()
			for each_sheet  in tqdm(["Enterprise","SP-Telco","SP-Non Telco","MES"]):
				df = xls_file.parse(each_sheet)
				df = df.fillna('')
				# df = self.removeEmptyRowSColumns(df)
				df_columns = list(df.columns.values)
				df = self.commonOperations(df,each_sheet)
				df["sheet_name"] = each_sheet
				if each_sheet == "Enterprise":
					df = df.drop(["IoT Connect", "ISN, VUT", "GSIP", "IZO Private Cloud", "UCaaS", "IZO Cloud Storage", "GVPN",
								"Managed Public Cloud", "Ethernet", "GHCC", "MHS", "IZO WAN-SDWAN", "SIM Connect",
								"Managed DDoS","SIEM+SOC","Internet Services", "MVNE"],axis = 1)
				
				if each_sheet in ["SP-Telco","MES"]: df = self.addSuggestedProducts(df)
				
				json_data = df.to_dict('records')
				each_sheet_data[each_sheet] = deepcopy(json_data)
				sheet_name = "_".join("_".join(each_sheet.split("-")).split()).lower()
				self.collection["icp_10000_accounts_25_apr_raw_dump"].insert_many(json_data)
			
			for segment_accounts in [each_sheet_data["SP-Telco"], each_sheet_data["MES"], each_sheet_data["Enterprise"], each_sheet_data["SP-Non Telco"]]:
				for each in segment_accounts:
					if each["account_id"] not in merged_data_account_id:
						merged_data_account_id.append(each["account_id"])
						merged_data.append(each)
					else:
						duplicate_data.append(each)
					
			if merged_data : self.collection["icp_10000_accounts_25_apr"].insert_many(merged_data)
			if duplicate_data : self.collection["icp_10000_accounts_25_apr_duplicate"].insert_many(duplicate_data)
		except Exception as e:
			print traceback.format_exc()

		return json.dumps({})


if __name__ == '__main__':
	try:
		obj = ExcelToJson()
		obj.main()
	except Exception :
		print(traceback.format_exc())
