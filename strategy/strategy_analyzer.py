import re

class StretagyAnalyzer():
    
    def __init__(self):
        self.func_on_key ={
            "source_link" : self.str_list,
            "data" : self.dic_list
        }
    
    def parser(self,stored_data,crawled_data):
        is_diff = False
        for stored_dict in stored_data:
            source_name = stored_dict["source_name"]
            source_data = stored_dict["company_data"]
            if source_name in crawled_data and crawled_data[source_name]: 
                for stored_key , stored_value in source_data.items():
                    if stored_key in crawled_data[source_name] and stored_value and crawled_data[source_name][stored_key]:
                        crawled_data[source_name][stored_key],is_diff = self.func_on_key[stored_key](stored_value,crawled_data[source_name][stored_key],is_diff)
                    elif stored_value:
                        crawled_data[source_name][stored_value] = stored_value
                        is_diff = True
            
            elif source_data:
                crawled_data[source_name] = source_data
                is_diff = True
        return crawled_data,is_diff
    
    def str_list(self,stored_list,crawled_list,is_diff):
        return_value = []
        is_diff = True if (list(set(stored_list).difference(set(crawled_list)))) or (list(set(crawled_list).difference(set(stored_list)))) else is_diff
        return_value = (list(set(sum([stored_list,crawled_list],[]))))
        return return_value,is_diff
    
    def dic_list(self,stored_list,crawled_list,is_diff):
        is_diff = is_diff
        for each_stored in stored_list:
            
            if "text" in each_stored and each_stored["text"]:
                has_key = False
                for index,each_crawled in enumerate(crawled_list):
                    if "text" in each_crawled and re.sub(r"@#@upvote.*$", "", each_stored["text"]) == re.sub(r"@#@upvote.*$", "",each_crawled["text"]):
                        crler_text = crawled_list[index]["text"]
                        strd_text = each_stored["text"]
                        has_key = True
                        if "subtext" in each_stored and each_stored["subtext"] and "subtext" in each_crawled and each_crawled["subtext"]:
                            each_sub_stored = each_stored["subtext"]   #parallel to text
                            each_sub_crawler = each_crawled["subtext"]
                            ##data : subtext >>sub_heading and subtext
                            temp_diff = False
                            if "subtext" in each_sub_stored and each_sub_stored["subtext"] and "subtext" in each_sub_crawler and each_sub_crawler["subtext"]:
                                for each_sub_text_stored in each_sub_stored["subtext"]: #list data:subtext:subtext
                                    has_sub_key = False 
                                    for sub_index , each_sub_text_crawler in enumerate(each_sub_crawler["subtext"]):
                                        if "heading" in each_sub_text_stored and "heading" in each_sub_text_crawler and each_sub_text_crawler["heading"] == each_sub_text_stored["heading"]:
                                            has_sub_key = True
                                            crawled_list[index]["subtext"]["subtext"][sub_index]["subtext"],temp_diff = self.str_list(each_sub_text_stored["subtext"],each_sub_text_crawler["subtext"],temp_diff)
                                            crawled_list[index]["text"],is_diff = (crler_text,temp_diff) if temp_diff else (strd_text,is_diff)
                                    if not has_sub_key:
                                        is_diff = True
                                        temp_diff = True
                                        crawled_list[index]["subtext"]["subtext"].append(each_sub_text_stored)
                                        sub_heading = str(each_sub_text_stored["heading"])
                                        crawled_list[index]["subtext"]["sub_heading"] = each_sub_crawler["sub_heading"]+" and "+ sub_heading if "sub_heading" in each_sub_crawler and each_sub_crawler["sub_heading"] else sub_heading
                            elif "subtext" in each_sub_stored and each_sub_stored["subtext"]:
                                is_diff = True
                                crawled_list[index] = each_stored
                            break
                        elif "subtext" in each_sub_stored and each_sub_stored["subtext"]:
                            is_diff = True
                            crawled_list[index] = each_stored
                        # break
                    
                    # elif "subtext" in each_stored and each_stored["subtext"]:
                    #     each_crawled.append(each_stored)
                
                if not has_key:
                    is_diff = True
                    crawled_list.append(each_stored)
        return crawled_list,is_diff
                                    
