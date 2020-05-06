import re
import os
import json
import gearman
import smtplib
import datetime
import requests
import traceback
import ipgetter
import socket
import redis
import subprocess
from unidecode import unidecode
from email.MIMEText import MIMEText
from socketIO_client import SocketIO
from email.MIMEImage import MIMEImage
from email.MIMEMultipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr
from email.mime.base import MIMEBase
from email import encoders
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm

socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class HtmlCreater(object):
    def __init__(self):
        print ("HtmlCreater working ")
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.server_path = 'http://'+str(self.config["serverip"])+":"+ str(self.config["serverport"])+"/"
        self.telegram_alarm = TelegramAlarm()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("newsletter_html_worker", self.nlInterface)
        self.gm_worker.register_task("tata_analyst_newsletter_html", self.analystInterface)
        self.gm_worker.register_task("alert_about_issues", self.alertInterface)
        self.gm_worker.register_task("excel_email_responder", self.ExcelInterface)
        self.gm_worker.register_task("mail_report", self.mail_report)
        # Switch fromaddr on Tata Server
        self.fromaddr = "asmi.marketing.insights@gmail.com"
        # self.fromaddr = "no-reply@tatacommunications.com"

        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        print "Waiting For Requests............"

    def telegramAlert(self,error):
        try:
            error_dict = {"worker_name" : "newsletter_html_worker", "error_desc" : str(error)}
            if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
        except Exception:
            print "TELEGRAM ALARM ERROR : ",traceback.format_exc()

    def login(self):
        try:
            # Switch SMTP relay on Tata Server
            # self.server = smtplib.SMTP('p44relay.vsnl.co.in', 25)
            self.server = smtplib.SMTP_SSL('smtp.googlemail.com', 465)
            self.server.login(self.fromaddr, "TAta12#$")
            print "LOGGED IN"
        except Exception:
            print "Login Error : ",traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))

    def logout(self):
        try:
            self.server.quit()
            print "LOGOUT"
        except Exception:
            print "FAILED TO LOGOUT",traceback.format_exc()

    def intentPath(self,e_n):
        intent_path = ""
        if e_n["company_id"] :
                intent_chart_path = "docs/All/"+e_n["company_id"]+"/intent_chart.png"
                if os.path.exists("web/"+ intent_chart_path):
                     intent_path = self.server_path + intent_chart_path
        return intent_path


    def changeStructure(self,newsletter):
        modified_struct = {}
        company_names = []
        try:
            map(lambda each_news: company_names.append(each_news.get("company_name","")) if each_news.get("company_name","") not in company_names else "" ,newsletter)
            map(lambda each_news: modified_struct.setdefault(each_news["category"],[]).append({"company_domain":each_news["company_domain"],"news":each_news["headline"], "snippet":each_news["snippet"], "company_id":each_news.get("company_id",""), "news_related_to":each_news.get("company_name",""), "link":each_news["link"],
            "date":each_news.get("date","")}),newsletter)
        except Exception:
            print "-------IMPORTANT-------",traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))
        return modified_struct,company_names


    def exists(self,path):
        status = False
        try:
            r = requests.get(path)
            if r.status_code == requests.codes.ok : status = True
        except Exception:
            pass
        return status

    def createHtml(self, json_data, company_names):

        add_category = """
        <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
            <table border="0" cellpadding="0" cellspacing="0" width="100%">
                <tr>
                    <td align="center" bgcolor="#b0bc25" style="padding:20px;">
                        <div class="contentEditableContainer contentTextEditable">
                            <div class="contentEditable" style="color:#ffffff;font-size:16px;line-height:19px;">
                                {}
                            </div>
                        </div>
                    </td>
                </tr>
            </table>
        </div>
        """
        view_more_element = """
                            <tr>
                                <td>
                                    <div class="contentEditableContainer contentTextEditable">
                                        <div class="contentEditable">
                                            <a target="_blank" href="{}" class="link3">View more</a></div>
                                    </div>
                                </td>
                            </tr>
                            """
        add_contents_for_category = """
          <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
        	<table border="0" cellpadding="0" cellspacing="0" width="100%">
				<tbody>
					<tr>
						<td height="25"></td>
					</tr>
					<tr>
						<td>
							<table align="center" border="0" cellpadding="0" cellspacing="0" valign="top" width="100%">
								<tbody>
									<tr>
										<td valign="top" width="175" class="specbundle">
											<table align="left" bgcolor="#fff" border="0" cellpadding="0" cellspacing="0" valign="top" width="100%" style="border: 1px solid #dddddd">
												<tbody>
													<tr>
														<td colspan="3" height="35">
														</td>
													</tr>
													<tr>
														<td width="18">
														</td>
														<td width="139">
															<div class="contentEditable" align="center">
																	<img alt="product image" data-default="placeholder" data-max-width="82" height="82" src="{}" width="82" style="display: block;max-width:100%;height: 100%"></div>
														</td>
														<td width="18">
														</td>
													</tr>
														<tr>
														<td colspan="3" height="35">
														</td>
													</tr>
												</tbody>
											</table>
										</td>
										<td width="18" class="specbundle">
										</td>
										<td bgcolor="#ffffff" style="border:1px solid #dddddd;" valign="top" width="365" class="specbundle">
											<table align="center" border="0" cellpadding="0" cellspacing="0" valign="top" width="100%">
												<tbody>
													<tr>
														<td colspan="3" height="15">
														</td>
													</tr>
													<tr>
														<td width="20">
														</td>
														<td width="325">
															<table align="center" border="0" cellpadding="0" cellspacing="0" valign="top" width="100%">
																<tbody>
																	<tr>
																		<td>
																			<div class="contentEditableContainer contentTextEditable">
																				<div class="contentEditable">
																					<h2>{}</h2>
																				</div>
																			</div>
																		</td>
																	</tr>
																	<tr>
																		<td height="13">
																		</td>
																	</tr>
																	<tr>
																		<td>
																			<div class="contentEditableContainer contentTextEditable">
																				<div class="contentEditable">
																					<p>{}</p>
																				</div>
																			</div>
																		</td>
																	</tr>
																	<tr>
																		<td height="16">
																		</td>
																	</tr>
																	{}
																	<tr>
																		<td height="16">
																		</td>
																	</tr>
																	{}
																</tbody>
															</table>
														</td>
														<td width="20">
														</td>
													</tr>
													<tr>
														<td colspan="3" height="15">
														</td>
													</tr>
												</tbody>
											</table>
										</td>
									</tr>
								</tbody>
							</table>
						</td>
					</tr>
				</tbody>
			</table>
        </div>
        <hr style="border-top: 1px solid #dddddd;margin-top:40px;margin-bottom:10px;">
        """

        html_end = """
                            <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
                            	<table align="center" border="0" cellpadding="0" cellspacing="0" width="100%">
                    						<tr>
                    							<td height="28">
                    							</td>
                    						</tr>
                    						<tr>
                    							<td align="center" valign="top">
                    								<div class="contentEditableContainer contentTextEditable">
                    									<div class="contentEditable">
                    										<p style="color:#A8B0B6; font-size:13px;line-height: 16px;">
                    											For any feedback and queries on this newsletter please contact</p>
                    									</div>
                    								</div>
                    							</td>
                    						</tr>
                    					</table>
                            </div>
                            <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
                            	<table align="center" border="0" cellpadding="0" cellspacing="0" width="100%">
                    						<tr>
                    							<td height="28">
                    							</td>
                    						</tr>
                    						<tr>
                    							<td align="center" valign="top">
                    								<div class="contentEditableContainer contentTextEditable">
                    									<div class="contentEditable">
                    										<p style="color:#A8B0B6; font-weight:bold;font-size:13px;line-height: 30px;">

                    												<a target='_blank' href="mailto:marketing.insights@tatacommunications.com" style="line-height: 20px;color:#A8B0B6; font-size:13px;">marketing.insights@tatacommunications.com</a>
                    											</p>
                    									</div>
                    								</div>
                    								<div class="contentEditableContainer contentTextEditable">
                    									<div class="contentEditable">
                    										<a target='_blank' href="[UNSUBSCRIBE]" style="line-height: 20px;color:#A8B0B6; font-size:13px;">Unsubscribe</a>
                                      </div>
                    								</div>
                    							</td>
                    						</tr>
                    					</table>
                            </div>
                            <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
                            	<table width="100%" border="0" cellspacing="0" cellpadding="0">
                                <tbody>
                                  <tr>
                                    <td height="28"></td>
                                  </tr>
                                </tbody>
                              </table>
                            </div>
                          </td>
                        </tr>
                      </tbody>
                    </table>
                    </td>
                          <td valign="top" width="20">&nbsp;</td>
                        </tr>
                      </tbody>
                    </table>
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
        asmi_logo = self.server_path +"images/asmi-logo.jpg"
        tata_logo = self.server_path+"images/logo.png"
        html_head = '''
        <!doctype html>
        <html>
        <img src="http://35.230.19.148/open_tracker/email_tracker.php?id=cid6" width="0" height="0" />
        <head>
        <meta charset="utf-8">
        <title>[Tata-Newsletter]</title>
        <style type="text/css">
        body {
           padding-top: 0 !important;
           padding-bottom: 0 !important;
           padding-top: 0 !important;
           padding-bottom: 0 !important;
           margin:0 !important;
           width: 100% !important;
           -webkit-text-size-adjust: 100% !important;
           -ms-text-size-adjust: 100% !important;
           -webkit-font-smoothing: antialiased !important;
         }
         .tableContent img {
           border: 0 !important;
           display: block !important;
           outline: none !important;
         }
         ul{
         	margin:0;
         }
        p{
        color:#999999;
        font-size:13px;
        line-height:19px;
        margin:0;
        }
        h2,h1{
        color:#555555;
        font-size:16px;
        font-weight:normal;
        margin: 0;
        }

        h2.white{
        	color:#ffffff;
        }

        a{
          color:#000000;
        }

        a.link1{
          font-size:13px;
          color:#3d86c6;
        }
        a.link2{
        padding:8px;
        background:#52619E;
        font-size:13px;
        color:#ffffff;
        text-decoration:none;
        font-weight:bold;
        }
        a.link3{
        	color:#3d86c6;
        	font-size:13px;
        	font-weight:bold;
        	text-decoration:none;
        }

        .bgBody{
        background: #F6F6F6;
        }
        .bgItem{
        background: #ffffff;
        }


        @media only screen and (max-width:480px)

        {

        table[class="MainContainer"], td[class="cell"]
        	{
        		width: 100% !important;
        		height:auto !important;
        	}
        td[class="specbundle"]
        	{
        		width: 100% !important;
        		float:left !important;
        		font-size:14px !important;
        		line-height:18px !important;
        		display:block !important;
        		padding-bottom:15px !important;
        	}

        td[class="spechide"]
        	{
        		display:none !important;
        	}
        	    img[class="banner"]
        	{
        	          width: 100% !important;
        	          height: auto !important;
        	}

        }

        @media only screen and (max-width:540px)

        {

        table[class="MainContainer"], td[class="cell"]
        	{
        		width: 100% !important;
        		height:auto !important;
        	}
        td[class="specbundle"]
        	{
        		width: 100% !important;
        		float:left !important;
        		font-size:14px !important;
        		line-height:18px !important;
        		display:block !important;
        		padding-bottom:15px !important;
        	}

        td[class="spechide"]
        	{
        		display:none !important;
        	}
        	    img[class="banner"]
        	{
        	          width: 100% !important;
        	          height: auto !important;
        	}

        }
        </style>
        <script type="colorScheme" class="swatch active">
          {
            "name":"Default",
            "bgBody":"efe6bd",
            "link":"c6e170",
            "color":"999999",
            "bgItem":"ffffff",
            "title":"832e53"
          }
        </script>
        </head>

        <body  style="padding-top: 0; padding-bottom: 0; padding-top: 0; padding-bottom: 0; background-repeat: repeat; width: 100% !important; -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%; -webkit-font-smoothing: antialiased;" toppadding="0" bgcolor="#efe6bd">
        	<table align="center" bgcolor="#f6f6f6" border="0" cellpadding="0" cellspacing="0" class="tableContent" width="100%">
          <tbody>
            <tr>
              <td><table align="center" bgcolor="#f6f6f6" border="0" cellpadding="0" cellspacing="0" style="font-family:helvetica, sans-serif;" width="700" class="MainContainer">
          <tbody>
            <tr>
              <td><table width="100%" border="0" cellspacing="0" cellpadding="0">
          <tbody>
            <tr>
              <td valign="top" width="20">&nbsp;</td>
              <td valign="top"><table width="100%" border="0" cellspacing="0" cellpadding="0">

              <!--  =========================== The header ===========================  -->
          <tbody>
            <tr>
            <!--  =========================== The body ===========================  -->
              <td class="movableContentContainer">
              	<div class="movableContent" style="border: 0px; padding:20px 20px 20px; position: relative;background: #3d86c6;">
                  	<table border="0" cellpadding="0" cellspacing="0" width="100%">
              				<tr>
              					<td>
              						<table align="center" border="0" cellpadding="0" cellspacing="0" width="100%">
              							<tbody>
              								<tr>
              									<td align="left" valign="middle">
              										<div class="contentEditableContainer contentImageEditable">
              											<div class="contentEditable">
              												<img alt="Company logo" data-default="placeholder" data-max-width="300" src="'''+tata_logo+'''"  />
              											</div>
              										</div>
              									</td>
              									<td align="left" valign="bottom" style="padding:0px 20px;">
              										<div class="contentEditableContainer contentImageEditable">
              											<div class="contentEditable" style="font-size: 16px;color: #fff;">
              												ASMI ACCOUNT - NEWSLETTER<br>
              												Tue, 06 Mar 2018
              											</div>
              										</div>
              									</td>
              									<td align="right" valign="middle">
              										<div class="contentEditableContainer contentImageEditable" style="display:inline-block;">
              											<div class="contentEditable">
              												<img alt="Company logo" data-default="placeholder" data-max-width="300" height="49" src="'''+asmi_logo+'''" width="130" />
              											</div>
              										</div>
              									</td>
              								</tr>
              							</tbody>
              						</table>
              					</td>
              				</tr>
          			</table>
                </div>
                <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
                	<table border="0" cellpadding="0" cellspacing="0" width="100%">
            				<tr>
            					<td height="25">
            					</td>
            				</tr>
            				<tr>
            					<td align="center" bgcolor="#b0bc25" valign="middle" width="560">
            						<div class="contentEditableContainer contentImageEditable">
            							<div class="contentEditable">
            							</div>
            						</div>
            					</td>
            				</tr>
        			    </table>
                </div>
        '''
        html_mid = ""
        list_count = 0
        intent_charts_list = list()
        link_flag = False
        html_flag = False
        news_flag = False
        link_list = []
        link_div_old = '''
        <tr>
            <td>
			    <div class="contentEditableContainer contentTextEditable">
					<div class="contentEditable">
                        <div align="left" style="color:#000; font-size:13px;line-height: 16px;">For more information about {} please visit <a target="_blank" href="asmiuat.com/bot?companyId={}&tabName=recent_development" class="link3">ASMI</a>
                        </div>
                    </div>
                </div>
            </td>
        </tr>
        '''
        intent_div = '''
            <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
        	<table border="0" cellpadding="0" cellspacing="0" width="100%">
    				<tbody><tr>
    					<td align="center" bgcolor="#3d86c6" style="padding:20px;">
    						<div class="contentEditableContainer contentTextEditable">
    							<div class="contentEditable">
    								<p style="color:#ffffff;font-size:16px;line-height:19px;">
    									Know what employees of your subscribed companies are searching for
    								</p>
    							</div>
    						</div>
    					</td>
    				</tr>
			    </tbody></table>
        </div>
        '''

        image_div = '''
        <div class="movableContent" style="border: 0px; padding-top: 0px; position: relative;">
        	<table border="0" cellpadding="0" cellspacing="0" width="100%">
				<tbody>
					<tr>
						<td height="25">
						</td>
					</tr>
					<tr>
						<td>
							<table align="left" border="0" cellpadding="0" cellspacing="0" valign="top">
								<tbody>
                                {}
								</tbody>
							</table>
						</td>
					</tr>
				</tbody>
			</table>
        </div>
        <hr style="border-top: 1px solid #dddddd;margin-top:40px;margin-bottom:10px;">

        '''
        row_div = '''<tr>{}</tr>'''
        td_element = '''
        <td valign="top" width="25%">
			<table align="left" bgcolor="#fff" border="0" cellpadding="0" cellspacing="0" valign="top" width="100%" style="border: 1px solid #dddddd">
				<tbody>
					<tr>
					   <td colspan="3" height="35">
						</td>
					</tr>
					<tr>
    					<td width="18">
    					</td>
    					<td width="139">
    					<div class="contentEditable" align="center">
                        <a href="asmiuat.com/bot?companyId={}&tabName=news_letter_intent">
    						<img alt="product image" data-default="placeholder" data-max-width="82" height="82" src="{}" width="82" style="display: block;max-width:100%;height: 100%"></a></div>
    					</td>
    					<td width="18">
    					</td>
					</tr>
					<tr>
						<td colspan="3" height="35">
						</td>
					</tr>
				</tbody>
			</table>
		</td>
'''

        try:
            intent_image_html = []

            for each_key in json_data.keys():
                link_flag = False
                link_element = ""
                html_mid = html_mid + add_category.format(str(each_key))
                for each_value in json_data[each_key]:
                    try:
                        news_flag = False
                        link_found = False
                        snippet = each_value.get("snippet","")
                        value = each_value["news"]
                        link = each_value["link"]
                        if link and link.startswith("//") and len(link)>1:
                            link = link[2:]
                        # image_link =  (self.server_path + str(each_value["company_domain"])) if each_value["company_domain"] else "https://logo.clearbit.com/"+each_value["news_related_to"].split()[0]+".com"

                        if each_value["company_domain"]:
                            image_link =  self.server_path + str(each_value["company_domain"])

                        else:
                            image_link = self.server_path + "images/newsletter/news.jpg"

                        if value and image_link : news_flag = True; html_flag = True
                        if each_value.get("company_id","") not in link_list :
                            link_div = link_div_old.format(each_value.get("news_related_to", ""), each_value.get("company_id",""))
                            link_list.append(each_value["company_id"])
                            link_found = True
                        if link:
                            link_element = view_more_element.format(link)
                        else:
                            link_element = ""

                        if news_flag :
                            if isinstance(value,unicode): value = str(unidecode(value))
                            if isinstance(snippet,unicode): snippet = str(unidecode(snippet))
                            html_mid = html_mid + add_contents_for_category.format(image_link, value.encode('utf-8') , snippet.encode('utf-8'), link_element, link_div if link_found else "")
                            list_count += 1
                            link_found = False
                        if list_count == 5 : link_flag = True

                        redis_key = str(each_value.get('company_id','')) + "_recent_development"
                        intent_data = {}
                        if self.redis_obj.exists(redis_key):
                            redis_data = json.loads(self.redis_obj.get(redis_key))
                            intent_data = redis_data["company_data"]["intent_data"]

                        intent_chart = [intent_data,each_value.get('news_related_to', ''), each_value.get('company_id',''), image_link]

                        if intent_chart[0] and all(intent_chart) and intent_chart not in intent_charts_list :
                            intent_image_html.append(intent_chart)
                            intent_charts_list.append(intent_chart)
                    except Exception:
                        print traceback.format_exc()
                        continue

            if intent_image_html:
                html_mid = html_mid + intent_div
                tmp = []
                row_list = []
                for intent_image in intent_image_html:
                    tmp.append(td_element.format( intent_image[2], intent_image[3]))
                    if len(tmp) > 3:
                        row_list.append(row_div.format(" ".join(tmp)))
                        tmp = []
                if tmp:
                    row_list.append(row_div.format(" ".join(tmp)))
                html_mid = html_mid + image_div.format(" ".join(row_list))

            if not link_flag and list_count<5: html_mid=html_mid + '<p style ="float: right;margin-right: 75px;margin-top: 10px;">For more information please visit  <a href="asmiuat.com/bot?companyId=b3JhY2xlIGNvcnBvcmF0aW9uIGphcGFuX21pbmF0by1rdV9qYXBhbg==" >ASMI</a></p>'
        except Exception:
            print "EXCEPTION :", traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))

        if html_flag : html = html_head + html_mid + html_end
        else :
            print("No News To Send..........")
            html=""
        return html


    def notifyAnalystHtml(self,analyst_news):
        recipients = analyst_news["recipient_id"]
        response  = "You have 15 minutes to create newsletter otherwise we will miss to notify " + ( (", ".join(recipients[:-1]) + " and " if ", ".join(recipients[:-1]) else "") + str(recipients[-1]) if recipients else "registered recipients")
        return response


    def mailStructure(self,email_id,newsletter,company_names):
        text = ""
        if newsletter:
            try:
                msg = MIMEMultipart()
                msg["From"] = formataddr((str(Header('ASMI', 'utf-8')), self.fromaddr))
                msg['To'] = email_id
                #if email_id == "chinmaya@lightinfosys.com":
                    #print "email", email_id
                    #msg["cc"] = "vishwvir@lightinfosys.com"
                    #msg['Disposition-Notification-To'] = 'asmi.marketing.insights@gmail.com'
                if company_names and (isinstance(company_names,str) or isinstance(company_names,unicode)) and company_names in ["alert_about_issues"]:
                    msg['Subject'] = "ASMI ISSUE ALERT"
                else:
                    msg['Subject'] = "Asmi Accounts Newsletter Mail for " +(", ".join(company_names[:-1]) + " and " if ", ".join(company_names[:-1]) else "") + str(company_names[-1]) if company_names else "NEWSLETTER MAIL"
                msg.attach(MIMEText(newsletter, 'html'))
                text = msg.as_string()
            except Exception:
                print "Error in Mail Struture : ",traceback.format_exc()
                self.telegramAlert(str(traceback.format_exc()))
        return text

    def mailNewsletter(self,email_id,text):
        status = False
        try:
            if email_id and text:
                print "Notified to : ",email_id
                self.reLoginStatus()
                self.server.sendmail(self.fromaddr, email_id, text)
                if email_id not in ["vishwvir@lightinfosys.com","chinmaya@lightinfosys.com","shashank@lightinfosys.com"]:
                    print "-----Copy To :", ["vishwvir@lightinfosys.com"]
                    self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", text)
            else:
                print "Skipped : ",email_id
                self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", self.mailStructure(email_id,"MAIL NOT SENT TO :"+ str(email_id),[]))
                status = True
        except Exception as e :
            status = True
            print traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))
        return status

    def reLoginStatus(self):
        try:
            status = self.server.noop()[0]
            if not (status == 250):
                print "SESSION TIMEOUT"
                self.login()
                print "ACTIVE SESSION"
            else: print "ACTIVE SESSION"
        except Exception:
            print '\n\n """IMPORTANT""" Error on Sending'
            self.telegramAlert(str(traceback.format_exc()))

    def nlInterface(self,g_j,g_d):
        subscribed_news = json.loads(g_d.data)
        print "SUBSCRIBED NEWSLETTER REQUEST.........."
        self.login()
        try:
            for email_id,newsletter in subscribed_news.items():
                miss_newsletter = True
                if newsletter:
                    newsletter_,company_names = self.changeStructure(newsletter)
                    html_newsletter = self.createHtml(newsletter_,company_names)
                    text = self.mailStructure(email_id,html_newsletter,company_names)
                    miss_newsletter = self.mailNewsletter(email_id,text)
                if miss_newsletter:
                    print "MISSED TO NOTIFY :",str(email_id)
            print "---------------"
        except Exception:
            print "EXCEPTION IN NLINTERFACE : ",traceback.format_exc()
        self.logout()
        return ""

    def analystInterface(self,g_j,g_d):
        analyst_news = json.loads(g_d.data)
        # import pdb; pdb.set_trace()
        print "ANALYST NEWSLETTER REQUEST.........."
        if "operation" in analyst_news and analyst_news["operation"] in ["preview_last_newsletter"]:
            recipients = analyst_news["last_sent_newsletter"]["recipient_id"]
            newsletter = analyst_news["last_sent_newsletter"]["newsletter"]

        elif "operation" in analyst_news and analyst_news["operation"] in ["notify_analyst"]:
            recipients = analyst_news["analyst_id"]
            newsletter = []
        else:
            recipients = analyst_news["recipient_id"]
            newsletter = analyst_news["company_news"]
        miss_newsletter = []
        newsletter,company_names = self.changeStructure(newsletter)

        if "operation" in analyst_news and analyst_news["operation"] in ["notify_analyst"]:
            html_newsletter =  self.notifyAnalystHtml(analyst_news)
        else:
            html_newsletter = self.createHtml(newsletter,company_names)
        if "preview" in analyst_news.get("operation",""):
            analyst_news["preview_newsletter"] = html_newsletter
            socketIO.emit('send_newslist', analyst_news)
        else:
            self.login()
            miss_newsletter = filter(lambda email_id: self.mailNewsletter(email_id,self.mailStructure(email_id,html_newsletter,company_names)),recipients)
            self.logout()
        if miss_newsletter or not newsletter:
            print "MISSED TO NOTIFY :",json.dumps(miss_newsletter,indent = 4)
        return ""

    def alertInterface(self,_,g_d):
        alert_about_issues = json.loads(g_d.data)
        print "ALERT REQUEST.........."
        recipients = alert_about_issues["recipients"]
        html_newsletter = self.get_ip_hostname() + alert_about_issues["alert"].strip()
        self.login()
        miss_newsletter = filter(lambda email_id: self.mailNewsletter(email_id,self.mailStructure(email_id,html_newsletter,"alert_about_issues")),recipients)
        self.logout()
        if miss_newsletter or not html_newsletter:
            print "MISSED TO ALERT :",json.dumps(miss_newsletter,indent = 4)
        return ""

    def ExcelmailStructure(self,email_id,excel_path,icp_backend_excel,file_name='',user_name=''):
        text = ""
        if excel_path:
            try:
                msg = MIMEMultipart()
                msg["From"] = formataddr((str(Header('ASMI', 'utf-8')), self.fromaddr))
                msg['To'] = email_id
                msg['Subject'] = "ICP FITMENT REPORT" if icp_backend_excel else "Enriched Data Report" 
                part = MIMEBase('application', "octet-stream")
                with open(excel_path, 'rb') as file_e:
                    part.set_payload(file_e.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition',
                                'attachment; filename="{}"'.format(os.path.basename(file_name)))
                greeting = str("Hi " + user_name+",") if user_name else "Hi There,"
                if icp_backend_excel: body = str(greeting+"\n\n Please find the attached Report.")
                else: body = str(greeting+"\n\n Please find attached coverage report for "+ file_name if file_name else "uploaded accounts")
                msg.attach(MIMEText(body,'plain'))
                msg.attach(part)
                text = msg.as_string()
            except Exception:
                print "Error in Mail Struture : ",traceback.format_exc()
                self.telegramAlert(str(traceback.format_exc()))
        return text

    def get_report_mail_text(self, email_id, file_path, user_name=''):
        text = ""
        if file_path:
            try:
                file_name = file_path.split("/")[-1]
                msg = MIMEMultipart()
                msg["From"] = formataddr((str(Header('ASMI', 'utf-8')), self.fromaddr))
                msg['To'] = email_id
                msg['Subject'] = "ASMI Generated Report" 
                part = MIMEBase('application', "octet-stream")
                with open(file_path, 'rb') as file_e:
                    part.set_payload(file_e.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition',
                                'attachment; filename="{}"'.format(os.path.basename(file_name)))
                greeting = str("Hi " + user_name+",") if user_name else "Hi There,"
                body = str(greeting+"\n\nPlease find the attached Report.")
                msg.attach(MIMEText(body,'plain'))
                msg.attach(part)
                text = msg.as_string()
            except Exception:
                print "Error in get_report_mail_text: ",traceback.format_exc()
                self.telegramAlert(str(traceback.format_exc()))
        return text
    
    def mailCoverageExcel(self,email_id,text):
        status = False
        try:
            if email_id and text:
                print "Notified to : ",email_id
                self.reLoginStatus()
                self.server.sendmail(self.fromaddr, email_id, text)
                if email_id not in ["vishwvir@lightinfosys.com","chinmaya@lightinfosys.com","shashank@lightinfosys.com","heena@lightinfosys.com"]:
                    print "-----Copy To :", ["vishwvir@lightinfosys.com"]
                    self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", text)
            else:
                print "Skipped : ",email_id
                self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", self.ExcelmailStructure(email_id,"MAIL NOT SENT TO : "+email_id))
                status = True
        except Exception as e :
            status = True
            print traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))
        return status

    def ExcelInterface(self,g_j,g_d):
        print "Coverage Excel Request.........."
        excel_sheet = json.loads(g_d.data)
        email_id_list = excel_sheet.get('recipient_email',[])
        excel_sheet_path = excel_sheet.get('path','')
        user_name = excel_sheet.get("username","")
        file_name = excel_sheet.get("uploaded_file_name","")
        icp_backend_excel = excel_sheet.get("icp_backend_excel",False)
        self.login()
        try:
            for email_id in email_id_list:
                miss_excel = True
                if icp_backend_excel :
                    user_name = email_id["username"]
                    email_id = email_id["email_id"]
                if excel_sheet_path:
                    text = self.ExcelmailStructure(email_id,excel_sheet_path,icp_backend_excel,file_name,user_name)
                    miss_excel = self.mailCoverageExcel(email_id,text)
                if miss_excel:
                    print "MISSED TO NOTIFY :",str(email_id)
            print "---------------"
        except Exception:
            print "EXCEPTION IN ExcelInterface : ",traceback.format_exc()
        self.logout()
        return ""

    def mail_report(self,g_j,g_d):
        print("\n\ncall received for mail report!!")
        data_dict = json.loads(g_d.data)
        self.login()
        try:
            email_id = data_dict["email_id"]
            username = data_dict["username"]
            file_path = "." + data_dict["file_path"].lstrip(".")
            compress_file_path = ".".join((file_path.split(".")[:-1])) + "_compressed.pdf"
            success_flag = self.compress_pdf(file_path, compress_file_path)
            if success_flag:
                text = self.get_report_mail_text(email_id, compress_file_path, username)
                miss_excel = self.mailCoverageExcel(email_id,text)
                if miss_excel:
                    print("Mail not sent !! >>" + email_id)
                else:
                    print("Mail sent !! >>" + email_id)
        except Exception as e:
            print("Error in mail_report: {}".format(e))
        self.logout()
        print("----"*10)
        return json.dumps({})

    def compress_pdf(self, input_file_path, output_file_path, power=0):
        """Function to compress PDF via Ghostscript command line interface"""
        success = False
        try:
            quality = {
                0: '/default',
                1: '/prepress',
                2: '/printer',
                3: '/ebook',
                4: '/screen'
            }
            if not os.path.isfile(input_file_path):
                print("Error: invalid path for input PDF file")
                sys.exit(1)
    
            if input_file_path.split('.')[-1].lower() != 'pdf':
                print("Error: input file is not a PDF")
                sys.exit(1)
    
            print("Compress PDF...")
            initial_size = os.path.getsize(input_file_path)
            subprocess.call(['gs', '-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.4',
                            '-dPDFSETTINGS={}'.format(quality[power]),
                            '-dNOPAUSE', '-dQUIET', '-dBATCH',
                            '-sOutputFile={}'.format(output_file_path),
                             input_file_path]
            )
            final_size = os.path.getsize(output_file_path)
            ratio = 1 - (final_size / initial_size)
            print("Compression by {0:.0%}.".format(ratio))
            print("Final file size is {0:.1f}MB".format(final_size / 1000000))
            print("Done.")
            success = True
        except Exception as e:
            print("Error in compress_pdf: {}".format(e))
        return success

    def get_ip_hostname(self):
        prefix = ""
        try:
            ip = str(ipgetter.myip())
            host = socket.gethostname()
            prefix = "<b>Host:</b> {host}<br><b>IP address: </b>{ip}<hr>".format(host=host,ip=ip)
        except Exception as e:
            print "Error in get_ip_hostname:\n", traceback.format_exc(),e
            prefix = "<b>IP address: </b>{ip}<hr>".format(ip=self.config.get("serverip",""))
        return prefix


if __name__ == '__main__':
    newsletter_obj = HtmlCreater()
    newsletter_obj.gm_worker.work()
