import json
import os
import re
from unidecode import unidecode
import traceback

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
            "Dec":"Q4",
        }
       
        self.yahooKeyFormat={
            "Net income":"Net Income",                
            "Total revenue" :"Total Revenue",
            "Cost of revenue":"Cost of Revenue",
            "Income before tax" :"Income Before Tax",
            "Gross profit" :"Gross Profit",
            "Operating income or loss" :"Operating Income",
        }  #"Income After Tax", manually appending
        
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
    
    def unpredictiveQuarter(self,quarterMonth):
        print "unpredictiveQuarter"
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
                if value[0][1] in self.quarters:
                    value =self.quarters[value[0][1]]+'\''+value[0][0]
                else:
                    value = self.unpredictiveQuarter(str(value[0][1]))+'\''+value[0][0]
            if check =="yahooQuarterly":
                value=re.findall(r'(\d{1,2})-(\d{4})',value)
                if value[0][0] in self.quarters:
                    value =self.quarters[value[0][0]]+'\''+value[0][1]
                else:
                    value = self.unpredictiveQuarter(str(value[0][0]))+'\''+value[0][1]            
            if check =="kableQuarterly":
                value=re.findall(r'([a-zA-Z]{1,3})-(\d{4})',value)
                if value[0][0] in self.quarters:
                    value =self.quarters[value[0][0]]+'\''+value[0][1]
                else:
                    value = self.unpredictiveQuarter(str(value[0][0]))+'\''+value[0][1]
        except Exception as e:
            print "Exception in valueModifier : : ", e
            print traceback.format_exc()
        # print "value end ",value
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
                        if innerKey != "":
                            newInnerKey=self.valueModifier(innerKey)                        
                            self.cleanedData["yearly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceSSL"][keys][innerKey]))})
                elif keys in data["FinanceDSL"]:
                    for innerKey in data["FinanceDSL"][keys]:
                        if innerKey != "":
                            newInnerKey=self.valueModifier(innerKey)                        
                            self.cleanedData["yearly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceDSL"][keys][innerKey]))})
                                                      
                    
                if keys in data["FinanceSISL"]:
                    for innerKey in data["FinanceSISL"][keys]:
                        if innerKey != "":
                            newInnerKey=self.valueModifier(innerKey,"kableQuarterly")                        
                            self.cleanedData["quarterly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceSISL"][keys][innerKey]))})
                elif keys in data["FinanceDISL"]:
                    for innerKey in data["FinanceDISL"][keys]:
                        if innerKey != "":
                            newInnerKey=self.valueModifier(innerKey,"kableQuarterly")                        
                            self.cleanedData["quarterly"][self.kableKeyFormat[keys]].update({newInnerKey:(self.valueModifier(data["FinanceDISL"][keys][innerKey]))})
            except Exception as e:
                print "Exception in kable vir : : ", e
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
                    if innerKey != "":
                        value =self.valueModifier(data["yearly"][keys][innerKey])
                        newInnerKey =self.valueModifier(innerKey,"yahooYearly")
                    # print innerKey,newInnerKey , value
                        self.cleanedData["yearly"][self.yahooKeyFormat[keys]].update({newInnerKey:value})
                for innerKey in data["quarterly"][keys]:
                    if innerKey != "":
                        value=self.valueModifier(data["quarterly"][keys][innerKey])
                        newInnerKey=self.valueModifier(innerKey,"yahooQuarterly")
                        # print innerKey,newInnerKey 
                        self.cleanedData["quarterly"][self.yahooKeyFormat[keys]].update({newInnerKey:value})
            except Exception as e:
                print "Exception in yahooFinance vir  :: ", e
                print traceback.format_exc()
        try:
            self.cleanedData["yearly"]["Income After Tax"]={}
            self.cleanedData["quarterly"]["Income After Tax"]={}
            for innerKey in data["yearly"]["Income before tax"]:
                if innerKey != "":
                    newInnerKey=self.valueModifier(innerKey,"yahooYearly")
                    self.cleanedData["yearly"]["Income After Tax"].update({newInnerKey:(str(int(self.valueModifier(data["yearly"]["Income before tax"][innerKey]))-int(self.valueModifier(data["yearly"]["Income tax expense"][innerKey]))))})            
            for innerKey in data["quarterly"]["Income before tax"]:
                if innerKey != "":
                    newInnerKey=self.valueModifier(innerKey,"yahooQuarterly")
                    self.cleanedData["quarterly"]["Income After Tax"].update({newInnerKey:(str(float(self.valueModifier(data["quarterly"]["Income before tax"][innerKey]))-float(self.valueModifier(data["quarterly"]["Income tax expense"][innerKey]))))})
        except Exception as e:
            print "Exception in yahoofinance vir 2 : : ", e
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
