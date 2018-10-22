import time
import traceback
def retreiveCrawlStatus( record, source, tab_name):
    # print "source>>", source
    crawl_threshold = {
        "swot" : {"kable": 2592000,"annual_report_swot":2592000, "mbaskool": 2592000},
        "geographic" : {"kable": 2592000, "ask": 2592000, "excel": 2592000, "craft": 2592000},
        "strategy" : {"sec" : 2592000,"investor_release":5260000,"annual_report_strategy":2592000},
        "overview" : { "kable": 2592000, "bloomberg": 2592000, "wikipedia": 2592000, "iv": 2592000, "ask_search": 2592000, "pivotal":86400, "zaubacorp": 2592000, "reuters": 2592000 , "economics_times":2592000,"sfdc":2592000},
        "recent_development" : {"kable": 86400, "bloomberg": 86400, "prnews": 86400, "agent3": 86400, "press_release" : 86400,"economics_times" : 86400,"capacity_media":86400,"telecoms":86400,"telecompaper":86400,"nojitter":86400,'money_control':86400,'hindu_news':86400},
        "ict" : {"kable": 2592000, "pivotal" : 2592000},
        "finance" : {"kable" : 15552000, "yahoo": 15552000, "craft": 15552000,"pivotal" : 15552000},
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
        if last_crawled_time:
            last_crawled_time = repr(float(str(last_crawled_time)))
            last_crawled_time = last_crawled_time.split(".")[0]

            if len(last_crawled_time)>10:
                last_crawled_time = last_crawled_time[:10]

            last_crawled_time = int(last_crawled_time)

            if tab_name not in [ "geographic_craft","geographic_ask","geographic_excel","geographic_kable","geographic_address_details"]:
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
