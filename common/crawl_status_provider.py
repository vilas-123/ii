import time
import traceback
def retreiveCrawlStatus( record, source, tab_name):
    # print "source>>", source
    crawl_threshold = {
        "swot" : {"kable": 2592000,"annual_report_swot":2592000, "mbaskool": 2592000},
        "geographic" : {"kable": 2592000, "ask": 10368000, "excel": 10368000, "craft": 10368000},
        "strategy" : {"sec" : 2592000,"investor_release":5260000,"annual_report_strategy":2592000},
        "overview" : { "kable": 2592000, "bloomberg": 2592000, "wikipedia": 2592000, "iv": 2592000, "ask_search": 2592000, "pivotal":86400, "zaubacorp": 2592000, "reuters": 2592000 , "economics_times":2592000},
        "recent_development" : {"kable": 604800, "bloomberg": 604800, "prnews": 604800, "agent3": 604800, "press_release" : 604800,"economics_times" : 604800,"capacity_media":604800,"telecoms":604800,"telecompaper":604800,"nojitter":604800,'money_control':604800,'hindu_news':604800},
        "ict" : {"kable": 2592000, "pivotal" : 2592000},
        # "finance" : {"kable" : 5260000, "yahoo": 5260000, "pivotal": 5260000 },
        "finance" : {"kable" : 5260000, "yahoo": 5260000, "craft": 5260000},
        "people" : {"discover" : 1296000, "kable" : 1296000, "insideview" : 1296000, "zaubacorp" : 1296000, "bloomberg" : 1296000, "agent3" : 1296000 , "economics_times":1296000, "official_website": 1296000},
        "vendor" : {"pivotal" : 2592000},
        "research" : {"moneycontrol_products" : 5260000,  "moneycontrol_finance" : 5260000,
                     "moneycontrol_shareholdings" : 5260000,  "moneycontrol_plantlocations" : 5260000,
                     "smc_products" : 5260000, "smc_shareholdings" : 5260000, "smc_finance": 5260000,
                     "annualreport_expansion" : 5260000, "annualreport_shareholdings" : 5260000,
                          "annualreport_finance" : 5260000, "annualreport_technology" : 5260000, "annualreport_plantlocations" : 5260000,
                          "financetabs_data": 5260000,
                     "yahoo_finance_data":5260000, "kable_finance_data":5260000, "nasdaq_finance_data":5260000, "finance_ar_finance_data":5260000
                          }
    }
    crawl_status = False
    data = record.get("company_data", {})
    last_crawled_time = record.get("crawled_timestamp", "")
    current_time = int(time.time())

    try:
        # import pdb;pdb.set_trace()
        if last_crawled_time:
            last_crawled_time = repr(float(str(last_crawled_time)))
            last_crawled_time = last_crawled_time.split(".")[0]

            if len(last_crawled_time)>10:
                last_crawled_time = last_crawled_time[:10]

            last_crawled_time = int(last_crawled_time)
            
            if tab_name != "geographic_craft":
                if current_time-last_crawled_time >= crawl_threshold[tab_name][source]:
                    crawl_status = True
        else:
            crawl_status = True
    except Exception as e:
        print "Exception in Crawl status", traceback.format_exc(), e
        crawl_status = True
    return crawl_status






def cleanData(data_dict, unique_id):
    for remove_k in ["fresh_data_keys", "crawl_status"]:
        for dkeys in data_dict[unique_id].keys():
            if remove_k in dkeys:
                del data_dict[unique_id][dkeys]
    return data_dict
