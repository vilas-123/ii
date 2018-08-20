
import re
import json

class IctAnalyzer():
    
    
    def __init__(self):
        self.debug = 0
    
    def isDiffIct(self,stored_key_list,target_key_list):
        diff = False
        
        if len(stored_key_list) == len(target_key_list):
            for target_dic in target_key_list:
                got_data = False
                for stored_dic in stored_key_list:
                    if isinstance(stored_dic, dict) and isinstance(target_dic, dict) and all( True if key in stored_dic and stored_dic[key] == target_dic[key] else False for key in target_dic):
                        got_data = True
                        break
                    if (isinstance(stored_dic, str) or isinstance(stored_dic, unicode))and (isinstance(target_dic, str) or isinstance(target_dic, unicode)) and stored_dic == target_dic:
                        got_data = True
                        break
                if not got_data:
                    diff = True
                    break
        else:
            diff = True
        if self.debug :print "--------------------", diff
        return diff
                
                
    def analyzer(self, stored_list, target_dict):
        no_compr  = True if not stored_list else False
        data_diff = True if not stored_list else False
        selected_dict = {}
        target_key_map = {}
        diff_keys  = []
        dict_blank = {}
        
        # new_target_dict = {}
        # for key,value in target_dict.iteritems():
        #     if isinstance(value, dict):
        #         new_target_dict.update(value)
        # target_dict = new_target_dict
        
        for key in target_dict.keys():
            if isinstance(target_dict[key],dict):
                for keys in target_dict[key]:
                    if keys.startswith("ict@#@"):
                        target_key_map[re.sub(r'^ict.*_',"",keys)] = keys
        
        for stored_dict in stored_list:
            source_name = stored_dict.get("source_name","")
            company_data = stored_dict.get("company_data",{})
            data_key = filter(lambda key : re.sub(r'^ict.*_',"",key) == source_name,company_data.keys())
            if data_key:
                data_key = data_key[0]
                source_stored_data = company_data[data_key]
                if source_name and source_name in target_key_map and source_name in target_dict and target_key_map[source_name] in target_dict[source_name]:
                    source_crawled_data = target_dict[source_name][target_key_map[source_name]]
                    diff_keys = (list(set(source_stored_data.keys()).difference(set(source_crawled_data.keys()))))
                    if diff_keys:
                        dict_blank[source_name] = diff_keys
                        data_diff = True
                        temp_is_diff = True
                        if self.debug :print "::::------>>>> 1"
                    else:
                        temp_is_diff = False
                        for key in source_crawled_data:
                            if key in source_stored_data:
                                
                                if isinstance(source_crawled_data[key],list) and self.isDiffIct(source_stored_data[key],source_crawled_data[key]):
                                    data_diff = True
                                    temp_is_diff = True
                                    if self.debug :print "::::------>>>> 2"
                                    break
                                
                                elif isinstance(source_crawled_data[key],dict) and (list(set(source_stored_data[key].keys()).difference(set(source_crawled_data[key].keys())))):
                                    data_diff =True
                                    temp_is_diff = True
                                    if self.debug :print "::::------>>>> 3"
                                    break
                                
                                elif isinstance(source_crawled_data[key],dict):
                                    for segment in source_crawled_data[key]:
                                        if segment not in source_stored_data[key]:
                                            data_diff = True
                                            temp_is_diff = True
                                            if self.debug :print "::::------>>>> 4"
                                            break
                                        elif ("subSegment" in source_crawled_data[key][segment] and "subSegment" in source_stored_data[key][segment]) and self.isDiffIct(source_stored_data[key][segment]["subSegment"],source_crawled_data[key][segment]["subSegment"]):
                                            data_diff = True
                                            temp_is_diff = True
                                            if self.debug :print "::::------>>>> 5"
                                            break
                            else :
                                data_diff = True
                                temp_is_diff = True
                                if self.debug :print "::::------>>>> 6"
                        if not temp_is_diff:
                            del target_dict[source_name][target_key_map[source_name]]
                            target_dict[source_name][data_key] = source_crawled_data
                elif source_stored_data:
                    if source_name not in target_dict: target_dict[source_name] = {}
                    target_dict[source_name][data_key] = source_stored_data
                    # dict_blank[source_name] = source_stored_data.keys()
                    data_diff = False
                    if self.debug :print "::::------>>>> 6",source_name
    
        if self.debug :print ":::::-----------is diff ------->>>>>", data_diff
        return target_dict,[data_diff],no_compr,dict_blank
                    
                    
