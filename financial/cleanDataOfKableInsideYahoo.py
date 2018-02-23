import json
import os
import re
from unidecode import unidecode
import traceback
from collections import OrderedDict

class cleanDataOfKableInsideYahoo(object):
    def __init__(self):

        self.quarters={
            "03":"Q1",
            "3":"Q1",
            "06":"Q2",
            "6":"Q2",
            "09":"Q3",
            "9":"Q3",
            "12":"Q4",
            "Jan":"Q1",
            "Feb":"Q1",
            "Mar":"Q1",
            "Apr":"Q1",
            "May":"Q2",
            "Jun":"Q2",
            "Jul":"Q2",
            "Aug":"Q3",
            "Sep":"Q3",
            "Oct":"Q3",
            "Nov":"Q4",
            "Dec":"Q4"
        }

        self.yahooKeyFormat={
            "Net income":"Net Income",
            "Total revenue" :"Total Revenue",
            "Cost of revenue":"Cost of Revenue",
            "Income before tax" :"Income Before Tax",
            "Gross profit" :"Gross Profit",
            "Operating income or loss" :"Operating Income"
        }  #"Income After Tax", manually appending

        self.craftKeyFormat={
            "Net Income":"Net Income",
            "Net Income After Taxes" : "Income After Tax",
            "Total Revenue" :"Total Revenue",
            "Cost of Revenue, Total":"Cost of Revenue",
            "Net Income Before Taxes" :"Income Before Tax",
            "Gross Profit" :"Gross Profit",
            "Operating Income" :"Operating Income"
        }

        self.insideviewKeyFormat={

            "Net Income":"Net Income",
            "Income After Tax" : "Income After Tax",
            "Total Revenue" :"Total Revenue",
            "Cost of Revenue, Total":"Cost of Revenue",
            "Income Before Tax" :"Income Before Tax",
            "Gross Profit" :"Gross Profit",
            "Operating Income" :"Operating Income"
        }

        self.kableKeyFormat={
            "Net Income":"Net Income",
            "Net Income After Taxes" : "Income After Tax",
            "Total Revenue" :"Total Revenue",
            "Cost of Revenue, Total":"Cost of Revenue",
            "Net Income Before Taxes" :"Income Before Tax",
            "Gross Profit" :"Gross Profit",
            "Operating Income" :"Operating Income"
        }

        self.kableKeyFormat1={
            "Total Equity":"FinanceSSL",
            "Total Liabilities":"FinanceSSL",
            "Total Assets":"FinanceSSL",
            "Cash from Financing Activities":"FinanceSSL",
            "Financing Cash Flow Items":"FinanceDSL",
            "Total Liabilities & Shareholders' Equity":"FinanceDSL",
            "Other Long Term Assets, Total":"FinanceDSL",
            "Property/ Plant/ Equipment, Total - Net":"FinanceDSL",
            "Amortization":"FinanceDSL",
            "Other Investing Cash Flow Items, Total":"FinanceDSL",
            "Research & Development":"FinanceDSL",
            "Accounts Payable":"FinanceDSL",
            "Long Term Debt":"FinanceDSL",
            "Depreciation/ Depletion":"FinanceDSL",
            "Depreciation/ Amortization":"FinanceDSL",
            "Provision for Income Taxes":"FinanceDSL",
            "Intangibles, Net":"FinanceDSL",
            "Total Long Term Debt":"FinanceDSL",
            "Working Capital Turnover":"FinanceARL",
            "Current Ratio":"FinanceARL",
            "Current Asset Turnover":"FinanceARL",
            "Inventory Turnover":"FinanceARL",
            "EPS Growth":"FinanceARL",
            "Sales Growth":"FinanceARL",
            "PBT Margin (Profit Before Tax)":"FinanceARL",
            "Book Value per Share":"FinanceARL",
            "EPS (Earnings per Share)":"FinanceARL",
            "Cash Ratio":"FinanceARL",
            "Quick Ratio":"FinanceARL",
            "EBITDA Growth":"FinanceARL"}

        self.yahooKeyFormat1={
            "Earnings before interest and taxes":"yearly",
            "Selling general and administrative" :"yearly",
            "Research development" :"yearly",
            "Non-recurring" :"yearly",
            "Net income from continuing ops":"yearly",
            "Preferred stock and other adjustments":"yearly",
            "Net income applicable to common shares":"yearly",
            "Income tax expense":"yearly",
            "Interest expense":"yearly",
            "Minority interest":"yearly"
        }

        self.required_craft_keys_mapping = {'Grossprofit':'Gross Profit',
          'EBIT': 'Operating Income',
          'Income Taxes Paid':'',
          'Cost of goods sold': 'Cost of Revenue',
          'Revenue': 'Total Revenue',
          'Net Income': 'Net Income',
          "Pre tax profit" : "Income Before Tax"
          }



    def unpredictiveQuarter(self,quarterMonth):
        unpredictiveQuarterPattern=[["1","2","4","01","02","04","Q1"],["5","7","05","07","Q2"],["8","10","08","Q3"],["11","Q4"]]
        for list1 in unpredictiveQuarterPattern:
            if quarterMonth in list1:
                return list1[-1]


    def valueModifier(self,value,check="justforValue"):
        # print "value start ", value
        try:
            value=unidecode(value)
            value=re.sub(r'^-$','',value )
            value=value.replace(",","")
            value=value.replace("/","-")
            # print "valueModifier value : ", value
            if check =="yahooYearly":
                value=re.findall(r'\d{1,2}-(\d{4})',value)[0]
            if check =="insideviewYearly":
                value=re.findall(r'(\d{4})',value)[0]
            if check =="insideviewQuarterly":
                value=re.findall(r'(\d{4})-(\d{1,2})',value)
                if value and value[0][0] and  value[0][1] and value[0][1] in self.quarters:
                    value =self.quarters[value[0][1]]+'\''+value[0][0]
                elif value and value[0][0] and  value[0][1]:
                    value = self.unpredictiveQuarter(str(value[0][1]))+'\''+value[0][0]
            if check =="yahooQuarterly":
                value=re.findall(r'(\d{1,2})-(\d{4})',value)
                if value and value[0][0] and value[0][1] and value[0][0] in self.quarters:
                    value =self.quarters[value[0][0]]+'\''+value[0][1]
                elif value and value[0][0] and  value[0][1]:
                    value = self.unpredictiveQuarter(str(value[0][0]))+'\''+value[0][1]
            if check =="kableQuarterly":
                value=re.findall(r'([a-zA-Z]{1,3})-(\d{4})',value)
                if value and value[0][0] and value[0][1] and value[0][0] in self.quarters:
                    value =self.quarters[value[0][0]]+'\''+value[0][1]
                elif value and value[0][0] and  value[0][1]:
                    value = self.unpredictiveQuarter(str(value[0][0]))+'\''+value[0][1]
            if check == "thsd_mill":
                minus = True if value.startswith("-") else False
                value = str(float(value)/1000) if ((value and value.isdigit()) or (value and minus)) else value
        except Exception as e:
            print "Exception in valueModifier : : ", e
            print traceback.format_exc()
        # print "value end ",value
        if isinstance(value, list) and not value:
            value = 0
        return value

    def initializer(self,data):
        try:
            self.cleanedData = {}
            self.cleanedData["company_name"]=data["company_name"]
            self.cleanedData["yearly"]={}
            self.cleanedData["quarterly"]={}
            self.cleanedData["currency"]=data["currency"]
            self.cleanedData["format"]=data["format"]
        except Exception as e:
                print "Exception in Initializer : : ", e

    def kable(self,data):
        self.initializer(data)
        for keys in self.kableKeyFormat:
            try:
                self.cleanedData["yearly"][self.kableKeyFormat[keys]]={}
                self.cleanedData["quarterly"][self.kableKeyFormat[keys]]={}
                if keys in data["FinanceSSL"]:
                    for innerKey in data["FinanceSSL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey)
                            self.cleanedData["yearly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceSSL"][keys][innerKey]))})
                elif keys in data["FinanceDSL"]:
                    for innerKey in data["FinanceDSL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey)
                            self.cleanedData["yearly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceDSL"][keys][innerKey]))})


                if keys in data["FinanceSISL"]:
                    for innerKey in data["FinanceSISL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey,"kableQuarterly")
                            self.cleanedData["quarterly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceSISL"][keys][innerKey]))})
                elif keys in data["FinanceDISL"]:
                    for innerKey in data["FinanceDISL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey,"kableQuarterly")
                            self.cleanedData["quarterly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceDISL"][keys][innerKey]))})
            except Exception as e:
                print "Exception in kable : : ", e
                print traceback.format_exc()
        return self.cleanedData


    def yahooFinance(self,data):
        self.initializer(data)

        # print json.dumps(data,indent =4 )
        for keys in self.yahooKeyFormat:
            try:
                self.cleanedData["yearly"][self.yahooKeyFormat[keys]]={}
                self.cleanedData["quarterly"][self.yahooKeyFormat[keys]]={}
                for innerKey in data["yearly"][keys]:
                    innerKey = innerKey.strip()
                    if innerKey != 0 and innerKey != "":
                        value =self.valueModifier(data["yearly"][keys][innerKey],"thsd_mill")
                        newInnerKey =self.valueModifier(innerKey,"yahooYearly")
                    # print innerKey,newInnerKey , value
                        self.cleanedData["yearly"][self.yahooKeyFormat[keys]].update({newInnerKey:value})
                for innerKey in data["quarterly"][keys]:
                    innerKey = innerKey.strip()
                    if innerKey != 0 and innerKey != "":
                        value=self.valueModifier(data["quarterly"][keys][innerKey],"thsd_mill")
                        newInnerKey=self.valueModifier(innerKey,"yahooQuarterly")
                        # print innerKey,newInnerKey
                        self.cleanedData["quarterly"][self.yahooKeyFormat[keys]].update({newInnerKey:value})
            except Exception as e:
                print "Exception in yahooFinance  :: ", e
                print traceback.format_exc()
        try:
            self.cleanedData["yearly"]["Income After Tax"]={}
            self.cleanedData["quarterly"]["Income After Tax"]={}
            for innerKey in data["yearly"]["Income before tax"]:
                innerKey = innerKey.strip()
                if innerKey != 0 and innerKey != "":
                    newInnerKey=self.valueModifier(innerKey,"yahooYearly")
                    yr_IBX_value =unidecode(data["yearly"]["Income before tax"][innerKey])
                    yr_IBX_value=yr_IBX_value.replace("-","")
                    yr_IBX_value=yr_IBX_value.replace(",","")
                    yr_ITE_value=unidecode(data["yearly"]["Income tax expense"][innerKey])
                    yr_ITE_value=yr_ITE_value.replace("-","")
                    yr_ITE_value=yr_ITE_value.replace(",","")

                    if str(yr_IBX_value).isdigit() and str(yr_ITE_value).isdigit():
                        self.cleanedData["yearly"]["Income After Tax"].update({newInnerKey:(str(float(self.valueModifier(data["yearly"]["Income before tax"][innerKey],"thsd_mill"))-float(self.valueModifier(data["yearly"]["Income tax expense"][innerKey],"thsd_mill"))))})
                    else:self.cleanedData["yearly"]["Income After Tax"].update({newInnerKey: "-"})
            for innerKey in data["quarterly"]["Income before tax"]:
                innerKey = innerKey.strip()
                if innerKey != 0 and innerKey != "":
                    newInnerKey=self.valueModifier(innerKey,"yahooQuarterly")
                    qrt_IBX_value =unidecode(data["quarterly"]["Income before tax"][innerKey])
                    qrt_IBX_value=qrt_IBX_value.replace("-","")
                    qrt_IBX_value=qrt_IBX_value.replace(",","")
                    qrt_ITE_value =unidecode(data["quarterly"]["Income tax expense"][innerKey])
                    qrt_ITE_value=qrt_ITE_value.replace("-","")
                    qrt_ITE_value=qrt_ITE_value.replace(",","")

                    if str(qrt_IBX_value).isdigit() and str(qrt_ITE_value).isdigit():
                        self.cleanedData["quarterly"]["Income After Tax"].update({newInnerKey:(str(float(self.valueModifier(data["quarterly"]["Income before tax"][innerKey],"thsd_mill"))-float(self.valueModifier(data["quarterly"]["Income tax expense"][innerKey],"thsd_mill"))))})
                    else:self.cleanedData["quarterly"]["Income After Tax"].update({newInnerKey:"-"})

        except Exception as e:
            print "Exception in yahoofinance : : ", e
            print traceback.format_exc()

        return self.cleanedData

    def insideview(self,data):
        self.initializer(data)
        for keys in self.insideviewKeyFormat:
            try:
                self.cleanedData["yearly"][self.insideviewKeyFormat[keys]]={}
                self.cleanedData["quarterly"][self.insideviewKeyFormat[keys]]={}
                for innerKey in data["yearly"][keys]:
                    if innerKey != "":
                        newInnerKey=self.valueModifier(innerKey,"insideviewYearly")
                        self.cleanedData["yearly"][self.insideviewKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["yearly"][keys][innerKey]))})
                for innerKey in data["yearly"][keys]:
                    if innerKey != "":
                        newInnerKey=self.valueModifier(innerKey,"insideviewYearly")
                        self.cleanedData["yearly"][self.insideviewKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["yearly"][keys][innerKey]))})
                for innerKey in data["quarterly"][keys]:
                    if innerKey != "":
                        newInnerKey=self.valueModifier(innerKey,"insideviewQuarterly")
                        self.cleanedData["quarterly"][self.insideviewKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["quarterly"][keys][innerKey]))})
                for innerKey in data["quarterly"][keys]:
                    if innerKey != "":
                        newInnerKey=self.valueModifier(innerKey,"insideviewQuarterly")
                        self.cleanedData["quarterly"][self.insideviewKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["quarterly"][keys][innerKey]))})
            except Exception as e:
                print "Exception in InsideView  :: ", e
                print traceback.format_exc()

        return self.cleanedData

    def initializer1(self,data):

        try:
            self.cleanedData1 = {}
            self.cleanedData1["company_name"]=data["company_name"]
            self.cleanedData1["FinanceSSL"]={}
            self.cleanedData1["FinanceDSL"]={}
            self.cleanedData1["FinanceARL"]={}
            self.cleanedData1["FinanceSISL"]={}
            self.cleanedData1["FinanceDISL"]={}
            self.cleanedData1["currency"]=data["currency"]
            self.cleanedData1["format"]=data["format"]
        except Exception as e:
                print "Exception in Initializer : : ", e

    def kable1(self,data):
        self.initializer1(data)

        for keys in self.kableKeyFormat1:
            try:
                # print raw_input(json.dumps(data["FinanceSSL"]))
                if keys in data["FinanceSSL"].keys() and self.kableKeyFormat1[keys]=='FinanceSSL':
                    self.cleanedData1["FinanceSSL"][keys]={}
                    for innerKey in data["FinanceSSL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey= self.valueModifier(innerKey)
                            # print raw_input(json.dumps(newInnerKey))
                            self.cleanedData1["FinanceSSL"][keys].update({newInnerKey:(self.valueModifier(data["FinanceSSL"][keys][innerKey]))})
                elif keys in data["FinanceDSL"].keys() and self.kableKeyFormat1[keys]=='FinanceDSL':
                    self.cleanedData1["FinanceDSL"][keys]={}
                    for innerKey in data["FinanceDSL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey)
                            self.cleanedData1["FinanceDSL"][keys].update({newInnerKey:(self.valueModifier(data["FinanceDSL"][keys][innerKey]))})

                elif keys in data["FinanceARL"].keys() and self.kableKeyFormat1[keys]=='FinanceARL':
                    self.cleanedData1["FinanceARL"][keys]={}
                    for innerKey in data["FinanceARL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey)
                            self.cleanedData1["FinanceARL"][keys].update({newInnerKey:(self.valueModifier(data["FinanceARL"][keys][innerKey]))})

                if keys in data["FinanceSISL"].keys() and self.kableKeyFormat1[keys]=='FinanceSSL':
                    self.cleanedData1["FinanceSISL"][keys]={}
                    for innerKey in data["FinanceSISL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey,'kableQuarterly')
                            self.cleanedData1["FinanceSISL"][keys].update({newInnerKey:(self.valueModifier(data["FinanceSISL"][keys][innerKey]))})
                elif keys in data["FinanceDISL"].keys():
                    self.cleanedData1["FinanceDISL"][keys]={}
                    for innerKey in data["FinanceDISL"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            newInnerKey=self.valueModifier(innerKey,'kableQuarterly')
                            self.cleanedData1["FinanceDISL"][keys].update({newInnerKey:(self.valueModifier(data["FinanceDISL"][keys][innerKey]))})

            except Exception as e:
                print "Exception in kable : : ", e
                print traceback.format_exc()
        return self.cleanedData1

    def craftFinance(self, data):
        self.initializer(data)
        # for keys in self.craftKeyFormat:
        #     cleanData["quarterly"][keys]={}
        #     cleanData["yearly"][keys]={}

        # data['quarterly']["Grossprofit"]
        try:
            for required_key in self.required_craft_keys_mapping.keys():
                print required_key
                if required_key in data['yearly']:
                    for each in data['yearly'][required_key].keys():
                        value = data['yearly'][required_key][each]
                        del data['yearly'][required_key][each]
                        data['yearly'][required_key][re.sub(r"['FY\, ']", "", each)] = value

                if required_key in data['quarterly']:
                    for each in data['quarterly'][required_key].keys():
                        if bool(set(each.split(',')).intersection(set(self.quarters.keys()))):
                            value = data['quarterly'][required_key][each]
                            del data['quarterly'][required_key][each]
                            each = each.replace(list(set(each.split(',')).intersection(set(self.quarters.keys())))[0],self.quarters[list(set(each.split(',')).intersection(set(self.quarters.keys())))[0]])
                            data['quarterly'][required_key][each] = value

            for required_key, required_value in self.required_craft_keys_mapping.items():
                # raw_input()
                if required_key in data['quarterly'] and required_value:
                    self.cleanedData['quarterly'][required_value] = dict(sorted(data['quarterly'][required_key].items(), key = lambda x:int(x[0].split(",")[1].strip()+re.sub(r"[^0-9]","",x[0].split(",")[0].strip())))[-5:])#data['quarterly'][required_key]
                    if required_value == "Net Income":
                        self.cleanedData['quarterly']["Income After Tax"] = self.cleanedData['quarterly']["Net Income"]

                if required_key in data['yearly'] and required_value:
                    self.cleanedData['yearly'][required_value] =  dict(sorted(data['yearly'][required_key].items(), key = lambda x:int(x[0]))[-5:])#data['yearly'][required_key]
                    if required_value == "Net Income":
                        self.cleanedData['yearly']["Income After Tax"] = self.cleanedData['yearly']["Net Income"]
            print "\n\n",self.cleanedData, "\n","*"*50
            for each_key in self.cleanedData['quarterly'].keys():
                print each_key
                for each in self.cleanedData['quarterly'][each_key].keys():
                    value = self.cleanedData['quarterly'][each_key][each]
                    del self.cleanedData['quarterly'][each_key][each]
                    each = "'".join(map(lambda x:x.strip(), each.split(",")))
                    self.cleanedData['quarterly'][each_key][each] = value
            print "\n\n",self.cleanedData, "\n","*"*50

        except Exception as e:
            print e
        return self.cleanedData

    def yahooFinance1(self,data):
        self.initializer(data)
        for keys in self.yahooKeyFormat1:
            self.cleanedData["quarterly"][keys]={}
            self.cleanedData["yearly"][keys]={}
            try:
                for innerKey in data["yearly"][keys]:
                    innerKey = innerKey.strip()
                    if innerKey != 0 and innerKey != "":
                        value = self.valueModifier(data["yearly"][keys][innerKey])
                        newInnerKey =self.valueModifier(innerKey,"yahooYearly")
                        self.cleanedData["yearly"][keys][newInnerKey] = value

                for innerKey in data["quarterly"][keys]:
                    innerKey = innerKey.strip()
                    if innerKey != 0 and innerKey != "":
                        value=self.valueModifier(data["quarterly"][keys][innerKey])
                        newInnerKey=self.valueModifier(innerKey,"yahooQuarterly")
                        # print innerKey,newInnerKey
                        self.cleanedData["quarterly"][keys].update({newInnerKey:value})
            except Exception as e:
                print "Exception in yahooFinance  :: ", e
                print traceback.format_exc()
        return self.cleanedData

#     def openFile(self):
#         path = '.'
#         result={}
#         function_dict = {
#             "insideView_finance_data.json" : self.insideview,
#             "kable_finance_data.json" : self.kable,
#             "yahoo_finance_data.json" : self.yahooFinance
#         }
#         for filename in os.listdir(path):
#             if not "json" in filename:
#                 continue
#             print "*"*15,filename,"*"*15
#             self.cleanedData={}
#             with open(filename,'r') as file:
#                 data = json.load(file)
#                 if str(filename) in function_dict:
#                     print json.dumps(function_dict[str(filename)](data[0]),indent=4)
#
#                 # if "yahoo" in str(filename).lower():
#                 #     print "*"*15,"Yahoo","*"*15
#                 #     print json.dumps(self.yahooFinance(data),indent=4)
#                 #     continue
#                 # if "kable" in str(filename).lower():
#                 #     print "*"*15,"Kable","*"*15
#                 #     print json.dumps(self.kable(data),indent=4)
#                 #     continue
#                 # if "insideview" in str(filename).lower():
#                 #     print "*"*15,"Insideview","*"*10
#                 #     print json.dumps(self.insideview(data),indent=4)
#
#
# if __name__ == "__main__":
#     cleanDataOfKableInsideYahoo().openFile()
