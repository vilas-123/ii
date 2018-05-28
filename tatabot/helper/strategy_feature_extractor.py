from nltk.stem.porter import *
import string
import traceback

class StrategyFeatureExtractor(object):

    def __init__(self):
        self.headings = {
                'strategi':['blueprint','scheme','plan'],
                'competit':[],
                'research': [],
                'develop':[],
                'market':['retail'],
                'distribut':['circul'],
                'futur':[],
                'enhanc':[],
                'highlight':[],
                'risk':[]
                }
        self.feedback_btn = """<div class="like-btn"><a href="" class="up-btn" data-value="{tab_name}" data-toggle="modal" data-target="#feedback_modal" data-key='{data_key}' data-type='{data_type}'><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href=""class="down-btn" data-value="overview" data-toggle="modal" data-target="#feedback_modal" data-key='{data_key}' data-type='{data_type}'><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>"""

    def stem_text(self, some_string):
        headings = self.headings
        stemmer = PorterStemmer()
        some_token = some_string.split()
        some_token_stemmed = list(map(lambda x : stemmer.stem(x), some_token))
        some_token_stemmed = [key for key in headings.keys() if list(set(some_token_stemmed) & set(headings[key] + [key]))]
        return some_token_stemmed

    # def getInfo(sub_dict, query_token_stemmed):
    #     output = []
    #     heading = sub_dict['heading'].translate(None, string.punctuation).lower().strip()
    #     heading_stemmed = self.stem_text(heading)
    #     intersection = list(set(query_token_stemmed) & set(heading_stemmed))
    #     if intersection:
    #         output = [sub_dict['heading'], sub_dict['subtext']]
    #     return output
    def modifyQuery(self, query):
        replace_with = {
            " blueprint ":[" blue print "],
            " research and development ":[" r&d "," r and d "," r & d "]
            }
        for key,values in replace_with.items():
            for word in values:
                query = query.replace(word,key)
        return query

    def fetch_feature(self, strategy_list, query):

        response_text = ""
        catched_keywords = []
        output = []
        every_text = []
        query = str(query).encode("utf-8")
        query = query.translate(None, string.punctuation).lower().strip()
        query = self.modifyQuery(query)
        query_token_stemmed = self.stem_text(query)
        if query_token_stemmed:
            for item in strategy_list:
                try:
                    main_title = item["text"]
                    catched_keywords.append(main_title)

                    main_heading = item["subtext"].get("sub_heading","")
                    catched_keywords.append(main_heading)
                    # btn_html = """&nbsp;<div class="like-btn"><a href="" class="up-btn" data-value="strategy" data-toggle="modal" data-target="#feedback_modal" data-key='"""+main_title+"""' data-type='"""+main_title+"""'><i class="fa fa-thumbs-up fa-lg" title="Like"><img style = "height:20px;width:20px" src='images/upvote.png'/ styel></i></a><a href="" class="down-btn" data-value="strategy" data-toggle="modal" data-target="#feedback_modal" data-key='"""+main_title+"""' data-type='"""+main_title+"""'><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style = "height:20px;width:20px" src='images/downvote.png'/></i></a></div>"""
                    btn_html = self.feedback_btn.format(tab_name="strategy", data_key=main_title, data_type=main_title)
                    output.append(['<div class="answer-div">' + main_title + btn_html + "</div>", ""])
                    every_text.append(['<div class="answer-div">' + main_title + btn_html + "</div>", ""])
                    main_heading = self.stem_text(main_heading)
                    list_of_subheading = item["subtext"].get("subtext", [])
                    processed_list_whole = [[data_dict.get("heading", ""), data_dict.get("subtext",[])] for data_dict in list_of_subheading]
                    every_text.extend(processed_list_whole)
                    processed_list = filter(lambda x: list(set(self.stem_text(x[0])) & set(query_token_stemmed)), processed_list_whole)
                    # processed_list = list(map(lambda x: getInfo(x,query_token_stemmed), list_of_subheading))
                    processed_list = [data for data in processed_list if data]
                    if processed_list:
                        output.extend(processed_list)
                    else:
                        output = output[:-1] if output else output
                except Exception as e:
                    print "Exception in strategy feature", traceback.format_exc()

        # print "output", output, every_text
        if len(query_token_stemmed) == 1 and "strategi" in query_token_stemmed :
            # temp_list = [data for data in output if "strategi" in self.stem_text(data[0])]
            # if temp_list:
                # output = temp_list
            # else:
                output = every_text

        if not output and "strategi" in query_token_stemmed:
            output = every_text

        if output:
            if not len(output) == len(every_text):
                response_text = "<br>".join(list(map(lambda x: self.generate_html(x), output))) + ">>>" + "$$".join(query_token_stemmed)
            else:
                response_text = "<br>".join(list(map(lambda x: self.generate_html(x), output))) + ">>>" + "onlystrategy"

        # print "outputoutput: ", output

        return response_text, catched_keywords

    def generate_html(self, input_list):
        html_string = "<b>" + input_list[0] + "</b><br>" + "<br>".join(input_list[1])
        return html_string

