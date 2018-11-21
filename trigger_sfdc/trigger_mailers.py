import time
import datetime
import json
import traceback
import gearman
from pymongo import MongoClient
from unidecode import unidecode

class MailerTrigger(object):

    def __init__(self):
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.sfdc_opp_tracking_data = self.sfdc_database["SFDCTriggerData"]

        self.gm_client = gearman.GearmanClient([ "localhost:4730" ])

        self.server_path = 'http://52.163.95.175:7054/'
        self.server_path = 'https://asmiuat.com/'
        self.landing_page_path = self.server_path + "ui/v2"

        self.region_mapping = {
            "Americas": ["Americas", "NAM"],
            "Europe": ["Europe"],
            "India": ["India", "Mumbai"],
            "APAC": ["APAC", "Asia", "SEA/ANZ", "Sri Lanka"],
            "MECAA": ["Africa","IMEA", "MENA", "South Africa", "MECAA", "MECCA"],
            "GSI": ["GSI"],
            "Other"	: ["Other","Others"]
        }
        self.nofity_change_type = ["opp owner change", "stage change", "new opp added", "new prod added"]

        self.sendMailersRegionWise = {
            "Americas": {
                "to": ["Praveen.Tripathi@tatacommunications.com", "Sugandh.Srivastava@tatacommunications.com", "Sakshi.Bakshi@tatacommunications.com"],
                "cc": ["Raunaq.Bathija@tatacommunications.com"],
                "names": ["Sakshi","Praveen","Sugandh"]
                },
            "Europe":{
                "to": ["Pallavi.Chauhan@tatacommunications.com", "Neeraj.Jain@tatacommunications.com"],
                "cc": ["Siddharth.Gautam@tatacommunications.com"],
                "names": ["Pallavi","Neeraj"]
                },
            "India": {
                "to": ["Saptarshi.Mitra@tatacommunications.com", "Rakesh.Kumar8@tatacommunications.com"],
                "cc": ["Shernia.Sawhney@tatacommunications.com"],
                "names": ["Saptarshi","Rakesh"]
                },
            "APAC": {
                "to": ["Ankita.Sinha2@tatacommunications.com", "Aritro.Chatterjee@tatacommunications.com"],
                "cc": ["Shernia.Sawhney@tatacommunications.com"],
                "names": ["Ankita","Aritro"]
                },
            "MECAA": {
                "to": ["Arihant.Arora@tatacommunications.com"],
                "cc": ["Shernia.Sawhney@tatacommunications.com"],
                "names": ["Arihant"]
                }
        }
        self.test = {
                "to": ["sanjeev.nair2@tatacommunications.com"],
                "cc" : ["shashank@lightinfosys.com"]
                }

        self.bid_order= [ "CAT 4","CAT 3","CAT 1-2", "CAT 1", None ]
        self.required_stage = ["Identified Opportunity", "Proposal Sent", "Qualified Opportunity", "Short listed", "Shortlisted", "Verbal Agreement"]

    def getQuery(self, region, stage, opp_change_type = False ,bid = "", stage_update = False, product_update = False , owner_update = False):
        query = {"Type" : "New Order", "Opportunity_Owner_s_Region__c": {"$in" :self.region_mapping[region]}}
        if bid:
            query["Order_Category__c"] = bid
        if stage:
            query["StageName"] = {"$in" : self.required_stage}
        if opp_change_type:
            query["opportunity_inserted"] = True
        else:
            query["opportunity_inserted"] = False
        if stage_update:
            query["products_inserted"] =  None
            query["$and"] = [{"opportunity_updated.field" : "StageName" }, {"opportunity_updated.field" : {"$ne": "Opportunity_Owner_Name__c"}}]
        elif product_update:
            query["products_inserted"] = {"$ne": None}
            query["opportunity_updated.field"] = {"$ne": "Opportunity_Owner_Name__c"}
        elif owner_update:
            query["opportunity_updated.field"] = "Opportunity_Owner_Name__c"

        return query

    def getOpportunities(self, region, data, category):
        data[region][category] = []
        limit_count = 2
        for stage in [True, False]:
            for bid in self.bid_order:
                if category == "OwnerChange":
                    query = self.getQuery(region,stage, False, bid, False, False, True)
                elif category == "ProductsAdded":
                    query = self.getQuery(region,stage, False, bid, False, True, False)
                elif category == "StageChange":
                    query = self.getQuery(region,stage, False, bid, True, False, False)
                elif category == "NewOpportunity":
                    query = self.getQuery(region,stage, True, bid)
                if region in ["MECAA" ]:
                    print query
                records = self.sfdc_opp_tracking_data.find(query).limit(limit_count)
                if records:
                    for record in records:
                        if len(data[region][category] ) < limit_count:
                            del record["_id"]
                            data[region][category].append(record)
                    if len(data[region][category] ) == limit_count:
                        break
            if len(data[region][category] ) == limit_count:
                        break
        return data

    def getHeaderHtml(self, region):
        now = datetime.datetime.now()
        date_txt = now.strftime("%a") +", " + str(now.day) + " "+ now.strftime("%b") + " "+ str(now.year)
        html_txt = """
         <!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title></title>
  <meta http-equiv="X-UA-Compatible" content="IE=edge" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />

  <style type="text/css">
  * {margin: 0px; padding: 0px; border:0px; box-sizing: border-box;}
  table {border:0px;}
  </style>

</head>
<body>

  <table border="0" cellpadding="0" cellspacing="0" style="width: 700px; font-family: Helvetica, sans-serif;font-size: 14px; margin:20px auto;">
    <tbody>
    <tr>
      <td>
        <table border="0" cellpadding="0" cellspacing="0" width="100%" style="border-bottom: 1px solid #DAD6E7; padding:10px 0px;">
          <tbody>
            <tr>
              <td align="left"><img src=" """+ self.server_path + """images/opportunityMailer/tataLogo.png"></td>
              <td align="right"><img src=" """+ self.server_path + """images/opportunityMailer/asmiLogo.png"></td>
            </tr>
          </tbody>
        </table>
      </td>
    </tr>
    <tr>
      <td style="padding: 20px; text-align: center; font-size: 16px; font-weight:600;">
        Opportunity update for """+ region + """<br/>
        <div style="font-size: 14px; font-weight: normal; padding: 5px 0px;">"""+ date_txt +"""</div>
      </td>
    </tr>
    <tr>
      <td style="padding: 15px; color:#fff;
background: #5c368d; background: -moz-linear-gradient(left, #5c368d 0%, #262d7d 70%); background: -webkit-linear-gradient(left, #5c368d 0%,#262d7d 70%); background: linear-gradient(to right, #5c368d 0%,#262d7d 70%); filter: progid:DXImageTransform.Microsoft.gradient( startColorstr='#5c368d', endColorstr='#262d7d',GradientType=1 );">
        <table border="0" cellpadding="0" cellspacing="0" width="100%">
          <tbody>
            <tr>
              <td align="left">
                <div style=" font-weight: 600; line-height: 28px; font-size: 16px;">Hi """ + self.join_list(self.sendMailersRegionWise[region]["names"]) + """,</div>
                <span style="font-size: 14px;">You have an update!</span>
              </td>
            </tr>

        """
        return html_txt

    def getNewOppHtml(self, opp_data):
        html_txt = """

        <tr>
              <td style="padding: 40px 0;">
                <table border="0" cellpadding="0" cellspacing="0" width="100%">
                  <tbody>
                    <tr>
                      <td style="padding-bottom: 5px;">
                        <table border="0" cellpadding="0" cellspacing="0" width="100%">
                  <tbody>
                    <tr>
                      <td style="width: 18px;"><div style="width: 10px; height: 10px; border-radius: 50%; background: #E85280;"></div></td>
                      <td style="font-weight: 600; font-size:16px;">New Opportunities</td>
                      <td align="right"><a href=""" + self.landing_page_path + """ target="_blank" style="padding: 8px 15px; border-radius: 2px; border:1px solid #fff; color:#fff; text-decoration: none; display: inline-block; float:right; font-size: 12px;">View all</a></td>
                    </tr>
                  </tbody>
                </table>
                      </td>
                    </tr>

        """
        for opp in opp_data:
            opp_link = self.landing_page_path + "/#/show-opportunities/" + opp["AccountId"] + "/" + opp["Id"]
            html_txt += """

            <tr>
                      <td style="padding: 5px background: #291f5c; border-radius: 3px;;">
                        <a href=" """ + opp_link + """ " target="_blank" style="width: 100%; padding: 15px 10px; background: #291f5c; border-radius: 3px; overflow: hidden; display: block; color:#fff; text-decoration: none;">
                          <table border="0" cellpadding="0" cellspacing="0" width="100%">
                            <tbody>
                              <tr>
                                <td valign="top" style="width: 15px; padding-top:5px;">
                                  <div style="width: 8px; height: 8px; border-radius: 50%; background: rgba(255, 255, 255,0.3)"></div>
                                </td>
                                <td>
                                  <div style="font-size: 16px;">""" + opp["Name"] + """</div>
                                  <div style="color: #6790FA; line-height: 28px; padding: 10px 0 0px 0; font-size: 12px;">Owner</div>
                                  <div style="padding-bottom: 15px;">""" + opp["Opportunity_Owner_Name__c"] +"""</div>
                                  <div><img src=" """ + self.server_path + """images/opportunityMailer/arrow.png"></div>
                                </td>
                              </tr>
                            </tbody>
                          </table>
                        </a>
                      </td>
                    </tr>

            """

        html_txt += """
           </tbody>
                </table>
              </td>
            </tr><!-- first news ends -->

        """

        return html_txt

    def getChangeOppHtml(self, opp_change_title, opp_change_key, opp_data):
        html_txt = """
        <tr>
              <td style="padding: 40px background: #291f5c; border-radius: 3px;;">
                <table border="0" cellpadding="0" cellspacing="0" width="100%">
                  <tbody>
                    <tr>
                      <td style="padding-bottom: 5px;">
                        <table border="0" cellpadding="0" cellspacing="0" width="100%">
                          <tbody>
                            <tr>
                              <td style="width: 18px;"><div style="width: 10px; height: 10px; border-radius: 50%; background: #E85280;"></div></td>
                              <td style="font-weight: 600; font-size:16px;">"""+opp_change_title+ """</td>
                              <td align="right"><a href=""" + self.landing_page_path + """ target="_blank" style="padding: 8px 15px; border-radius: 2px; border:1px solid #fff; color:#fff; text-decoration: none; display: inline-block; float:right; font-size: 12px;">View all</a></td>
                            </tr>
                          </tbody>
                </table>
                      </td>
                    </tr>

        """
        for opp in opp_data:
            opp_link = self.landing_page_path + "/#/show-opportunities/"+ opp["AccountId"]+ "/"+ opp["Id"]
            html_txt += """
              <tr>
                      <td style="padding: 5px 0;">
                        <a href=" """+ opp_link +""" " target="_blank" style="width: 100%; padding: 15px 10px; background: #291f5c; border-radius: 3px; overflow: hidden; display: block; color:#fff; text-decoration: none;">
                          <table border="0" cellpadding="0" cellspacing="0" width="100%">
                            <tbody>
                              <tr>
                                <td valign="top" style="width: 15px; padding-top:5px;">
                                  <div style="width: 8px; height: 8px; border-radius: 50%; background: rgba(255, 255, 255,0.3)"></div>
                                </td>
                                <td>
                                  <div style="font-size: 16px;">"""+ opp["Name"] + """</div>"""

            if opp_change_key in ["Stage", "Products"]:
                if opp_change_key == "Stage":
                    for records in opp["opportunity_updated"]:
                        if records["field"] == "StageName":
                            change_text = """Changed to """+ records["db_value"] +""" from """+ records["updated_value"]
                            break
                else:
                    change_text = ""
                    for product in opp["products_inserted"]:
                        if product["Product_Type__c"]:
                            change_text +=  product["Product_Type__c"] + " "

                html_txt += """<div style="color: #6790FA; line-height: 28px; padding: 10px 0 0px 0; font-size: 12px;">""" + opp_change_key + """</div>
                                  <div style="padding-bottom: 15px;">"""+change_text+"""</div>
                                  <div><img src=" """+ self.server_path + """images/opportunityMailer/arrow.png"></div>
                                </td>"""
            if opp_change_key == "Owner":
                html_txt += """
                <div style="color: #6790FA; line-height: 28px; padding: 10px 0 0px 0; font-size: 12px;">Owner</div>
                                  <div style="padding-bottom: 15px;">"""+ opp["Opportunity_Owner_Name__c"] +"""</div>

                """
            else:
                html_txt += """<td valign="center" style="width: 100px;">
                                  <div style="color: #6790FA; line-height: 28px;padding: 10px 0 0px 0; font-size: 12px;">Owner</div>
                                  """+ opp["Opportunity_Owner_Name__c"] +"""
                                </td>"""

            html_txt += """</tr>
                            </tbody>
                          </table>
                        </a>
                      </td>
                    </tr>

            """

        html_txt += """

         </tbody>
                </table>
              </td>
            </tr><!-- first news ends -->

        """

        return html_txt

    def getHtmlFooter(self):
        html_txt = """


            <tr>
              <td style="text-align: center; padding: 0px 0 20px 0; color:#8D99FF; font-size: 14px; line-height: 24px;">
                Help us make this newsletter even cooler..!!<br>
                Leave your feedback at <a href="mailto:marketing.insights@tatacommunications.com" style="color: #8a93f9;font-size: 12px;font-weight: bold;letter-spacing: 0.4px;">
                  marketing.insights@tatacommunications.com
                </a>
              </td>
            </tr>
          </tbody>
        </table>
      </td>
    </tr>
    </tbody>
  </table>

</body>
</html>

        """
        return html_txt


    def getRegionWiseHtml(self, data):
        html_data= {}
        for region in self.sendMailersRegionWise:
            if data[region]:
                html_data[region] = self.getHeaderHtml(region)

                if data[region]["OwnerChange"]:
                    html_data[region] += self.getChangeOppHtml("New Opportunity Owner", "Owner", data[region]["OwnerChange"])
                if data[region]["ProductsAdded"]:
                    html_data[region] += self.getChangeOppHtml("New Products added in exisiting Opportunity", "Products" , data[region]["ProductsAdded"])
                if data[region]["StageChange"]:
                    html_data[region] += self.getChangeOppHtml("Opportunities with change in Stage", "Stage", data[region]["StageChange"])
                if data[region]["NewOpportunity"]:
                    html_data[region] += self.getNewOppHtml( data[region]["NewOpportunity"])

                html_data[region] += self.getHtmlFooter()

        return html_data

    def join_list(self, str_list):
        plain_str = ""
        try:
            str_list = map(lambda x:unidecode(x), str_list)
            str_list = map(lambda x: ' '.join([w.title() if w.islower() else w for w in str(x).split()]),str_list)
            if len(str_list) > 2:
                plain_str = ", ".join(str_list[:len(str_list)-2]) + ", " + " and ".join(str_list[len(str_list)-2:])
            else:
                plain_str = " and ".join(str_list)
        except Exception as e:
            print "Error in join_list:\n", traceback.format_exc(), e
            plain_str = "".join(str_list[:1])
        plain_str = plain_str.replace("_", " ")
        return plain_str.strip()

    def handle_utf8_ascii(self, mail_text):
        try:
            mail_text = unidecode(mail_text)
        except Exception as e:
            try:
                mail_text = mail_text.encode("utf8")
            except Exception as e:
                pass
        return mail_text

    def main(self):
        data = {}
        for region in self.sendMailersRegionWise:
            data[region] = {}
            for category in ["OwnerChange","ProductsAdded", "StageChange", "NewOpportunity"]:
                data = self.getOpportunities(region, data, category)
        html_data = self.getRegionWiseHtml(data)

        for region, toaddrs_dict in self.sendMailersRegionWise.items():
            if region in html_data and html_data[region]:
                mailer_data = {"html_txt": self.handle_utf8_ascii(html_data[region]), "toaddrs_dict": toaddrs_dict, "subject": "Opportunity Updates - {}".format(region)}
                # mailer_data["toaddrs_dict"] = self.test
                print json.dumps(mailer_data, indent = 4)
                print "\n\n\n\n"
                # job = self.gm_client.submit_job('smtp_mailer_worker', json.dumps(mailer_data))

if __name__ == '__main__':
    obj = MailerTrigger()
    obj.main()
