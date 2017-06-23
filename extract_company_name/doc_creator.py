import gearman
import json
import spacy
from spacy.symbols import *
import re
import traceback
from nltk.corpus import stopwords
from nltk.stem.porter import *
from tell_worker_spacy_specific import TellSpecificWorker
from wh_worker_spacy_specific import WhSpecificWorker

class SpacyWorker(object):

    def __init__(self):
        print "\n Loading spacy...."
        self.nlp = spacy.load('en')
        self.tell_obj = TellSpecificWorker()
        self.wh_obj = WhSpecificWorker()
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gearman_worker.register_task("doc_creator", self.main)

    def main(self, job, gearman_job):
        try:
            print "\n inside doc creator"
            doc = ""
            json_data = json.loads(gearman_job.data)
            json_data["focus_word"] = []
            query = json_data['sentence'].lower().strip()
            doc = self.nlp(query)
            json_data["doc"] = doc
            if "call_type" in json_data:
                if json_data["call_type"] == "tell":
                    json_data = self.tell_obj.main(json_data)
                elif json_data["call_type"] == "wh":
                    json_data = self.wh_obj.main(json_data)
        except Exception as e:
            print "\n Error in main : ", e
            print traceback.format_exc()
        print json.dumps(json_data, indent = 4)
        return json.dumps(json_data)


if __name__ == "__main__":
    SpacyWorker().gearman_worker.work()
