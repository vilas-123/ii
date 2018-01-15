import traceback
import json
import re

class ShareHoldingMerger(object):
    def __init__(self):
        self.source_priorities = [ "moneycontrol", "smc", "annualreport" ]
        self.threshold_count = -4

    def getCounts(self, key):
        count_dict = {
                        "id" : "",
                        "downvote" : "",
                        "net_result" : "",
                        "upvote" : ""
                     }
        try:
            splitted_val = key.split("@#@")
            count_dict["id"] = splitted_val[4].split(":")[-1]
            count_dict["downvote"] = int(splitted_val[2].split(":")[-1])
            count_dict["net_result"] = int(splitted_val[3].split(":")[-1])
            count_dict["upvote"] = int(splitted_val[1].split(":")[-1])
        except Exception as e:
            print e
        return count_dict

    def prioritizer(self, product_count_json):
        try:
            key_to_send = ""
            net_count_list = product_count_json.values()
            if len(set(net_count_list)) == 1:
                for each in self.source_priorities:
                    if each in product_count_json:
                        key_to_send = each + "_shareholdings"
                        break
            else:
                max_val = max(product_count_json.values())
                max_keys = [k for k,v in product_count_json.items() if v == max_val]
                for each in self.source_priorities:
                    if each in max_keys:
                        key_to_send = each + "_shareholdings"
                        break
        except Exception as e:
            print e
        return key_to_send

    def makeResultJsons(self, key_to_send, products_json, count_dict):
        replica_json, new_products_json = {}, {}
        try:
            # import pdb; pdb.set_trace()

            # products_json[key_to_send].update(count_dict)
            filtered_keyz_list = [ each_key for each_key in products_json if "@#@upvote" in each_key ]
            if len(filtered_keyz_list) == 1:
                # import pdb; pdb.set_trace()
                # filtered_key = filtered_keyz_list[0].split("@#@")[0]
                # new_products_json[filtered_key], replica_json[filtered_key] = {}, {}
                # replica_json[filtered_key].update(count_dict)
                # replica_json[filtered_key]["source_name"] = key_to_send.split("_")[0]
                # new_products_json[filtered_key] = products_json[filtered_keyz_list[0]]
                # new_products_json["source_name"] = key_to_send.split("_")[0]
                # replica_json[filtered_key]["source_link"] = products_json["source_link"][0]
                # replica_json["tab_name"] = "research"
                filtered_key = filtered_keyz_list[0].split("@#@")[0]
                new_products_json[filtered_key], replica_json[filtered_key] = {}, {}
                replica_json.update(count_dict)
                replica_json["source_name"] = key_to_send.split("_")[0]
                new_products_json[filtered_key] = products_json[filtered_keyz_list[0]]
                new_products_json["source_name"] = key_to_send.split("_")[0]
                new_products_json["source_specifier"] = key_to_send.split("_")[0] + "_shareholdings"
                replica_json["source_link"] = products_json["source_link"][0]
                replica_json["tab_name"] = "research"
        except Exception as e:
            print e
        return new_products_json, replica_json

    def main(self, products_json):
        new_products_json, replica_json = {}, {}
        try:
            print "starting merging====>"
            data_to_send = {}
            temp_dict = {}
            count_dict = {}
            # import pdb; pdb.set_trace()
            for each_source, each_source_data in products_json.items():
                crawler_name = each_source.split("_")[0]
                not_key = crawler_name + "_crawled_timestamp"
                keyz = each_source_data.keys()
                filtered_keyz_list = [ each_key for each_key in keyz if "@#@upvote" in each_key ]
                if len(filtered_keyz_list) == 1:
                    count_dict[each_source] = self.getCounts(filtered_keyz_list[0])
                    if count_dict[each_source]["net_result"] > self.threshold_count:
                        temp_dict[crawler_name] = count_dict[each_source]["net_result"]
            # import pdb; pdb.set_trace()
            if temp_dict:
                key_to_send = self.prioritizer(temp_dict)
                if key_to_send:
                    # products_json[key_to_send]
                    new_products_json, replica_json  = self.makeResultJsons(key_to_send, products_json[key_to_send], count_dict[key_to_send])
        except Exception as e:
            print "Error in main", traceback.format_exc(), e
        return new_products_json, replica_json

if __name__ == "__main__":
    pa_obj = ProductAnalyzer()
    data = {u'moneycontrol_products': {u'product@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1514528232': {u'table_list': [[u'Product Name', u'Unit', u'InstalledCapacity', u'ProductionQuantity', u'SalesQuantity', u'SalesValue', u'% of Sales to Total Sales'], [u'Hot Rolled Coils/Plates/Sheets', u'-', u'NA', u'NA', u'8,450,648.00', u'29,903.01', u'52.54'], [u'Rolled Product', u'-', u'NA', u'NA', u'3,061,745.00', u'10,709.37', u'18.82'], [u'Coils (Cold Rolled)', u'-', u'NA', u'NA', u'2,048,189.00', u'8,231.56', u'14.46'], [u'Others', u'-', u'NA', u'NA', u'NA', u'3,236.01', u'5.69'], [u'Coils & Sheets (Galvanised)', u'-', u'NA', u'NA', u'474,109.00', u'2,054.47', u'3.61'], [u'Billets & Blooms', u'-', u'NA', u'NA', u'527,085.00', u'1,488.88', u'2.62'], [u'Other Operating Revenue', u'-', u'NA', u'NA', u'NA', u'669.28', u'1.18'], [u'M S/S S Slabs', u'-', u'NA', u'NA', u'212,350.00', u'620.67', u'1.09'], [u'Finished Goods', u'-', u'NA', u'NA', u'NA', u'0.00', u'-'], [u'Traded Goods', u'-', u'NA', u'NA', u'NA', u'0.00', u'-']]}, u'moneycontrol_crawled_timestamp': u'1514528232'}}
