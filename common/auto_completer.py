import json
from gearman import GearmanWorker
from many_stop_words import get_stop_words
from nltk.corpus import stopwords
class AutoComplete(object):
    
    def __init__(self):
        with open("helper/companieslist.json","r") as compList:
            self.compList = json.load(compList)
        removewords = stopwords.words("english")
        tmp_list = list(get_stop_words())
        removewords.extend(tmp_list)
        self.stopList = " " + " ".join(removewords)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("autoCompleteTata", self.completer)

    def completer(self, job, gm_job):
        json_data = json.loads(gm_job.data)
        query = json_data["search_term"].lower()
        query = " " + query
        if query in self.stopList:
            return json.dumps({"result":[]})
        else:
            comp_list = filter(lambda item: query in item, self.compList)
            return json.dumps({"result":comp_list})


if __name__ == '__main__':
    auto_obj = AutoComplete()
    auto_obj.gm_worker.work()