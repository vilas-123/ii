# import spacy
import os
import json
import traceback
# import textacy
import re
import sys
reload(sys)
sys.setdefaultencoding("utf-8")
from recent_development.news_filter import NewsFilter

class NewsHeadingRelevancy(object):

    def __init__(self):
        # self.nlp = spacy.load("en_md")
        self.comp_abbr_dict = self.readJson("tatabot/extractor/company_abbreviations.json")
        self.news_filter_obj = NewsFilter()

    def readJson(self, filename):
        try:
            di = {}
            with open(filename, "r") as rj:
                di = json.load(rj)
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc(), e
        return di

    def writeJson(self, filename, di):
        try:
            with open(filename, "w") as wj:
                json.dump(di, wj, indent = 4)
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc(), e

    def extractNewsHeading(self, news_list):
        try:
            print "inside extractNewsHeading"
            news_heading_list = []
            for news in news_list:
                news_heading = str(news.split("Source :")[0])
                # news_key_list = [s for s in news.keys() if "news" in s]
                # timestamp_dict = {each_key:re.findall(r"@#@id:(.*)", each_key)[0] for each_key in news_key_list}
                # sorted_list = sorted(timestamp_dict.keys(), key =lambda x:int(timestamp_dict[x].split("_")[1]), reverse= True)
                # news_heading = news[next((s for s in news.keys() if "news" in s), None)]
                # news_heading = news[sorted_list[0]]
                # date_obj = news["date"]
                date_obj = re.search("\(\d{2,4}\/\d{2,4}\/\d{2,4}\)", news_heading)
                date = ""
                if date_obj : date = date_obj.group()
                news_heading = re.sub("\(\d{2,4}\/\d{2,4}\/\d{2,4}\)","",news_heading)
                news_heading_list.append(news_heading)
        except Exception as e:
            print "\n Error in extractNewsHeading : ", traceback.format_exc(), e
        return news_heading_list

    # def extendSopList(self, sop_list, noun_chunk_list):
    #     try:
    #         extended_sop_list = []
    #         for sop_tuple in sop_list:
    #             for noun_chunk in noun_chunk_list:
    #                 if sop_tuple[0] in noun_chunk and sop_tuple[0] not in noun_chunk_list:
    #                     extended_sop_list.append((noun_chunk.lower(), sop_tuple[1].lower(), sop_tuple[2].lower()))
    #     except Exception as e:
    #         print "\n Error in extendSopList : ", traceback.format_exc(), e
    #     return extended_sop_list

    # def cleaner(self, text):
    #     try:
    #         cleaned_text = ""
    #         cleaned_text = re.sub(r'[|]', ' or ', text)
    #         cleaned_text = cleaned_text.replace("'s", " ")
    #         cleaned_text = cleaned_text.replace("'", " ")
    #         cleaned_text = cleaned_text.replace(",", " ")
    #         cleaned_text = cleaned_text.replace(";", " ")
    #         cleaned_text = cleaned_text.replace(":", " ")
    #         cleaned_text = cleaned_text.replace("?"," ")
    #         cleaned_text = cleaned_text.replace("-"," ")
    #         cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
    #     except Exception as e:
    #         print "\n Error in cleaner : ", traceback.format_exc(), e
    #     return cleaned_text

    def headingCleaner(self, news_heading):
        try:
            cleaned_news_heading = ""
            cleaned_news_heading = re.sub("[^A-Za-z0-9& ]", " ", news_heading)
        except Exception as e:
            print "\n Error in headingCleaner : ", traceback.format_exc(), e
        return cleaned_news_heading

    def validateUsingCompanyName(self, news_heading, company_name, stripped_company_name):
        try:
            # import pdb; pdb.set_trace()
            flag = False
            news_heading = self.headingCleaner(news_heading)
            if stripped_company_name.lower() in " " + news_heading.lower() + " ":
                flag = True
        except Exception as e:
            print "\n Error in validateUsingCompanyName : ", traceback.format_exc(), e
        return flag

    # def validateUsingSOP(self, news_heading, company_name, stripped_company_name):
    #     try:
    #         if "Tata Steel planning to raise" in news_heading:
    #             import pdb; pdb.set_trace()
    #         doc = self.nlp(unicode(news_heading))
    #         flag = False
    #         noun_chunk_list = []
    #         sop_list = []
    #         extended_sop_list = []
    #         valid_sop_list = []
    #
    #         noun_chunk_list = [ " " + self.cleaner(i.text.lower()) + " " for i in textacy.extract.noun_chunks(doc) if i ]
    #         sop_list = [ (" " + self.cleaner(i[0].text.lower()) + " ", " " + self.cleaner(i[1].text.lower()) + " ", " " + self.cleaner(i[2].text.lower()) + " ") for i in textacy.extract.subject_verb_object_triples(doc) if len(i) == 3 ]
    #         extended_sop_list = self.extendSopList(sop_list, noun_chunk_list)
    #         sop_list.extend(extended_sop_list)
    #
    #         valid_sop_list = [ sop_tuple for sop_tuple in sop_list if " " + stripped_company_name + " " in sop_tuple[0] ]
    #         if valid_sop_list:
    #             flag = True
    #     except Exception as e:
    #         import pdb; pdb.set_trace()
    #         print "\n Error in validateUsingSOP : ", traceback.format_exc(), e
    #     return flag

    def modifyNewsHeading(self, news_heading):
        try:
            modified_news_heading = ""
            splitted_news_heading = [i.strip() for i in news_heading.split()]
            splitted_news_heading = [self.comp_abbr_dict[token.lower()] if token.lower() in self.comp_abbr_dict else token for token in splitted_news_heading ]
            modified_news_heading = " ".join(splitted_news_heading)
        except Exception as e:
            print "\n Error in modifyNewsHeading : ", traceback.format_exc(), e
        return modified_news_heading

    def getValidInvalid(self, news_dict):
        try:
            valid_list = []
            invalid_list = []
            for news in news_dict:
                if news_dict[news]:
                    valid_list.append(news)
                else:
                    invalid_list.append(news)
        except Exception as e:
            print "\n Error in getValidInvalid : ", traceback.format_exc(), e
        return valid_list, invalid_list

    def main(self, news_list, company_name, stripped_company_name):
        try:
            news_validated_list = []
            news_heading_list = []
            news_heading_list = self.extractNewsHeading(news_list)
            news_heading_list = self.news_filter_obj.filter_news(news_heading_list)
            print "filtered news list\n","*"*30,"\n", news_heading_list
            news_heading_list = map(lambda news_heading : self.modifyNewsHeading(news_heading), news_heading_list)
            validated_news_heading_list =  map(lambda news_heading: self.validateUsingCompanyName(news_heading, company_name, stripped_company_name), news_heading_list)
            # filtered_news_heading_list = self.news_filter_obj.filter_news(validated_news_heading_list)

            # validated_news_heading_list = map(lambda news_heading: self.validateUsingSOP(news_heading, company_name, stripped_company_name), news_heading_list)
            news_dict = dict(zip(news_list, validated_news_heading_list))
            news_validated_list = [ k for k,v in news_dict.iteritems() if v]
            # self.writeJson(stripped_company_name + "_sop.json", news_dict)
            # print "-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-="
            # valid_list, invalid_list = self.getValidInvalid(news_dict)
            #
            # print "valid count : ", len(valid_list)
            # print "invalid count : ", len(invalid_list)
            # print "total count : ", len(news_heading_list)
            # import pdb; pdb.set_trace()
            # # print "==============>", news_heading_list[:5]
            # doc = self.nlp(unicode(news_heading))
            # triplet = textacy.extract.subject_verb_object_triples(doc)

        except Exception as e:
            print "\n Error in main : ", traceback.format_exc(), e
        return news_validated_list

