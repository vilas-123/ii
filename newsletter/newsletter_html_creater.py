import json
import os
import smtplib
from email.MIMEMultipart import MIMEMultipart
from email.MIMEText import MIMEText
from email.MIMEImage import MIMEImage
import datetime
import re
import gearman


class HtmlCreater(object):
    def __init__(self):
        print ("HtmlCreater working ")
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.server_path = 'http://'+str(self.config["serverip"])+":"+ str(self.config["serverport"])+"/"
        
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("newsletter_html_worker", self.sendmail)        
        # self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        # self.gm_worker.register_task(str(self.worker_names["newsletter_worker"]), self.sendmail )

    def getDataFromJson(self, data):
        json_data = {}

        for each_value in data.values():
            data["company_data"] = each_value["news"]
            data["company_name"] = each_value["company_name"]
            data["company_id"] = each_value.get("company_id","")
            data["intent_chart_path"]=""
            if data["company_id"] :                
                intent_chart_path = "docs/All/"+data["company_id"]+"/intent_chart.png"
                if os.path.exists("web/"+ intent_chart_path):
                    data["intent_chart_path"] = self.server_path + intent_chart_path
                    
        for key in data["company_data"].keys():
            if key in json_data:
                json_data[key].extend([{"news":data["company_data"][key], "news_related_to":data["company_name"],"intent_chart_path":data["intent_chart_path"]}])
            else:
                json_data[key] = [{"news":data["company_data"][key], "news_related_to":data["company_name"],"intent_chart_path":data["intent_chart_path"]}]
        # data.append(json_data)
        return json_data

    def createHtml(self, data):

        json_data = self.getDataFromJson(data)

        add_category = """
        <div align="center">
        <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="750" style="width:562.5pt;background:white">
        <tbody>
          <tr>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
            </td>
            <td width="782" colspan="2" style="width:586.5pt;padding:0in 0in 0in 0in">
              <p class="MsoNormal">&nbsp;<u></u><u></u></p>
            </td>
          </tr>
          <tr>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><img width="17" height="34" id="m_1204201370749609083_x0000_i1027" src="https://ci4.googleusercontent.com/proxy/TX4fpP07If3-DpX78eQg13a-N-HI2sRQ9zY6dQOz4wTMjpq-ybEZgsjAXpX9PVFmZnaEdvOZiDlqEPrEeo7DQtmQwFeQS0afygFzIioBz-3fh8W1mE0o-QDuazUT6efB1GZR-g1ZXqljJAQAVID_5ZkooNcgFN1WMe-3xZ4=s0-d-e1-ft#https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/c1dab234-e3d7-4372-a1e3-66a6f3f5352b.png" alt="https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/c1dab234-e3d7-4372-a1e3-66a6f3f5352b.png" class="CToWUd"><u></u><u></u></span></p>
            </td>
            <td width="100%" style="width:100.0%;background:#b0bc25;padding:0in 0in 0in 0in">
              <p align="center" style="margin:0in;margin-bottom:.0001pt;text-align:center"><b><span style="font-size:10.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:white"> {}<u></u><u></u></span></b></p>
            </td>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><img width="17" height="34" id="m_1204201370749609083_x0000_i1028" src="https://ci5.googleusercontent.com/proxy/akdo0fC2VwAQR80gDC0F6gjqx1BJfLeAMb-rrwQjLlUJ9PgEL1e-iPYqwJvLjTBEe-SM7IJFqU5GYcIbnDPBEv5aGSI1UKLNKt5ChmEzOzz7k_cEB29RMpdYGX0Y91Z6erRMOaLkC_qqBz__t77HxEB1Xb926wjfcdWtJJA=s0-d-e1-ft#https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/8a3f7fbb-6439-4b5b-87a5-232349b42df9.png" alt="https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/8a3f7fbb-6439-4b5b-87a5-232349b42df9.png" class="CToWUd"><u></u><u></u></span></p>
            </td>
          </tr>
          <tr>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
            </td>
            <td style="padding:0in 0in 0in 0in"></td>
            <td style="padding:0in 0in 0in 0in"></td>
          </tr>
          </tbody>
        </table>
        </div>
        """
        add_contents_for_category = """
          <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;display:none"><u></u>&nbsp;<u></u></span></p>
          <div align="center">
              <table class="m_1204201370749609083MsoNormalTable" border="1" cellspacing="0" cellpadding="0" width="740" style="width:555.0pt;background:white;border:none;border-bottom:solid #cccccc 1.0pt">
                <tbody>
                  <tr>
                    <td width="149" style="width:111.85pt;border:none;padding:0in 0in 0in 0in">
                      <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
                    </td>
                    <td width="591" colspan="2" style="width:443.25pt;border:none;padding:0in 0in 0in 0in">
                      <p class="MsoNormal">&nbsp;<u></u><u></u></p>
                    </td>
                  </tr>
                  <tr style="height:70pt">
                    <td width="100" style="width:111.85pt;border:solid #cccccc 1.0pt;padding:0in 0in 0in 0in;height:105.0pt">
                      <p class="MsoNormal" align="center" style="text-align:center"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#1f497d"><img border="0" width="120" height="75" id="m_1204201370749609083_x0000_i1030" src="{}" alt="Image could not be loaded" class="CToWUd"></span><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u><u></u></span></p>
                    </td>
                    <td width="17" style="width:12.65pt;border:none;padding:0in 0in 0in 0in;height:105.0pt">
                      <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
                    </td>
                    <td width="574" valign="top" style="width:430.5pt;border:none;padding:0in 0in 0in 0in;height:105.0pt">
                      <p><span style="font-size:10.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#3d86c6"> {}<u></u><u></u></span></p>
                     <p><span class="m_1204201370749609083MsoHyperlink"><b><span style="font-size:9.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#3d86c6;text-decoration:none"><a href="{}"target="_blank" data-saferedirecturl="{}"><span style="color:#3d86c6;text-decoration:none">View
                       more</span></a></span></b></span><span style="font-size:9.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u><u></u></span></p>
                    </td>
                  </tr>
                  <tr>
                    <td width="149" style="width:111.85pt;border:none;padding:0in 0in 0in 0in">
                      <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
                    </td>
                    <td width="17" style="width:12.65pt;border:none;padding:0in 0in 0in 0in"></td>
                    <td width="574" style="width:430.5pt;border:none;padding:0in 0in 0in 0in"></td>
                  </tr>
                </tbody>
              </table>
          </div>

        """

        html_end = """
                    </tbody>
                  </table>
              </div>

            <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;</span></p>
            <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
          </div>
          </body>
        </html>

        """

        html_head = """<!DOCTYPE html>
        <html lang="en">
        <head>
          <title>Bootstrap Example</title>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.7/css/bootstrap.min.css">
          <script src="https://ajax.googleapis.com/ajax/libs/jquery/3.2.1/jquery.min.js"></script>
          <script src="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.7/js/bootstrap.min.js"></script>
        </head>
        <body>

        <div class="container">
          <div bgcolor="#D8E7F4" lang="EN-US" link="blue" vlink="purple">
            <div class="adM">
            </div>
            <div class="m_1204201370749609083WordSection1"><div class="adM">
            </div>
            <div align="center">
              <div class="adM">
              </div>

                <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="820" style="width:615.0pt;background:white">
                  <tbody>

                    <div align="center">
                  <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="820" style="width:615.0pt;background:#3d86c6">
                    <tbody>
                      <tr>
                        <td style="padding:0in 15.0pt 0in 15.0pt">
                          <div align="center">
                              <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="778" style="width:583.5pt;background:#3d86c6">
                                <tbody>
                                  <tr style="height:94.15pt">
                                    <td width="190" style="width:142.5pt;padding:0in 15.0pt 0in 15.0pt;height:94.15pt">
                                      <p class="MsoNormal" align="center" style="text-align:center"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#1f497d"><img width="200" height="140" id="m_1204201370749609083_x0000_i1025" src="https://logo.clearbit.com/tatacommunication.com" alt="cid:image005.png@01D35318.3DFF0500" class="CToWUd"></span><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u><u></u></span></p>
                                    </td>
                                    <td width="404" style="width:303.0pt;padding:0in 15.0pt 0in 15.0pt;height:94.15pt">
                                      <p class="MsoNormal" align="center" style="text-align:center"><span style="font-size:1.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
                                      <p class="MsoNormal"><span style="font-size:1.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
                                      <p class="MsoNormal"><span style="font-size:1.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
                                      <p class="MsoNormal"><span style="font-size:1.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
                                      <p class="MsoNormal"><span style="font-size:1.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
                                      <p class="MsoNormal"><span style="font-size:20px;color:#fff;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u>TOP X ACCOUNTS -  NEWSLETTER <br/></u>"""+datetime.datetime.now().strftime("%a, %d %b %Y")+"""<u></u></span></p>
                                    </td>
                                    <td width="184" style="width:138.0pt;padding:0in 15.0pt 0in 15.0pt;height:94.15pt">
                                    </td>
                                  </tr>
                                </tbody>
                              </table>
                          </div>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                  </div>
        """
        html_mid = ""
        list_count = 0
        intent_charts_list = list()
        for each_key in set(json_data.keys()):
            link_flag = False
            # import pdb; pdb.set_trace()
            print each_key
            print json_data[each_key],"\n\n"
            intent_image_html = list()
            html_mid = html_mid + add_category.format(str(each_key))
            for each_value in json_data[each_key]:
                value = re.search(r"(.*)\s?\|?(source\s?:)\s?(.*)",each_value["news"][0]).group(1)
                link = re.search(r"(.*)\s?\|?(source\s?:)\s?(.*)",each_value["news"][0]).group(3)
                image_link = "https://logo.clearbit.com/"+each_value["news_related_to"].split()[0]+".com"
                html_mid = html_mid + add_contents_for_category.format(image_link, value.encode('utf-8'), link,3)
                list_count += 1
                if list_count == 5 : link_flag = True               
                intent_chart = each_value.get('intent_chart_path','')
                if intent_chart and intent_chart not in intent_charts_list :
                    intent_image_html.append(intent_chart)
                    intent_charts_list.append(intent_chart)
            if intent_image_html :
                html_mid = html_mid + '<p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;display:none"><u></u>&nbsp;<u></u></span></p><div align="center">'
                for intent_image in intent_image_html:
                    html_mid = html_mid + '<img src="'+intent_image.encode('utf-8')+'" alt="" style="width:400px">'
                    
                html_mid = html_mid + '</div >'
            if link_flag : html_mid=html_mid + '<p style ="float: right;margin-right: 75px;margin-top: 10px;">For more information please visit our bot at <a href="asmiuat.com/bot?company_id=b3JhY2xlIGNvcnBvcmF0aW9uIGphcGFuX21pbmF0by1rdV9qYXBhbg==" >ASMI</a></p>'
        if not link_flag and list_count<5: html_mid=html_mid + '<p style ="float: right;margin-right: 75px;margin-top: 10px;">For more information please visit our bot at <a href="asmiuat.com/bot?company_id=b3JhY2xlIGNvcnBvcmF0aW9uIGphcGFuX21pbmF0by1rdV9qYXBhbg==" >ASMI</a></p>'
        # html_mid = html_mid + html_temp

                # html_mid = html_mid + add_contents_for_category.format(str(each[each_key][0]))
            # print html_mid
            # html_mid_str = "".join( html_mid)
            # print html_mid_str
        html = html_head + html_mid + html_end
        return html

    def sendmail(self, gearman_job, gearman_data):
        try:
            fromaddr = "nikita@lightinfosys.com"
            toaddr = ""

            news_data = json.loads(gearman_data.data)
            for email_id, company_id in news_data.items():
                toaddr = email_id

                html = self.createHtml(company_id)
                # Html_file= open("newsletter/"+company_id.get('company_id',"unknown")+".html","w")
                # Html_file.write(html)
                # Html_file.close()
                toaddr = "nisha@lightinfosys.com"
                msg = MIMEMultipart()
                msg['From'] = fromaddr
                msg['To'] = toaddr
                msg['Subject'] = "NEWSLETTER MAIL"
                # msg.attach(MIMEText(body, 'plain'))
                msg.attach(MIMEText(html, 'html'))

                server = smtplib.SMTP_SSL('smtp.googlemail.com', 465)
                server.login(fromaddr, "nikita@123")
                text = msg.as_string()
                if toaddr:
                    server.sendmail(fromaddr, toaddr, text)
                else:
                    server.sendmail(fromaddr, "nikita@lightinfosys.com", text)

                server.quit()

        except Exception as e :
            print "inside newsletter_worker", e

        return json.dumps({})

# obj = HtmlCreater().sendmail()
if __name__ == '__main__':
    newsletter_obj = HtmlCreater()
    newsletter_obj.gm_worker.work()
