import json, traceback
import pymongo, os

from common.agent3_script import Agent3Functions


class DataCollector(object):
    def __init__(self):
        self.agent3_obj = Agent3Functions()
    
    def cleanLastLog(self):
        try:
            filepath = "people/cron_agent3employees_log.txt"
            if os.path.exists(filepath):
                with open(filepath, 'w') as f:
                    f.write("")
        except Exception:
            print "ERROR in cleanLastLog",traceback.format_exc()
    
    def run(self):
        try:
            self.cleanLastLog()
            session = self.agent3_obj.getSession()
            self.agent3_obj.saveAllPeople(session)
        except Exception:
            print "ERROR in DataCollector : ",traceback.format_exc()


if __name__ == '__main__':
    obj = DataCollector()
    obj.run()
    
    
