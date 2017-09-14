import re
class SwotAnalyzer():
    
    def __init__(self):
        pass    
    
    def dic_analyzer(self,swot_stored_dic,swot_target_dic,is_diff):
        is_diff_data = is_diff
        for swot_stored_key in swot_stored_dic:
            temp_ss_key = re.sub(r"@#@upvote.*$", "", swot_stored_key)
            got_data = False
            for swot_target_key in swot_target_dic:
                temp_st_key = re.sub(r"@#@upvote.*$", "", swot_target_key)
                if temp_st_key == temp_ss_key:
                    got_data = True
                    if (len(swot_target_dic[swot_target_key]) != len(swot_stored_dic[swot_stored_key])):
                        is_diff_data = True
                    else:
                        del swot_target_dic[swot_target_key]
                        swot_target_dic[swot_stored_key] = swot_stored_dic[swot_stored_key]
                    break
            if not got_data:
                swot_target_dic[swot_stored_key] = swot_stored_dic[swot_stored_key]

        return is_diff_data,swot_target_dic
                
    
    def analyzer(self,stored_list,target_dict):
        print ">>>----------In Swot Analyser ----->"
        is_diff = True if not stored_list else False
        for stored_dic in stored_list:
            stored_data = stored_dic["company_data"]
            source_name = stored_dic.get("source_name", "")
            if source_name and source_name in target_dict:
                target_data = target_dict[source_name]
                for source_data_key in stored_data:
                    temp_skey = re.sub(r"@#@upvote.*$", "", source_data_key)
                    got_data = False
                    for target_data_key in target_data:
                        temp_tkey = re.sub(r"@#@upvote.*$", "", target_data_key)
                        if temp_tkey == temp_skey:
                            got_data = True
                            source_key_value = stored_data[source_data_key]
                            target_key_value = target_data[target_data_key]
                            if isinstance(source_key_value,str) and isinstance(target_key_value,str) :
                                
                                if (source_key_value != target_key_value):
                                    is_diff = True
                                elif (source_key_value == target_key_value):
                                    del target_dict[source_name][target_data_key]
                                    target_dict[source_name][source_data_key] = target_key_value
                            elif isinstance(source_key_value,list) and isinstance(target_key_value,list):
                                if ((list(set(source_key_value).difference(set(target_key_value)))) or (list(set(source_key_value).difference(set(target_key_value))))):
                                    target_dict[source_name][target_data_key].extend((list(set(source_key_value).difference(set(target_key_value)))))
                                    is_diff = True
                                else:
                                    del target_dict[source_name][target_data_key]
                                    target_dict[source_name][source_data_key] = target_key_value
                            elif isinstance(source_key_value,dict) and isinstance(target_key_value,dict):
                                is_diff, target_dict[source_name][target_data_key] = self.dic_analyzer(source_key_value,target_key_value,is_diff)
                            break
                                
                            
                    if not got_data:
                        target_data[source_data_key] = stored_data[source_data_key]
                        is_diff = True
            elif source_stored_data and source_name:
                target_dict[source_name] = source_stored_data
                is_diff = True
        print "Swot Data Changed : ", is_diff
        return target_dict,[is_diff]
        
        
