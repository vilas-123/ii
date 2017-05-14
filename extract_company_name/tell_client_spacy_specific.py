import json
import gearman

class SpacyClient(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])

    def run(self):
        # query_list = [
            # "exl light systems analysis report",
            # "show the exl light systems results",
            # "Give me details of exl light systems",
            # "microsoft light systems analysis report",
            # "Give me details of Mircosoft light systems",
            # "Give me detailed information for Mircosoft light systems",
            # "Show me detailed information for Oracle light systems",
            # "Can you show me information for Oracle light systems",
            # "show microsoft light systems analysis report",
            # "Give me details of exl light systems",
            # "show the exl light systems results",
            # "Give me details of Mircosoft",
            # "Give me detailed information for Mircosoft",
            # "Show me detailed information for Oracle",
            # "Can you show me information for Oracle",
            # "show microsoft analysis report",
            # "microsoft analysis report",
            # "give the microsoft analysis report for this year",
            # "i want to see results for microsoft",
            # "results for microsoft",
            # "swot analysis for micosoft",
            # "swot analysis of microsoft",
            # "i want to have a look at exl service holdings",
            # "i want to look at exl service holdings",
            # "i want to see report of genpact limited",
            # "show me insights of genpact limited",
            # "give me information on microsoft",
            # "give me information on strategies of microsoft ",
            # "give me information on microsoft light systems",
            # "give me information on strategies of microsoft light systems"
            # # "does this builder has any projects in pune",
            # # "does the gym in this projects has cross - fit facility",
            # # "are the prices going to drop in magarpatta",  ???
            # # "Are these developer's projects approved by hdfc?",
            # # "do you help in resale of new flats",
            # # "do you have properties in mysore",
            # # "are you going to send me the location of this project"
            # ]
        query_list =  [
                "do you have analysis report of tata",
                "give me information on microsoft",
                "give me information on strategies of microsoft ",
                "give me information on microsoft light systems",
                "give me information on strategies of microsoft light systems",
                "exl light systems analysis report",
                "show the exl light systems results",
                "Give me details of exl",
                "Give me details of exl light systems",
                "microsoft light systems analysis report",
                "Give me details of Mircosoft light systems",
                "Give me detailed information for Mircosoft light systems",
                "Show me detailed information for Oracle light systems",
                "Can you show me information for Oracle light systems",
                "show microsoft light systems analysis report",
                "Give me details of exl light systems",
                "show the exl light systems results",
                "Give me details of Mircosoft",
                "Give me detailed information for Mircosoft",
                "Show me detailed information for Oracle",
                "Can you show me information for Oracle",
                "show microsoft analysis report",
                "microsoft analysis report",
                "give the microsoft analysis report for this year",
                "i want to see results for microsoft",
                "results for microsoft",
                "swot analysis for micosoft",
                "swot analysis of microsoft"
                ]

        for query in query_list:
            print query
            data = json.dumps({'sentence': query})
            completed_job_request = self.gm_client.submit_job("tell_worker", data)
            data = json.loads(completed_job_request.result)
            print json.dumps(data["focus_word"], indent = 4)
            print raw_input("-----------")
        #    print completed_job_request
        #    result_dict = json.loads(reply)
        #    print result_dict["asked_attr_list"]

if __name__ == '__main__':
   SpacyClient().run()
