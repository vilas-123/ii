import random
import re
import traceback
from decimal import Decimal

from unidecode import unidecode


class FinanceFormater(object):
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
        self.craftKeyFormat = {
            'Gross Profit':'Gross Profit',
            'Ebit': 'Operating Income',
            'Cost Of Goods Sold': 'Cost of Revenue',
            'Revenue': 'Total Revenue',
            'Net Income': 'Net Income',
            "Pre Tax Profit" : "Income Before Tax"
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
        self.quarters_possibilities = sum([self.quarters.keys(),self.quarters.values()],[])
        
    def unpredictiveQuarter(self,quarterMonth):
        unpredictiveQuarterPattern=[["1","2","4","01","02","04","Q1"],["5","7","05","07","Q2"],["8","10","08","Q3"],["11","Q4"]]
        for list1 in unpredictiveQuarterPattern:
            if quarterMonth in list1:
                return list1[-1]
        return ""
            
    def valueModifier(self,value,check="justforValue"):
        # print "value start ", value
        try:
            try:
                value=unidecode(value)
            except Exception:
                pass
            value = value.strip()
            value=re.sub(r'^-$','',value)
            value=value.replace(",","")
            value=value.replace("/","-")
            if check =="yahooYearly":
                value=re.findall(r'(\d{4})-\d{1,2}', value)[0]
            elif check =="insideviewYearly":
                value=re.findall(r'(\d{4})',value)[0]
            elif check == "craftYearly":
                value = re.sub(r"['FY\, ']", "", value)
            elif check =="insideviewQuarterly":
                value=re.findall(r'(\d{4})-(\d{1,2})',value)
                if value and value[0][0] and  value[0][1] and value[0][1] in self.quarters:
                    value =self.quarters[value[0][1]]+'\''+value[0][0]
                elif value and value[0][0] and  value[0][1]:
                    tmp = self.unpredictiveQuarter(str(value[0][1]))
                    value = tmp +'\''+value[0][0] if tmp else ""
                else: value = ""
            elif check =="yahooQuarterly":
                value=re.findall(r'(\d{4})-(\d{1,2})', value)
                if value and value[0][0] and value[0][1] and value[0][1] in self.quarters:
                    value =self.quarters[value[0][1]]+'\''+value[0][0]
                elif value and value[0][0] and  value[0][1]:
                    tmp = self.unpredictiveQuarter(str(value[0][1]))
                    value = tmp+'\''+value[0][0] if tmp else ""
                else: value = ""
            elif check =="kableQuarterly":
                value=re.findall(r'([a-zA-Z]{1,3})-(\d{4})',value)
                if value and value[0][0] and value[0][1] and value[0][0] in self.quarters:
                    value =self.quarters[value[0][0]]+'\''+value[0][1]
                elif value and value[0][0] and  value[0][1]:
                    tmp = self.unpredictiveQuarter(str(value[0][0]))
                    value = tmp +'\''+value[0][1] if tmp else ""
                else: value = ""
            elif check == "craftQuarterly":
                value = value.title()
                change = list(set([value.split()[0].strip()]).intersection(set(self.quarters_possibilities)))
                if change:
                    value = value.replace(change[0],self.quarters[change[0]]) if change[0] in self.quarters else value
                    value = "'".join(map(lambda x:x.strip(), value.split(",")))
                else: value = ""
            elif check == "thsd_mill":
                minus = True if value.startswith("-") else False
                if ((value and value.isdigit()) or (value and minus)):
                    value = float(value)/1000000
                    value = str(value) if value else ""
                else: value = ""
        except Exception as e:
            print "Exception in valueModifier : : on ",check , " ::: ", e
            print traceback.format_exc()
            value = ""
        if (isinstance(value, list) and not value) or (value in ["0.0","0","None","none","NULL","Null","null"]):
            value = ""
        return value

    def kable(self,data):
        cleanedData = {
            "yearly" : {},
            "quarterly" : {}
        }
        for keys in self.kableKeyFormat:
            try:
                if keys in data["yearly"]:
                    cleanedData["yearly"][self.kableKeyFormat[keys]]={}
                    for innerKey in data["yearly"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey not in [0,"","-","Currency","currency"]:
                            newInnerKey=self.valueModifier(innerKey)
                            newInnerValue = self.valueModifier(data["yearly"][keys][innerKey])
                            if newInnerKey and newInnerValue:cleanedData["yearly"][self.kableKeyFormat[keys]][newInnerKey] = newInnerValue
                    if not cleanedData["yearly"][self.kableKeyFormat[keys]]:
                        del cleanedData["yearly"][self.kableKeyFormat[keys]]
                if keys in data["quarterly"]:
                    cleanedData["quarterly"][self.kableKeyFormat[keys]]={}
                    for innerKey in data["quarterly"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey not in [0,"","-","Currency","currency"]:
                            newInnerKey=self.valueModifier(innerKey,"kableQuarterly")
                            newInnerValue = self.valueModifier(data["quarterly"][keys][innerKey])
                            if newInnerKey and newInnerValue:cleanedData["quarterly"][self.kableKeyFormat[keys]][newInnerKey] = newInnerValue
                    if not cleanedData["quarterly"][self.kableKeyFormat[keys]]:
                        del cleanedData["quarterly"][self.kableKeyFormat[keys]]
            except Exception as e:
                print "Exception in kable : : ", e
                print traceback.format_exc()
        data.update(cleanedData)
        del cleanedData
    
    
    def craft(self, data):
        cleanedData = {
            "yearly" : {},
            "quarterly" : {}
        }
        try:
            for required_key, required_value in self.craftKeyFormat.items():
                if required_key in data['quarterly'] and required_value:
                    cleanedData["quarterly"][required_value] = {}
                    for each in data['quarterly'][required_key].keys():
                        value = data['quarterly'][required_key][each]
                        key = self.valueModifier(each,"craftQuarterly")
                        if key and value:
                            cleanedData['quarterly'][required_value][key] = value
                            if required_value == "Net Income":
                                cleanedData['quarterly']["Income After Tax"] = cleanedData['quarterly'][required_value]
                    if not cleanedData["quarterly"][required_value]:
                        del cleanedData["quarterly"][required_value]

                if required_key in data['yearly'] and required_value:
                    cleanedData["yearly"][required_value] = {}
                    for each,value in data['yearly'][required_key].items():
                        key = self.valueModifier(each,"craftYearly")
                        if value and key :
                            cleanedData["yearly"][required_value][key] = value
                            if required_value == "Net Income":
                                cleanedData['yearly']["Income After Tax"] = cleanedData['yearly'][required_value]
                    if not cleanedData["yearly"][required_value]:
                        del cleanedData["yearly"][required_value]
        except Exception:
            print traceback.format_exc()
        data.update(cleanedData)
        del cleanedData
    
    def correctValue(self, value):
       
        if str(value).startswith("-."):
            value = "".join(["-0"]+str(value).split('-')[1:])
        elif str(value).startswith("."):
           value = "0"+str(value)
        return str(value)

 
    def yahooFinance(self,data):
        cleanedData = {
            "yearly" : {},
            "quarterly" : {}
        }
        cleanedData["format"] = "MILLION"
        for keys in self.yahooKeyFormat:
            try:
                if keys in data["yearly"]:
                    cleanedData["yearly"][self.yahooKeyFormat[keys]]={}
                    for innerKey in data["yearly"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            value = self.valueModifier(data["yearly"][keys][innerKey],"thsd_mill")
                            newInnerKey =self.valueModifier(innerKey,"yahooYearly")
                            if value and newInnerKey: cleanedData["yearly"][self.yahooKeyFormat[keys]][newInnerKey] = value
                    if not cleanedData["yearly"][self.yahooKeyFormat[keys]]:
                        del cleanedData["yearly"][self.yahooKeyFormat[keys]]
                if keys in data["quarterly"]:
                    cleanedData["quarterly"][self.yahooKeyFormat[keys]]={}
                    for innerKey in data["quarterly"][keys]:
                        innerKey = innerKey.strip()
                        if innerKey != 0 and innerKey != "":
                            value=self.valueModifier(data["quarterly"][keys][innerKey],"thsd_mill")
                            newInnerKey=self.valueModifier(innerKey,"yahooQuarterly")
                            if value and newInnerKey: cleanedData["quarterly"][self.yahooKeyFormat[keys]][newInnerKey] = value
                    if not cleanedData["quarterly"][self.yahooKeyFormat[keys]]:
                        del cleanedData["quarterly"][self.yahooKeyFormat[keys]]
            except Exception:
                print "Exception in yahooFinance  : (Yearly / Quarterly) : "
                print traceback.format_exc()
        try:
            if "Income before tax" in data["yearly"] and "Income tax expense" in data["yearly"]:
                cleanedData["yearly"]["Income After Tax"]={}
                for innerKey in data["yearly"]["Income before tax"]:
                    innerKey = innerKey.strip()
                    if innerKey != 0 and innerKey != "":
                        newInnerKey = self.valueModifier(innerKey,"yahooYearly")
                        yr_IBX_value = unidecode(data["yearly"]["Income before tax"][innerKey])
                        yr_IBX_value = yr_IBX_value.replace("-","")
                        yr_IBX_value = yr_IBX_value.replace(",","")
                        yr_ITE_value = unidecode(data["yearly"]["Income tax expense"][innerKey])
                        yr_ITE_value = yr_ITE_value.replace("-","")
                        yr_ITE_value = yr_ITE_value.replace(",","")
                        if str(yr_IBX_value).isdigit() and str(yr_ITE_value).isdigit():
                            value = (str(float(self.valueModifier(data["yearly"]["Income before tax"][innerKey],"thsd_mill"))-float(self.valueModifier(data["yearly"]["Income tax expense"][innerKey],"thsd_mill"))))
                            if newInnerKey and value :cleanedData["yearly"]["Income After Tax"][newInnerKey] = value 
                        # else:cleanedData["yearly"]["Income After Tax"].update({newInnerKey: "-"})
                if not cleanedData["yearly"]["Income After Tax"]:
                    del cleanedData["yearly"]["Income After Tax"]
        except Exception :
            print "Exception in yahoofinance : ( Yearly Income After Tax) : "
            print traceback.format_exc()
            
        try:
            if "Income before tax" in data["quarterly"] and "Income tax expense" in data["quarterly"]:
                cleanedData["quarterly"]["Income After Tax"]={}
                for innerKey in data["quarterly"]["Income before tax"]:
                    innerKey = innerKey.strip()
                    if innerKey != 0 and innerKey != "":
                        newInnerKey = self.valueModifier(innerKey,"yahooQuarterly")
                        qrt_IBX_value = unidecode(data["quarterly"]["Income before tax"][innerKey])
                        qrt_IBX_value = qrt_IBX_value.replace("-","")
                        qrt_IBX_value = qrt_IBX_value.replace(",","")
                        qrt_ITE_value = unidecode(data["quarterly"]["Income tax expense"][innerKey])
                        qrt_ITE_value = qrt_ITE_value.replace("-","")
                        qrt_ITE_value = qrt_ITE_value.replace(",","")
                        if str(qrt_IBX_value).isdigit() and str(qrt_ITE_value).isdigit():
                            value = (str(float(self.valueModifier(data["quarterly"]["Income before tax"][innerKey],"thsd_mill"))-float(self.valueModifier(data["quarterly"]["Income tax expense"][innerKey],"thsd_mill"))))
                            if newInnerKey and value : cleanedData["quarterly"]["Income After Tax"][newInnerKey] = value
                        # else:cleanedData["quarterly"]["Income After Tax"].update({newInnerKey:"-"})
                if not cleanedData["quarterly"]["Income After Tax"]:
                    del cleanedData["quarterly"]["Income After Tax"]

        except Exception:
            print "Exception in yahoofinance : (Quarterly Income After Tax) : "
            print traceback.format_exc()
        data.update(cleanedData)
        del cleanedData
        
    # def dataFormat(self,ip_data):
    #     # ip_data = json.load(open('data.json'))
    #     # self.insights('sender', ip_data, True)
    #     op_data = {}
    #     
    #     
    #     for key in ip_data:
    #         if key not in ['yearly', 'quarterly']:
    #             op_data[key] = ip_data[key]
    #         else:
    #             term_data = ip_data[key]
    #             op_data[key] = {}
    #             for prop in term_data:
    #                 op_data[key][prop] = [{_key: term_data[prop][_key]} for _key in term_data[prop] if _key not in  ['Currency',"currency"]]
    #     return op_data

    def insights(self, source, finance_json, from_sender=False):
        
        templates = {
           'yearly': [
               "%(KEY)s %(THIS_TERM)s was %(VALUE)s %(CURRENCY)s",
               "%(KEY)s has %(EFFECT)s by %(DIFF)s %(CURRENCY)s from %(PREVIOUS_TERM)s to %(THIS_TERM)s",
               "%(KEY)s in %(THIS_TERM)s was %(VALUE)s %(CURRENCY)s",
               "%(KEY)s was %(VALUE)s %(CURRENCY)s in year %(THIS_TERM)s",
           ],
           'quarterly': [
               "%(KEY)s for the %(THIS_TERM)s and %(PREVIOUS_TERM)s quarter was %(EFFECT)s by %(DIFF)s %(CURRENCY)s.",
               "%(KEY)s for the %(THIS_TERM)s quarter was %(VALUE)s %(CURRENCY)s.",
               "%(KEY)s for the company for the %(THIS_TERM)s quarter was %(VALUE)s %(CURRENCY)s.",
               "%(KEY)s is %(VALUE)s %(CURRENCY)s for %(THIS_TERM)s."
           ]
        }
       
        yahoo_lst = [
           "Earnings before interest and taxes",
           "Income tax expense",
           "Interest expense",
           "Minority interest",
           "Net income applicable to common shares",
           "Net income from continuing ops",
           "Non recurring",
           "Research development",
           "Selling general administrative",
        ]
       
        kable_qrt_lst = [
           "Accounts Payable",
           "Amortization",
           "Cash from Financing Activities",
           "Depreciation/ Amortization",
           "Depreciation/ Depletion",
           "Financing Cash Flow Items",
           "Intangibles, Net",
           "Long Term Debt",
           "Other Investing Cash Flow Items, Total",
           "Other Long Term Assets, Total",
           "Property/ Plant/ Equipment, Total - Net",
           "Provision for Income Taxes",
           "Research & Development",
           "Total Assets",
           "Total Equity",
           "Total Liabilities & Shareholders' Equity",
           "Total Liabilities",
           "Total Long Term Debt"
        ]
        
        kable_yr_lst = [
            "Book Value per Share",
            "Cash Ratio",
            "Current Asset Turnover",
            "Current Ratio",
            "EBITDA Growth",
            "EPS (Earnings per Share)",
            "EPS Growth",
            "Inventory Turnover",
            "PBT Margin (Profit Before Tax)",
            "Quick Ratio",
            "Sales Growth",
            "Working Capital Turnover"
        ]
        
        craft_lst = [
            "Total Debt",
            "Research Development Expense",
            "Current Liabilities",
            "Interest Expense",
            "Total Operating Expense",
            "Income Tax Expense",
            "Current Assets",
            "General Administrative Expense",
            "Total Equity",
            "Total Assets"
        ]
       
        key_maps = {}
        
        selected_dict = {
            'yahoo_yearly': yahoo_lst,
            'yahoo_quarterly': yahoo_lst,

            'kable_yearly': kable_qrt_lst + kable_yr_lst,
            'kable_quarterly': kable_qrt_lst,

            'craft_yearly': craft_lst,
            'craft_quarterly': craft_lst
        }
        
        flag_dict = {
                'yahoo_yearly': 'yahooYearly',
                'yahoo_quarterly': 'yahooQuarterly',

                'kable_yearly': 'justforValue',
                'kable_quarterly': 'kableQuarterly',

                'craft_yearly': 'craftYearly',
                'craft_quarterly': 'craftQuarterly'
        }
        try:
            insights = []

            if from_sender:
                selected_keys = {
                        'yearly': finance_json['yearly'].keys(),
                        'quarterly': finance_json['quarterly'].keys(),
                }
                flag = {
                        'yearly': 'from_sender',
                        'quarterly': 'from_sender'
                }
            else:
                selected_keys = {
                        'yearly': selected_dict[source+'_yearly'],
                        'quarterly': selected_dict[source+'_quarterly'],
                }

                flag = {
                        'yearly': flag_dict[source+'_yearly'],
                        'quarterly': flag_dict[source+'_quarterly'],
                }

            for term in ['yearly', 'quarterly']:  # 2 iters
                if not finance_json[term]:
                    continue
                template = templates[term]

                _format = finance_json['format'].lower()
                if _format:
                    currency = _format[:-1] if _format[-1] == 's' else _format
                if source == 'kable':
                    currency += ' ' + finance_json[term]['Currency']
                else:
                    currency += ' ' + finance_json['currency']

                for key in selected_keys[term]:   # 10 iters
                    if key in key_maps:
                        key = key_maps[key]
                    _template = random.choice(template)

                    # _temp(term, key, finance_json, flag[term])
                    data = finance_json[term].get(key, '')
                    if not data:
                        # print 'Data not found for {} in insights for term {}'.format(key, term)
                        continue

                    if 'Absolute' in [data.get('Currency', ''), data.get('currency', '')]:
                        continue
                    elif '%' in [data.get('Currency', ''), data.get('currency', '')]:
                        currency = 'percent'

                    dictlist = []
                    for _key in data:
                        _key = _key.strip()
                        if _key in ['Currency', 'currency']:
                            continue
                        if _key != 0 and _key != "":
                            if not from_sender:
                                if source == 'yahoo':
                                    value = self.valueModifier(data[_key], "thsd_mill")
                                # elif source == 'craft':
                                #     value = data[_key]
                                else:
                                    value = self.valueModifier(data[_key])
                                _key = self.valueModifier(_key, flag[term])
                            else:
                                value = data[_key]
                            if _key and value:
                                dictlist.append([_key, value])

                    if len(dictlist) >= 2:
                        if term == 'yearly':
                            dictlist.sort(key=lambda x: x[0], reverse=True)
                            # curr_term = str(dictlist[0][0][0]) if source == 'yahoo' else str(dictlist[0][0])
                            # prev_term = str(dictlist[1][0][0]) if source == 'yahoo' else str(dictlist[1][0])
                            curr_term = str(dictlist[0][0])
                            prev_term = str(dictlist[1][0])

                        else:
                            dictlist.sort(key=lambda x: x[0].split("'")[0])
                            curr_term = str(dictlist[0][0])
                            prev_term = str(dictlist[1][0])

                        if dictlist[0][1] and dictlist[1][1]:
                            curr_val = str(dictlist[0][1])
                            value1 = Decimal(dictlist[0][1])
                            value2 = Decimal(dictlist[1][1])
                            val = value1 - value2
                            if val > 0:
                                effect = 'increased'
                            if val < 0:
                                effect = 'decreased'

                            if '(DIFF)' in _template and val == 0:
                                _template = key + " is same for %(THIS_TERM)s and %(PREVIOUS_TERM)s"
                                insights.append(_template % {'THIS_TERM': curr_term, 'PREVIOUS_TERM': prev_term})
                            else:
                                format_dict = {
                                    'KEY': key,
                                    'VALUE': curr_val,
                                    'THIS_TERM': curr_term,
                                    'PREVIOUS_TERM': prev_term,
                                    'CURRENCY': currency
                                }
    
                                if '(DIFF)' in _template:
                                    format_dict['DIFF'] = str(abs(val))
                                    format_dict['EFFECT'] = effect
    
                                if from_sender:
                                    finance_json[term][key]['text'] = _template % format_dict
                                else:
                                    insights.append(_template % format_dict)
        except Exception:
            print traceback.format_exc()
    
        if not from_sender:
            finance_json['insights'] = {'insights' : insights}
            
        else:
            for k in ["yearly","quarterly"]:
                for ek,ev in finance_json[k].items():
                    try:
                        finance_json[k][ek] = sorted(map(lambda (k,v): {k:self.correctValue(v)},ev.items()),key=lambda k: k.keys() if k in ["yearly"] else (str(k.keys()).split("'")[1], str(k.keys()).split("'")[0]), reverse=True)
                    except Exception:
                        print traceback.format_exc()
                        continue
