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
            completed_job_request = self.gm_client.submit_job("tell_specific_worker", data)
            data = json.loads(completed_job_request.result)
            print json.dumps(data["focus_word"], indent = 4)
            print raw_input("-----------")
        #    print completed_job_request
        #    result_dict = json.loads(reply)
        #    print result_dict["asked_attr_list"]

if __name__ == '__main__':
   SpacyClient().run()


# query_list = ["Which all are the best appartments available?", "Who all are the best developers available with you, if I needed villa?",
# "What all are the flats available with a gym and pool in it?", "What all kind of project types are available with you for 50lac?", "Which all developers provide properties with no vastu complaint?",
# "What all types of properties are HDFC approved?", "What would be the cost of an HDFC approved non-vastu complaint projects?", "What will I have to pay for a project with a swimming pool and 24hr power backup?",
# "What would be the budget that I have to keep in mind if I go for a villa with 4 bedrooms and it should be within the city premises.",
# "What all amenities can I get in a property if I have a budget between 3 to 4cr and vastu complaint should not be there.",
# "What all project types you have for 3-4cr, made by some renowned developers and should be approved by HDFC.",
# "Which all are the property that you suggest to be a good deal for 4cr?", "What is the price range for 4bhk?",
# "At what budeget can I get a flat with 2 bedrooms?", "What all projects are available with car parking space available?",
# "What all properties are available that is near to railway station or should be within 5kms.",
# "Who all are the developers that you deal with?", "what is the possesion date?", "what is launch and possesion date?",
# "what would be the advantage of buying these properties thru hdfc?", "what about eplilson kompally", "what are your ongoing residential and commercial projects that you are marketing in and around kolkata?",
# "what would be the cost of a flat in mumbai?", "i just want to know whats rate goining on for yashwin project", "what about your arg puram kanota",
# "who will verify these property?", "then what is your role ?", "what kind of properties do you have", "do you help in resale of new flats",
# "could you plz give the link", "can i get loan on this property from nationalize bank like hdf,icici,sbi etc?",
# "can you offer home loan on above property", "can you share such property details which are cover unde loan.", "hi are you offering loan in amrapali kingswood in noida extension",
# "is there any expert team in hdfc red who can take responsibilty?", "could you help me with the contact details",
# "please give me mob no of flat for rs 15 lac", "it is how far from nearest metro", "whats the average psf rate for residential flat?",
# "do you have properties in mysore?", "can u send me the link to it?", "are all these properties verified by hdfc?", "how do we know which ones are approved",
# "is the prashant nilaya project approved ?", "what about yesh greens", "can you provide me valid no. for sukhwani sepia wakad",
# "for a property worth 30 lacs, how much loan can i get", "which property listed on your website financed by hdfc",
# "need to understand why is this property listed on hdfc red..?", "is it like re-sale..?", "what is the diiference from buying hdfc red and availing hdfc home loan from hdfc bank..?",
# "could you provide me contact details", "if you could provide any contact", "who can take decisions", "can u help me the rate for neelkanth sanskriti ar karanjade",
# "can u help me with the rate for neelkanth sanskriti ar karanjade", "is it negotiable",
# "can you give details of 2 bhk flats in vallabh nagar area in bhosari", "can u provide me the number?", "can you provide loan without down payment",
# "are you having mantra 360 project finance in talegaon dabhade", "is there any mail id", "are there 2 bhk availble?",
# "what about pardus 1st main rd, coffee board layout, kempapura, hebbal", "what are the projects in kothrus", "what about kothrus",
# "is there any such possibility of getting 100% loan and zero down payment for flat from the developer?", "what do you suggest in terms of area",
# "is ajwa a good location?", "do you know any good residental projects in puri orrisa", "is it a famous name, well known in the area?",
# "could you please give me the developer'name and phone no", "what's the price of 1,700 sq ft ?", "is shubhankar durvaa approved by hdfc finance ?",
# "can u help me to know if there are any 3 bhk flats within the range of 10 km from hitech city",
# "can you tell me age of this apartments", "can you list down properties which are under construction", "did you find any other options",
# "what is rate of kumar piccadilly property?"]
