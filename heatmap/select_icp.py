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
        # import pdb; pdb.set_trace()
        heatmap_data = data_dict.get("heatmap_data", {})
        reco_icp_list = []
        company_name = heatmap_data.get("customer_names","")
        company_status = re.findall(r"tier\s?(\d\/\d|\d)",heatmap_data.get("tier", "").lower())
        if company_status and isinstance(company_status,list):
            company_status = company_status[0].strip()

        global_footprint = heatmap_data.get("global_footprint",0)
        client_sites = heatmap_data.get("client_sites",0)
        industry = heatmap_data.get("industry","")
        region = heatmap_data.get("hq_region","")

        region_wise_spread = self.region_mapping(data_dict.get("region_wise_spread", {}))
        region_wise_estate = self.calculate_site_spread(region_wise_spread,global_footprint)
        # print region_wise_estate, "@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@"
        try:
            for each_condition in self.icp_condition_list:
                count = 0
                status_cond = each_condition.get("CompanyStatus","").lower()
                sites_spread_cond =  each_condition.get("sites_spread","").lower()
                status_cond = re.findall(r"tier\s?(\d\/\d|\d)", status_cond)
                if status_cond:
                    status_cond = status_cond[0].strip()
                sites_spread_cond = re.findall(r"(\<\=\d{0,2}|\>\=\d{0,2})",sites_spread_cond)
                if sites_spread_cond:
                    sites_spread_cond = sites_spread_cond[0].strip()

                # print sites_spread_cond
                if int(global_footprint) >= int(each_condition.get("global_footprint","0")):
                    count = count + 1
                if client_sites >= each_condition.get("customer_sites",0):
                    count = count + 1
                if industry in each_condition.get("industry",[]):
                    count = count + 1
                if region.lower() == each_condition.get("Region","").lower():
                    count = count + 1
                if company_status  == status_cond:
                    count = count + 1
                # import pdb; pdb.set_trace()
                if "india" in each_condition.get("sites_spread","").lower() and region_wise_estate and sites_spread_cond and "india" in region_wise_estate and eval(str(float(region_wise_estate["india"])*100)+sites_spread_cond):
                    count = count + 1
                if not "india" in each_condition.get("sites_spread","").lower() and region_wise_estate and sites_spread_cond and any(map(lambda x:eval(str(float(x*100))+sites_spread_cond),region_wise_estate.values())):
                    count = count + 1
                if count > 5:
                    reco_icp_list.append(each_condition["Product"])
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
