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

    def run(self, gearmanjob, gearman_data):
        data_dict = json.loads(gearman_data.data)
        heatmap_data = data_dict.get("heatmap_data", {})
        reco_icp_list = []
        company_name = heatmap_data["customer_names"]
        company_status = re.findall(r"tier\s?(\d\/\d|\d)",heatmap_data["tier"].lower())
        if isinstance(company_status,list):
            company_status = company_status[0].strip()

        global_footprint = heatmap_data["global_footprint"]
        client_sites = heatmap_data["client_sites"]
        industry = heatmap_data["industry"]
        region = heatmap_data["hq_region"]
        region_wise_spread = self.calculate_site_spread(data_dict.get("region_wise_spread", {}),global_footprint)

        for each_condition in self.icp_condition_list:
            count = 0
            status_cond = re.findall(r"tier\s?(\d\/\d|\d)",each_condition.get("CompanyStatus","").lower())
            sites_spread_cond = re.findall(r"(\<\=\d{0,2}|\>\=\d{0,2})", each_condition.get("sites_spread","").lower())
            if status_cond and isinstance(status_cond,list):
                status_cond = status_cond[0].strip()
            if sites_spread_cond and isinstance(sites_spread_cond,list):
                sites_spread_cond = sites_spread_cond[0].strip()
            if int(global_footprint) > int(each_condition.get("global_footprint","")):
                count = count + 1
            if client_sites > each_condition.get("customer_sites",0):
                count = count + 1
            if industry in each_condition("industry",""):
                count = count + 1
            if region.lower() == each_condition["Region"].lower():
                count = count + 1
            if company_status  == status_cond:
                count = count + 1
            if "india" in each_condition.get("sites_spread","").lower() and eval(str(region_wise_spread["india"])+sites_spread_cond):
                count = count + 1
            import pdb; pdb.set_trace()

            if not "india" in each_condition.get("sites_spread","").lower() and any(map(lambda x:eval(str(x)+sites_spread_cond),region_wise_spread.values())):
                count = count + 1
            if count > 5:
                reco_icp_list.append(each_condition["Product"])
        return json.dumps(reco_icp_list)

    def calculate_site_spread(self, region_wise_spread, global_footprint):
        region_wise_estate = {}
        for region, sites in region_wise_spread.items():
            region_wise_estate[region] = float(sites)/ float(global_footprint)

        return region_wise_estate

if __name__ == '__main__':
    SelectICP().gm_worker.work()