if __name__ == '__main__':
    
    db_data =[ {
        "source_name" : "sec",
        "collection_name" : "tata_strategy_collection",
        "company_id" : "YWNjZW50dXJlIHBsY19faXJlbGFuZA==",
        "company_name" : "accenture plc",
        "company_data" : {
            "source_link" : [ 
                "https://www.sec.gov/Archives/edgar/data/1467373/000146737316001080/acn831201610k.htm"
            ],
            "data" : [ 
                {
                    "text" : "Business@#@upvote:0@#@downvote:0@#@net_result:0@#@id:AAAAAAAAA",
                    "subtext" : {
                        "sub_heading" : "Banking & Capital Markets and Accenture Strategy",
                        "subtext" : [ 
                            {
                                "subtext" : [ 
                                    "industry group serves retail and commercial banks, mortgage lenders, payment providers, investment banks, wealth and asset management firms, broker/dealers, depositories, exchanges, clearing and settlement organizations, and other diversified financial enterprises.", 
                                    "This group represented approximately 72% of our Financial Services operating group's net revenues in fiscal 2016.", 
                                    "Our"
                                ],
                                "heading" : "Banking & Capital Markets"
                            }, 
                            {
                                "subtext" : [ 
                                    " helps clients achieve specific business outcomes and enhance shareholder value by defining and executing industryspecific strategies enabled by technology.", 
                                    "We bring together our strategy capabilities in business and technology to help senior management teams shape and execute their transformation objectives, focusing on issues related to digital disruption, competitive agility, global operating models and the future workforce.", 
                                    "We provide a range of strategy services focused on areas such as digital technologies; enterprise architecture and applications; CFO and enterprise value; IT; security; mergers and acquisitions; operations; advanced customer services; sustainability; and talent and organization."
                                ],
                                "heading" : "Accenture Strategy"
                            }
                        ]
                    }
                }, 
                {
                    "text" : "Business Continued@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886175395_1",
                    "subtext" : {
                        "sub_heading" : "Research And Innovation and Competition",
                        "subtext" : [ 
                            {
                                "subtext" : [ 
                                    ", which is a component of our overall investment in our business, have been major factors in our success, and we believe they will help us continue to grow in the future.", 
                                    "We use our investment in research and developmenton which we spent $643 million, $626 million and $640 million in fiscal 2016, 2015 and 2014, respectivelyto help create, commercialize and disseminate innovative business strategies and technology solutions.", 
                                    "We spend a significant portion of our research and development investment to develop marketready solutions for our clients.", 
                                    "Our research and innovation program is designed to generate early insights into how knowledge can be harnessed to create innovative business solutions for our clients and to develop business strategies with significant value."
                                ],
                                "heading" : "Research And Innovation"
                            }, 
                            {
                                "subtext" : [ 
                                    "We operate in a highly competitive and rapidly changing global marketplace and compete with a variety of organizations that offer services and solutions competitive with those we offer.", 
                                    "Our competitors include: large multinational providers, including the services arms of large global technology providers (hardware, equipment and software), that offer some or all of the services and solutions that we do; offshore service providers in lowercost locations, particularly in India, that offer services globally that are similar to the services and solutions we offer; accounting firms that provide consulting and other services and solutions in areas that compete with us; niche solution or service providers or local competitors that compete with us in a specific geographic market, industry segment or service area, including digital agencies and emerging startups and other companies that can scale rapidly to focus on certain markets and provide new or alternative products, services or delivery models; and inhouse departments of large corporations that use their own resources, rather than engage an outside firm for the types of services and solutions we provide.", 
                                    "We believe that the principal competitive factors in the industries in which we compete include: skills and capabilities of people; technical and industry expertise; innovative service and product offerings; ability to add business value and improve performance; reputation and client references; contractual terms, including competitive pricing; ability to deliver results reliably and on a timely basis; scope of services; service delivery approach; quality of services and solutions; availability of appropriate resources; and global reach and scale, including level of presence in key emerging markets."
                                ],
                                "heading" : "Competition"
                            }
                        ]
                    }
                }
            ]
        },
        "crawled_timestamp" : "1502886175395"
        }]
            
            
    crler_data = {
        "sec" : {
            "source_link" : [ 
                "https://www.sec.gov/Archives/edgar/data/1467373/000146737316001080/acn831201610k.htm"
            ],
            "data" : [ 
                
                {
                    "text" : "Business@#@upvote:0@#@downvote:0@#@net_result:0@#@id:BBBBBBB",
                    "subtext" : {
                        "sub_heading" : "Banking & Capital Markets and Accenture Strategy",
                        "subtext" : [ 
                            {
                                "subtext" : [ 
                                    "industry group serves retail and commercial banks, mortgage lenders, payment providers, investment banks, wealth and asset management firms, broker/dealers, depositories, exchanges, clearing and settlement organizations, and other diversified financial enterprises.", 
                                    "This group represented approximately 72% of our Financial Services operating group's net revenues in fiscal 2016.", 
                                    "Our"
                                ],
                                "heading" : "Banking & Capital Markets"
                            }, 
                            {
                                "subtext" : [ 
                                    " helps clients achieve specific business outcomes and enhance shareholder value by defining and executing industryspecific strategies enabled by technology.", 
                                    "We bring together our strategy capabilities in business and technology to help senior management teams shape and execute their transformation objectives, focusing on issues related to digital disruption, competitive agility, global operating models and the future workforce.", 
                                    "We provide a range of strategy services focused on areas such as digital technologies; enterprise architecture and applications; CFO and enterprise value; IT; security; mergers and acquisitions; operations; advanced customer services; sustainability; and talent and organization."
                                ],
                                "heading" : "Accenture Strategy"
                            }
                        ]
                    }
                }, 
                {
                    "text" : "Business Continued@#@upvote:0@#@downvote:0@#@net_result:0@#@id:2222222222",
                    "subtext" : {
                        "sub_heading" : "Research And Innovation and Competition",
                        "subtext" : [ 
                            {
                                "subtext" : [ 
                                    ", which is a component of our overall investment in our business, have been major factors in our success, and we believe they will help us continue to grow in the future.", 
                                    "We use our investment in research and developmenton which we spent $643 million, $626 million and $640 million in fiscal 2016, 2015 and 2014, respectivelyto help create, commercialize and disseminate innovative business strategies and technology solutions.", 
                                    "We spend a significant portion of our research and development investment to develop marketready solutions for our clients.", 
                                    "Our research and innovation program is designed to generate early insights into how knowledge can be harnessed to create innovative business solutions for our clients and to develop business strategies with significant value."
                                ],
                                "heading" : "Research And Innovation"
                            }, 
                            {
                                "subtext" : [ 
                                    "We operate in a highly competitive and rapidly changing global marketplace and compete with a variety of organizations that offer services and solutions competitive with those we offer.", 
                                    "Our competitors include: large multinational providers, including the services arms of large global technology providers (hardware, equipment and software), that offer some or all of the services and solutions that we do; offshore service providers in lowercost locations, particularly in India, that offer services globally that are similar to the services and solutions we offer; accounting firms that provide consulting and other services and solutions in areas that compete with us; niche solution or service providers or local competitors that compete with us in a specific geographic market, industry segment or service area, including digital agencies and emerging startups and other companies that can scale rapidly to focus on certain markets and provide new or alternative products, services or delivery models; and inhouse departments of large corporations that use their own resources, rather than engage an outside firm for the types of services and solutions we provide.", 
                                    "We believe that the principal competitive factors in the industries in which we compete include: skills and capabilities of people; technical and industry expertise; innovative service and product offerings; ability to add business value and improve performance; reputation and client references; contractual terms, including competitive pricing; ability to deliver results reliably and on a timely basis; scope of services; service delivery approach; quality of services and solutions; availability of appropriate resources; and global reach and scale, including level of presence in key emerging markets."
                                ],
                                "heading" : "Competition"
                            }
                        ]
                    }
                }
            ]
        }
         }
    
    
    print StretagyAnalyzer().parser(db_data,crler_data);
                
                
                
                
    
 