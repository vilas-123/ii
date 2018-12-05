import re
import time
import datetime
import traceback
import json
import gearman
import base64
import MySQLdb
from copy import deepcopy
from pymongo import MongoClient

class OpportunityMailer(object):

    def __init__(self):
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.opportunitymailer = self.sfdc_database["OpportunityMailer"]
        self.db = MySQLdb.connect("localhost", "root", "tataDB@12", "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()
        self.gm_client = gearman.GearmanClient(["localhost:4730"])
        self.id_count = 0

    def getHeaderHtml(self, data):
        # owner_name = data["opp_owner_name"]
        account_name = data["account_name"]
        opportunity_name = data["opportunity_name"]
        opportunity_redirection = data["opportunity_redirection"]
        first_msg = data["data_request"]["message"] if data.get("data_request","") else "You have an update for the following opportunity."
        header_text = data["data_request"]["header"] if data.get("data_request","") else "ASMI OPPORTUNITY INSIGHTS"

        now = datetime.datetime.now()
        date_txt = now.strftime("%a") +", " + str(now.day) + " "+ now.strftime("%b") + " "+ str(now.year)

        html_text = """

        <!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN" "http://www.w3.org/TR/html4/loose.dtd">

<html lang="en">
<head>

  <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="X-UA-Compatible" content="IE=edge">

  <title></title>

  <style type="text/css">

  </style>
</head>
<body style="margin:0; padding:0; background-color:#F2F2F2;color: #212121;
line-height: 24px;
font-size: 16px;
font-weight: normal;
font-family: regular-font;">
  <table width="640" cellpadding="0" cellspacing="0" border="0" style="font-family:helvetica,sans-serif;margin: 0 auto;">
    <tr>
      <td height="10" style="font-size:10px; line-height:10px;">&nbsp;</td>
    </tr>
    <tr>
      <td  valign="top">

        <table width="600" cellpadding="0" cellspacing="0" border="0"  style="margin:0; padding:0; background-color:#fff;">
          <tr>
            <td align="center" valign="middle" style="padding-bottom: 14px;
            padding-top: 14px;">
             <img src="{tata_communications_logo}"  alt="tata_communications_logo" width="100px">
            </td>
            <td align="center" valign="middle" style="padding-bottom: 14px;
            padding-top: 14px;"">
              <span style="font-weight: 600;font-size: 14px;letter-spacing: 0.4px">""" + header_text + """</span><br><span style="font-size: 12px;line-height: 14px;">"""+ date_txt +"""</span>
            </td>
            <td align="center" valign="middle" style="padding-bottom: 14px;
            padding-top: 14px;">
              <img src="{asmi_logo}" alt="asmi_logo" width="100px">
            </td>
          </tr>
        </table>

        <table width="600" cellpadding="0" cellspacing="0" border="0"  style="margin:0; padding:0;background: #262d7d">
          <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="left" valign="middle" width="100%" style=" padding-bottom: 10px;
             padding-top: 10px;">
              <p style="font-weight: 400;color: #fff;padding-bottom: 10px;
               padding-top: 10px;margin:0">
                <span style="font-weight: 600">Hey,</span><br>
                <span>""" + first_msg + """</span>
              </p>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>


          <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="left" valign="middle" width="95%" style="padding: 10px;
             padding-top: 10px;background: #fff;">

              <table style="width:100%;background: #fff;float: left;padding: 18px 0;border-radius: 4px;" float="left">
              <tbody>
              <tr>
                <td width="132px">
                    <a style="text-decoration:none;" href=" """ + opportunity_redirection + """ " traget="_blank">
                    <div float="left" style="float: left; padding-left: 10px">
                      <img src="{company_logo}"  alt="company_logo" width="128px" height="128px">
                    </div>
                    </a>
                </td>
                <td>
                    <a style="text-decoration:none;" href=" """ + opportunity_redirection + """ " traget="_blank">
                    <div float="left" style="float:left;padding-left: 14px">
                      <p  style="padding-bottom: 12px;margin: 0;padding:0; color:#212121">""" + account_name + """</p>
                      <p style="margin: 0;padding:0">
                        <span style="font-size: 14px;font-weight: 400;color: #908c8c;line-height: 10px;padding-bottom: 2px;display: inline-block;">Opportunity Name</span><br>
                        <span style="color:#212121;">""" + opportunity_name + """</span>
                      </p>
                    </div>
                    </a>
                </td>
              </tr>
              </tbody>
              </table>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>
        """
        return html_text


    def getRecommendationHtml(self, statement_type, statement_list, count):
        if statement_type == "analyst":
            header = "Analyst Recommendations"
        else:
            header = "Key Insights"
        html_text = """
        <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="left" valign="middle" width="100%" style="padding-bottom: 10px;padding-top: 10px;">
              <div  style="width:95%;background:transparent;float: left;padding: 14px;border-radius: 4px;border: 1px solid #fff;margin: 10px 0;position: relative;">
                <div style="
                padding: 5px 5px;
                font-weight: 600;
                letter-spacing: 0.4px;
                color: #fff;">"""+ header +""" <span class="count">("""+ count +""")</span></div>


        """
        for statement_dict in statement_list:
            html_text += """
                  <div style=" padding: 6px;
                   padding-left: 5px;
                   position: relative;">

                  <div>

                   <a style="text-decoration:none" href=" """+statement_dict["redirection_link"] +""" " traget="_blank"> <p style="margin: 0;font-size: 14px;
                   font-weight: 400;
                   letter-spacing: 0.2px;
                   line-height: 18px;
                   padding-bottom: 4px;
                   color: #fff;">""" + " - " + statement_dict["statement"]+ """</p> </a> """
            if statement_type == "analyst":
                html_text += """
                    <span style="color: #aa9cc6;
                    font-size: 12px;
                    font-weight: 400;">""" + statement_dict["date"] + """</span><br>
                    """
            html_text += """

                  </div>
                  </div>
                  """

        html_text += """

            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>
        """

        return html_text

    def getWidgetHtml(self, widgets):
        html_text = """

        <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="left" valign="middle" width="100%" style="padding-bottom: 10px;
             padding-top: 10px;">
             <table style="width: 98%;margin-left:2%;">
             <tbody style="width:100%;">
        """
        bi_chunks = [widgets[i:i + 2] for i in range(0, len(widgets), 2)]
        for chunk in bi_chunks:
            html_text += """<tr style="width:100%">"""
            for widget in chunk:
                html_text += """<td style="font-size: 14px;font-weight: 600;color: #fff;width:43%;float:left;margin-right:2%;margin-bottom:10px;background:#291f5c;padding: 12px;border-radius: 4px;height: 20px;
    vertical-align: middle;">""" + """<a style="text-decoration:none;font-size: 14px;font-weight: 600;color: #fff;width:100%;vertical-align: middle;" href=" """ + widget["redirection_link"] +""" " traget="_blank">""" + widget["name"] + """</a></td>"""
            html_text += """</tr>"""

        # widgets = iter(widgets)
        # for widget in widgets:
        #     if widget:
        #         html_text += """
        #         <div style="width: 280px;
        #         float: left;">
        #         <a style="text-decoration:none" href=" """+widget["redirection_link"] +""" " traget="_blank">
        #           <div style="margin-left: 4px !important;
        #            background-color: #291f5c !important;
        #            padding: 12px;
        #            margin: 5px;
        #            border-radius: 4px;">
        #             <p  style="font-size: 14px;font-weight: 600;color: #fff;line-height: 18px;margin: 0;">"""+ widget["name"] +"""</p>
        #           </div>
        #         </a>
        #         </div>
        #         """
        html_text += """
            </tbody>
            </table>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>
        """

        return html_text

    def getFooterHtml(self, data):
        server_path = data["server_path"]
        html_text = """
        <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="center" valign="middle" width="100%">
              <p style="color:#fff;margin: 14px 0;font-weight: 300;font-size: 14px">For more informtion please visit :<a href='""" + server_path + """/ui/v2' style="color:#6170b2">&nbsp;ASMI&nbsp;</a></p>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>

          <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="center" valign="middle" width="100%" style="padding-bottom: 10px;
             padding-top: 10px;">
              <p style="color:#fff;margin: 14px 0;font-weight: 300;font-size: 12px">
                Help us make this newsletter even cooler..!!<br>
                Leave your feedback at <a href="mailto:marketing.insights@tatacommunications.com" style="color: #8a93f9;font-size: 12px;font-weight: bold;letter-spacing: 0.4px;">
                  marketing.insights@tatacommunications.com
                </a><br>
              </p>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>

        </table>

              </td>
            </tr>
            <tr>
              <td height="10" style="font-size:10px; line-height:10px;">&nbsp;</td>
            </tr>
          </table>"""
        return html_text

    def saveOpportunityMailer(self, mailer_details, data):
        data_to_save = deepcopy(mailer_details)
        data_to_save["html_text"] = self.modify_html(data_to_save["html_text"], data, "preview")
        data_to_save["sent_time"] = int(time.time()*1000)
        self.opportunitymailer.insert(data_to_save)

    def getNewID(self):
        self.id_count +=1
        txt = str(round(time.time() * 1000)) + "_" + str(self.id_count)
        return str(base64.b64encode(txt))

    def updateEmailTrackerDB(self, mail_id):
        query = "INSERT INTO emailTracker (id, status) VALUES ('" + mail_id + "', 'no');"
        self.cursor.execute(query)
        self.db.commit()

    def getDummyData(self):
        data = {}
        with open("emailer_sample_data.json", "r") as f:
            data = json.load(f)
        return data

    def modify_html(self, html_text, data, call_type, track_mail=False):
        try:
            server_path = data["server_path"]
            images_path_mapping = {
                "asmi_logo": "cid:asmi_logo" if call_type == "send" else (server_path + "/images/opportunityMailer/asmiLogo.png"),
                "tata_communications_logo": "cid:tata_communications_logo" if call_type == "send" else (server_path + "/images/opportunityMailer/tataLogo.png"),
                "company_logo": "cid:company_logo" if call_type == "send" else (server_path + "/" + data["logo_path"])
                }
            html_text = html_text.format(**images_path_mapping)
            if track_mail:
                dummy_table = "<table><tbody><tr><td>"
                tracker_img = '<img src="https://asmiuat.com/open_tracker/email_tracker.php?id=' + data["id"] + '" width="0" height="0" style="display:none;"/>'
                close_dummy_table = "</td></tr></tbody></table>"
                html_text += dummy_table + tracker_img + close_dummy_table
            if call_type != "send":
                html_text = re.sub(r"href=(?:\"|\').+?(?:\"|\')"," ", html_text)
        except Exception as e:
            print "Error in modify_html:\n", traceback.format_exc(), e
        html_text += """</body></html>"""
        return html_text

    def main(self, data):
        preview_html = ""
        mailer_details = {}
        # mailer_details["id"] = self.getNewID()
        mailer_details["id"] = data["id"]
        html_text = self.getHeaderHtml(data)
        if "asmi_statements" in data and data["asmi_statements"]:
            html_text += self.getRecommendationHtml("asmi", data["asmi_statements"], str(data.get("asmi_statement_count", "")))
        if "analyst_recommendations" in data and data["analyst_recommendations"]:
            html_text += self.getRecommendationHtml("analyst", data["analyst_recommendations"], str(data.get("analyst_recommendations_count", "")))
        if "widgets" in data and data["widgets"]:
            html_text += self.getWidgetHtml(data["widgets"])
        html_text += self.getFooterHtml(data)

        if data["call_type"] == "send":
            mailer_details["html_text"] = html_text
            mailer_details["data_received"] = data
            mailer_details["toaddrs_dict"] = data["toaddrs_dict"]
            mailer_details["subject"] = "Opportunity Insights for " + data["opportunity_name"] + "|" + data["account_name"]
            self.saveOpportunityMailer(mailer_details, data)
            self.updateEmailTrackerDB(mailer_details["id"])
            image_dict = {
                "asmi_logo": "web/images/opportunityMailer/asmiLogo.png",
                "tata_communications_logo": "web/images/opportunityMailer/tataLogo.png",
                "company_logo": "web/" + data["logo_path"]
                }
            send_dict = {
                "html_txt": self.modify_html(mailer_details["html_text"], data, "send", track_mail=True),
                "toaddrs_dict": mailer_details["toaddrs_dict"],
                "subject": mailer_details["subject"],
                "image_dict": image_dict
                }

            # send_dict["toaddrs_dict"] = {'cc': ['sanjeev.nair2@tatacommunications.com'], 'to': ['shashank@lightinfosys.com']}
            print "Sending Mail to: ", send_dict["toaddrs_dict"]
            self.gm_client.submit_job('smtp_mailer_worker', json.dumps(send_dict), background=True)
            print "Mail Sent..!!"
        preview_html = self.modify_html(html_text, data, "preview")
        return preview_html

    def send_data_request_mail(self, data):
        try:
            message = """<a href="mailto:{email}" style="color: #8a93f9; font-weight: bold;letter-spacing: 0.4px;">{person_name}</a> has requested data for {widget_name} on the following opportunity.""".format(
                email=data["email"],
                person_name=data["username"].title(),
                widget_name=data["widget_name"])
            data["data_request"] = {
                "header": "ASMI DATA REQUESTS",
                "message": message
                }
            html_text = self.getHeaderHtml(data)
            html_text += self.getFooterHtml(data)
            image_dict = {
                "asmi_logo": "web/images/opportunityMailer/asmiLogo.png",
                "tata_communications_logo": "web/images/opportunityMailer/tataLogo.png",
                "company_logo": "web/" + data["logo_path"]
                }
            send_dict = {
                "html_txt": self.modify_html(html_text, data, "send"),
                "toaddrs_dict": data["toaddrs_dict"],
                "subject": "Data Request on " + data["opportunity_name"] + "|" + data["account_name"],
                "image_dict": image_dict
                }
            print "Sending Mail to: ", send_dict["toaddrs_dict"]
            self.gm_client.submit_job('smtp_mailer_worker', json.dumps(send_dict), background=True)
            print "Mail Sent..!!"
        except Exception as e:
            print "Error in send_data_request_mail:\n", traceback.format_exc(), e

if __name__ == '__main__':
    obj = OpportunityMailer()
    obj.main()
    # data = obj.getDummyData()
    # obj.main(data)
