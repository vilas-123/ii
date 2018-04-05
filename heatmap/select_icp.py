import json
import re
import gearman

class SelectICP(object):
    def __init__(self):
        with open("./web/config.json") as config_file:
            self.config = json.load(config_file)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("get_icp_product_list", self.run)
        with open("./heatmap/icp_calculation.json") as icp_condition:
            self.icp_condition_list = json.load(icp_condition)
        with open("./geographic/tata_region_mapping.json") as geographic_mapping:
            self.region_map = json.load(geographic_mapping)

    def run(self, gearmanjob, gearman_data):
        data_dict = json.loads(gearman_data.data)
        heatmap_data = data_dict.get("heatmap_data", {})
        reco_icp_list = []
        company_name = heatmap_data.get("customer_names","")
        company_status = re.findall(r"(tier)\s?(\d\/\d|\d)|(not)?\s?(ET500)",heatmap_data.get("tier", "").lower())
        if company_status and isinstance(company_status,list):
            company_status =  " ".join(company_status[0]).strip()

        global_footprint = heatmap_data.get("global_footprint",0)
        client_sites = heatmap_data.get("client_sites",0)
        industry = heatmap_data.get("industry","")
        region = heatmap_data.get("hq_region","")

        region_wise_spread = self.region_mapping(data_dict.get("region_wise_spread", {}))
        region_wise_estate = self.calculate_site_spread(region_wise_spread,global_footprint)
        # print region_wise_estate, "@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@"
        try:
            for each_condition in self.icp_condition_list:
                condition_checked = []
                status_check = []
                if "CompanyStatus" in each_condition:
                    for each_status in set(each_condition.get("CompanyStatus",[])):
                        status_cond = each_status.lower()
                        status_cond = re.findall(r"(tier)\s?(\d\/\d|\d)|(not)?\s?(ET500)", status_cond)
                        if status_cond:
                            status_cond =  " ".join(status_cond[0]).strip()
                        if company_status  == status_cond:
                            status_check.append(True)
                    if any(status_check):
                        condition_checked.append(True)
                    else:
                        condition_checked.append(False)

                spread_check = []
                if "sites_spread" in each_condition:
                    for each_spread in each_condition.get("sites_spread",[]):
                        sites_spread_cond = each_spread.lower()
                        sites_spread_cond = re.findall(r"(\<\=\d{0,2}|\>\=\d{0,2})",sites_spread_cond)
                        if sites_spread_cond:
                            sites_spread_cond = sites_spread_cond[0].strip()
                            if "india" in each_spread.lower() and region_wise_estate and "india" in region_wise_estate and eval(str(float(region_wise_estate["india"])*100)+sites_spread_cond):
                                spread_check.append(True)
                            if not "india" in each_spread.lower() and region_wise_estate and any(map(lambda x:eval(str(float(x*100))+sites_spread_cond),region_wise_estate.values())):
                                spread_check.append(True)

                    if any(spread_check):
                        condition_checked.append(True)
                    else:
                        condition_checked.append(False)

                footprint_checked = []
                if "global_footprint" in each_condition:
                    for each_footprint in each_condition.get("global_footprint",[]):
                        if int(global_footprint) > int(each_footprint):
                            footprint_checked.append(True)
                    if any(footprint_checked):
                        condition_checked.append(True)
                    else:
                        condition_checked.append(False)

                site_checked = []
                if "customer_sites" in each_condition:
                    for each_site in each_condition.get("customer_sites",[]):
                        if int(client_sites) > int(each_site):
                            site_checked.append(True)
                    if any(site_checked):
                        condition_checked.append(True)
                    else:
                        condition_checked.append(False)
                if "industry" in each_condition:
                    if industry in each_condition["industry"]:
                        condition_checked.append(True)
                    else:
                        condition_checked.append(False)

                if "Region" in each_condition:
                    if region.lower() == each_condition["Region"].lower():
                        condition_checked.append(True)
                    else:
                        condition_checked.append(False)

                if all(condition_checked):
                    reco_icp_list.append(each_condition["Product"])
            print "icp found", reco_icp_list
        except Exception as e:
            print e
        return json.dumps(reco_icp_list)

    def region_mapping(self, geography_data):
        region_wise_spread = {}
        flatten_geo_data = filter(lambda x: isinstance(x,dict),sum(geography_data.values(),[]))
        flatten_region_data = []
        for each in flatten_geo_data:
            for region, cities in self.region_map.items():
                if each.get("name", "").lower() in cities or each.get("actual_name","").lower() in cities:
                    if region in region_wise_spread:
                        region_wise_spread[region] = region_wise_spread[region] + int(each.get("count", "1"))
                    else:
                        region_wise_spread[region] = int(each.get("count", "1"))
        # print region_wise_spread
        return region_wise_spread

    def calculate_site_spread(self, region_wise_spread, global_footprint):
        region_wise_estate = {}
        for region, sites in region_wise_spread.items():
            region_wise_estate[region] = float(sites)/ float(global_footprint)
        return region_wise_estate

if __name__ == '__main__':
    SelectICP().gm_worker.work()
#     data = {
#     "icp_products" : [
#
#     ],
#     "client_sites" : 8,
#     "revenue_dist" : {
#         "Total Revenue" : 0.0742517103,
#         "Media" : 0,
#         "Network Services" : 0.0742517103,
#         "MSS" : 0,
#         "Data Center Services" : 0,
#         "UCC" : 0,
#         "Mobility & IoT" : 0
#     },
#     "quest_sfdc_names" : "HC&ECOMM - 91 Springboard Business Hub Private Limited",
#     "global_footprint" : 1,
#     "industry" : "Professional",
#     "customer_names" : "91 Springboard Business Hub Private Limited",
#     "account_rtm" : "New Logo",
#     "sales_group_name" : "91 Springboard Business Hub Private Limited",
#     "hq_region" : "India",
#     "tier" : "Tier 2/3",
#     "sfdc_name" : "ExlService Holdings Inc",
#     "ict_spent" : 0,
#     "account_name" : "EXLServices Holdings"
# }
# SelectICP().run(data)