if __name__ == '__main__':
    target_dict = {
    "kable1": {"ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:pavan_kable": {
        "byFunction": [
            {
                "y": "12.09", 
                "name": "Communications"
            }, 
            {
                "y": "18.41", 
                "name": "Data centre"
            }, 
            {
                "y": "13.67", 
                "name": "Applications"
            }, 
            {
                "y": "2,768.69", 
                "name": "Total ICT Expenditure"
            }, 
            {
                "y": "11.7", 
                "name": "Management"
            }, 
            {
                "y": "15.1", 
                "name": "Network"
            }, 
            {
                "y": "14.53", 
                "name": "End-user computing"
            }, 
            {
                "y": "14.51", 
                "name": "Service desk"
            }
        ], 
        "bySegment": {
            "Consulting": {
                "subSegment": [
                    {
                        "name": "Systems planning & design consulting", 
                        "value": "112.55"
                    }, 
                    {
                        "name": "Disaster recovery & business continuity planning", 
                        "value": "104.5"
                    }, 
                    {
                        "name": "Training, education, and other consulting", 
                        "value": "100.19"
                    }
                ], 
                "value": "317.24"
            }, 
            "Hardware": {
                "subSegment": [
                    {
                        "name": "Infrastructure as a service", 
                        "value": "45.48"
                    }, 
                    {
                        "name": "Security", 
                        "value": "73.97"
                    }, 
                    {
                        "name": "Peripherals", 
                        "value": "40.72"
                    }, 
                    {
                        "name": "Network & communications", 
                        "value": "79.66"
                    }, 
                    {
                        "name": "Desktops/laptops/thin clients", 
                        "value": "65.05"
                    }, 
                    {
                        "name": "Servers", 
                        "value": "65.23"
                    }, 
                    {
                        "name": "Mobile devices", 
                        "value": "54.46"
                    }, 
                    {
                        "name": "Storage", 
                        "value": "45.73"
                    }
                ], 
                "value": "470.31"
            }, 
            "IT services": {
                "subSegment": [
                    {
                        "name": "Desktop services & user support", 
                        "value": "65.85"
                    }, 
                    {
                        "name": "Storage services", 
                        "value": "62.38"
                    }, 
                    {
                        "name": "Systems integration", 
                        "value": "56.74"
                    }, 
                    {
                        "name": "Other", 
                        "value": "14.15"
                    }, 
                    {
                        "name": "Hosting & data centre services", 
                        "value": "73.64"
                    }, 
                    {
                        "name": "Application services", 
                        "value": "75.42"
                    }, 
                    {
                        "name": "Security & privacy services", 
                        "value": "76.74"
                    }
                ], 
                "value": "424.92"
            }, 
            "Other": {
                "subSegment": [], 
                "value": "208.33"
            }, 
            "Communications services": {
                "subSegment": [
                    {
                        "name": "Broadband", 
                        "value": "51.74"
                    }, 
                    {
                        "name": "Other", 
                        "value": "9.32"
                    }, 
                    {
                        "name": "Network services", 
                        "value": "63.22"
                    }, 
                    {
                        "name": "Mobile data", 
                        "value": "40.06"
                    }, 
                    {
                        "name": "Fixed voice", 
                        "value": "39.29"
                    }, 
                    {
                        "name": "Conferencing services", 
                        "value": "51.98"
                    }, 
                    {
                        "name": "SD-WAN", 
                        "value": "30.64"
                    }, 
                    {
                        "name": "Mobile voice", 
                        "value": "38.62"
                    }, 
                    {
                        "name": "Managed & hosted IP PBX", 
                        "value": "35.57"
                    }
                ], 
                "value": "360.44"
            }, 
            "Software": {
                "subSegment": [
                    {
                        "name": "Software infrastructure", 
                        "value": "73.24"
                    }, 
                    {
                        "name": "Other", 
                        "value": "30.47"
                    }, 
                    {
                        "name": "IT Management software", 
                        "value": "87.26"
                    }, 
                    {
                        "name": "Enterprise applications", 
                        "value": "90.21"
                    }, 
                    {
                        "name": "Information management", 
                        "value": "83.22"
                    }, 
                    {
                        "name": "Security", 
                        "value": "87.15"
                    }
                ], 
                "value": "451.56"
            }
        }, 
        "byChannel": [
            {
                "y": "13.37", 
                "name": "IT services providers/consulting firms"
            }, 
            {
                "y": "13.77", 
                "name": "Local resellers of technology products"
            }, 
            {
                "y": "13.97", 
                "name": "Telcos"
            }, 
            {
                "y": "19.36", 
                "name": "Internal development and maintenance"
            }, 
            {
                "y": "16.62", 
                "name": "Technology(product)vendors(direct)"
            }, 
            {
                "y": "12.97", 
                "name": "Systems integrators"
            }, 
            {
                "y": "9.93", 
                "name": "Specialist outsourcers"
            }, 
            {
                "y": "2,768.69", 
                "name": "Total ICT Expenditure"
            }
        ], 
        "source_link": [
            "http://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=oracle corporation&n=782"
        ]
    }
    }
}
     
     
    stored_list = [
    {
        "source_name": "kable", 
        "collection_name": "tata_ict_collection", 
        "company_id": "b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=", 
        "company_name": "oracle corporation", 
        "company_data": {
            "ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1505221740219_kable": {
                "byFunction": [
                    {
                        "y": "12.09", 
                        "name": "Communications"
                    }, 
                    {
                        "y": "18.41", 
                        "name": "Data centre"
                    }, 
                    {
                        "y": "13.67", 
                        "name": "Applications"
                    }, 
                    {
                        "y": "2,768.69", 
                        "name": "Total ICT Expenditure"
                    }, 
                    {
                        "y": "11.7", 
                        "name": "Management"
                    }, 
                    {
                        "y": "15.1", 
                        "name": "Network"
                    }, 
                    {
                        "y": "14.53", 
                        "name": "End-user computing"
                    }, 
                    {
                        "y": "14.51", 
                        "name": "Service desk"
                    }
                ], 
                "bySegment": {
                    "Consulting": {
                        "subSegment": [
                            {
                                "name": "Systems planning & design consulting", 
                                "value": "112.55"
                            }, 
                            {
                                "name": "Disaster recovery & business continuity planning", 
                                "value": "104.5"
                            }, 
                            {
                                "name": "Training, education, and other consulting", 
                                "value": "100.19"
                            }
                        ], 
                        "value": "317.24"
                    }, 
                    "Hardware": {
                        "subSegment": [
                            {
                                "name": "Infrastructure as a service", 
                                "value": "45.48"
                            }, 
                            {
                                "name": "Security", 
                                "value": "73.97"
                            }, 
                            {
                                "name": "Peripherals", 
                                "value": "40.72"
                            }, 
                            {
                                "name": "Network & communications", 
                                "value": "79.66"
                            }, 
                            {
                                "name": "Desktops/laptops/thin clients", 
                                "value": "65.05"
                            }, 
                            {
                                "name": "Servers", 
                                "value": "65.23"
                            }, 
                            {
                                "name": "Mobile devices", 
                                "value": "54.46"
                            }, 
                            {
                                "name": "Storage", 
                                "value": "45.73"
                            }
                        ], 
                        "value": "470.31"
                    }, 
                    "IT services": {
                        "subSegment": [
                            {
                                "name": "Desktop services & user support", 
                                "value": "65.85"
                            }, 
                            {
                                "name": "Storage services", 
                                "value": "62.38"
                            }, 
                            {
                                "name": "Systems integration", 
                                "value": "56.74"
                            }, 
                            {
                                "name": "Other", 
                                "value": "14.15"
                            }, 
                            {
                                "name": "Hosting & data centre services", 
                                "value": "73.64"
                            }, 
                            {
                                "name": "Application services", 
                                "value": "75.42"
                            }, 
                            {
                                "name": "Security & privacy services", 
                                "value": "76.74"
                            }
                        ], 
                        "value": "424.92"
                    }, 
                    "Other": {
                        "subSegment": [], 
                        "value": "208.33"
                    }, 
                    "Communications services": {
                        "subSegment": [
                            {
                                "name": "Broadband", 
                                "value": "51.74"
                            }, 
                            {
                                "name": "Other", 
                                "value": "9.32"
                            }, 
                            {
                                "name": "Network services", 
                                "value": "63.22"
                            }, 
                            {
                                "name": "Mobile data", 
                                "value": "40.06"
                            }, 
                            {
                                "name": "Fixed voice", 
                                "value": "39.29"
                            }, 
                            {
                                "name": "Conferencing services", 
                                "value": "51.98"
                            }, 
                            {
                                "name": "SD-WAN", 
                                "value": "30.64"
                            }, 
                            {
                                "name": "Mobile voice", 
                                "value": "38.62"
                            }, 
                            {
                                "name": "Managed & hosted IP PBX", 
                                "value": "35.57"
                            }
                        ], 
                        "value": "360.44"
                    }, 
                    "Software": {
                        "subSegment": [
                            {
                                "name": "Software infrastructure", 
                                "value": "73.24"
                            }, 
                            {
                                "name": "Other", 
                                "value": "30.47"
                            }, 
                            {
                                "name": "IT Management software", 
                                "value": "87.26"
                            }, 
                            {
                                "name": "Enterprise applications", 
                                "value": "90.21"
                            }, 
                            {
                                "name": "Information management", 
                                "value": "83.22"
                            }, 
                            {
                                "name": "Security", 
                                "value": "87.15"
                            }
                        ], 
                        "value": "451.56"
                    }
                }, 
                "byChannel": [
                    {
                        "y": "13.37", 
                        "name": "IT services providers/consulting firms"
                    }, 
                    {
                        "y": "13.77", 
                        "name": "Local resellers of technology products"
                    }, 
                    {
                        "y": "13.97", 
                        "name": "Telcos"
                    }, 
                    {
                        "y": "19.36", 
                        "name": "Internal development and maintenance"
                    }, 
                    {
                        "y": "16.62", 
                        "name": "Technology(product)vendors(direct)"
                    }, 
                    {
                        "y": "12.97", 
                        "name": "Systems integrators"
                    }, 
                    {
                        "y": "9.93", 
                        "name": "Specialist outsourcers"
                    }, 
                    {
                        "y": "2,768.69", 
                        "name": "Total ICT Expenditure"
                    }
                ], 
                "source_link": [
                    "http://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=oracle corporation&n=782"
                ]
            }
        }, 
        "crawled_timestamp": "1505221740219"
    }
]

    print IctAnalyzer().analyzer(stored_list,target_dict)       
        
        










































