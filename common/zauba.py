import requests
import json
from bs4 import BeautifulSoup

class zaubaSearch():
		
	def searchResult(self, company_name):
		search = requests.get("https://www.zaubacorp.com/companysearchresults/"+company_name)
		response = BeautifulSoup(search.content,"lxml")
		table = response.table
		if table and table.find_all('tr'):
			result = table.find_all('tr')
		limit = [10 if len(result) > 10 else len(result)]
		output = []
		for i in range(1, len(result)):
			company = {}
			company["company_url"] = ""
			company["ticker"] = ""
			company["site_link"] = result[i].find('a')['href']
			company["company_name"] = result[i].find('a').find('h5').string
			company["address"] = result[i].find_all("td")[2].text
			output.append(company)
		return output

if __name__ == '__main__':
	obj = zaubaSearch()
	print json.dumps(obj.searchResult("genpact"),indent=4)