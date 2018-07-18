import json
import traceback
class Notification(object):
    def __init__(self):
        super(Notification,self).__init__()
        print "Loaded Notification"
    
    
    def generateResponse(self,newsletter,instant):
        notification = ""
        try:
            name = instant["sql_data"][newsletter["newsletter_id"]]
            if newsletter["type"] == "no_newsletter":
                notification = "Please sumbit a newsletter for '" + name + "' in 15 minutes otherwise it will be skipped." 
            elif newsletter["type"] == "newsletter_skipped":
                notification = "'" + name.title() + "' Newsletter is skipped." 
            elif newsletter["type"] == "new_crawl_news":
                notification = "Please check " + str(newsletter["fresh_news_count"])+ " new added news in '" + name + "'." 
            elif newsletter["type"] == "newsletter_sent":
                notification =  "'" + name.title() + "' Newsletter sent."
        except Exception:
            print traceback.format_exc()
        return notification
    
    def notifyInterface(self,instant):
        notifications = []
        for newsletter in instant["notification_raw"]:
            name = instant["sql_data"][newsletter["newsletter_id"]]
            notifications.append({
                "name":name,
                "newsletter_id" : newsletter["newsletter_id"],
                "notification" : self.generateResponse(newsletter,instant)
            })
            
        return notifications

        