if __name__ == "__main__":
    news_list = [
         u'Global cloud access security broker market (casb) analysis 2017 - forecasts to 2021: increasing usage of cloud apps drives growth and fuels m&a; (12/06/2017) Source : //www.prnewswire.com/news-releases/global-cloud-access-security-broker-market-casb-analysis-2017---forecasts-to-2021-increasing-usage-of-cloud-apps-drives-growth-and-fuels-ma-300567876.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_9',
         u'Netsuite adds three new partners seeking to drive growth with cloud erp (12/05/2017) Source : //www.prnewswire.com/news-releases/netsuite-adds-three-new-partners-seeking-to-drive-growth-with-cloud-erp-300566067.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_26',
         u'Global industrial convergence markets 2017-2022: bundle of 8 reports focusing on 5g, ai, cloud computing, data analytics, iiot and robotics (12/04/2017) Source : //www.prnewswire.com/news-releases/global-industrial-convergence-markets-2017-2022-bundle-of-8-reports-focusing-on-5g-ai-cloud-computing-data-analytics-iiot-and-robotics-300565814.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_32',
         u'Bv investment partners announces majority investment in apps associates (11/30/2017) Source : //www.prnewswire.com/news-releases/bv-investment-partners-announces-majority-investment-in-apps-associates-300564378.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_40',
         u'Ibaset appoints industry veteran to lead global sales strategy (12/06/2017) Source : //www.prnewswire.com/news-releases/ibaset-appoints-industry-veteran-to-lead-global-sales-strategy-300567188.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_65',
         u'Aurablocks partners with biz2credit, demonstrates next generation lending on oracle blockchain cloud service at oracle openworld 2017 (12/01/2017) Source : //www.prnewswire.com/news-releases/aurablocks-partners-with-biz2credit-demonstrates-next-generation-lending-on-oracle-blockchain-cloud-service-at-oracle-openworld-2017-300565411.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_77',
         u'Univfy expands leadership team with key hires to support continued rapid growth (11/29/2017) Source : //www.prnewswire.com/news-releases/univfy-expands-leadership-team-with-key-hires-to-support-continued-rapid-growth-300563533.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_88',
         u'Cloud Enterprise Application Software Market- Popular Trends & Technological Advancements to Watch Out for Near Future 2022 (2017/12/11) Source :http://ct.moreover.com/?a=32749664007&p=29k&v=1&x=CWhsAC_oJ4D9bQtHFAsJOw@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_1',
         u'Cloud Based Contact Center Market Research Report 2017 (2017/12/11) Source :http://ct.moreover.com/?a=32749441464&p=29k&v=1&x=iT0B1lh2qs9ketf79vBNzQ@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_2',
         u'essay 2500word by AMJ1999 (2017/12/11) Source :http://ct.moreover.com/?a=32749295166&p=29k&v=1&x=AX7JBWoF4hQE_2O8av-EPg@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_3',
         u'Oracle Database Docker Image in Docker Cloud (Digital Ocean) (2017/12/11) Source :http://ct.moreover.com/?a=32749427771&p=29k&v=1&x=k_t_3Rpf8OmbEs-j5AxyoA@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_4',
         u'Cloud Computing Server Market Existing Services In Banking, Financial, Insurance, Healthcare & Growth And Forecast By 2017-2022 (2017/12/11) Source :http://ct.moreover.com/?a=32748673799&p=29k&v=1&x=2nUY0kSN5NAjrAm2VWAXow@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_5',
         u'The merger behind a $28M telco powerhouse (2017/12/11) Source :http://ct.moreover.com/?a=32748420982&p=29k&v=1&x=8d7W8yP0Qrj2FBS1d3VH0w@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_6',
         u'Microsoft NZ lifts FY profit 15% on consulting gains; Oracle NZ posts loss on impairment (2017/12/11) Source :http://ct.moreover.com/?a=32747132899&p=29k&v=1&x=K5GvFftJNoi6CeWjUAcw6w@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_7',
         u'Ireland risks shooting itself in the foot over the Microsoft email case (2017/12/10) Source :http://ct.moreover.com/?a=32745458113&p=29k&v=1&x=AEsJjYUSAdB6nZMho9c0QQ@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_8',
         u'Dec 10, Section Head Oracle Data Base, MTN - Uganda (2017/12/10) Source :http://ct.moreover.com/?a=32734684790&p=29k&v=1&x=WagPNILrMQfnQQKhbqv4xA@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_9',
         u'WhatsApp to the rescue of train commuters for real-time update (2017/12/10) Source :http://ct.moreover.com/?a=32733430417&p=29k&v=1&x=S8_UOnS2dKTjnyszYVWFww@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_10',
         u'Post From andy_pavlo (2017/12/09) Source :http://twitter.com/andy_pavlo/statuses/939599232905957376@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_11',
         u"Optimize Your Databases Using Foglight for Oracle's Performance Investigator (PI) (2017/12/09) Source :http://ct.moreover.com/?a=32729818649&p=29k&v=1&x=__d1QFWUYSB9F2gxu87V0A@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_12",
         u'Global Core Banking Solution Market Analysis by Application, Service, Deployment Model, Regional Outlook, Growth & Forecast From 2017-2022 (2017/12/09) Source :http://ct.moreover.com/?a=32728172028&p=29k&v=1&x=Fx3R3pZUjhH5zBFjlZV8Nw@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_13',
         u'Dec 9, Oracle Jobs in Kenya (2017/12/09) Source :http://ct.moreover.com/?a=32726991989&p=29k&v=1&x=jk1d7ha5UAGybWOdLWL52Q@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_14',
         u'ORACLE\u2019S BIG BET: New campus expected to transform part of South Austin... (2017/12/09) Source :http://ct.moreover.com/?a=32725356974&p=29k&v=1&x=sYMITnWvC7iJ9-9VNU-YnA@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_15',
         u'TEVTA-Oracle to establish 150 IT Labs across Punjab (2017/12/09) Source :http://ct.moreover.com/?a=32723807393&p=29k&v=1&x=tbqwdIn4Xxznlg0mZRPh4A@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_16',
         u'Innovative features on Supply Chain Analytics Market Analysis, and also elements for its future market growth by focusing on Top Companies like SAS Institute Inc., SAP SE, IBM Corporation, Oracle Corporation, Sage Clarity Systems, Kinaxis Inc., MicroStrat (2017/12/08) Source :http://ct.moreover.com/?a=32722569748&p=29k&v=1&x=7YJlqtw9Io3wobWlEvJxPA@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_17',
         u'Kinetica hires industry veterans to kick-start growth of its GPU-fueled database (2017/12/08) Source :http://ct.moreover.com/?a=32722827097&p=29k&v=1&x=PZD0TzJerdnr6q-8xwNZbQ@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_18',
         u'Onapsis Helps SAP Customers Check GDPR Compliance (2017/12/08) Source :http://ct.moreover.com/?a=32721560879&p=29k&v=1&x=B1ahxIvd6rsU6jumMsnCag@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_19',
         u"Oracle's Safra Catz joins Mickey Mouse board (2017/12/08) Source :http://ct.moreover.com/?a=32720543341&p=29k&v=1&x=CAayR-4sR5bVdxX1YI6oPQ@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_agent3_20",
         u'Cloud enterprise content management market - expected to reach $34.4 billion by 2022 (12/08/2017) Source : //www.prnewswire.com/news-releases/cloud-enterprise-content-management-market---expected-to-reach-344-billion-by-2022-300569079.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_1',
         u'Data backup and recovery market worth 11.59 billion usd by 2022 (12/08/2017) Source : //www.prnewswire.com/news-releases/data-backup-and-recovery-market-worth-1159-billion-usd-by-2022-662801063.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_2',
         u'Youappi ranked fourth on deloitte technology fast 500 emea list (12/07/2017) Source : //www.prnewswire.com/news-releases/youappi-ranked-fourth-on-deloitte-technology-fast-500-emea-list-300568800.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_3',
         u'Global service fulfillment procurement report 2017: robustness of communication networks and overall reliability and security across the telecom industry (12/07/2017) Source : //www.prnewswire.com/news-releases/global-service-fulfillment-procurement-report-2017-robustness-of-communication-networks-and-overall-reliability-and-security-across-the-telecom-industry-300568561.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_4',
         u'Ai in oil & gas market worth 2.85 billion usd by 2022 (12/07/2017) Source : //www.prnewswire.com/news-releases/ai-in-oil--gas-market-worth-285-billion-usd-by-2022-662554783.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_5',
         u'Global business analytics software market expected to reach $ 86,451 million by 2023 - allied market research (12/07/2017) Source : //www.prnewswire.com/news-releases/global-business-analytics-software-market-expected-to-reach--86451-million-by-2023---allied-market-research-662521313.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_6',
         u'John walsh, m.d. joins emd serono as vice president of neurology & immunology, us medical affairs (12/07/2017) Source : //www.prnewswire.com/news-releases/john-walsh-md-joins-emd-serono-as-vice-president-of-neurology--immunology-us-medical-affairs-300568206.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_7',
         u'Merck receives approval (updated registration) for mavenclad (cladribine tablets) in australia (12/07/2017) Source : //www.prnewswire.com/news-releases/merck-receives-approval-updated-registration-for-mavenclad-cladribine-tablets-in-australia-300568331.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_8',
         u'Genesis media introduces new pricing model for fully viewed 6-second video ads (12/06/2017) Source : //www.prnewswire.com/news-releases/genesis-media-introduces-new-pricing-model-for-fully-viewed-6-second-video-ads-300567758.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_10',
         u'Oracle open sources kubernetes tools for serverless deployment and intelligent multi-cloud management (12/06/2017) Source : //www.prnewswire.com/news-releases/oracle-open-sources-kubernetes-tools-for-serverless-deployment-and-intelligent-multi-cloud-management-300567282.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_11',
         u'Cloud native computing foundation welcomes alibaba cloud as platinum member (12/06/2017) Source : //www.prnewswire.com/news-releases/cloud-native-computing-foundation-welcomes-alibaba-cloud-as-platinum-member-300567685.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_12',
         u'Seismic named a 2017 company of the year by business intelligence group (12/06/2017) Source : //www.prnewswire.com/news-releases/seismic-named-a-2017-company-of-the-year-by-business-intelligence-group-300567223.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_13',
         u'Terix passes 1800+ site milestone in retail deployment project (12/06/2017) Source : //www.prnewswire.com/news-releases/terix-passes-1800-site-milestone-in-retail-deployment-project-300567586.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_14',
         u'Global learning management system (lms) market expected to reach $15,391 million by 2023 - allied market research (12/06/2017) Source : //www.prnewswire.com/news-releases/global-learning-management-system-lms-market-expected-to-reach-15391-million-by-2023---allied-market-research-662286653.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_15',
         u'Supply chain integration - agility vs. pain (12/06/2017) Source : //www.prnewswire.com/news-releases/supply-chain-integration--agility-vs-pain-300567577.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_16',
         u'Unifi software earns frost & sullivan recognition as a leader in customer value in the big data and analytics industry (12/06/2017) Source : //www.prnewswire.com/news-releases/unifi-software-earns-frost--sullivan-recognition-as-a-leader-in-customer-value-in-the-big-data-and-analytics-industry-300567196.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_17',
         u'Megaport provides enterprises with direct access to ibm cloud (12/06/2017) Source : //www.prnewswire.com/news-releases/megaport-provides-enterprises-with-direct-access-to-ibm-cloud-300567543.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_18',
         u'Oracle sets the date for its second quarter fiscal year 2018 earnings announcement (12/05/2017) Source : //www.prnewswire.com/news-releases/oracle-sets-the-date-for-its-second-quarter-fiscal-year-2018-earnings-announcement-300566967.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_19',
         u'Marketo appoints jill rowley as chief growth advisor (12/05/2017) Source : //www.prnewswire.com/news-releases/marketo-appoints-jill-rowley-as-chief-growth-advisor-300566739.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_20',
         u'Synthio welcomes technology veteran tim poschel as chief information officer (12/05/2017) Source : //www.prnewswire.com/news-releases/synthio-welcomes-technology-veteran-tim-poschel-as-chief-information-officer-300566990.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_21',
         u'Global it bfsi market forecast to 2022: exploration of digital channels to roll out new services at a faster pace (12/05/2017) Source : //www.prnewswire.com/news-releases/global-it-bfsi-market-forecast-to-2022-exploration-of-digital-channels-to-roll-out-new-services-at-a-faster-pace-300566875.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_22',
         u'Ispecimen announces data connector program to seamlessly connect biospecimen providers to the ispecimen marketplace (12/05/2017) Source : //www.prnewswire.com/news-releases/ispecimen-announces-data-connector-program-to-seamlessly-connect-biospecimen-providers-to-the-ispecimen-marketplace-300566829.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_23',
         u'Idify hires nielsen exec to tackle $300b marketing waste (12/05/2017) Source : //www.prnewswire.com/news-releases/idify-hires-nielsen-exec-to-tackle-300b-marketing-waste-300566562.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_24',
         u'Data-centric security market worth 5.83 billion usd by 2022 (12/05/2017) Source : //www.prnewswire.com/news-releases/data-centric-security-market-worth-583-billion-usd-by-2022-662075203.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_25',
         u'Xen project introduces the unikraft unikernel project (12/05/2017) Source : //www.prnewswire.com/news-releases/xen-project-introduces-the-unikraft-unikernel-project-300566688.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_27',
         u'Cloud native computing foundation announces jfrog as gold member (12/04/2017) Source : //www.prnewswire.com/news-releases/cloud-native-computing-foundation-announces-jfrog-as-gold-member-300565642.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_28',
         u'Oracle financial services unveils flexcube v14 (12/04/2017) Source : //www.prnewswire.com/news-releases/oracle-financial-services-unveils-flexcube-v14-300565639.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_29',
         u'Blackline makes software 500 list for 7th year in a row (12/04/2017) Source : //www.prnewswire.com/news-releases/blackline-makes-software-500-list-for-7th-year-in-a-row-300565431.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_30',
         u'Shipping software leader pacejet attracts new capital to support rapid growth (12/04/2017) Source : //www.prnewswire.com/news-releases/shipping-software-leader-pacejet-attracts-new-capital-to-support-rapid-growth-300565631.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_31',
         u"Broadcom to nominate slate of 11 independent, highly qualified directors for election at qualcomm's 2018 annual meeting (12/04/2017) Source : //www.prnewswire.com/news-releases/broadcom-to-nominate-slate-of-11-independent-highly-qualified-directors-for-election-at-qualcomms-2018-annual-meeting-300565794.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_33",
         u"Merck's mavenclad (cladribine tablets) approved for relapsing-remitting multiple sclerosis in canada (12/04/2017) Source : //www.prnewswire.com/news-releases/mercks-mavenclad-cladribine-tablets-approved-for-relapsing-remitting-multiple-sclerosis-in-canada-661779283.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_34",
         u'Equinix to connect its data centers globally to expand interconnection opportunities for businesses (12/04/2017) Source : //www.prnewswire.com/news-releases/equinix-to-connect-its-data-centers-globally-to-expand-interconnection-opportunities-for-businesses-300565715.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_35',
         u'Megaport achieves aws networking competency status (12/04/2017) Source : //www.prnewswire.com/news-releases/megaport-achieves-aws-networking-competency-status-300565699.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_36',
         u'Global back office systems & suppliers report 2017 - definitive resource for evaluating the leading transaction processing solutions (12/01/2017) Source : //www.prnewswire.com/news-releases/global-back-office-systems--suppliers-report-2017---definitive-resource-for-evaluating-the-leading-transaction-processing-solutions-300565262.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_37',
         u'Document management systems market worth 6.78 billion usd by 2023 (12/01/2017) Source : //www.prnewswire.com/news-releases/document-management-systems-market-worth-678-billion-usd-by-2023-661281213.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_38',
         u'Global payment systems & suppliers market report 2017: unprecedented rate of change in the payments sector, with traditional models being undermined (11/30/2017) Source : //www.prnewswire.com/news-releases/global-payment-systems--suppliers-market-report-2017-unprecedented-rate-of-change-in-the-payments-sector-with-traditional-models-being-undermined-300564276.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_39',
         u'Global saas-based scm market expected to reach $9,420 million by 2023 - allied market research (11/30/2017) Source : //www.prnewswire.com/news-releases/global-saas-based-scm-market-expected-to-reach-9420-million-by-2023---allied-market-research-660992803.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_41',
         u'Goldman sachs honors illumio ceo andrew rubin for entrepreneurship (11/29/2017) Source : //www.prnewswire.com/news-releases/goldman-sachs-honors-illumio-ceo-andrew-rubin-for-entrepreneurship-300562223.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_42',
         u'Digital marketing software market worth 74.96 billion usd by 2022 (11/29/2017) Source : //www.prnewswire.com/news-releases/digital-marketing-software-market-worth-7496-billion-usd-by-2022-660752893.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_43',
         u'Tech data hosts inaugural diversity and inclusion conference (11/29/2017) Source : //www.prnewswire.com/news-releases/tech-data-hosts-inaugural-diversity-and-inclusion-conference-300563360.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_44',
         u'Jiva 6.1, the end-to-end population health management platform from zeomega, achieves oracle validated integration with oracle healthcare foundation (11/29/2017) Source : //www.prnewswire.com/news-releases/jiva-61-the-end-to-end-population-health-management-platform-from-zeomega-achieves-oracle-validated-integration-with-oracle-healthcare-foundation-300563429.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_45',
         u'Fastbase, inc. offers shares at 30% discount upon $132m valuation (11/29/2017) Source : //www.prnewswire.com/news-releases/fastbase-inc-offers-shares-at-30-discount-upon-132m-valuation-300563473.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_46',
         u'Hubspot and fastbase will strongly profit from rise in marketing analytic spending (11/29/2017) Source : //www.prnewswire.com/news-releases/hubspot-and-fastbase-will-strongly-profit-from-rise-in-marketing-analytic-spending-300563454.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_47',
         u'Renowned cleantech investor and opower founder join voltus strategic advisory board (11/28/2017) Source : //www.prnewswire.com/news-releases/renowned-cleantech-investor-and-opower-founder-join-voltus-strategic-advisory-board-300563015.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_48',
         u"International women's development agency (iwda) furthers its vision of a gender equal world with netsuite oneworld (11/28/2017) Source : //www.prnewswire.com/news-releases/international-womens-development-agency-iwda-furthers-its-vision-of-a-gender-equal-world-with-netsuite-oneworld-300562502.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_49",
         u'Cherryroad goes global (11/28/2017) Source : //www.prnewswire.com/news-releases/cherryroad-goes-global-300562751.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_50',
         u'It bfsi market worth 149.74 billion usd by 2022 (11/28/2017) Source : //www.prnewswire.com/news-releases/it-bfsi-market-worth-14974-billion-usd-by-2022-660539483.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_51',
         u'Cybersecurity expert perry keating joins protiviti as managing director in security and privacy practice (11/28/2017) Source : //www.prnewswire.com/news-releases/cybersecurity-expert-perry-keating-joins-protiviti-as-managing-director-in-security-and-privacy-practice-300562448.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_52',
         u"Tarsus group's cloud-based consolidation solution to be showcased in cch tagetik webinar (11/28/2017) Source : //www.prnewswire.com/news-releases/tarsus-groups-cloud-based-consolidation-solution-to-be-showcased-in-cch-tagetik-webinar-660522473.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_53",
         u'Time travel vr startup owlized opens investment to public (11/28/2017) Source : //www.prnewswire.com/news-releases/time-travel-vr-startup-owlized-opens-investment-to-public-300562452.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_54',
         u'Vuzix strengthens sales and business development team with the hire of two new industry experts formerly of general electric and ge digital (11/28/2017) Source : //www.prnewswire.com/news-releases/vuzix-strengthens-sales-and-business-development-team-with-the-hire-of-two-new-industry-experts-formerly-of-general-electric-and-ge-digital-300562508.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_55',
         u'Neeyamo inc. sponsors and exhibits at the hr congress brussels to be held on 28-29 november at the egg brussels (11/27/2017) Source : //www.prnewswire.com/news-releases/neeyamo-inc-sponsors-and-exhibits-at-the-hr-congress-brussels-to-be-held-on-28-29-november-at-the-egg-brussels-300562203.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_56',
         u'Global retail sourcing and procurement market report 2014-2025 - sap se, oracle, sciquest, and ibm accounted for 78% of the $377 million market in 2016 (11/27/2017) Source : //www.prnewswire.com/news-releases/global-retail-sourcing-and-procurement-market-report-2014-2025---sap-se-oracle-sciquest-and-ibm-accounted-for-78-of-the-377-million-market-in-2016-300561827.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_57',
         u'Automotive analytics market to reach 3.81 billion usd by 2023 - industryarc (11/27/2017) Source : //www.prnewswire.com/news-releases/automotive-analytics-market-to-reach-381-billion-usd-by-2023---industryarc-660239773.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_58',
         u'Element data acquires auguri corporation technology and patents for cloud based decision support platform (11/27/2017) Source : //www.prnewswire.com/news-releases/element-data-acquires-auguri-corporation-technology-and-patents-for-cloud-based-decision-support-platform-300551142.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_59',
         u'Public safety lte & mobile broadband market, 2030 (11/23/2017) Source : //www.prnewswire.com/news-releases/public-safety-lte--mobile-broadband-market-2030-300561433.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_60',
         u'Oil and gas cloud applications market worth 5.68 billion usd by 2022 (11/23/2017) Source : //www.prnewswire.com/news-releases/oil-and-gas-cloud-applications-market-worth-568-billion-usd-by-2022-659563593.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_61',
         u'Attunity ltd. closes public offering raising gross proceeds of $20 million (12/08/2017) Source : //www.prnewswire.com/news-releases/attunity-ltd-closes-public-offering-raising-gross-proceeds-of-20-million-662798033.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_62',
         u'Developers alliance releases report on interoperability as oracle v. google heads to court (12/07/2017) Source : //www.prnewswire.com/news-releases/developers-alliance-releases-report-on-interoperability-as-oracle-v-google-heads-to-court-300568759.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_63',
         u"The future's next mega-trend is here as smart companies embrace the industrial internet of things (12/07/2017) Source : //www.prnewswire.com/news-releases/the-futures-next-mega-trend-is-here-as-smart-companies-embrace-the-industrial-internet-of-things-662526523.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_64",
         u'Global neural network software market: demand for better predictive analysis spikes uptake - transparency market research (12/06/2017) Source : //www.prnewswire.com/news-releases/global-neural-network-software-market-demand-for-better-predictive-analysis-spikes-uptake---transparency-market-research-662284003.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_66',
         u'Attunity ltd. prices public offering raising gross proceeds of $20 million (12/06/2017) Source : //www.prnewswire.com/news-releases/attunity-ltd-prices-public-offering-raising-gross-proceeds-of-20-million-300567668.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_67',
         u'Nea welcomes enterprise software veteran hilarie koplow-mcadams as venture partner (12/06/2017) Source : //www.prnewswire.com/news-releases/nea-welcomes-enterprise-software-veteran-hilarie-koplow-mcadams-as-venture-partner-300567303.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_68',
         u'Smart workplace market in industry verticals 2018 - 2023 (12/05/2017) Source : //www.prnewswire.com/news-releases/smart-workplace-market-in-industry-verticals-2018---2023-300567423.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_69',
         u'Attunity ltd. announces proposed public offering of ordinary shares (12/05/2017) Source : //www.prnewswire.com/news-releases/attunity-ltd-announces-proposed-public-offering-of-ordinary-shares-662137613.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_70',
         u'Anti-money laundering software market to rise at nearly 11.07% cagr to 2021 | reportsnreports (12/05/2017) Source : //www.prnewswire.com/news-releases/anti-money-laundering-software-market-to-rise-at-nearly-1107-cagr-to-2021--reportsnreports-662080693.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_71',
         u'Earny, the automated consumer advocate service, raises $9 million in series a funding (12/05/2017) Source : //www.prnewswire.com/news-releases/earny-the-automated-consumer-advocate-service-raises-9-million-in-series-a-funding-300564327.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_72',
         u'Zeta global acquires disqus (12/05/2017) Source : //www.prnewswire.com/news-releases/zeta-global-acquires-disqus-300566451.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_73',
         u'Document management systems market 11.17% cagr to 2023 led by north america | reportsnreports (12/05/2017) Source : //www.prnewswire.com/news-releases/document-management-systems-market-1117-cagr-to-2023-led-by-north-america--reportsnreports-662020903.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_74',
         u'The it bfsi market size is expected to grow from usd 82.06 billion in 2017 to usd 149.74 billion by 2022, at a cagr of 12.8% (12/05/2017) Source : //www.prnewswire.com/news-releases/the-it-bfsi-market-size-is-expected-to-grow-from-usd-8206-billion-in-2017-to-usd-14974-billion-by-2022-at-a-cagr-of-128-300566543.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_75',
         u'Rego payment architectures, inc. announces kirk bradley to head technology board of advisors and david aparo as interim cto (12/04/2017) Source : //www.prnewswire.com/news-releases/rego-payment-architectures-inc-announces-kirk-bradley-to-head-technology-board-of-advisors-and-david-aparo-as-interim-cto-300565850.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_76',
         u'Iconics announces iotworx, support for multiple device operating systems and device management (12/01/2017) Source : //www.prnewswire.com/news-releases/iconics-announces-iotworx-support-for-multiple-device-operating-systems-and-device-management-300565010.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_78',
         u'The global spend analytics market size is estimated to grow from usd 1.33 billion in 2017 to usd 3.01 billion by 2022, at a compound annual growth rate (cagr) of 17.7% (12/01/2017) Source : //www.prnewswire.com/news-releases/the-global-spend-analytics-market-size-is-estimated-to-grow-from-usd-133-billion-in-2017-to-usd-301-billion-by-2022-at-a-compound-annual-growth-rate-cagr-of-177-300565062.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_79',
         u'The cloud enterprise content management (ecm) market size is estimated to grow from usd 9.77 billion in 2017 to usd 34.42 billion by 2022, at a compound annual growth rate (cagr) of 28.6% (12/01/2017) Source : //www.prnewswire.com/news-releases/the-cloud-enterprise-content-management-ecm-market-size-is-estimated-to-grow-from-usd-977-billion-in-2017-to-usd-3442-billion-by-2022-at-a-compound-annual-growth-rate-cagr-of-286-300564986.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_80',
         u'The global business process management market is expected to grow with a cagr of 12% over the period of 2017 - 2023 (11/30/2017) Source : //www.prnewswire.com/news-releases/the-global-business-process-management-market-is-expected-to-grow-with-a-cagr-of-12-over-the-period-of-2017---2023-300564841.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_81',
         u'Global data center storage market- strategic assessment and forecast till 2021 (11/30/2017) Source : //www.prnewswire.com/news-releases/global-data-center-storage-market--strategic-assessment-and-forecast-till-2021-300564753.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_82',
         u'The oil and gas cloud applications market size is expected to grow from usd 3.33 billion in 2017 to usd 5.68 billion by 2022 (11/30/2017) Source : //www.prnewswire.com/news-releases/the-oil-and-gas-cloud-applications-market-size-is-expected-to-grow-from-usd-333-billion-in-2017-to-usd-568-billion-by-2022-300564380.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_83',
         u'The global telecom order management market size is expected to grow from usd 1.96 billion in 2017 to usd 3.22 billion by 2022 (11/30/2017) Source : //www.prnewswire.com/news-releases/the-global-telecom-order-management-market-size-is-expected-to-grow-from-usd-196-billion-in-2017-to-usd-322-billion-by-2022-300564362.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_84',
         u'The global aot market size is expected to grow from usd 7.19 billion in 2017 to usd 27.78 billion by 2022 (11/30/2017) Source : //www.prnewswire.com/news-releases/the-global-aot-market-size-is-expected-to-grow-from-usd-719-billion-in-2017-to-usd-2778-billion-by-2022-300564333.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_85',
         u'The market for egrc is expected to grow from usd 22.14 billion in 2017 to usd 43.87 billion by 2022 (11/29/2017) Source : //www.prnewswire.com/news-releases/the-market-for-egrc-is-expected-to-grow-from-usd-2214-billion-in-2017-to-usd-4387-billion-by-2022-300564055.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_86',
         u'Big data and analytics in latin america: telcos adopting big data and analytics tools aiming enhanced customer experience and business productivity (11/29/2017) Source : //www.prnewswire.com/news-releases/big-data-and-analytics-in-latin-america-telcos-adopting-big-data-and-analytics-tools-aiming-enhanced-customer-experience-and-business-productivity-300563983.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_87',
         u'Atscale furthers vision, brings its universal semantic layer to the aws cloud (11/29/2017) Source : //www.prnewswire.com/news-releases/atscale-furthers-vision-brings-its-universal-semantic-layer-to-the-aws-cloud-300563000.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_89',
         u'The global in-memory computing market is forecasted to grow at a cagr of 36.72% during the period 2017-2021 (11/29/2017) Source : //www.prnewswire.com/news-releases/the-global-in-memory-computing-market-is-forecasted-to-grow-at-a-cagr-of-3672-during-the-period-2017-2021-300563479.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_90',
         u'The global advanced analytics market is forecasted to grow at a cagr of 9.39% during the period 2017-2021 (11/28/2017) Source : //www.prnewswire.com/news-releases/the-global-advanced-analytics-market-is-forecasted-to-grow-at-a-cagr-of-939-during-the-period-2017-2021-300563173.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_91',
         u'The healthcare analytics market is expected to reach usd 29.84 billion by 2022 from usd 8.92 billion in 2017, at a cagr of 27.3% (11/28/2017) Source : //www.prnewswire.com/news-releases/the-healthcare-analytics-market-is-expected-to-reach-usd-2984-billion-by-2022-from-usd-892-billion-in-2017-at-a-cagr-of-273-300562967.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_92',
         u'The global cognitive analytics market size is expected to reach $15.1 billion by 2023 (11/28/2017) Source : //www.prnewswire.com/news-releases/the-global-cognitive-analytics-market-size-is-expected-to-reach-151-billion-by-2023-300562836.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_93',
         u'The global retail sourcing and procurement market is expected to reach usd 2.74 billion by 2025 (11/28/2017) Source : //www.prnewswire.com/news-releases/the-global-retail-sourcing-and-procurement-market-is-expected-to-reach-usd-274-billion-by-2025-300562672.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_94',
         u'Healthcare analytics/medical analytics market 27.3% cagr to 2022 led by north america - reportsnreports (11/28/2017) Source : //www.prnewswire.com/news-releases/healthcare-analyticsmedical-analytics-market-273-cagr-to-2022-led-by-north-america---reportsnreports-660521093.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_95',
         u'Barmak meftah joins 4iq board of directors (11/28/2017) Source : //www.prnewswire.com/news-releases/barmak-meftah-joins-4iq-board-of-directors-300562426.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_96',
         u'Centage corporation appoints software industry veteran ken marshall as interim ceo (11/28/2017) Source : //www.prnewswire.com/news-releases/centage-corporation-appoints-software-industry-veteran-ken-marshall-as-interim-ceo-300562287.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_97',
         u'Attunity launches modern data integration platform on aws marketplace (11/28/2017) Source : //www.prnewswire.com/news-releases/attunity-launches-modern-data-integration-platform-on-aws-marketplace-660480573.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_98',
         u'The global visual analytics market is expected to grow from usd 2.57 billion in 2017 to usd 6.51 billion by 2022, at a compound annual growth rate (cagr) of 20.4% (11/27/2017) Source : //www.prnewswire.com/news-releases/the-global-visual-analytics-market-is-expected-to-grow-from-usd-257-billion-in-2017-to-usd-651-billion-by-2022-at-a-compound-annual-growth-rate-cagr-of-204-300562281.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_99',
         u'The global data migration market size is expected to grow from usd 5.14 billion in 2017 to usd 11.49 billion by 2022, at a compound annual growth rate (cagr) of 17.5% (11/27/2017) Source : //www.prnewswire.com/news-releases/the-global-data-migration-market-size-is-expected-to-grow-from-usd-514-billion-in-2017-to-usd-1149-billion-by-2022-at-a-compound-annual-growth-rate-cagr-of-175-300562129.html@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_prnews_100',
         u'Excel4apps Introduces GL Wand for PeopleSoft as an Alternative to PS/nVision for Simplified Self-Service Reporting. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/excel4apps-introduces-gl-wand-for-peoplesoft-as-an-alternative-to-ps-nvision-for-simplified-self-service-reporting@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_1',
         u'Determine, Inc. to Present at the CPO Focus Summit Conference. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/determine-inc-to-present-at-the-cpo-focus-summit-conference@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_2',
         u'Secure-24 Named to Computerworld\u2019s 2017 List of 100 Best Places to Work in IT. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/secure-24-named-to-computerworld-s-2017-list-of-100-best-places-to-work-in-it@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_3',
         u'SNS FiRe Conference Names Aptage a 2017 FiReStarter Company. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/sns-fire-conference-names-aptage-a-2017-firestarter-company@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_4',
         u'Global Data Asset Management Market: Rising Focus on Digital Asset Organizations to Boost Adoption in Enterprise Sector, says. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/global-data-asset-management-market-rising-focus-on-digital-asset-organizations-to-boost-adoption-in-enterprise-sector-says@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_5',
         u'Supply Chain Analytics Market Size to Reach $9.87 Billion by 2025: Grand View Research, Inc.. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/supply-chain-analytics-market-size-to-reach-9-87-billion-by-2025-grand-view-research-inc@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_6',
         u'Cognitive Systems, Content Analytics and Discovery Software Market: Rising Usage of Artificial Intelligence Key to Growth, says. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/cognitive-systems-content-analytics-and-discovery-software-market-rising-usage-of-artificial-intelligence-key-to-growth-says@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_7',
         u'Hothead Games Fuels Business Growth With NetSuite OneWorld. ( 6/14/2017 ) Source : https://www.bloomberg.com/press-releases/2017-06-14/hothead-games-fuels-business-growth-with-netsuite-oneworld-j3x07qst@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1512983708213_bloomberg_8'
    ]
    # with open("tatasteel.json", "r") as rj:
        # news_list = json.load(rj)
    company_name = "oracle corporation"
    stripped_company_name = "oracle"
    news_heading_list = NewsHeadingRelevancy().main(news_list, company_name, stripped_company_name)
