import xlrd
import json
import pycountry
import six

from pymongo import MongoClient

class PopSync(object):
    
    def __init__(self):
        # with open("./web/config.json") as filename :
            # self.config = json.load(filename)
        # if self.config["mongo_security_flag"] :
            # uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        
        #temp collections
        self.temp_izo_pop = self.sfdc_database['temp_IZO_PoP_collection']
        self.temp_gvpn_pop = self.sfdc_database['temp_GVPN_PoP_collection']
        # self.temp_gvpn_nni = self.sfdc_database['temp_GVPN_NNI_collection']
        # self.temp_airport_nodes = self.sfdc_database['temp_airport_nodes_collection']
        self.temp_collections = ["temp_IZO_PoP_collection", "temp_GVPN_PoP_collection"]
        
        self.temp_pop_info = self.sfdc_database['temp_PoPInfo']
        self.pop_info = self.sfdc_database['PoPInfo']
        
    def convertAirportNodes(self, worksheet):
        key_list = [key.value for key in worksheet.row(7) if key.value != '']
        record_list = [[cell.value for cell in worksheet.row(j)] for j in range(8, worksheet.nrows)]
        for each in record_list:
            d = {}
            del each[:2]
            for key, value in zip(key_list, each):
                d[key.strip()] = value if value else None
            self.temp_airport_nodes.insert_one(d)

        
    def convertGVPNNNI(self, worksheet):
        key_list = [key.value for key in worksheet.row(4) if key.value != '']
        record_list = [[cell.value for cell in worksheet.row(j)] for j in range(5, 23)]
        for each in record_list:
            del each[7:]
            d = {}
            for key, value in zip(key_list, each):
                if key == 'No. of POP*':
                    d['No of POP'] = value if value else None
                elif value == '-':
                    d[key.strip()] = None
                else:
                    d[key.strip()] = value if value else None
            self.temp_gvpn_nni.insert_one(d)
        
    def convertIZOPoP(self, worksheet):
        key_list = [key.value for key in worksheet.row(0) ]
        key_list[1] = 'Data Center'
        key_list[2] = 'Service Provider'
        del key_list[3:]
        record_list = [[cell.value for cell in worksheet.row(j)] for j in range(1, worksheet.nrows)]
        for each in record_list:
            d = {}
            d['IZO Private Sites'] = each[0]
            d['Data Center'] = each[1]
            d['Service Provider'] = []
            if each[2] =='x':
                d['Service Provider'].append('AWS(Amazon Web Service)')
            if each[3] == 'x':
                d['Service Provider'].append('MSFT Azure(Microsoft Azure)')
            if each[4] == 'x':
                d['Service Provider'].append('Equinix Cloud Exchange')
            self.temp_izo_pop.insert_one(d)

    
    def convertGVPNPoP(self, worksheet):
        key_list = [key.value for key in worksheet.row(0) if key.value != '']
        record_list = [[cell.value for cell in worksheet.row(j)] for j in range(1, worksheet.nrows)]
        for each in record_list:
            d = {}
            for key, value in zip(key_list, each):
                d[key.strip()] = value if value else None
            self.temp_gvpn_pop.insert_one(d)
    
    def convertMain(self):
        file_path = './ASMI_Internal/POP Information/Copy of TCL MPLS POP List v 7.6 - Mar\'16.xlsx'
        book = xlrd.open_workbook(file_path)
        
        worksheet1 = book.sheet_by_name('GVPN PoP List')
        worksheet2 = book.sheet_by_name('GVPN NNI List')
        worksheet3 = book.sheet_by_name('IZO PoP list')
        worksheet4 = book.sheet_by_name('Airport Connect Nodes List')
        
        return worksheet1, worksheet2, worksheet3, worksheet4

    def convertExcelToTempCollections(self):
        worksheet_gvpn_pop, worksheet_gvpn_nni, worksheet_izo_pop, worksheet_airport = self.convertMain()
        self.convertIZOPoP(worksheet_izo_pop)
        self.convertGVPNPoP(worksheet_gvpn_pop)
        # self.convertGVPNNNI(worksheet_gvpn_nni)
        # self.convertAirportNodes(worksheet_airport)
    
    def countryCode(self,country = ''):
        code = ''
        country = country.strip().title().replace("*","")
        if country == "Ivory Coast":
            code = "CI"
        elif  country == "South Korea":
            code = "KR"
        elif  country == "Russia":
            code = "RU"
        elif  country in ["Uk", "London", "London Slough"] :
            code = "GB"
        elif  country == "India (Tier1)":
            code = "IN"
        elif  country == "Uae":
            code = "AE"
        elif  country in ["Usa","Ashburn", "San Jose" , "Dallas", "Chicago"]:
            code = "US"
        elif  country == "Tokyo":
            code = "JP"
        elif  country in [ "Netherlands", "Amsterdam"]:
            code = "NL"
            # self.flag = True
        elif  country in [ "Frankfurt", "Germany"]:
            code = "DE"
        elif  country in [ "France", "Paris"]:
            code = "DE"
        else:
            try:
                code = pycountry.countries.get(name = country).alpha_2
            except:
                code = pycountry.countries.get(common_name=country).alpha_2
        return code
    
    
    
    def processTeamCollections(self):
        records = self.temp_gvpn_pop.find()
        for record in records:
            if record["CITY"] != 102.0:
                temp_data = { "type": "GVPN_PoP", "services": [] , "country_code": ""}
                temp_data["country_code"] = self.countryCode(record["Country"])
                for k,v in six.iteritems(record):
                    if k in ["GVPN", "Priority Ethernet", "EAS Service Gateways", "TP Ready", "VPLS"] and v in ["YES", "YES, special price!!!","Limited"]:
                        temp_data["services"].append(k)
                    
                self.temp_pop_info.insert_one(temp_data)
            else:
                print (record)

        records = self.temp_izo_pop.find()
        for record in records:
            temp_data = { "type": "IZO_PoP",  "services": record["Service Provider"] , "country_code": ""}
            temp_data["country_code"] = self.countryCode(record["IZO Private Sites"])
            self.temp_pop_info.insert_one(temp_data)
    
    def deleteTempCollections(self):
        self.temp_izo_pop.drop()
        self.temp_gvpn_pop.drop()
        # self.temp_gvpn_nni.drop()
        # self.temp_airport_nodes.drop()
        self.temp_pop_info.drop()
    
    def groupCountries(self):
        data = list(self.temp_pop_info.find())
        countries,products = [],[]
        for each in data:
            countries.append(each["country_code"])
            products.append(each["type"])
        
        for p in set(products):
            for c in set(countries):
                temp_data = {}
                for each in data:
                    if p == each["type"] and c == each["country_code"]:
                        temp_data["type"] = p
                        temp_data["country_code"] = c
                        services = temp_data.get("services",[])
                        services = list(set(services).union(set(each["services"])))
                        temp_data["services"] = services
                if temp_data:
                    self.pop_info.insert_one(temp_data)
        # self.pop_info.aggregate([
        #     {"$group":
        #         {"_id" : {"country_code" : "$country_code","type" : "$type"},"services": { "$push": "$services" },"country_code" : {"$first":"$country_code"},"type" : {"$first":"$type"}}         
        #     },
        #     {"$addFields":
        #         {"services":{ "$reduce":{ "input":"$services","initialValue":[],"in":{"$setUnion":["$$value","$$this"]}}}}
        #     },
        #     { "$project" :
        #         {"_id" : 0 ,"country_code" : 1,"type" : 1,"services" : 1}},
        #     { "$out" : "PoPInfo_v2"}
        # ])
                        
            
        
        
    def main(self):
        self.convertExcelToTempCollections()
        self.processTeamCollections()
        self.groupCountries()
        self.deleteTempCollections()
        print ("Done")



if __name__ == '__main__':
    obj = PopSync()
    obj.main()