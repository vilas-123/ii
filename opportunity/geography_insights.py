import re
import json
import shelve
import signal
import pycountry
import traceback
from tqdm import tqdm
from time import sleep
from copy import deepcopy
from unidecode import unidecode
from pymongo import MongoClient
from collections import defaultdict
from geopy.geocoders import Nominatim
from datetime import datetime, timedelta
from collections import Counter, OrderedDict
from gearman import GearmanClient, GearmanWorker
from common.platform_redis import PlatfromCacheDb
from opportunity.competitor_widget import Competitor
from opportunity.opportunity_worker import Opportunity
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class GeoInsights(object):

    def __init__(self):
        with open("web/config.json", "r") as f:
            self.config = json.load(f)
        if self.config["mongo_security_flag"]:
            client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            client = MongoClient()
        self.cache_obj = PlatfromCacheDb()
        self.opportunity_obj = Opportunity()
        self.competitor_obj = Competitor()
        sfdc_db = client.tata_sfdc_data
        self.sfdeals_collection = sfdc_db.SFDeals
        self.sfaccounts_collection = sfdc_db.SFAccounts
        self.pop_info_collection = sfdc_db.PoPInfo
        self.geo_insights_collection = client.tata_company_data.geography_insights_data
        self.distinct_products = self.sfdeals_collection.distinct('Products_Services__r.records.Product_Type__c')
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("geography_insights", self.main)
        self.gm_worker.register_task("geography_insights_filters", self.handle_filters)
        shelf_file = shelve.open('opportunity/location_shelf.db')
        self.location_data = {key: shelf_file[key] for key in shelf_file}
        shelf_file.close()
        self.geolocator = Nominatim(user_agent='country_find')
        self.new_locations = {}
        self.pycountries_list = map(lambda x:x.alpha_2, list(pycountry.countries))

    def make_ui_data(self, geo_insights_data):
        label_info_keys = {
                'inventory_data': ['product', 'opportunity_owner_region', 'stage_name', 'total_mrc'],
                'similar_companies': ['account_id', 'account_name', 'product', 'opportunity_owner_region', 'industry'],
                'feasible_product_locations': ['account_name', 'product'],
                'contract_expiry_data': ['address', 'contract_id', 'expiry_date', 'product', 'opportunity_owner_region', 'days_remaining', 'service_option']
                }

        for label in label_info_keys:
            data = geo_insights_data[label].get('locations',[])

            res = {}
            for record in data:
                key = '{}_{}'.format(record['latitude'], record['longitude'])
                if key not in res:
                    res[key] = {
                            'city': record['city'],
                            'country_code': record['country_code'],
                            'country_name': record['country_name'],
                            'latitude': record['latitude'],
                            'longitude': record['longitude'],
                            'label_info': [{k: record[k] for k in label_info_keys[label]}]
                        }
                else:
                    rec = {k: record.get(k, '') for k in label_info_keys[label]}
                    if rec not in res[key]['label_info']:
                        res[key]['label_info'].append(rec)

            if list(res.values()):
                geo_insights_data[label]['locations'] = list(res.values())

        for each_pop in geo_insights_data.get('pop_info',[]):
            each_pop["IZO_info"] = list(set(sum(each_pop.get("IZO_info",[]),[])))
            each_pop["GVPN_info"] = list(set(sum(each_pop.get("GVPN_info",[]),[])))

    def get_customer_inventory(self, company_dict, geo_insights_data):
        inventory_data = {}
        try:
            temp_set = []
            res = list(self.sfdeals_collection.aggregate([
                {'$match': {
                    'AccountId': company_dict["SFAccounts_Id"],
                    'Products_Services__r.records.Product_Type__c': {'$in': self.distinct_products},
                    'Opportunity_Owner_s_Region__c':{'$exists':True}
                    }},
                {'$project': {
                    'response': {
                        '$filter': {
                            'input': '$Service_Records__r.records',
                            'as': 'item',
                            'cond': {'$and': [
                                {'$in': ['$$item.Type_of_Service__c', self.distinct_products]},
                                {'$not': {'$eq': ['$$item.A_End_City__c', None]}}
                                ]
                                }}
                                },
                    'Products_Services__r.records': 1,
                    'Opportunity_Owner_s_Region__c': 1,
                    'StageName':1
                    }},
                {'$match': {'response': {'$nin': [[], None]}}}
                ]))

            for doc in tqdm(res, desc="\tinventory_data", ncols=100):
                mrc_dict = {}
                for record in doc['Products_Services__r']['records']:
                    if record['Product_Type__c'] not in mrc_dict:
                        mrc_dict[record['Product_Type__c']] = record['Product_Total_MRC__c']
                    else:
                        mrc_dict[record['Product_Type__c']] += record['Product_Total_MRC__c']

                for record in doc['response']:
                    _record = {
                        'city': record['A_End_City__c'].title(),
                        'product': record['Type_of_Service__c'],
                        'opportunity_owner_region': doc['Opportunity_Owner_s_Region__c'],
                        'stage_name': doc['StageName'],
                        'total_mrc': mrc_dict.get(record['Type_of_Service__c'], 0),
                        }
                    country_code, country_name, latitude, longitude = self.get_lat_long(_record['city'])

                    if not country_code:
                        continue

                    _record['latitude'] = latitude
                    _record['longitude'] = longitude
                    _record['country_code'] = country_code
                    _record['country_name'] = country_name

                    if _record not in temp_set:
                        temp_set.append(_record)
            if temp_set:
                inventory_data["locations"] = temp_set
                inventory_data["add_checkbox"] = ["company_locations"] if geo_insights_data.get("company_locations",[]) else []
                inventory_data["heading"] = "See the existing inventory with {company_name}".format(company_name=company_dict["SFAccounts_Name"])
                inventory_data["statement"] = self.inventory_statement(
                    company_dict["SFAccounts_Name"],
                    deepcopy(temp_set),
                    geo_insights_data.get('pop_info',[]),
                    geo_insights_data.get('company_locations',[]))
                inventory_data["filters"] = {
                    "opportunity_owner_region": filter(None,list(set(map(lambda x: x["opportunity_owner_region"], temp_set)))),
                    "product": filter(None,list(set(map(lambda x: x["product"], temp_set))))
                    }
        except Exception as e:
            print "Error in get_customer_inventory:\n", traceback.format_exc(),e
        return inventory_data


    def get_similar_comp_deployments(self, product_names_list, company_dict, geo_insights_data):
        similar_deployments = {}
        try:
            deployment_locations = []
            account = self.sfaccounts_collection.find_one({'Id': company_dict["SFAccounts_Id"]})
            similar_accounts = self.sfaccounts_collection.find({
                'Account_RTM__c': account['Account_RTM__c'],
                'Account_Manager_Region__c': account['Account_Manager_Region__c']
                })
            similar_accounts = {acc['Id']: (acc['Name'], acc['Industry']) for acc in similar_accounts}
            res = list(self.sfdeals_collection.aggregate([
                {'$match': {
                    'AccountId': {'$in': list(similar_accounts.keys())},
                    'Opportunity_Owner_s_Region__c':{'$exists':True}
                    }},
                {'$project': {
                    'response': {'$filter': {
                        'input': '$Service_Records__r.records',
                        'as': 'item',
                        'cond': {'$and': [
                            # {'$eq': ['$$item.Type_of_Service__c', product]},
                            {'$in': ["$$item.Type_of_Service__c",product_names_list]},
                            {'$not': {'$eq': ['$$item.A_End_City__c', None]}},
                            {'$not': {'$eq': ['$$item.Product_Type__c', None]}}
                            ]}
                        }},
                    'Opportunity_Owner_s_Region__c': 1,
                    'AccountId': 1
                    }},
                {'$match': {'response': {'$nin': [[], None]}}},
                ]))

            for doc in tqdm(res, desc="\tsimilar_companies", ncols=100):
                for record in doc['response']:
                    _record = {
                        'city': record['A_End_City__c'].title(),
                        'product': record['Type_of_Service__c'],
                        'account_id': doc['AccountId'],
                        'account_name': similar_accounts[doc['AccountId']][0],
                        'industry': similar_accounts[doc['AccountId']][1],
                        'opportunity_owner_region': doc['Opportunity_Owner_s_Region__c']
                        }

                    country_code, country_name, latitude, longitude = self.get_lat_long(_record['city'])
                    if not country_code:
                        continue

                    _record['latitude'] = latitude
                    _record['longitude'] = longitude
                    _record['country_code'] = country_code
                    _record['country_name'] = country_name

                    if _record not in deployment_locations:
                        deployment_locations.append(_record)

            if deployment_locations:
                deployed_products = self.join_with_others(list(set(map(lambda x:x['product'], deployment_locations))), "product")
                similar_deployments["locations"] = deployment_locations
                similar_deployments["add_checkbox"] = ["company_locations"] if geo_insights_data.get("company_locations",[]) else []
                similar_deployments["heading"] = "See the deployment of {product_names} in customers like {company_name}".format(product_names=deployed_products, company_name=company_dict["SFAccounts_Name"])
                similar_deployments["statement"] = ""
                similar_deployments["filters"] = {
                    "opportunity_owner_region": filter(None,list(set(map(lambda x: x["opportunity_owner_region"], deployment_locations)))),
                    "product": filter(None,list(set(map(lambda x: x["product"], deployment_locations)))),
                    "industry": filter(None,list(set(map(lambda x: x["industry"], deployment_locations))))
                    }
        except Exception as e:
            print "Error in get_similar_comp_deployments:\n", traceback.format_exc(), e
        return similar_deployments

    def get_lat_long(self, location_name):
        country_code, country_name, latitude, longitude = "", "", "", ""
        geodata = {}
        try:
            location_name = unidecode(location_name.strip().title())
            if self.location_data.get(location_name, ""):
                geodata = self.location_data[location_name]
            elif location_name not in self.location_data:
                print '\tNot in cache.. Getting from Nominatim: ', location_name
                for i in range(2):
                    try:
                        location_obj = self.geolocator.geocode(location_name, addressdetails=True)
                        geodata = {
                            "raw": location_obj.raw,
                            "latitude": location_obj.latitude,
                            "longitude": location_obj.longitude
                            }
                        self.location_data[location_name] = geodata
                        self.new_locations[location_name] = geodata
                    except Exception:
                        self.location_data[location_name] = None
                        self.new_locations[location_name] = None
                        print '\t\titer -- {}'.format(i)
                        sleep_time = 5 * i
                        print "\tSleeping..", sleep_time
                        sleep(sleep_time)
                        continue
                    break
                sleep(1)
            if geodata:
                country_code = geodata['raw']['address']['country_code'].upper()
                country_name = str(unidecode(pycountry.countries.get(alpha_2=country_code).name)).title() if country_code in self.pycountries_list else unidecode(geodata['raw']['address']['country'].title())
                latitude = geodata['latitude']
                longitude = geodata['longitude']
        except Exception as e:
            print "Error in get_lat_long:\n", traceback.format_exc(), e
        return country_code, country_name, latitude, longitude

    def get_feasible_product_locations(self, company_dict, geo_insights_data):
        feasible_data = {}
        try:
            product_locations = []
            similar_company_locations = geo_insights_data["similar_companies"].get("locations",[])
            inventory_data_locations = deepcopy(geo_insights_data["inventory_data"].get("locations",[]))

            company_locations = deepcopy(geo_insights_data["company_locations"])
            inventory_lat_log = map(lambda x:(x['latitude'],x['longitude']), inventory_data_locations)
            for loc in company_locations:
                if tuple((loc["latitude"], loc["longitude"])) not in inventory_lat_log:
                    inventory_data_locations.append(loc)

            product_info = {"_".join([str(x["latitude"]), str(x["longitude"])]): x.get('product','') for x in inventory_data_locations}

            product_info = defaultdict(list)
            for loc in inventory_data_locations:
                key = "_".join([str(loc["latitude"]), str(loc["longitude"])])
                product_info[key].append(loc.get('product', ''))

            for record in similar_company_locations:
                key_name = "_".join([str(record["latitude"]), str(record["longitude"])])
                if key_name in product_info:
                    # if not product_info[key_name] or product_info[key_name] != record["product"]:
                    if not product_info[key_name] or record["product"] not in product_info[key_name]:
                        f_product = {
                            'city': record['city'],
                            'country_code': record['country_code'],
                            'country_name': record['country_name'],
                            'product': record['product'],
                            'latitude': record['latitude'],
                            'longitude': record['longitude'],
                            'account_name': record['account_name']
                            }
                        if f_product not in product_locations:
                            product_locations.append(f_product)

            if product_locations:
                deployed_products = self.join_with_others(list(set(map(lambda x:x['product'], product_locations))), "product")
                feasible_data["locations"] = product_locations
                feasible_data["add_checkbox"] = ["pop_info"] if geo_insights_data.get("pop_info",[]) else []
                feasible_data["heading"] = "See the locations where we can deploy {product_names} for {company_name}".format(product_names=deployed_products, company_name=company_dict["SFAccounts_Name"])
                feasible_data["statement"] = "We are providing {product} service to {other_company} at {location_name} which presents a case to position this services to {company_name} as well".format(
                    product=product_locations[0]["product"],
                    other_company=product_locations[0]["account_name"],
                    location_name=product_locations[0]["city"] if product_locations[0]["city"] else product_locations[0]["product"],
                    company_name=company_dict["SFAccounts_Name"]
                    )
                feasible_data["filters"] = {
                    "product": filter(None,list(set(map(lambda x: x["product"], product_locations))))
                    }
        except Exception as e:
            print "Error in feasible_prod_deployment_loc:\n", traceback.format_exc(),e
        return feasible_data

    def get_contract_list(self, company_dict):
        contract_data = {}
        try:
            company_name = company_dict["SFAccounts_Name"]
            account_id = company_dict["SFAccounts_Id"]
            res = list(self.sfdeals_collection.aggregate([
                {'$match': {
                    'AccountId': account_id,
                    'Opportunity_Owner_s_Region__c':{'$exists':True}}},
                {'$project': {
                    'response': {
                        '$filter': {
                            'input': '$Service_Records__r.records',
                            'as': 'item',
                            'cond': {'$and': [
                                {'$not': {'$eq': ['$$item.A_End_City__c', None]}},
                                {'$not': {'$eq': ['$$item.Contract_Expiry_Date__c', None]}},
                                {'$not': {'$eq': ['$$item.Service_Status__c', 'Closed']}}
                            ]}
                        }
                    },
                    'Opportunity_Owner_s_Region__c': 1
                }},
                {'$match': {'response': {'$nin': [[], None]}}},
            ]))

            today = datetime.today()
            # from_date = today + timedelta(180)  # from 6 months
            to_date = today + timedelta(365)  # to 12 months
            res_list = []
            for doc in tqdm(res, desc="\tcontract_expiry_data", ncols=100):
                for record in doc['response']:
                    expiry_date = datetime.strptime(record['Contract_Expiry_Date__c'], '%Y-%m-%d')
                    days_diff = (expiry_date - datetime.today()).days
                    if expiry_date >= today and expiry_date <= to_date:
                        _record = {
                            'city': record['A_End_City__c'].title(),
                            'product': record['Type_of_Service__c'],
                            'expiry_date': record['Contract_Expiry_Date__c'],
                            'address': record['A_End_Address__c'],
                            'contract_id': record['Name'],
                            'opportunity_owner_region': doc['Opportunity_Owner_s_Region__c'],
                            'service_option': record['Service_Option__c'] if record['Service_Option__c'] else "",
                            'bandwidth': record['Port_Bandwidth__c'],
                            'days_remaining': days_diff
                            }

                        country_code, country_name, latitude, longitude = self.get_lat_long(_record['city'])
                        if not country_code:
                            continue

                        _record['country_code'] = country_code
                        _record['country_name'] = country_name
                        _record['latitude'] = latitude
                        _record['longitude'] = longitude

                        if _record not in res_list and _record['latitude'] and _record['longitude']:
                            res_list.append(_record)
            if res_list:
                contract_data["locations"] = res_list
                contract_data["statement"] = self.create_renewal_statement(res_list, company_name)
                contract_data["heading"] = "See the contracts expiring within a year"
                contract_data["filters"] = {
                    "opportunity_owner_region": filter(None,list(set(map(lambda x: x["opportunity_owner_region"], contract_data["locations"])))),
                    "product": filter(None,list(set(map(lambda x: x["product"], contract_data["locations"]))))
                    }
        except Exception as e:
            print "Error in get_contract_list:\n", traceback.format_exc(), e
        return contract_data

    def inventory_statement(self, company_name, res_list, pop_info, cmp_locations):
        pop_prod_dict = defaultdict(list)
        for record in pop_info:
            for label in ['GVPN_info', 'IZO_info']:
                if not record[label]:
                    continue
                for prod in record[label][0]:
                    pop_prod_dict[prod].append(record['country_name'])

        res = defaultdict(list)
        for record in res_list:
            res[record['product']].append(record['country_name'])

        common_prods = set(res.keys()) & set(pop_prod_dict.keys())

        _res = {}
        for prod in common_prods:
            diff = set(pop_prod_dict[prod]) - set(res[prod])
            if diff:
                _res[prod] = list(diff)

        if _res:
            product = OrderedDict(sorted(_res.items(), key=lambda x:len(x[1]), reverse=True)).keys()[0]
            exist_loc = res[product][0]
            feasible_loc = self.get_country_significance(product, _res[product])[0]

            statement = 'We are providing {product} to {company} in {exist_loc} but '\
                        'not in {feasible_loc}, although {company} has '\
                        'presence in {feasible_loc}, and we have the capability to '\
                        'provide {product} in {feasible_loc} as well. This is evident '\
                        'from the fact the we are providing {product} to {company} '\
                        'competitors in {feasible_loc}'.format(
                            company=company_name,
                            exist_loc=exist_loc,
                            feasible_loc=feasible_loc,
                            product=product
                            )
        else:
            statement = ''

        return statement

    def get_country_significance(self, product_name, country_list):
        country_priority_dict = {}
        try:
            mongo_doc = list(self.sfdeals_collection.aggregate([
                {"$match":{"Service_Records__r.records.Type_of_Service__c":product_name,"Service_Records__r.records":{"$size":3}}},
                {"$project":{
                    "cities":{
                        '$filter': {
                            'input': '$Service_Records__r.records',
                            'as': 'item',
                            'cond': {'$eq': ['$$item.Type_of_Service__c',product_name]}
                            }
                        }
                    }
                },
                {"$unwind":"$cities"},
                {"$group":{
                    "_id":None,
                    "city_names":{"$push":"$cities.A_End_City__c"}
                    }
                }]))
            if mongo_doc:
                city_names_dict = Counter(mongo_doc[0]["city_names"])
                for city, count in city_names_dict.items():
                    country_code, country_name, latitude, longitude = self.get_lat_long(city)
                    if country_name and country_name in country_list:
                        country_priority_dict[country_name] = country_priority_dict.setdefault(country_name,0) + count
            if country_priority_dict:
                country_list = sorted(country_priority_dict, key=country_priority_dict.get, reverse=True)
        except Exception as e:
            print "Error in get_country_significance:\n", traceback.format_exc(), e
        return country_list

    def create_renewal_statement(self, contracts_list, company_name):
        asmi_statement = ""
        valid_lines = []
        try:
            contract_statement = "The contract for {service_name} with {company_name} are up for renewal over the next {period}."
            # bandwidth_statement = "The total bandwidth being supplied to {location_names} is {bandwidth} Mbps respectively"
            service_statement = "We are providing unmanaged service to {company_name} at {location_names}, however we have the capability to provide managed services in these locations."
            service_list = list(set(filter(None, map(lambda x: x["product"], contracts_list))))
            unmanaged_services = filter(lambda x: re.match(r"unmanaged", x["service_option"], flags=re.I), contracts_list)
            if service_list:
                period_line = "6-12 months."
                considering_services = service_list[:4]
                days_remaining = map(lambda x:x["days_remaining"], filter(lambda x:x["product"] in considering_services, contracts_list))
                if days_remaining:
                    near, far = min(days_remaining), max(days_remaining)
                    if near != far:
                        period_line = self.days_to_string(near) + " to " + self.days_to_string(far)
                        match = re.search(r'\d+\s(?P<time>months?|days?|weeks?)\sto\s\d+\s(\1)', period_line, flags=re.I)
                        if match and match.groupdict().get("time"):
                            time_val = match.groupdict()["time"]
                            period_line = re.sub(r' ' + time_val + r' to ',"-", period_line)
                    else:
                        period_line = self.days_to_string(near)
                service_names = self.join_list(considering_services)
                valid_lines.append(contract_statement.format(service_name=service_names, company_name=company_name, period=period_line))
            if unmanaged_services:
                location_names = list(set(map(lambda x:x["city"].strip().title(), unmanaged_services)))
                location_names = self.join_list(location_names[:4])
                if location_names:
                    valid_lines.append(service_statement.format(location_names=location_names, company_name=company_name))
            asmi_statement = " ".join(valid_lines)
        except Exception as e:
            print "Error in create_renewal_statement:\n", traceback.format_exc(), e
        return asmi_statement

    def days_to_string(self, day_num):
        day_str = str(day_num) + " days"
        if day_num in range(7,30):
            day_str = str(day_num/7) + " weeks"
        elif day_num >= 30:
            day_str = str(day_num/30) + " months"
        return day_str

    def join_list(self, str_list):
        plain_str = ""
        try:
            str_list = map(lambda x:unidecode(x), str_list)
            str_list = map(lambda x: ' '.join([w.title() if w.islower() else w for w in str(x).split()]),str_list)
            if len(str_list) > 2:
                plain_str = ", ".join(str_list[:len(str_list)-2]) + ", " + " and ".join(str_list[len(str_list)-2:])
            else:
                plain_str = " and ".join(str_list)
        except Exception as e:
            print "Error in join_list:\n", traceback.format_exc(), e
            plain_str = "".join(str_list[:1])
        plain_str = plain_str.replace("_", " ")
        return plain_str.strip()

    def join_with_others(self, str_list, content):
        modified_list = str_list[:2]
        if len(str_list)>3:
            other_length = len(str_list)-2
            other_str = str(other_length) + " other " + (content if other_length==1 else content + "s")
            modified_list.append(other_str)
        return self.join_list(modified_list)

    def get_pop_info(self):
        pop_info = []
        res = list(self.pop_info_collection.aggregate([
            # {'$match': {'country_code': {'$in': company_locs}}},
            {'$group': {
                '_id': '$country_code',
                'GVPN_PoP': {'$push': {'$cond': [
                    {'$eq': ['$type', 'GVPN_PoP']},
                    '$services',
                    None
                    ]}},
                'IZO_PoP': {'$push': {'$cond': [
                    {'$eq': ['$type', 'IZO_PoP']},
                    '$services',
                    None
                    ]}}
                }},
            {'$project': {
                'country_code': '$_id',
                'GVPN_PoP': {'$filter': {
                    'input': '$GVPN_PoP',
                    'as': 'item',
                    'cond': {'$and': [
                        {'$not': {'$eq': ['$$item', None]}}
                        ]}
                    }},
                'IZO_PoP': {'$filter': {
                    'input': '$IZO_PoP',
                    'as': 'item',
                    'cond': {'$and': [
                        {'$not': {'$eq': ['$$item', None]}}
                        ]}
                    }},
                '_id': 0
                }}
            ]))
        for each in tqdm(res, desc="\tpop_info", ncols=100):
            country_code, country_name, latitude, longitude = self.get_lat_long(each["country_code"])
            if latitude and longitude:
                pop_data = {
                    "city": "",
                    "country_code": each["country_code"],
                    'country_name': country_name,
                    "latitude": latitude,
                    "longitude": longitude,
                    "GVPN_info": each["GVPN_PoP"],
                    "IZO_info": each["IZO_PoP"]}
                pop_info.append(pop_data)
        return pop_info

    def get_company_locations(self, data_dict):
        locations = []
        try:
            company_id = data_dict['company_dict']["id"]
            address_details = self.cache_obj.getTabData("geographic", company_id).get("geo_address_data",{})
            geo_presence = data_dict.get("geography_data",{})
            if "source_link" in geo_presence: del geo_presence["source_link"]
            geo_presence = sum(geo_presence.values(),[])
            print "Geo presence: ", geo_presence[:2]
            for each in tqdm(geo_presence, desc="\tcompany_locations", ncols=100):
                if each.get("count","") and address_details.get(each["code"],{}):
                    for city_name, address_list in address_details[each["code"]].items():
                        city_data = {
                            "city": city_name,
                            "address": ", ".join(address_list)
                            }
                        city_data["country_code"], city_data['country_name'], city_data["latitude"], city_data["longitude"] = self.get_lat_long(city_name)
                        if city_data["latitude"] and city_data["longitude"]:
                            locations.append(city_data)
                else:
                    locations.append({
                        "city": "",
                        "address": "",
                        "latitude": each["latitude"],
                        "longitude": each["longitude"],
                        "country_code": each["code"],
                        "country_name": each["name"]
                        })
        except Exception as e:
            print "Error in get_company_locations:\n", traceback.format_exc(), e
        return locations

    def get_products_data(self, account_id, propensity_page=False):
        products_data = {}
        try:
            mongo_docs = list(self.sfdeals_collection.aggregate([
                {"$match": {"AccountId": account_id,"Products_Services__r.records": {"$exists": True}}},
                {"$project":{
                    "product_list": {
                        "$map": {
                            "input": "$Products_Services__r.records",
                            "as": "product_info",
                            "in": {
                                "opportunity_type": {"$ifNull":["$Opportunity_Type_Category__c",""]},
                                "created_date":{"$ifNull":["$CreatedDate",""]},
                                "stage_name":{"$ifNull":["$StageName",""]},
                                "opportunity_owner_region":{"$ifNull":["$Opportunity_Owner_s_Region__c",""]},
                                "product": "$$product_info.Product_Type__c",
                                "product_lob": {"$ifNull":["$$product_info.Product_Line_of_Business__c",""]},
                                "mrc":{"$ifNull":["$$product_info.Product_Total_MRC__c",0]}
                                }
                            }
                        }
                    }
                },
                {"$unwind": "$product_list"},
                {"$replaceRoot": {"newRoot": "$product_list"}}
                ]))

            product_list = self.add_mrc_values(mongo_docs, ["product","stage_name","opportunity_owner_region","financial_year","opportunity_type","product_lob"])
            if not propensity_page:
                # data needed for opportunity page
                product_list = filter(lambda x:x["stage_name"] == "closed won", product_list)

            if product_list:

                products_data["product_list"] = sorted(product_list, key=lambda x:-x.get("mrc",0))
                products_data["filters"] = {
                    "stage_name": list(set(map(lambda x:x["stage_name"],product_list))),
                    "opportunity_owner_region": list(set(map(lambda x:x["opportunity_owner_region"],product_list))),
                    "financial_year": sorted(filter(None,list(set(map(lambda x:x["financial_year"],product_list))))),
                    "opportunity_type": sorted(filter(None,list(set(map(lambda x:x["opportunity_type"],product_list))))),
                    "product_lob": sorted(filter(None,list(set(map(lambda x:x["product_lob"],product_list)))))
                    }

            if mongo_docs and products_data and propensity_page:
                data_to_save = deepcopy(products_data)
                data_to_save["product_list"] = mongo_docs
                self.cache_obj.redis_obj.setex(account_id + "_propensity_relationship_summary", self.cache_obj.ttl, json.dumps(data_to_save))
                print "\tpropensity data stored in redis to handle filters"

                # if products_data["filters"]["financial_year"]:
                #     initial_filters = {"financial_year": products_data["filters"]["financial_year"][:1]}
                #     products_data = self.get_filtered_products(account_id, initial_filters, data_to_save)
        except Exception as e:
            print "Error in get_products_list:\n", traceback.format_exc(),e
        return products_data

    def add_mrc_values(self, mongo_docs, common_columns):
        product_list = []
        modified_data = {}
        mongo_products = deepcopy(mongo_docs)
        for prod_info in mongo_products:
            if prod_info["product"]:
                prod_info["stage_name"] = self.opportunity_obj.get_updated_stage(prod_info["stage_name"]).replace("_"," ")
                prod_info["opportunity_owner_region"] = self.opportunity_obj.region_mapping[prod_info["opportunity_owner_region"]]
                prod_info["financial_year"] = self.get_financial_year(prod_info["created_date"].split("T")[0])
                dict_to_send = {"Product_Type__c" : prod_info["product"] , "Product_Line_of_Business__c" : prod_info["product_lob"]}
                prod_info["product_lob"] = self.opportunity_obj.get_updated_lob(dict_to_send)
                if not prod_info["product_lob"]:
                    prod_info["product_lob"] = "---"
                key_name = "_".join(map(lambda x:prod_info[x].strip().lower(),common_columns))
                # print key_name
                modified_data.setdefault(key_name,[]).append(prod_info)

        for same_products in modified_data.values():
            final_product_doc = deepcopy(same_products[0])
            final_product_doc["mrc"] = sum(map(lambda x:x['mrc'],same_products))
            product_list.append(final_product_doc)
        return product_list

    def get_financial_year(self, datestring):
        current_date = datetime.today().date()
        check_date = datetime.strptime(datestring, "%Y-%m-%d")
        financial_year_start_date = datetime.strptime(str(current_date.year) + "-04-01","%Y-%m-%d").date()
        if current_date < financial_year_start_date:
            start_date = datetime.strptime("01-04-{}".format(str(financial_year_start_date.year - 1)), "%d-%m-%Y")
            end_date = datetime.strptime("31-03-{}".format(str(financial_year_start_date.year)), "%d-%m-%Y")
        else:
            start_date = datetime.strptime("01-04-{}".format(str(financial_year_start_date.year)), "%d-%m-%Y")
            end_date = datetime.strptime("31-03-{}".format(str(financial_year_start_date.year + 1)), "%d-%m-%Y")
        prev_start_date = datetime(start_date.year - 1, *start_date.timetuple()[1:-4])
        prev_end_date = datetime(end_date.year - 1, *end_date.timetuple()[1:-4])
        if start_date <= check_date <= end_date:
            returnstr = "Current Year"
        elif prev_start_date <= check_date <= prev_end_date:
            returnstr = "Previous Year"
        else:
            returnstr = "Prior to FY " + str(prev_end_date.year - 1) + "-" + str(prev_end_date.year)[-2:]
        return returnstr

    def get_mongo_switch(self, field_name):
        switch_cases = []
        if field_name == "stage_name":
            distinct_stage_names = self.sfdeals_collection.distinct("StageName")
            switch_cases = [{"case": {"$eq": ["$StageName",k]},"then": self.opportunity_obj.get_updated_stage(k)} for k in distinct_stage_names]
        elif field_name == "opportunity_owner_region":
            distinct_regions = filter(None,self.sfdeals_collection.distinct("Opportunity_Owner_s_Region__c"))
            switch_cases = [{"case": {"$eq": ["$Opportunity_Owner_s_Region__c",k]},"then": self.opportunity_obj.region_mapping[k]} for k in distinct_regions]
        return {"branches": switch_cases,"default": ""}

    # def get_products_sold(self, inventory_data):
    #     data_list = []
    #     try:
    #         product_dict = {}
    #         for product_info in inventory_data.get("locations",[]):
    #             updated_stage_name = self.opportunity_obj.get_updated_stage(product_info["stage_name"])
    #             if updated_stage_name == "closed_won":
    #                 product_dict.setdefault(product_info["product"],{})
    #                 product_dict[product_info["product"]].setdefault(product_info["opportunity_owner_region"],0)
    #                 product_dict[product_info["product"]][product_info["opportunity_owner_region"]] += product_info.get("total_mrc",0)
    #                 product_dict[product_info["product"]][product_info["opportunity_owner_region"]] = round(product_dict[product_info["product"]][product_info["opportunity_owner_region"]],2)
    #         for name, info in product_dict.items():
    #             for region, mrc in info.items():
    #                 if name:
    #                     data_list.append({
    #                         "product": name,
    #                         "opportunity_owner_region": region,
    #                         "mrc": mrc
    #                         })
    #         data_list = sorted(data_list, key=lambda x:-x.get("mrc",0))
    #     except Exception as e:
    #         print "Error in get_products_sold:\n", traceback.format_exc(), e
    #     return data_list

    def shelve_locations(self):
        try:
            print('Shelving to opportunity/location_shelf.db..')
            shelf_file = shelve.open('opportunity/location_shelf.db')
            for loc in self.new_locations:
                shelf_file[loc] = self.new_locations[loc]
            shelf_file.close()
        except Exception as e:
            print "Error in shelve_locations:\n", traceback.format_exc(), e
        self.new_locations = {}

    def get_geo_insights(self, company_dict, product_name):
        valid_data = {}
        try:
            mongo_doc = self.geo_insights_collection.find_one({"account_id":company_dict["SFAccounts_Id"]})
            days_diff = (datetime.today() - datetime.utcfromtimestamp(mongo_doc.get("timestamp",0))).days if mongo_doc else ""
            if mongo_doc and mongo_doc.get("insights_data",{}) and days_diff <= 6:
                valid_data = mongo_doc["insights_data"]
                valid_data["similar_companies"] = valid_data["similar_companies"].get(product_name,{})
                valid_data["feasible_product_locations"] = valid_data["feasible_product_locations"].get(product_name,{})
        except Exception as e:
            print "Error in get_geo_insights:\n", traceback.format_exc(), e
        return valid_data

    def main(self, gjob, gdata):
        print "call received.."
        json_data = json.loads(gdata.data)
        geo_insights_data = {}
        try:
            current_lob = json_data.get('redirect_page_data',{}).get("updated_lob","")
            opportunity_id = json_data.get('redirect_page_data',{}).get('opportunity_id',"")
            account_id = json_data.get('redirect_page_data',{}).get('account_id',"")
            redis_key = opportunity_id + "_geography_insights_" + current_lob.strip().lower()
            if redis_key in self.cache_obj.redis_obj.keys():
                redis_data = json.loads(self.cache_obj.redis_obj.get(redis_key))
                geo_insights_data = deepcopy(redis_data)
                print "\tData found in redis..!!"
            else:
                company_dict = json_data['company_dict']
                product_names_list = self.competitor_obj.get_current_lob_products(json_data.get('redirect_page_data',{}))
                geo_insights_data['company_locations'] = self.get_company_locations(json_data)
                geo_insights_data['pop_info'] = self.get_pop_info()
                #NOTE: Order is important
                geo_insights_data["inventory_data"] = self.get_customer_inventory(company_dict, geo_insights_data)
                geo_insights_data['similar_companies'] = self.get_similar_comp_deployments(product_names_list, company_dict, geo_insights_data)
                geo_insights_data['feasible_product_locations'] = self.get_feasible_product_locations(company_dict, geo_insights_data)
                geo_insights_data["contract_expiry_data"] = self.get_contract_list(company_dict)

                geo_insights_data["products_sold_data"] = self.get_products_data(account_id).get("product_list",[])
                self.make_ui_data(geo_insights_data)
                self.shelve_locations()
                if geo_insights_data and opportunity_id:
                    self.cache_obj.redis_obj.setex(opportunity_id + "_geography_insights_" + current_lob.strip().lower(), self.cache_obj.ttl, json.dumps(geo_insights_data))
                    print "\tdata stored in redis to handle filters"
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e
        data_exists = filter(lambda x: x[0] not in ["pop_info","company_locations"] and x[1], geo_insights_data.items())
        if not data_exists:
            geo_insights_data = {}
        json_data["opportunity_data"] = {
            "relationship_analysis": geo_insights_data
            }
        self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(json_data), background=True)

        print "Call to opportunity accumulator"
        print "-----"*15
        return json.dumps({})

    def shelve_new_locations(self, data):
        for loc in data:
            print('loc ----- > : ', loc)
            country_code, latitude, longitude = self.get_lat_long(loc)

        self.shelve_locations()

    def handle_filters(self, gjob, gdata):
        print "filter call received.."
        json_data = json.loads(gdata.data)
    # def handle_filters(self, json_data):
        main_category = json_data["key"]
        opportunity_id = json_data["opportunity_id"]
        filters_inputs = dict(filter(lambda x:x[1] is not None,json_data["filters"].items()))
        filters_inputs = dict(filter(lambda x:x[1].strip().lower() != "all",filters_inputs.items()))
        result_data = {main_category:{}}
        current_lob = json_data.get("selected_lob","")
        try:
            geo_insights_data = json.loads(self.cache_obj.redis_obj.get(opportunity_id + "_geography_insights_" + current_lob.strip().lower()))
            data_dict = geo_insights_data[main_category]
            data_dict["filters"] = self.update_filters(data_dict, filters_inputs)

            filter_locations = []
            for location in data_dict["locations"]:
                lat_long_info = dict(filter(lambda x:x[0] not in ["label_info"], location.items()))
                for each in location["label_info"]:
                    check_doc = dict(filter(lambda x:x[0] in filters_inputs.keys(), each.items()))
                    if check_doc == filters_inputs:
                        lat_long_info.setdefault("label_info",[]).append(each)
                if lat_long_info.get("label_info",[]):
                    filter_locations.append(lat_long_info)

            data_dict["locations"] = filter_locations
            data_dict["selected_filters"] = filters_inputs
            data_dict["selected_checkbox"] = json_data.get("add_checkbox",{})
            result_data[main_category] = data_dict
            result_data.update(dict(filter(lambda x:x[0] in ["pop_info","company_locations"], geo_insights_data.items())))
            result_data["key"] = main_category
        except Exception as e:
            print "Error in handle_filters:\n", traceback.format_exc(), e
        data_to_send = {
            "socket_id": json_data["uId"],
            "data": result_data
            }
        socketIO.emit("send_relationship_data", data_to_send)
        print "filter call sent..!!"
        print "------"*15
        return json.dumps({})

    def update_filters(self, data_dict, filters_inputs):
        # all_filtered_info = sum(map(lambda x:x['label_info'],filter_locations),[])
        # {k:list(set(map(lambda x:x[k],all_filtered_info))) for k in data_dict["filters"].keys()}
        filter_dict = {}
        for each_key in data_dict["filters"].keys():
            filtered_items = []
            match_condition = self.filter_keys(each_key, filters_inputs)
            for location in data_dict["locations"]:
                for info in location["label_info"]:
                    if all([x in info.items() for x in match_condition.items()]):
                        filtered_items.append(info)
            filter_dict[each_key] = list(set(map(lambda x:x[each_key],filtered_items)))
        return filter_dict

    def update_propensity_filters(self, data_dict, filters_inputs, check_key):
        filter_dict = {}
        for each_key in data_dict["filters"].keys():
            filtered_items = []
            match_condition = self.filter_keys(each_key, filters_inputs)
            for product_info in data_dict[check_key]:
                if all([any([x in product_info.items() for x in [(cond[0],i) for i in cond[1]]]) for cond in match_condition.items()]):
                    filtered_items.append(product_info)
            filter_dict[each_key] = sorted(filter(None,list(set(map(lambda x:x[each_key],filtered_items)))))
        return filter_dict

    def filter_keys(self, key_name, filters_inputs):
        return dict(filter(lambda x:x[0] != key_name, filters_inputs.items()))

    def get_filtered_products(self, account_id, filters_inputs, products_data={}):
        filtered_products = []
        products_data = {}
        try:
            filters_inputs = dict(filter(lambda x:filter(None,list(set(map(lambda y:y.strip().lower() != "all", x[1])))),filters_inputs.items()))
            print "\tGeo Filters: ", filters_inputs
            common_columns = ["product","stage_name","opportunity_owner_region","financial_year","opportunity_type","product_lob"]
            common_columns.extend([i for i in filters_inputs.keys() if i not in common_columns])
            if not products_data:
                products_data = json.loads(self.cache_obj.redis_obj.get(account_id + "_propensity_relationship_summary"))
            products_data["product_list"] = self.add_mrc_values(products_data["product_list"], common_columns)
            products_data["filters"] = self.update_propensity_filters(products_data, filters_inputs, "product_list")

            for products_info in products_data["product_list"]:
                if all([any([x in products_info.items() for x in [(cond[0],i) for i in cond[1]]]) for cond in filters_inputs.items()]):
                    filtered_products.append(products_info)
            products_data["product_list"] = sorted(filtered_products, key=lambda x:-x.get("mrc",0))
            products_data["selected_filters"] = filters_inputs
        except Exception as e:
            print "Error in get_filtered_products:\n", traceback.format_exc(), e
        return products_data

if __name__ == '__main__':
    # sample_data = {}
    # sample_data['LOB'] = 'nws'
    # sample_data['product_type'] = 'Internet Access Service'
    # res = main(sample_data)
    print("Waiting for call..")
    try:
        obj = GeoInsights()
        signal.signal(signal.SIGTERM, obj.shelve_locations)
        obj.gm_worker.work()

        # with open("opportunity/geo_insights_data.json") as f:
        #     json_data = json.load(f)
        # obj.main(json_data)

        # with open("opportunity/cities.json") as f:
        #     data = json.load(f)
        # obj.shelve_new_locations(data)
    except KeyboardInterrupt:
        obj.shelve_locations()
    # GeoInsights().handle_filters({"filters":{"product":"NPL"},"key":"inventory_data","opportunity_id":"0060O00000ti34oQAA"})