if __name__ == '__main__':
    print "-------------------------"

    db = [{
    "source_name" : "kable",
    "collection_name" : "tata_swot_collection",
    "company_id" : "dGhlIHdhbHQgZGlzbmV5IGNvbXBhbnlfYnVyYmFua191bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=",
    "company_name" : "the walt disney company",
    "company_data" : {
        "source_link" : [ 
            "http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=the walt disney company&n=117161"
        ],
        "summary@#@upvote:0@#@downvote:0@#@net_resul33333" : "The Walt Disney Company (Walt Disney) is a diversified international family entertainment and media company. Diverse business operations, core operations: media networks and strong operating performance are its key strengths, even as increased trade receivables and limited solvency position remain areas of concern. Vulnerability of intellectual property, competitive pressures, foreign currency fluctuations and stringent regulatory environment may affect the company's operations in future. However, growing entertainment and media industry in the US, agreements and new launches, strategic business expansions and acquisitions could present ample growth opportunities to the company.",
        "swot" : {
            "opportunities_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_2WWWWWWWWWW" : [ 
                {
                    "Description" : "BAMTech will provide and support Walt Disney's streaming video and other digital products from Disney ABC Television Group and ESPN.",
                    "Sequence" : "1",
                    "Type" : "Opportunities",
                    "Id" : "336517",
                    "Title" : "Acquisitions"
                }, 
                {
                    "Description" : "In March 2016, the Walt Disney Company along with DLF Brands announced plans to open stores in India.",
                    "Sequence" : "2",
                    "Type" : "Opportunities",
                    "Id" : "103771",
                    "Title" : "Business Initiatives"
                }, 
                {
                    "Description" : "In January 2016, the company also announced the opening of the Shanghai Disney Resort, Disney's newest world-class destination.",
                    "Sequence" : "2",
                    "Type" : "Opportunities",
                    "Id" : "119636",
                    "Title" : "New Launches"
                }
            ],
            "weaknesses@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_4" : [ 
                {
                    "Title" : "Increased Credit Risk",
                    "Id" : "244677",
                    "Type" : "Weaknesses",
                    "Description" : "Walt Disney's increasing accounts receivable affect its competitiveness and profitability. The company's accounts receivable increased 11.4% to US$8.3 billion in 2016, from US$7.4 billion in 2015, indicating an increase in credit sales. As a part of its operational process, the company entered into several factoring agreements with trade debtors for trade settlements. Such increasing accounts receivable reflect inefficient credit management by the company. In the backdrop of reviving economy, the probability of defaults by any of creditors increased, impacting the company's overall financial position.",
                    "Sequence" : "3"
                }, 
                {
                    "Title" : "Substantial Debt",
                    "Id" : "99146",
                    "Type" : "Weaknesses",
                    "Description" : "The company's substantial debt may impact its ability to borrow and repay money. At the end of FY2016, the company recorded a 16.4% increase in debt to US$20.2 billion, compared with US$17.3 billion during the previous year.",
                    "Sequence" : "3"
                }
            ],
            "strengths@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_8" : [ 
                {
                    "Title" : "Diversified Entertainment Provider",
                    "Id" : "73344",
                    "Type" : "Strengths",
                    "Description" : "Walt Disney is one of the leading entertainment conglomerates in the world. It is a diversified entertainment company with operations in various countries across the world. It offers a wide range of services and products through its various segments namely, Media Networks, Parks and Resorts, Studio Entertainment, Consumer Products and Interactive. Its Media Networks segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations. Its cable networks include ESPN, the Disney Channels and ABC Family (Freedom) and Hungama and UTV/Bindass networks in India. Its broadcasting business includes a domestic broadcast network, television production and distribution operations, and eight owned domestic television stations.  Under its Parks and Resorts segment the company operates the Walt Disney World Resort in Florida; the Disneyland Resort in California; Aulani, a Disney Resort & Spa in Hawaii; the Disney Vacation Club; the Disney Cruise Line; and Adventures by Disney. The company also holds 81% stake in Disneyland Paris, 47% in Hong Kong Disneyland Resort and 43% in Shanghai Disney Resort. Under its The Studio Entertainment segment, the company produces and acquires live-action and animated motion pictures, direct-to-video content, musical recordings and live stage plays. The company distributes films under the banners, Walt Disney Pictures, Pixar, Marvel, Lucasfilm and Touchstone and in India it distributes under the UTV banner. Under its Consumer Products segment, the company designs, develops, publishes, promotes and sells a wide variety of products through its merchandise licensing, publishing and retail businesses. Strengthening its leadership position, The Walt Disney Company garnered the No. 2 ranking on Barron's annual ranking of the World's Most Respected Companies. In January 2016, Disney also received 15 nominations for the 88th Oscars.",
                    "Sequence" : "1"
                }, 
                {
                    "Title" : "Operating Performance ",
                    "Id" : "336516",
                    "Type" : "Strengths",
                    "Description" : "Walt Disney recorded a strong operating performance in FY2016 during which it recorded revenues of US$55.6 billion, with an annual growth of 6%, at a CAGR of 7.1% during FY2012 to FY2016. The increase was primarily a result of higher theatrical distribution revenues. The company's operating margin was 25.5% in FY2016, which was higher than competitors such as Marriott Vacations Worldwide Corporation (Marriott) and Liberty Interactive Corporation (Liberty), which reported respective operating margins of 8% and 9.9%. Its return on equity (ROE) was 21.7% during the review period, significantly higher than Marriott and Liberty, which reported respective ROEs of 14.6% and 9.7%. A strong operating performance helps enhance investor confidence and improve the company's growth prospects. In FY2016, the Studio Entertainment segment reported US$9.4 billion, which accounted for 17% of the company's total revenue and grew 28.2% year-on-year. This increase was due to growth from theatrical distribution, home entertainment and TV/SVOD distribution and other.",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "Core Operations: Media Networks ",
                    "Id" : "65797",
                    "Type" : "Strengths",
                    "Description" : "Although Walt Disney carries out operations through four business segments, namely, Media Networks; Parks and Resorts; Studio Entertainment and Consumer Products and Interactive Media, its Media Networks is its core segment contributed to about 42.6% of the company's total revenue in FY2016. Through this segment the company manages its operations in television, Internet and radio media. This segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations. Its cable networks group produces its own programs or acquires rights from third parties to air programs on its networks. The Cable networks derive the majority of their revenue from affiliate fees and ad sales. Some of its cable networks include ESPN, the Disney Channels and ABC Family (renamed Freedom). The company also operates Hungama and UTV/Bindass networks in India. The Disney Channels includes over 100 channels offered in 34 languages across 163 countries. Some of its major Disney brands include Disney Channel, Disney Junior, Disney XD, Disney Cinemagic, Disney Cinema and DLife. Disney Channels also operates Radio Disney. Freeform is a domestic cable network targets viewers in the age group of 14-34.",
                    "Sequence" : "2"
                }
            ],
            "weaknesses_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_1" : [ 
                {
                    "Description" : "Such increasing accounts receivable reflect inefficient credit management by the company.",
                    "Sequence" : "3",
                    "Type" : "Weaknesses",
                    "Id" : "244677",
                    "Title" : "Increased Credit Risk"
                }, 
                {
                    "Description" : "The company's substantial debt may impact its ability to borrow and repay money. At the end of FY2016, the company recorded a 16.4% increase in debt to US$20.2 billion, compared with US$17.3 billion during the previous year.",
                    "Sequence" : "3",
                    "Type" : "Weaknesses",
                    "Id" : "99146",
                    "Title" : "Substantial Debt"
                }
            ],
            "opportunities@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_6" : [ 
                {
                    "Title" : "Positive Outlook of Media and Entertainment Industry in the US",
                    "Id" : "104537",
                    "Type" : "Opportunities",
                    "Description" : "Walt Disney has the opportunity to generate high revenue due to the growing entertainment media. The company has a significant market presence in media and entertainment industry. It operates various divisions such as Media Networks; Parks; and Resorts; Studio Entertainment; Consumer Products; and Interactive Media. According to the International Trade Administration 2016 and the US Department of Commerce, the US media and entertainment (M&E) industry is the largest M&E market across the world and third largest global industry. The US M&E market is estimated to reach US$771 billion by 2019 in compared to US$632 billion in 2015. The US publishing sector is the largest in the world and three times as large as Germany's. By 2019, digital publishing will account for 45% all publishing industry in the US. ",
                    "Sequence" : "1"
                }, 
                {
                    "Title" : "Acquisitions",
                    "Id" : "336517",
                    "Type" : "Opportunities",
                    "Description" : "The company supports growth in its diversified portfolio through the acquisition and integration of firms as part of an inorganic growth strategy. In August 2016, the company acquired 33% interest BAMTech, LLC for US$1 billion to launch ESPN streaming service. The acquisition allows the company to expand its technology infrastructure to monitor its streaming capabilities at ESPN and across the company. BAMTech is a technology services and video streaming service provider with nearly 7.5 million total paid subscribers for its OTT products. BAMTech will provide and support Walt Disney's streaming video and other digital products from Disney ABC Television Group and ESPN.",
                    "Sequence" : "1"
                }, 
                {
                    "Title" : "Business Initiatives",
                    "Id" : "103771",
                    "Type" : "Opportunities",
                    "Description" : "Walt Disney is taking various strategic initiatives to drive its growth and expected to strengthen the company's operations and increase its returns.  In October 2016, the company opened a store in Middlesbrough, UK. In June 2016, the company opened its Shanghai Disney resort in Mainland China. In March 2016, the Walt Disney Company along with DLF Brands announced plans to open stores in India. In the same month, the company added two new cruise lines to increase its customer capacity to 2,500 additional floating guest rooms. ",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "New Launches",
                    "Id" : "119636",
                    "Type" : "Opportunities",
                    "Description" : "The company could capitalize on its new product launches to drive revenues. In March 2016, ESPN offered live and on-demand streaming in the US through ESPN Cricket Pass, a subscription streaming service accessible on computers, smartphones, tablets and connected devices through a dedicated website and app. In January 2016, ESPN.com launched a new sports vertical covering the world of competitive gaming. The new launch is a part of the company's efforts to capitalize on increasing requirements of the growing audience. In January 2016, the company also announced the opening of the Shanghai Disney Resort, Disney's newest world-class destination. The world-class resort, located in the Pudong District of Shanghai, is the first destination resort of Disney in mainland China.",
                    "Sequence" : "2"
                }
            ],
            "threats@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_7" : [ 
                {
                    "Title" : "Vulnerability of Intellectual Property ",
                    "Id" : "147098",
                    "Type" : "Threats",
                    "Description" : "Walt Disney's market position depends on its ability to obtain patents for its technologies and products. Its intellectual property assets include rights to the content of television programs, motion pictures, sound recordings, electronic games, character likenesses, theme park attractions, books and magazines; patents or patent applications for its innovations associated with its products and services; trademarks in names, logos and characters; and others. The company depends on various sources such as copyright, trademark, unfair competition, patent, trade secret and Internet/domain name statutes and laws and contract provisions to protect its intellectual property in the US and other countries. Concurrently, with advancing technology, it becomes highly difficult for the company to protect its intellectual property. The company's intellectual property in the US and worldwide could be challenged, invalidated, or infringed by competitors. Any failure of Walt Disney to protect its intellectual property rights could have an adverse effect over its business, operating results and financial condition.",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "Currency Fluctuations",
                    "Id" : "336523",
                    "Type" : "Threats",
                    "Description" : "Unfavorable changes in foreign currency exchange rates are likely to increase the company's expenses. The company is based in Europe, the Middle East and Africa; North America; South America; and Asia Pacific. Walt Disney recorded 23.4% of its total sales from international customers during FY2016. Currency fluctuations could incur additional costs to the company, or increase its capital expenditure. In addition, the company recorded US$156 million loss of foreign currency translation in FY2016. ",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "Competition",
                    "Id" : "123941",
                    "Type" : "Threats",
                    "Description" : "Walt Disney operates in a highly competitive environment characterized by technological changes and launching of new programs. The company faces competition in each of its business segments, especially for viewers with other television and cable networks, independent television stations and other media, such as DVDs, video games and the Internet. Increasing networks intensified competition for advertising revenue in both broadcasting and cable networks. Walt Disney's Media Networks segment primarily focuses on the acquisition of sports and other programming, which is highly competitive. The company's parks and resorts segment competes with other forms of entertainment, lodging, tourism and recreational activities. Walt Disney's parks and resorts face competition from Paramount Parks and smaller local US-based amusement parks. Walt Disney's Internet web sites and digital products compete with various other web sites and entertainment products in their respective categories. The company's business faces challenges from competitors such as Time Warner Inc., Liberty Interactive Corporation, CBS Corporation, Citadel Broadcasting Corporation, and News Corporation. In March 2017, Time Warner's Turner and Warner Bros partnered with Boomerang to launch standalone domestic premium video subscription service. In March 2017, CBS Corporation signed a multiyear agreement with Verizon Communications Inc. for the continued retransmission consent of CBS-owned television stations. The entertainment and media industry is subject to frequent changes due to rapidly changing customer preferences, which increases the competition in the industry. Failure to harness competitive advantages, and tackle the growing competition could affect the company's financial and operational performance.",
                    "Sequence" : "4"
                }, 
                {
                    "Title" : "Regulatory Environment",
                    "Id" : "144822",
                    "Type" : "Threats",
                    "Description" : "Walt Disney's entertainment networks and programs are subject to several regulations by authorities in the US and other countries. The company's television business in the US is regulated by several US federal laws and regulations administered by various federal agencies, including the FCC, pursuant to the Communications Act of 1934. FCC regulates the company's operations such as licensing of television and radio stations, television and radio station ownership limits, cable and satellite carriage of broadcast television stations, digital television, and cable and satellite carriage of programming. It also restricts the company's ability to own more than one television station in a particular market, depending on the size and nature of the market. Changes in the regulations could affect the company's business operations and impede its expansion activities.",
                    "Sequence" : "8"
                }
            ],
            "threats_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_5" : [ 
                {
                    "Description" : "The company depends on various sources such as copyright, trademark, unfair competition, patent, trade secret and Internet/domain name statutes and laws and contract provisions to protect its intellectual property in the US and other countries.",
                    "Sequence" : "2",
                    "Type" : "Threats",
                    "Id" : "147098",
                    "Title" : "Vulnerability of Intellectual Property "
                }, 
                {
                    "Description" : "In addition, the company recorded US$156 million loss of foreign currency translation in FY2016.",
                    "Sequence" : "2",
                    "Type" : "Threats",
                    "Id" : "336523",
                    "Title" : "Currency Fluctuations"
                }, 
                {
                    "Description" : "The company faces competition in each of its business segments, especially for viewers with other television and cable networks, independent television stations and other media, such as DVDs, video games and the Internet. Walt Disney's Media Networks segment primarily focuses on the acquisition of sports and other programming, which is highly competitive.",
                    "Sequence" : "4",
                    "Type" : "Threats",
                    "Id" : "123941",
                    "Title" : "Competition"
                }, 
                {
                    "Description" : "FCC regulates the company's operations such as licensing of television and radio stations, television and radio station ownership limits, cable and satellite carriage of broadcast television stations, digital television, and cable and satellite carriage of programming.",
                    "Sequence" : "8",
                    "Type" : "Threats",
                    "Id" : "144822",
                    "Title" : "Regulatory Environment"
                }
            ],
            "strengths_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_3" : [ 
                {
                    "Description" : "It offers a wide range of services and products through its various segments namely, Media Networks, Parks and Resorts, Studio Entertainment, Consumer Products and Interactive. Its Media Networks segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations.",
                    "Sequence" : "1",
                    "Type" : "Strengths",
                    "Id" : "73344",
                    "Title" : "Diversified Entertainment Provider"
                }, 
                {
                    "Description" : "Walt Disney recorded a strong operating performance in FY2016 during which it recorded revenues of US$55.6 billion, with an annual growth of 6%, at a CAGR of 7.1% during FY2012 to FY2016.",
                    "Sequence" : "2",
                    "Type" : "Strengths",
                    "Id" : "336516",
                    "Title" : "Operating Performance "
                }, 
                {
                    "Description" : "This segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations. Some of its cable networks include ESPN, the Disney Channels and ABC Family (renamed Freedom).",
                    "Sequence" : "2",
                    "Type" : "Strengths",
                    "Id" : "65797",
                    "Title" : "Core Operations: Media Networks "
                }
            ]
        }
    },
    "crawled_timestamp" : "1503132395401"
}]
    
    
    source = {
    "kable" :{
        "source_link" : [ 
            "http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=the walt disney company&n=117161"
        ],
        "summary@#@upvote:0@#@downvote:0@#@net_resul" : "The Walt Disney Company (Walt Disney) is a diversified international family entertainment and media company. Diverse business operations, core operations: media networks and strong operating performance are its key strengths, even as increased trade receivables and limited solvency position remain areas of concern. Vulnerability of intellectual property, competitive pressures, foreign currency fluctuations and stringent regulatory environment may affect the company's operations in future. However, growing entertainment and media industry in the US, agreements and new launches, strategic business expansions and acquisitions could present ample growth opportunities to the company.",
        "swot" : {
            "opportunities_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:BBBBBBBBBBBBBBB" : [ 
                {
                    "Description" : "BAMTech will provide and support Walt Disney's streaming video and other digital products from Disney ABC Television Group and ESPN.",
                    "Sequence" : "1",
                    "Type" : "Opportunities",
                    "Id" : "336517",
                    "Title" : "Acquisitions"
                },
                {
                    "Description" : "In March 2016, the Walt Disney Company along with DLF Brands announced plans to open stores in India.",
                    "Sequence" : "2",
                    "Type" : "Opportunities",
                    "Id" : "103771",
                    "Title" : "Business Initiatives"
                }, 
                {
                    "Description" : "In January 2016, the company also announced the opening of the Shanghai Disney Resort, Disney's newest world-class destination.",
                    "Sequence" : "2",
                    "Type" : "Opportunities",
                    "Id" : "119636",
                    "Title" : "New Launches"
                }
            ],
            "weaknesses@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_4" : [ 
                {
                    "Title" : "Increased Credit Risk",
                    "Id" : "244677",
                    "Type" : "Weaknesses",
                    "Description" : "Walt Disney's increasing accounts receivable affect its competitiveness and profitability. The company's accounts receivable increased 11.4% to US$8.3 billion in 2016, from US$7.4 billion in 2015, indicating an increase in credit sales. As a part of its operational process, the company entered into several factoring agreements with trade debtors for trade settlements. Such increasing accounts receivable reflect inefficient credit management by the company. In the backdrop of reviving economy, the probability of defaults by any of creditors increased, impacting the company's overall financial position.",
                    "Sequence" : "3"
                }, 
                {
                    "Title" : "Substantial Debt",
                    "Id" : "99146",
                    "Type" : "Weaknesses",
                    "Description" : "The company's substantial debt may impact its ability to borrow and repay money. At the end of FY2016, the company recorded a 16.4% increase in debt to US$20.2 billion, compared with US$17.3 billion during the previous year.",
                    "Sequence" : "3"
                }
            ],
            "strengths@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_8" : [ 
                {
                    "Title" : "Diversified Entertainment Provider",
                    "Id" : "73344",
                    "Type" : "Strengths",
                    "Description" : "Walt Disney is one of the leading entertainment conglomerates in the world. It is a diversified entertainment company with operations in various countries across the world. It offers a wide range of services and products through its various segments namely, Media Networks, Parks and Resorts, Studio Entertainment, Consumer Products and Interactive. Its Media Networks segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations. Its cable networks include ESPN, the Disney Channels and ABC Family (Freedom) and Hungama and UTV/Bindass networks in India. Its broadcasting business includes a domestic broadcast network, television production and distribution operations, and eight owned domestic television stations.  Under its Parks and Resorts segment the company operates the Walt Disney World Resort in Florida; the Disneyland Resort in California; Aulani, a Disney Resort & Spa in Hawaii; the Disney Vacation Club; the Disney Cruise Line; and Adventures by Disney. The company also holds 81% stake in Disneyland Paris, 47% in Hong Kong Disneyland Resort and 43% in Shanghai Disney Resort. Under its The Studio Entertainment segment, the company produces and acquires live-action and animated motion pictures, direct-to-video content, musical recordings and live stage plays. The company distributes films under the banners, Walt Disney Pictures, Pixar, Marvel, Lucasfilm and Touchstone and in India it distributes under the UTV banner. Under its Consumer Products segment, the company designs, develops, publishes, promotes and sells a wide variety of products through its merchandise licensing, publishing and retail businesses. Strengthening its leadership position, The Walt Disney Company garnered the No. 2 ranking on Barron's annual ranking of the World's Most Respected Companies. In January 2016, Disney also received 15 nominations for the 88th Oscars.",
                    "Sequence" : "1"
                }, 
                {
                    "Title" : "Operating Performance ",
                    "Id" : "336516",
                    "Type" : "Strengths",
                    "Description" : "Walt Disney recorded a strong operating performance in FY2016 during which it recorded revenues of US$55.6 billion, with an annual growth of 6%, at a CAGR of 7.1% during FY2012 to FY2016. The increase was primarily a result of higher theatrical distribution revenues. The company's operating margin was 25.5% in FY2016, which was higher than competitors such as Marriott Vacations Worldwide Corporation (Marriott) and Liberty Interactive Corporation (Liberty), which reported respective operating margins of 8% and 9.9%. Its return on equity (ROE) was 21.7% during the review period, significantly higher than Marriott and Liberty, which reported respective ROEs of 14.6% and 9.7%. A strong operating performance helps enhance investor confidence and improve the company's growth prospects. In FY2016, the Studio Entertainment segment reported US$9.4 billion, which accounted for 17% of the company's total revenue and grew 28.2% year-on-year. This increase was due to growth from theatrical distribution, home entertainment and TV/SVOD distribution and other.",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "Core Operations: Media Networks ",
                    "Id" : "65797",
                    "Type" : "Strengths",
                    "Description" : "Although Walt Disney carries out operations through four business segments, namely, Media Networks; Parks and Resorts; Studio Entertainment and Consumer Products and Interactive Media, its Media Networks is its core segment contributed to about 42.6% of the company's total revenue in FY2016. Through this segment the company manages its operations in television, Internet and radio media. This segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations. Its cable networks group produces its own programs or acquires rights from third parties to air programs on its networks. The Cable networks derive the majority of their revenue from affiliate fees and ad sales. Some of its cable networks include ESPN, the Disney Channels and ABC Family (renamed Freedom). The company also operates Hungama and UTV/Bindass networks in India. The Disney Channels includes over 100 channels offered in 34 languages across 163 countries. Some of its major Disney brands include Disney Channel, Disney Junior, Disney XD, Disney Cinemagic, Disney Cinema and DLife. Disney Channels also operates Radio Disney. Freeform is a domestic cable network targets viewers in the age group of 14-34.",
                    "Sequence" : "2"
                }
            ],
            "weaknesses_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_1" : [ 
                {
                    "Description" : "Such increasing accounts receivable reflect inefficient credit management by the company.",
                    "Sequence" : "3",
                    "Type" : "Weaknesses",
                    "Id" : "244677",
                    "Title" : "Increased Credit Risk"
                }, 
                {
                    "Description" : "The company's substantial debt may impact its ability to borrow and repay money. At the end of FY2016, the company recorded a 16.4% increase in debt to US$20.2 billion, compared with US$17.3 billion during the previous year.",
                    "Sequence" : "3",
                    "Type" : "Weaknesses",
                    "Id" : "99146",
                    "Title" : "Substantial Debt"
                }
            ],
            "opportunities@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_6" : [ 
                {
                    "Title" : "Positive Outlook of Media and Entertainment Industry in the US",
                    "Id" : "104537",
                    "Type" : "Opportunities",
                    "Description" : "Walt Disney has the opportunity to generate high revenue due to the growing entertainment media. The company has a significant market presence in media and entertainment industry. It operates various divisions such as Media Networks; Parks; and Resorts; Studio Entertainment; Consumer Products; and Interactive Media. According to the International Trade Administration 2016 and the US Department of Commerce, the US media and entertainment (M&E) industry is the largest M&E market across the world and third largest global industry. The US M&E market is estimated to reach US$771 billion by 2019 in compared to US$632 billion in 2015. The US publishing sector is the largest in the world and three times as large as Germany's. By 2019, digital publishing will account for 45% all publishing industry in the US. ",
                    "Sequence" : "1"
                }, 
                {
                    "Title" : "Acquisitions",
                    "Id" : "336517",
                    "Type" : "Opportunities",
                    "Description" : "The company supports growth in its diversified portfolio through the acquisition and integration of firms as part of an inorganic growth strategy. In August 2016, the company acquired 33% interest BAMTech, LLC for US$1 billion to launch ESPN streaming service. The acquisition allows the company to expand its technology infrastructure to monitor its streaming capabilities at ESPN and across the company. BAMTech is a technology services and video streaming service provider with nearly 7.5 million total paid subscribers for its OTT products. BAMTech will provide and support Walt Disney's streaming video and other digital products from Disney ABC Television Group and ESPN.",
                    "Sequence" : "1"
                }, 
                {
                    "Title" : "Business Initiatives",
                    "Id" : "103771",
                    "Type" : "Opportunities",
                    "Description" : "Walt Disney is taking various strategic initiatives to drive its growth and expected to strengthen the company's operations and increase its returns.  In October 2016, the company opened a store in Middlesbrough, UK. In June 2016, the company opened its Shanghai Disney resort in Mainland China. In March 2016, the Walt Disney Company along with DLF Brands announced plans to open stores in India. In the same month, the company added two new cruise lines to increase its customer capacity to 2,500 additional floating guest rooms. ",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "New Launches",
                    "Id" : "119636",
                    "Type" : "Opportunities",
                    "Description" : "The company could capitalize on its new product launches to drive revenues. In March 2016, ESPN offered live and on-demand streaming in the US through ESPN Cricket Pass, a subscription streaming service accessible on computers, smartphones, tablets and connected devices through a dedicated website and app. In January 2016, ESPN.com launched a new sports vertical covering the world of competitive gaming. The new launch is a part of the company's efforts to capitalize on increasing requirements of the growing audience. In January 2016, the company also announced the opening of the Shanghai Disney Resort, Disney's newest world-class destination. The world-class resort, located in the Pudong District of Shanghai, is the first destination resort of Disney in mainland China.",
                    "Sequence" : "2"
                }
            ],
            "threats@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_7" : [ 
                {
                    "Title" : "Vulnerability of Intellectual Property ",
                    "Id" : "147098",
                    "Type" : "Threats",
                    "Description" : "Walt Disney's market position depends on its ability to obtain patents for its technologies and products. Its intellectual property assets include rights to the content of television programs, motion pictures, sound recordings, electronic games, character likenesses, theme park attractions, books and magazines; patents or patent applications for its innovations associated with its products and services; trademarks in names, logos and characters; and others. The company depends on various sources such as copyright, trademark, unfair competition, patent, trade secret and Internet/domain name statutes and laws and contract provisions to protect its intellectual property in the US and other countries. Concurrently, with advancing technology, it becomes highly difficult for the company to protect its intellectual property. The company's intellectual property in the US and worldwide could be challenged, invalidated, or infringed by competitors. Any failure of Walt Disney to protect its intellectual property rights could have an adverse effect over its business, operating results and financial condition.",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "Currency Fluctuations",
                    "Id" : "336523",
                    "Type" : "Threats",
                    "Description" : "Unfavorable changes in foreign currency exchange rates are likely to increase the company's expenses. The company is based in Europe, the Middle East and Africa; North America; South America; and Asia Pacific. Walt Disney recorded 23.4% of its total sales from international customers during FY2016. Currency fluctuations could incur additional costs to the company, or increase its capital expenditure. In addition, the company recorded US$156 million loss of foreign currency translation in FY2016. ",
                    "Sequence" : "2"
                }, 
                {
                    "Title" : "Competition",
                    "Id" : "123941",
                    "Type" : "Threats",
                    "Description" : "Walt Disney operates in a highly competitive environment characterized by technological changes and launching of new programs. The company faces competition in each of its business segments, especially for viewers with other television and cable networks, independent television stations and other media, such as DVDs, video games and the Internet. Increasing networks intensified competition for advertising revenue in both broadcasting and cable networks. Walt Disney's Media Networks segment primarily focuses on the acquisition of sports and other programming, which is highly competitive. The company's parks and resorts segment competes with other forms of entertainment, lodging, tourism and recreational activities. Walt Disney's parks and resorts face competition from Paramount Parks and smaller local US-based amusement parks. Walt Disney's Internet web sites and digital products compete with various other web sites and entertainment products in their respective categories. The company's business faces challenges from competitors such as Time Warner Inc., Liberty Interactive Corporation, CBS Corporation, Citadel Broadcasting Corporation, and News Corporation. In March 2017, Time Warner's Turner and Warner Bros partnered with Boomerang to launch standalone domestic premium video subscription service. In March 2017, CBS Corporation signed a multiyear agreement with Verizon Communications Inc. for the continued retransmission consent of CBS-owned television stations. The entertainment and media industry is subject to frequent changes due to rapidly changing customer preferences, which increases the competition in the industry. Failure to harness competitive advantages, and tackle the growing competition could affect the company's financial and operational performance.",
                    "Sequence" : "4"
                }, 
                {
                    "Title" : "Regulatory Environment",
                    "Id" : "144822",
                    "Type" : "Threats",
                    "Description" : "Walt Disney's entertainment networks and programs are subject to several regulations by authorities in the US and other countries. The company's television business in the US is regulated by several US federal laws and regulations administered by various federal agencies, including the FCC, pursuant to the Communications Act of 1934. FCC regulates the company's operations such as licensing of television and radio stations, television and radio station ownership limits, cable and satellite carriage of broadcast television stations, digital television, and cable and satellite carriage of programming. It also restricts the company's ability to own more than one television station in a particular market, depending on the size and nature of the market. Changes in the regulations could affect the company's business operations and impede its expansion activities.",
                    "Sequence" : "8"
                }
            ],
            "threats_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_5" : [ 
                {
                    "Description" : "The company depends on various sources such as copyright, trademark, unfair competition, patent, trade secret and Internet/domain name statutes and laws and contract provisions to protect its intellectual property in the US and other countries.",
                    "Sequence" : "2",
                    "Type" : "Threats",
                    "Id" : "147098",
                    "Title" : "Vulnerability of Intellectual Property "
                }, 
                {
                    "Description" : "In addition, the company recorded US$156 million loss of foreign currency translation in FY2016.",
                    "Sequence" : "2",
                    "Type" : "Threats",
                    "Id" : "336523",
                    "Title" : "Currency Fluctuations"
                }, 
                {
                    "Description" : "The company faces competition in each of its business segments, especially for viewers with other television and cable networks, independent television stations and other media, such as DVDs, video games and the Internet. Walt Disney's Media Networks segment primarily focuses on the acquisition of sports and other programming, which is highly competitive.",
                    "Sequence" : "4",
                    "Type" : "Threats",
                    "Id" : "123941",
                    "Title" : "Competition"
                }, 
                {
                    "Description" : "FCC regulates the company's operations such as licensing of television and radio stations, television and radio station ownership limits, cable and satellite carriage of broadcast television stations, digital television, and cable and satellite carriage of programming.",
                    "Sequence" : "8",
                    "Type" : "Threats",
                    "Id" : "144822",
                    "Title" : "Regulatory Environment"
                }
            ],
            "strengths_summarized@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1503132395401_3" : [ 
                {
                    "Description" : "It offers a wide range of services and products through its various segments namely, Media Networks, Parks and Resorts, Studio Entertainment, Consumer Products and Interactive. Its Media Networks segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations.",
                    "Sequence" : "1",
                    "Type" : "Strengths",
                    "Id" : "73344",
                    "Title" : "Diversified Entertainment Provider"
                }, 
                {
                    "Description" : "Walt Disney recorded a strong operating performance in FY2016 during which it recorded revenues of US$55.6 billion, with an annual growth of 6%, at a CAGR of 7.1% during FY2012 to FY2016.",
                    "Sequence" : "2",
                    "Type" : "Strengths",
                    "Id" : "336516",
                    "Title" : "Operating Performance "
                }, 
                {
                    "Description" : "This segment includes cable and broadcast television networks, television production operations, television distribution, domestic television stations and radio networks and stations. Some of its cable networks include ESPN, the Disney Channels and ABC Family (renamed Freedom).",
                    "Sequence" : "2",
                    "Type" : "Strengths",
                    "Id" : "65797",
                    "Title" : "Core Operations: Media Networks "
                }
            ]
        }
    }
        
        }
    
    print SwotAnalyzer().analyzer(db,source)
    
                
                       
                           
               
               
                  
        
                       
        
        
        
        
                   
                       
                       
