import httplib, urllib, base64
import json
import enchant
import gearman
import sys

class BingSpellChecker():

    def __init__(self):
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("target_being_spell_check", self.checkBeing)
        self.enchat_ob = enchant.Dict("en_US")

    def checkBeing(self, gearman_job, notification_data):
    # def checkBeing(self,notification_data):
        data = json.loads(notification_data.data)
        # query = notification_data
        query = str(data['query'])
        print "Actual Query -->", query
        query = self.checkIfWrong(query)
        print "Corrected Query -->", query
        return query

    def checkIfWrong(self, query):
        corrected_list = []
        query_split_list = query.split()
        
        for words in query_split_list:
            if not self.enchat_ob.check(words) and len(words)>1:
                query = self.bingApiCall(query)
                break
        return query


    def bingApiCall(self, query):
        
        headers = {
            'Ocp-Apim-Subscription-Key': '5a66a1e3ee87458897d42c972966e4e2',
        }
        # headers = {
        #     'Ocp-Apim-Subscription-Key': 'aa8f45916c184e4882db002d1f183537',
        # }
        # Request parameters
        params = urllib.urlencode({
            'text': query,
            'mode': 'spell'
        })

        try:
            conn = httplib.HTTPSConnection('api.cognitive.microsoft.com')
            conn.request("GET", "/bing/v7.0/spellcheck/?%s" % params, "", headers)
            print conn.status
            response = conn.getresponse()
            data = response.read()
            conn.close()
        except Exception as e:
            print("[Errno {0}] {1}".format(e.errno, e.strerror))
            return "query"

        corrected_query = self.postProcessing(query,data)
        print "==" * 50
        print "\nuser query => \t",query,"\ncorrected_query => \t",corrected_query,"\n"
        print "==" * 50
        return corrected_query

    def postProcessing(self, query, data):
        word_list = []
        data_dict = {}
        correction_dict = {}
        corrected_query = ''
        data_dict = json.loads(data)
        query_list = query.split()

        for word in data_dict['flaggedTokens']:
            correction_dict[str(word['token'])] = str(word['suggestions'][0]['suggestion'])

        for i in query_list:
            if i in correction_dict.keys():
                i = i.replace(i,correction_dict[i])
                corrected_query = corrected_query + ' ' + i
            else:
                corrected_query = corrected_query + ' ' + i
        return corrected_query


if __name__ == '__main__':
    # sc = spellChecker()
    # query = sys.argv[1]
    # sc.checkIfWrong(query)
    BingSpellChecker().gm_worker.work()
    # while True:
    #     try:
    #         spellChecker().checkBeing(raw_input("-------query----"))
    #     except Exception:
    #         print "-------------*********************************----------------"
    #         break