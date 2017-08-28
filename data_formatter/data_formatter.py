from preprocess.summarization_gensim import Summarize
from helper.country_abbr import nameChanger
import json
import traceback
import re
from copy import deepcopy
import sys
reload(sys)
sys.setdefaultencoding('utf-8')
                        
class DataFormatter(object):
    
    def __init__(self):
        with open('./geographic/continent_company_syn.json') as f:
            self.master = json.load(f)
        self.summarize_obj = Summarize()
    
    def kableIVSourceOverview(self, overview_json, data, call_type):
    
        source_name = " ".join(data.get("sources", []))
        if call_type == "wiki":
            data_json = {}
            data_json["overview"] = data
        else:
            data_json = data
            
        filler_dct = {
                    "content" : "",
                    "upvote" : 0,
                    "downvote" : 0,
                    "source_name" : "",
                    "source_link" : source_name
                    }
        try:
            if "overview" in data_json :
                for key, val in data_json["overview"].items():
                    if key == "overview": key = "description"
                    if key == "area_served": key = "geographic_presence"
                    
                    if val and key in overview_json["overview"]:
                        
                        filler_dct["content"] = val
                        overview_json["overview"][key].append(deepcopy(filler_dct))
                        filler_dct["content"] = ""

                        if key in ["description"]:
                            filler_dct["content"] = self.summarize_obj.run(val)
                            overview_json["overview"]["summarized_description"].append(deepcopy(filler_dct))
                            filler_dct["content"] = ""

        except Exception as e:
            print traceback.format_exc()

        return overview_json
            

    def blmbrgSourceOverview(self, overview_json, blmbrg_json):
        for b_k, b_v in blmbrg_json.items():
            if b_k in overview_json["overview"] and b_v:
                filler_dct = {
                    "content" : b_v,
                    "upvote" : 0,
                    "downvote" : 0,
                    "source_name" : "bloomberg",
                    "source_link" : ""
                    }
                overview_json["overview"][b_k] = deepcopy(filler_dct)
                filler_dct["content"] = ""


    def overviewNewFormat(self, thread_dict):
        source_names = {
                        "kable" : self.kableIVSourceOverview,
                        "iv" : self.kableIVSourceOverview,
                        "wiki" : self.kableIVSourceOverview,
                        "bloomberg" : self.blmbrgSourceOverview
                        }
        with open('./data_formatter/new_overview.json', 'r') as fr:
                overview_json = json.load(fr)
                overview_json["overview"]["summarized_description"] = []
                
        try:
            for source_key, source_fun in source_names.items():
                if source_key in thread_dict:
                    overview_json = source_fun(overview_json, thread_dict[source_key], source_key)
        except Exception as e:
            print "Error in ", source_key
        print json.dumps(overview_json , indent = 4)


    def swotNewFormat(self, data):
        source_name = " ".join(data.get("sources", []))
        
        with open('./data_formatter/new_swot_analysis.json', 'r') as fr:
                swot_json = json.load(fr)
        
        filler_dct = {
                    "content" : "",
                    "upvote" : 0,
                    "downvote" : 0,
                    "source_name" : "",
                    "source_link" : source_name
                    }
        
        if "summary" in data and data["summary"]:
            filler_dct["content"] = data["summary"]
            swot_json["summary"].append(deepcopy(filler_dct))
            filler_dct["content"] = ""
            
        if "swot" in data:
            for key, val in data["swot"].items():
                if key in swot_json["swot"] and data[key]:
                    filler_dct["content"] = val
                    swot_json["swot"][key].append(deepcopy(filler_dct))
                    filler_dct["content"] = ""
        return swot_json
        

    def recentDevNewFormat(self, recent_development_kable, blmbrg_data):
        new_data = {}
        final_data = [recent_development_kable, blmbrg_data]
        for source_data in final_data:
            for year, info_list in source_data.items():
                for each in info_list:
                    splitted_each = re.split(r'\b'+ "Source :" +r'\b', each)
                    filler_dct = {
                                "content" : splitted_each[0],
                                "upvote" : 0,
                                "downvote" : 0,
                                "source_name" : "",
                                "source_link" : splitted_each[-1]
                                }
                    if year not in new_data:
                        new_data[year] = [filler_dct]
                    elif year in new_data:
                        new_data[year].append(filler_dct)
        return new_data
    
    def geographicNewFormat(self, timestamp, kable_countries, excel_countries, source_dict):
        
        final_new_format = {}
        i = 0
        
        for source_locations, source_name in zip([kable_countries, iv_countries, excel_countries], ["kable", "iv", "excel"]):
            source_link = source_dict[source_name]
            geographic_presence = self.arrangeCountry(source_locations)
                    
            new_geo_dct = {}
      
            for continent, cont_list in geographic_presence.items():
                if isinstance(cont_list, list):
                    country_code = []
                    for country_name in cont_list:
                        country_code.append(nameChanger(country_name))
                    new_geo_dct[continent] = country_code
            geographic_presence = new_geo_dct
            
            for new_cont, code_list in geographic_presence.items():
                for code in code_list:
                    i +=1
                    location_dict = { "upvote" : 0, "downvote" : 0, "source_name" : source_name, "source_link" : source_link, "id" : timestamp+"_"+str(i), "net_result" : 0 }
                    if new_cont in final_new_format:
                        final_new_format[new_cont][code] = location_dict
                    else:
                        final_new_format[new_cont] = {}
                        final_new_format[new_cont][code] = location_dict
        return  final_new_format  
  
    def arrangeCountry(self, country_list):
        # print "country_list",country_list
        arrange = {}
        for each in country_list:
            for continent, country_dicts in self.master.iteritems():
                for country, country_variations in country_dicts.iteritems():
                    if each.lower() in [varr.lower() for varr in country_variations if varr]:
                        if not arrange.has_key(continent):  arrange[continent] = [country]
                        elif not each in arrange[continent]: arrange[continent].append(country)

        return arrange
    def clientRelationsNewFormat(self):
        
        pass
    
