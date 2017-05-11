import requests
from bs4 import BeautifulSoup as bs

def ivCall(req_obj, query):
        debug = 0
        # data = dict(gs_searchString = sys.argv[1], gsearch="true", methodName="executeSearch",pageNum=1,searchTarget="COMPANY")
        # response2 = self.session.get("https://my.insideview.com/iv/simplesearch.do", params = data)	
        response3 = req_obj.get('https://my.insideview.com/iv/simplesearch.do?allCompanies=true&methodName=executeSearch&pageNum=1&searchTarget=COMPANY&gs_searchString=' + sys.argv[1])
        companies_dict = {}
        soup =  bs(response3.content,'lxml')
        to_search = soup.find("div",{"id" : "company_results_table"})
        for link in to_search.find_all('a',class_= "comp_name_class bluefont company-hover"):
                if debug:
                        print "*"*100
                        print link
                        print link.get('name').split('_')[1]
                companies_dict[link.text.strip()] = 'https://my.insideview.com' + link.get('href')
                response4 = req_obj.get('https://my.insideview.com' + link.get('href'))
                response5 = req_obj.get('https://my.insideview.com/iv/companyinfo.do?methodToCall=getFinancialDetails&id=' + link.get('name').split('_')[1])
                with open('file.html', 'w') as fw:
                        fw.write(response5.content)
                # raw_input("???")
        return companies_dict

if __name__ == '__main__':
	pass