if __name__ == "__main__":
    obj = StrategyFeatureExtractor()

    response = "no response"
    x = [
            {
                "text": "Business",
                "subtext": {
                    "sub_heading": "Strategy and  Sales And Distribution",
                    "subtext": [
                        {
                            "subtext": [
                                "Since 2010, IBM has invested approximately $30 billion in these areas, built out the IBM Cloud on a global scale, established the Watson Group, announced 50 acquisitions and entered into major partnerships, including the landmark alliance with Apple to bring mobile to the enterprise.",
                                "As IBM's clients transform, \"digital\" itself is not the destination, but a foundation to create a truly Cognitive Enterprise.",
                                "Through these developments, IBM is emerging as more than a hardware, software and services company; IBM is transforming into a cognitive solutions and cloud platform company."
                            ],
                            "heading": "Strategy"
                        },
                        {
                            "subtext": [
                                "The company's Sales and Distribution organization manages the IBM global footprint, with dedicated countrybased operating units focused on delivering unique value and a superior client experience.",
                                "Within these units, client relationship professionals work with integrated teams of consultants, product specialists and delivery fulfillment teams to enable clients' business growth and innovation.",
                                "These teams deliver value by understanding the clients' business and needs, and then bringing together capabilities from across IBM and an extensive network of Business Partners to develop and implement client solutions.",
                                "8 By combining global expertise and digital sales capabilities with local experience, IBM's geographic structure enables client relationships through dedicated management focus for local clients, speed in addressing new market opportunities and timely investments in emerging opportunities."
                            ],
                            "heading": " Sales And Distribution"
                        }
                    ]
                }
            },
            {
                "text": "Business Continued",
                "subtext": {
                    "sub_heading": " Research, Development And Intellectual Property and  Competition",
                    "subtext": [
                        {
                            "subtext": [
                                "Research, Development and Intellectual Property IBM's research and development (R&D) operations differentiate the company from its competitors.",
                                "IBM Research works with clients and the company's business units through global labs on nearterm and midterm innovations.",
                                "It contributes many new technologies to IBM's portfolio every year and helps clients address their most difficult challenges.",
                                "IBM Research also explores the boundaries of science and technologyfrom nanotechnology and future systems, to big data analytics, secure clouds and advancing the world's first cognitive computing platform, IBM Watson."
                            ],
                            "heading": "Research, Development And Intellectual Property"
                        },
                        {
                            "subtext": [
                                "The company participates in a highly competitive environment, where its competitors vary by industry segment, and range from large multinational enterprises to smaller, more narrowly focused entities.",
                                "Overall, across its business segments, the company recognizes hundreds of competitors worldwide.",
                                "Across its business, the company's principal methods of competition are: technology innovation; performance; price; quality; brand; its broad range of capabilities, products and services; client relationships; the ability to deliver business value to clients; and service and support.",
                                "The company has been executing a strategy to transform its business, including shifting to higher value market segments and offerings and increasing its capabilities through organic investments and strategic acquisitions."
                            ],
                            "heading": " Competition"
                        }
                    ]
                }
            }
        ]

    response = obj.fetch_feature(x, "what are the sales blue print of tata")
    print response
