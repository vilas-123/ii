import traceback
import json
import time
import re
import base64
import itertools
from copy import deepcopy
from pymongo import MongoClient
from helper.cleaner import Cleaner

class SearchResultMerger(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        # with open("helper/renamed_cities.json","r") as rcf:
        #     renamed_cities = json.load(rcf)
        #     self.renamed_cities = dict(itertools.chain.from_iterable([i.items() for i in renamed_cities.values()]))
        with open("helper/domain_names.json") as f:
            domain_names = json.load(f)
            domain_names = dict(filter(lambda x: x[0] not in ["brand_top_level_domains"], domain_names.items()))
            self.domain_names = map(lambda x:re.escape(x),itertools.chain.from_iterable(domain_names.values()))
        if self.config["mongo_security_flag"]:
            self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_obj = MongoClient()
        self.suggestion_collection = self.mongo_obj["tata_company_data"]["tata_company_suggestion_collection"]
        self.cleaner_obj = Cleaner()
        self.organisation_types = ["corp","inc","llc","co","p.c.","p.a.","s.c.","ltd","chtd","lc","societa per azioni","s.p.a.","club",
                              "foundation","fund","group","institute","society","union","syndicate"]
        self.organisation_suffix = ["labs", "ventures","solutions","partners","holdings", "brothers",
                               "tech","technology","technologies","sol","solutions","soln","solns",
                               "techno", "foods","books","digital","electric","electricals","communications",
                               "logistics","companies","coms"
                               "company","works","unlimited", "dynamics","bros","incorporated","limited","corporation"]


    def companyurl(self, *args):
        c1 = args[0]
        c2 = args[1]
        company_url1 = c1["clean_company_url"]
        company_url2 = c2["clean_company_url"]
        returnvalue = False
        try:
            if company_url1 and company_url2:
                returnvalue = company_url1 == company_url2
        except AttributeError:
            print "ERROR IN COMPANY URL ATTRIBUTE ERROR SEARCH NOT FOUND"
        return returnvalue

    def citymatch(self, *args):
        c1 = args[0]
        c2 = args[1]
        city1 = c1["clean_city"].strip().lower()
        city2 = c2["clean_city"].strip().lower()
        if city1 and city2:
            return city1 == city2
        else:
            return True

    def countrymatch(self, *args):
        c1 = args[0]
        c2 = args[1]
        sc1 = c1["stripped_country"].strip().lower()
        sc2 = c2["stripped_country"].strip().lower()
        if sc1 and sc2:
            return sc1 == sc2
        else:
            return True

    def dunsmatch(self, *args):
        c1 = args[0]
        c2 = args[1]
        duns1 = c1.get("duns",0)
        duns2 = c2.get("duns",0)
        if duns1 and duns2:
            return duns1 == duns2
        else:
            return True

    def pidmatch(self, *args):
        c1 = args[0]
        c2 = args[1]
        pid1 = c1.get("pid",0)
        pid2 = c2.get("pid",0)
        if pid1 and pid2:
            return pid1 == pid2
        else:
            return True

    def sitelinkmatch(self, *args):
        c1 = args[0]
        c2 = args[1]
        links1 = c1.get("site_link",{})
        links2 = c2.get("site_link",{})
        common_keys = set(links1.keys()).intersection(links2.keys()) - set(["pivotal"])
        if common_keys:
            return any(map(lambda x: links1[x].strip().lower() == links1[x].strip().lower(),common_keys))
        else:
            return True

    def boolComparator(self, *args):
        bool_result = False
        try:
            c1 = args[0]
            c2 = args[1]
            source = args[2]
            bool_result = False
            # if False:
            if c1.get("stripped_country","") and c1["stripped_country"] != "IN" and source == "zauba":
                pass
            elif source not in c1["site_link"].keys():
                if self.countrymatch(c1,c2) and (self.companyurl(c1,c2) or self.nameMatch(c1,c2) != "not_matched"):
                    bool_result = True

                # name_match_flag = self.nameMatch(c1,c2)
                # if name_match_flag == "company_name_match" and self.countrymatch(c1,c2):
                #     bool_result = True
                # else:
                #     website = self.companyurl(c1,c2)
                #     if website:
                #         if name_match_flag == "stripped_name_match":
                #             params = dict(
                #                     country = self.countrymatch(c1,c2),
                #                     city = self.citymatch(c1,c2),
                #                     # duns = self.dunsmatch(c1,c2),
                #                     # pid = self.pidmatch(c1,c2)
                #                     )
                #             bool_result = all(params.values())
                #     else:
                #         bool_result = bool(website)
        except Exception as e:
            print "Error in boolComparator:\n", traceback.format_exc(),e
        return bool_result

    def nameMatch(self, *args):
        name_match_flag = "not_matched"
        c1 = args[0]
        c2 = args[1]
        company1 = c1["clean_company_name"].strip().lower()
        company2 = c2["clean_company_name"].strip().lower()
        stripped_1 = c1["stripped_name"]
        stripped_2 = c2["stripped_name"]
        if company1 == company2:
            name_match_flag = "company_name_match"
        elif stripped_1 == stripped_2:
            name_match_flag = "stripped_name_match"
        # else:
        #     set_company1 = set(company1.split())
        #     set_company2 = set(company2.split())
        #     new_set = set_company1.union(set_company2) - set_company1.intersection(set_company2)
        #     choice_set = []
        #     for each in new_set:
        #         if not (each in self.organisation_suffix or each in self.organisation_types):
        #             choice_set.append(each)
        #     name_match_flag = "not_matched" if choice_set else "stripped_name_match"
        return name_match_flag

    def getCleanedData(self,all_source_data):
        a = time.time()
        for source, search_results in all_source_data.items():
            for each_dict in search_results:
                # city = re.sub(r'\s+',' ',re.sub(r'\(.+?\)',' ',each_dict["city"]))
                # each_dict["clean_city"] = self.renamed_cities[city] if city in self.renamed_cities else city
                each_dict["clean_company_name"] = self.cleaner_obj.synonymsMatch(each_dict["company_name"])
                comp_url = each_dict["company_url"]
                comp_url = re.sub(r'website incorrect/web not found','',comp_url,flags=re.I).strip()
                regexpattern = re.compile("(?:https?\:\/\/)?(?:www\.)?(.+)")
                searchobj = re.search(regexpattern,comp_url)
                cleaned_comp_url = searchobj.group(1) if searchobj else comp_url
                cleaned_comp_url = re.sub(r'('+'|'.join(self.domain_names)+r')$','',cleaned_comp_url).strip()
                each_dict["clean_company_url"] = cleaned_comp_url.lower().strip()
                if not each_dict["stripped_name"]: each_dict["stripped_name"] = each_dict["company_name"].strip().lower()
        print "clean time: ", time.time() - a
        return all_source_data

    def getBaseSource(self,all_source_data):
        base_source = "kable"
        if not all_source_data.get("kable",[]):
            rest_keys = all_source_data.keys()
            res_num_dict = {key:len(val) for key, val in all_source_data.items() if key in rest_keys}
            base_source = sorted(res_num_dict, key=len)[0]
        return base_source

    def getMergedDict(self,firstcomp,secondcomp):
        site_link = dict(filter(lambda x: x[1], secondcomp.get("site_link",{}).items()))
        social_media_links = dict(filter(lambda x:x[1],secondcomp.get("social_media_links",{}).items()))
        if site_link: firstcomp["site_link"].update(site_link)
        if social_media_links: firstcomp["social_media_links"].update(social_media_links)
        ticker_name = secondcomp.get("ticker","")
        if ticker_name:
            pervious_tickers_list = [i.lower().strip() for i in firstcomp.get("ticker","").split(",")]
            current_ticker_list = [i.lower().strip() for i in ticker_name.split(",")]
            pervious_tickers_list.extend(current_ticker_list)
            firstcomp["ticker"] = ", ".join(list(set(filter(None,pervious_tickers_list))))
        dunsid = secondcomp.get("duns",0)
        pid = secondcomp.get("pid","")
        result_page = secondcomp.get("result_page",0)
        PageNumber = secondcomp.get("PageNumber",0)
        if dunsid: firstcomp["duns"] = dunsid
        if pid: firstcomp["pid"] = pid
        if result_page: firstcomp["result_page"] = result_page
        if PageNumber: firstcomp["PageNumber"] = PageNumber
        empty_fields = [key for key, value in firstcomp.items() if not value]
        for field_name in empty_fields:
            if secondcomp.get(field_name):
                firstcomp[field_name] = secondcomp[field_name]
        return firstcomp

    def getSortedBaseResults(self, all_results, base_source, sfdc_name):
        search_results = all_results[base_source]
        priority_companies = []
        other_companies = []
        existing_ids = self.suggestion_collection.distinct("suggestion_comp_id")
        for comp_dict in search_results:
            comp_dict.setdefault("merged_entities",[]).append({"crawler_name":base_source,"company_name":comp_dict["company_name"],"account_name": sfdc_name})
            generate_id_string = str(comp_dict["company_name"] + "_" + comp_dict["city"] + "_" + comp_dict["country"]).strip().lower()
            base64id = base64.b64encode(generate_id_string)
            if base64id in existing_ids:
                priority_companies.append(comp_dict)
            else:
                other_companies.append(comp_dict)
        return priority_companies + other_companies

    def mergeAllSources(self,all_source_data, sfdc_name):
        sfdc_name = sfdc_name.strip().lower()
        from pprint import pprint
        pprint(dict(map(lambda x:(x[0],len(x[1])),all_source_data.iteritems())))
        all_source_data = self.getCleanedData(all_source_data)
        base_source = self.getBaseSource(all_source_data)
        remaining_sources = deepcopy(self.config["search_list_sources"])
        remaining_sources.remove(base_source)
        merged_search_results = self.getSortedBaseResults(all_source_data, base_source, sfdc_name)
        for each_source in remaining_sources:
            for searched_dct in all_source_data[each_source]:
                merged_info = {"crawler_name":each_source,"company_name":searched_dct["company_name"],"account_name": sfdc_name}
                # update_flag = False
                for base_comp_dct in merged_search_results:
                    # if each_source == "pivotal" and base_comp_dct["company_name"].lower() == "tata consultancy services ltd":
                    #     import pdb; pdb.set_trace()
                    if self.boolComparator(base_comp_dct,searched_dct, each_source):
                        # update_flag = True
                        # if each_source == "pivotal" and base_comp_dct["company_name"].lower() == "tata consultancy services ltd":
                        #     import pdb; pdb.set_trace()
                        base_comp_dct = self.getMergedDict(base_comp_dct,searched_dct)
                        base_comp_dct.setdefault("merged_entities",[]).append(merged_info)
                        break
                # if not update_flag:
                else:
                    if searched_dct not in merged_search_results:
                        searched_dct.setdefault("merged_entities",[]).append(merged_info)
                        merged_search_results.append(searched_dct)
                # else:
                #     break
        only_mbaskool = filter(lambda x:len(x["site_link"])==1 and "mbaskool" in x["site_link"],merged_search_results)
        pivotal_merge = filter(lambda x:x.get("duns","") and len(x["site_link"])>1,merged_search_results)
        only_pivotal = filter(lambda x:x.get("duns","") and len(x["site_link"])==1,merged_search_results)
        to_remove_pivotal = filter(lambda single_dict:any(map(lambda merged_dict: self.countrymatch(merged_dict,single_dict) and self.nameMatch(merged_dict,single_dict)!="not_matched",pivotal_merge)),only_pivotal)
        merged_search_results = filter(lambda x:x not in list(to_remove_pivotal+only_mbaskool) and x["site_link"],merged_search_results)
        for each in merged_search_results:
            # del each["clean_city"]
            del each["clean_company_url"]
            del each["clean_company_name"]
        return merged_search_results

if __name__ == '__main__':
    obj = SearchResultMerger()