if __name__ == '__main__':
    obj = DataFormatter()
    timestamp = "34234234"
    kable_countries = ['Italy', 'Germany', 'Montenegro']
    iv_countries = ['Brazil']
    excel_countries = ['Australia', 'New Zealand']
    
    source_dict = {
        "kable" : "kable.com",
        "iv" : "iv.com",
        "excel" : "excel"
    }
    print obj.geographicNewFormat(timestamp, kable_countries, excel_countries, source_dict)
    rec_kable = {"2017": ["In April, Oracle announced plans to acquire Moat, a digital measurement cloud company.", "In April, the company signed an agreement to acquire Wercker., a continuous integration and delivery platform.", "In February, Commercial Bank of Dubai entered into an agreement with Oracle for payments and cash management.", "In February, the company announced a global partnership with Mastercard, to offer seamless payments to retail and hospitality industries.", "In February, the company partnered with Ford Motor Company for the Oracle\u2019s HCM Cloud Suite to enhance employee and manager experience.", "In January, the company signed an agreement to acquire Apiary."]}
    
    rec_blmbrg = {"2019": ["In April, Oracle announced plans to acquire Moat, a digital measurement cloud company.", "In April, the company signed an agreement to acquire Wercker., a continuous integration and delivery platform.", "In February, Commercial Bank of Dubai entered into an agreement with Oracle for payments and cash management.", "In February, the company announced a global partnership with Mastercard, to offer seamless payments to retail and hospitality industries.", "In February, the company partnered with Ford Motor Company for the Oracle\u2019s HCM Cloud Suite to enhance employee and manager experience.", "In January, the company signed an agreement to acquire Apiary."]}
    # print obj.recentDevNewFormat(rec_kable, rec_blmbrg)
    # obj.overviewNewFormat({"wiki": {"predecessor": "reliance commercial corporation", "website": "www.ril.com", "founder": "dhirubhai ambani", "total_assets": " 7,068 billion (us$110 billion) (2017)", "revenue": " 3,301 billion (us$51 billion) (2017)", "profit": " 299 billion (us$4.6 billion) (2017)", "overview": "Reliance Industries Limited (RIL) is an Indian conglomerate holding company headquartered in Mumbai, Maharashtra, India. Reliance owns businesses across India engaged in energy, petrochemicals, textiles, natural resources, retail, and telecommunications. Reliance is the third most profitable company in India, the second-largest publicly traded company in India by market capitalization, and the second largest company in India as measured by revenue after the government-controlled Indian Oil Corporation. The company is ranked 215th on the Fortune Global 500 list of the world\'s biggest corporations as of 2016. It is ranked 8th among the Top 250 Global Energy Companies by Platts as of 2016.", "area_served": "worldwide", "wiki_company_name": "reliance industries limited", "traded_as": "bse: 500325, nse: reliance, lse: rigd\\nbse sensex constituent\\ncnx nifty constituent", "headquarter": "mumbai, maharashtra, india", "class": "public", "founded": "1966; 51 years ago (1966)", "services": "security services", "products": "petroleum\\nnatural gas\\npetrochemicals\\ntextiles\\nretail\\ntelecommunications\\nmedia", "operating_income": " 555 billion (us$8.6 billion) (2017)", "owner": "mukesh ambani (52%)", "employees": "24,930 (2016)", "subsidiaries": "reliance jio infocomm\\nreliance retail\\nnetwork 18\\nreliance petroleum", "industry": "conglomerate"}, "kable": {"partners": [], "key_insights": "", "products": [], "founder": [], "sources": ["https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=reliance industries limited&n=8258"], "owner": [], "overview": {"website": "www.ril.com", "founded": "", "description": "Reliance Industries Limited (RIL) is an industrial conglomerate with business interests in energy, petrochemicals, textiles, and retail and telecommunications sectors. It carries out oil and gas exploration, development and production, refining of crude oil, marketing of petroleum products, and petrochemicals production. Its refined product line comprises naphtha, propylene, kerosene oil, sulphur and petroleum coke. As part of petrochemicals, it commercializes petrochemicals products including aromatics, elastomers and polyesters. The company operates a range of retail stores comprising food and grocery specialty stores, footwear stores, hypermarkets and other specialty stores. It also provides broadband internet and security services. RIL is headquartered in Mumbai, Maharashtra, India.", "address": "222, Maker Chamber Iv, 3Rd Floor, Nariman Pt, MUMBAI, India, 400021", "geographic_presence": [{"TelephoneNumber": "91 22 22785000", "City": "MUMBAI", "Sequence": "1", "Url": "www.ril.com", "Country": "India", "Company": None, "CompanyName": None, "ZipCode": "400021", "FaxNumber": "91 22 22785110", "ProductionDetails": None, "State": "Andhra Pradesh", "IsProductionFacilities": False, "AddressLine3": None, "AddressLine1": "222", "IsHeadOffice": True, "AddressLine2": "Maker Chamber Iv, 3Rd Floor, Nariman Pt", "ContentEntityStatus": None, "Id": "643113", "ProductionLinesCapacity": None}], "employees": "24,121", "industry_type": "", "headquarter": "", "class": ""}, "segments": [{"Id": "7529", "Title": "Oil and Gas", "BusinessSegmentTypeName": "Overview", "Description": "RIL, through Oil and Gas segment, conducts exploration, development and production of crude oil and natural gas. Its domestic portfolio comprises of five conventional oil and gas blocks in Krishna Godavari, Mahanadi, Cauvery Palar, Gujarat Saurashtra & Cambay Basin and Coal Bed Methane (CBM) blocks in Sohagpur East and West in Madhya Pradesh. The company\\u2019s core assets include Panna-Mukta, Tapti, CBM blocks and KG-D6. At the end of the FY2016, the company had 4.32 million MT of proved oil reserves and 71,731 million cubic meter of proved gas reserves. ", "Sequence": 1}, {"Id": "8477", "Title": "Oil and Gas", "BusinessSegmentTypeName": "Capital Expenditure", "Description": "In FY2016, the company incurred capital expenditure of INR 97 billion for Oil and Gas segment, as compared to INR 158.10 billion.", "Sequence": 4}, {"Id": "7925", "Title": "Oil and Gas ", "BusinessSegmentTypeName": "Production", "Description": "In FY2016, the company produced 1.8 MMBBL of crude oil and condensate and 328 billion cubic feet (BCF) of natural gas. RIL\\u2019s share of production in India was 124 BCFe. ", "Sequence": 2}, {"Id": "6153", "Title": "Oil and Gas ", "BusinessSegmentTypeName": "Financials", "Description": "In FY2016, the Oil and Gas segment reported revenue of  INR 75.18 billion indicating a decrease of 31.25% over that in the previous year. The segment accounted for 2.54% of the company\\u2019s total revenue.", "Sequence": 3}, {"Id": "8480", "Title": "Organized Retail", "BusinessSegmentTypeName": "Overview", "Description": "The company\\u2019s organized retail segment consists of organized retail business in India. As of March 31, 2016, the company had 3,383 retail stores across 200 cities in India. Reliance retail covers Value Formats, Fashion and Lifestyle, Digital, Brands and Jewellery. Value formats offer a comprehensive range of products ranging from fresh produce, dairy, staples, processed food, food/non-food and FMCG products among others. Reliance Trends, the apparel and accessories specialty format offers an extensive range of its own labels, apart from other national and international brands. Reliance Digital offers comprehensive assortment of top brands, a large selection of innovative products. It also offers cutting-edge, high value products through the own-label brand \\u2018ReConnect\\u2019. Reliance Brands has a portfolio of 40 brands that span across the entire spectrum of luxury, high-premium and high-street lifestyle sectors. ", "Sequence": 1}, {"Id": "8481", "Title": "Organized Retail", "BusinessSegmentTypeName": "Financials", "Description": "In FY2016, the Organized Retail segment reported revenue of INR 210.11 billion indicating an increase of 22.72% over that in the previous year. The segment accounted for 7.10% of the company\\u2019s total revenue.", "Sequence": 3}, {"Id": "8482", "Title": "Organized Retail", "BusinessSegmentTypeName": "Capital Expenditure", "Description": "In FY2016, the company incurred capital expenditure of INR 2.69 billion for Organized Retail segment, as compared to INR 3.68 billion.", "Sequence": 4}, {"Id": "7278", "Title": "Others", "BusinessSegmentTypeName": "Overview", "Description": "The company\\u2019s Others segment comprises textile manufacturing, telecom and broadband business, media and SEZ development. In textiles business, the company owns Naroda Textile Complex and sells its textile products under several brands, namely, Vimal and V2. As part of media business, the company operates Network18 Media & Investments Limited (Network18) and its subsidiary TV18 Broadcast Limited (TV18). ", "Sequence": 1}, {"Id": "6223", "Title": "Others", "BusinessSegmentTypeName": "Financials", "Description": "In FY2016, the Others segment reported revenue of INR 94.29 billion indicating an increase of 9.14% over that in the previous year. The segment accounted for 3.18% of the company\\u2019s total revenue.", "Sequence": 3}, {"Id": "8476", "Title": "Others", "BusinessSegmentTypeName": "Capital Expenditure", "Description": "In FY2016, the company incurred capital expenditure of INR 508.21 billion for others segment, as compared to INR 393.41 billion.", "Sequence": 4}, {"Id": "7279", "Title": "Petrochemicals", "BusinessSegmentTypeName": "Overview", "Description": "The company\'s Petrochemicals segment produces and markets petrochemical products such as polyesters, polymers and polyester intermediates, and other petrochemicals. It is one of the leading producers of polyester fiber and yarn and also amongst the top ten global producers of major petrochemical products. The company also manufactures polymers such as polyethylene, polyvinyl chloride and polystyrene and organic chemicals including ethylene oxide and ethylene glycols. The polyester intermediates produced by the company comprise purified terephthalic acid, paraxylene, and ethylene glycol. It also manufactures chemicals such as benzene, butadiene, polybutadiene Rubber (PBR) and Linear Alkyl Benzene (LAB). ", "Sequence": 1}, {"Id": "7707", "Title": "Petrochemicals", "BusinessSegmentTypeName": "Production", "Description": "RIL\\u2019s petrochemicals production in India was 24.7 MMT in FY2016. It also produced 4.6 MMT of polymers, 2.2 MMT of polyester, 6.43 MMT of fiber intermediates and 300 kilo tons of elastomer/ chemicals. ", "Sequence": 2}, {"Id": "6514", "Title": "Petrochemicals", "BusinessSegmentTypeName": "Financials", "Description": "In FY2016, the Petrochemicals segment reported revenue of INR 817.66 billion indicating a decrease of 13.61% over that in the previous year. The segment accounted for 27.60% of the company\\u2019s total revenue.", "Sequence": 3}, {"Id": "8478", "Title": "Petrochemicals", "BusinessSegmentTypeName": "Capital Expenditure", "Description": "In FY2016, the company incurred capital expenditure of INR 45.07 billion for petrochemicals segment, as compared to INR 80.56 billion. ", "Sequence": 4}, {"Id": "7168", "Title": "Refining", "BusinessSegmentTypeName": "Overview", "Description": "The company carries out refining and marketing of petroleum. It operates two of the world\\u2019s most complex and energy efficient refineries with a capacity of 1.24 MMBPD. The company\\u2019s refinery is in Jamnagar, Gujarat, India and has the strategic advantage of being in close proximity to the Middle East, the largest crude oil producing region in the world. The refinery produces a range of petroleum products covering transport fuels and valuable petrochemical feed stocks. The end products of the refinery include LPG, propylene, naphtha, reformate, gasoline, sulfur, high speed diesel and superior kerosene oil. In FY2016, the company processed 69.6 (MMt) of crude. Fuels from Jamnagar refinery are exported to several countries across the world. RIL\\u2019s global footprint covers international trading locations, including US, London and Singapore, international tankages and through GAPCO, which owns and operates storage facilities and retail distribution networks in Tanzania, Uganda and Kenya. ", "Sequence": 1}, {"Id": "6494", "Title": "Refining", "BusinessSegmentTypeName": "Financials", "Description": "In FY2016, the Refining segment reported revenue of INR 1,763.67 billion indicating a decrease of 31.42% over that in the previous year. The segment accounted for 59.60% of the company\\u2019s total revenue. ", "Sequence": 3}, {"Id": "8479", "Title": "Refining", "BusinessSegmentTypeName": "Capital Expenditure", "Description": "In FY2016, the company incurred capital expenditure of INR 396.33 billion for Refining segment, as compared to INR 313.17 billion.  ", "Sequence": 4}], "clients": [], "key_financials": {"total_assets": "", "revenue": "45,823", "operating_income": "", "gross_profit": "", "fiscal_year_end": "March", "net_income": ""}}, "wiki_link": "http://en.wikipedia.org/?curid=402982", "iv": {"partners": [], "key_insights": "", "products": [], "founder": [], "sources": [], "owner": [], "overview": {"website": "", "founded": "", "description": "", "address": "", "geographic_presence": [], "employees": "", "industry_type": "", "headquarter": "", "class": ""}, "segments": [], "clients": [], "key_financials": {"total_assets": "", "revenue": "", "operating_income": "", "gross_profit": "", "fiscal_year_end": "", "net_income": ""}}})