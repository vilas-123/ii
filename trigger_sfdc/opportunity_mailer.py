import time
import datetime
import json
import gearman
import base64
import MySQLdb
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
        self.server_path = 'http://52.163.95.175:7054/'
        self.server_path = 'https://asmiuat.com/'
        self.id_count = 0

    def getHeaderHtml(self, owner_name, logo_link, account_name, opportunity_name, mail_id =""):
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
    body{
      color: #212121;
      line-height: 24px;
      font-size: 16px;
      font-weight: normal;
      font-family: regular-font;
      background: #fff;
    }
    .wrapper{
      margin: 0 auto;
    }
    .blue-bg{
      background: linear-gradient(to left, #262d7d, #5c368d);
    }
    .py-10{
      padding-bottom: 10px;
      padding-top: 10px;
    }
    .py-14{
      padding-bottom: 14px;
      padding-top: 14px;
    }
    .m-0{
      margin: 0;
    }
    .p-0{
      padding: 0;
    }
    .relative{
      position: relative;
    }
    .absolute{
      position: absolute
    }
    .date{
      color: #aa9cc6;
      font-size: 12px;
      font-weight: 400;
    }
    .list-dis{
      font-size: 14px;
      font-weight: 400;
      letter-spacing: 0.2px;
      line-height: 18px;
      padding-bottom: 4px;
      color: #fff;
    }
    .block-lable{
      top: -12px;
      left: 14px;
      padding: 0px 5px;
      font-weight: 600;
      letter-spacing: 0.4px;
      color: #fff;
      background: linear-gradient(to left, #4b3388, #5c368d);
    }
    .recommend-list{
      padding: 6px;
      padding-left: 30px;
      position: relative;
    }
    .dot{
      display: inline-block;
      border-radius: 50%;
      background-color: #e95180!important;
      width: 8px;
      height: 8px;
      position: absolute;
      left: 12px;
      top: 12px;
    }
    .arrow-img{
      margin-top: 10px;
    }
    .col-6{
      width: 50%;
      float: left;
    }
    .green-ng{
      background-color: #291f5c !important;
    }
    .lightblue-bg{
      background-color: #291f5c !important;
    }

    .col-12{
      width: 100%;
      float: left;
    }
    .mr-0{
      margin-right: 0 !important;
    }
    .ml-0{
      margin-left: 0 !important;
    }
    .inner-section{
        padding: 12px;
        margin: 5px;
        border-radius: 4px;
    }
  </style>
</head>
<body style="margin:0; padding:0; background-color:#F2F2F2;" >
  <table width="640" cellpadding="0" cellspacing="0" border="0" class="wrapper" style="font-family:helvetica,sans-serif">
    <tr>
      <td height="10" style="font-size:10px; line-height:10px;">&nbsp;</td>
    </tr>
    <tr>
      <td  valign="top">

        <table width="600" cellpadding="0" cellspacing="0" border="0" class="container" style="margin:0; padding:0; background-color:#fff;">
          <tr>
            <td align="center" valign="middle" class="py-14">
             <img src="./img/tata.png" alt="" width="100px">
            </td>
            <td align="center" valign="middle" class="py-14">
              <span style="font-weight: 600;font-size: 14px;letter-spacing: 0.4px">ASMI OPPORTUNITY INSIGHTS</span><br><span style="font-size: 12px;line-height: 14px;">"""+ date_txt +"""</span>
            </td>
            <td align="center" valign="middle" class="py-14">
              <img src="./img/asmi-logo.png" alt="" width="100px">
            </td>
          </tr>
        </table>

        <table width="600" cellpadding="0" cellspacing="0" border="0" class="container blue-bg" style="margin:0; padding:0;">
          <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="left" valign="middle" class="py-10" width="100%">
              <p style="font-weight: 400;color: #fff" class="py-10 m-0">
                <span style="font-weight: 600">Hey,</span><br>
                <span>You have an update for the following opportunity.</span>
              </p>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>


          <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="left" valign="middle" class="py-10" width="100%">
              <div style="width:100%;background: #fff;float: left;padding: 18px 0;border-radius: 4px;">
                <div style="float: left; padding-left: 10px">
                  <img src=" """+ logo_link  +""" " alt="company logo" width="100px">
                </div>
                <div style="float:left;padding-left: 14px">
                  <p class="m-0 p-0" style="padding-bottom: 12px;">"""+ account_name +"""</p>
                  <p class="m-0 p-0">
                    <span style="font-size: 14px;font-weight: 400;color: #908c8c;line-height: 10px;padding-bottom: 2px;display: inline-block;">Opportunity Name</span><br>
                    <span>"""+ opportunity_name +"""</span>
                  </p>
                </div>
              </div>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>
        """
        if mail_id:
            tracker_img = '<img src="https://asmiuat.com/open_tracker/email_tracker.php?id='+mail_id+'" width="0" height="0" />'
            html_text += tracker_img

        return html_text


    def getRecommendationHtml(self, statement_type, statement_list, count):
        if statement_type == "analyst":
            header = "Analyst Recommendations"
        else:
            header = "Key Insights"
        html_text = """
        <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="left" valign="middle" class="py-10" width="100%">
              <div class="relative" style="width:100%;background:transparent;float: left;padding: 14px 0;border-radius: 4px;border: 1px solid #fff;margin: 10px 0;">
                <div class="absolute block-lable">"""+ header +""" <span class="count">("""+ count +""")</span></div>


        """
        for statement_dict in statement_list:
            html_text += """
                  <div class="recommend-list">

                  <div>
                  <span class="dot"></span>
                   <a style="text-decoration:none" href=" """+statement_dict["redirection_link"] +""" " traget="_blank"> <p class="list-dis m-0">""" + statement_dict["statement"]+ """</p> </a> """
            if statement_type == "analyst":
                html_text += """
                    <span class="date">""" + statement_dict["date"] + """</span><br>
                    """
            html_text += """
                    <img src="./img/white-arrow.png" alt="" class="arrow-img">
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
            <td align="left" valign="middle" class="py-10" width="100%">

        """
        count = 0
        widgets = iter(widgets)
        for widget in widgets:
            html_text += """
            <div class="relative col-12">
            """
            count +=1
            if count % 2 == 0:
                class_type_1 = "inner-section green-ng ml-0"
                class_type_2 = "inner-section lightblue-bg ml-0"
            else:
                class_type_1 = "inner-section lightblue-bg ml-0"
                class_type_2 = "inner-section green-ng ml-0"

            next_widget = next(widgets, {})
            if widget:
                html_text += """
                <div class="col-6">
                <a style="text-decoration:none" href=" """+widget["redirection_link"] +""" " traget="_blank">
                  <div class=" """+ class_type_1 +""" ">
                    <p class="m-0" style="font-size: 14px;font-weight: 600;color: #fff;line-height: 18px;">"""+ widget["name"] +"""</p>
                  </div>
                </a>
                </div>
                """
            if next_widget:
                html_text += """
                <div class="col-6">
                <a style="text-decoration:none" href=" """+next_widget["redirection_link"] +""" " traget="_blank">
                  <div class=" """+ class_type_2 +""" ">
                    <p class="m-0" style="font-size: 14px;font-weight: 600;color: #fff;line-height: 18px;">"""+ next_widget["name"] +"""</p>
                  </div>
                </a>
                </div>
                """

            html_text += """
            </div>
            """
        html_text += """
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>
        """

        return html_text

    def getFooterHtml(self):
        html_text = """
        <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="center" valign="middle" width="100%">
              <p style="color:#fff;margin: 14px 0;font-weight: 300;font-size: 14px">For more informtion please visit :<a href="https://asmiuat.com/ui/v2" style="color:#6170b2">&nbsp;ASMI&nbsp;</a></p>
            </td>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
          </tr>

          <tr>
            <td width="10px" style="font-size:10px; line-height:10px;padding: 0 4px">&nbsp;</td>
            <td align="center" valign="middle" class="py-10" width="100%">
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
  </table>
</body>
</html>
        """
        return html_text

    def saveOpportunityMailer(self, mailer_details):
        mailer_details["sent_time"] = int(time.time()*1000)
        self.opportunitymailer.insert(mailer_details)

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

    def main(self, data):
        mailer_details = {}
        mailer_details["id"] = self.getNewID()
        logo_link = self.server_path + data["logo_path"]
        if data["call_type"] == "send":
            html_text = self.getHeaderHtml(data["opp_owner_name"], logo_link, data["account_name"],data["opportunity_name"], mailer_details["id"])
        else:
            html_text = self.getHeaderHtml(data["opp_owner_name"], logo_link, data["account_name"],data["opportunity_name"])
        if "asmi_statements" in data and data["asmi_statements"]:
            html_text += self.getRecommendationHtml("asmi", data["asmi_statements"], str(data.get("asmi_statement_count", "")))
        if "analyst_recommendations" in data and data["analyst_recommendations"]:
            html_text += self.getRecommendationHtml("analyst", data["analyst_recommendations"], str(data.get("analyst_recommendations_count", "")))
        if "widgets" in data and data["widgets"]:
            html_text += self.getWidgetHtml(data["widgets"])
        html_text += self.getFooterHtml()

        if data["call_type"] == "send":
            mailer_details["html_text"] = html_text
            mailer_details["data_received"] = data
            # mailer_details["toaddrs_dict"] = {"to": [data["opp_owner_email"]], "cc" : [data["analyst_email"]]}
            mailer_details["toaddrs_dict"] = data["toaddrs_dict"]
            mailer_details["subject"] = "Opportunity Insights for " + data["opportunity_name"] + "|" + data["account_name"]
            self.saveOpportunityMailer(mailer_details)

            self.updateEmailTrackerDB(mailer_details["id"])

            send_dict = {
                "html_txt": mailer_details["html_text"],
                "toaddrs_dict": mailer_details["toaddrs_dict"],
                "subject": mailer_details["subject"]
                }

            #send_dict["toaddrs_dict"] = {'cc': ['sanjeev.nair2@tatacommunications.com', 'mahesh@lightinfosys.com'], 'to': ['shashank@lightinfosys.com']}
            print "Mail sent: ", send_dict["toaddrs_dict"]
            job = self.gm_client.submit_job('smtp_mailer_worker', json.dumps(send_dict), background=True)
        return html_text

if __name__ == '__main__':
    obj = OpportunityMailer()
    obj.main()
    # data = obj.getDummyData()
    # obj.main(data)
