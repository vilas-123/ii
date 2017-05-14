import json
import gearman

class SpacyClient(object):

    def __init__(self):
        self.gm_client = gearman.GearmanClient(['localhost:4730'])

    def run(self):
        query_list = [
            "can this price vary bhkwise",  #noun verb (verb to price)
            "could this price vary bhkwise", #noun verb
            "would this price vary bhkwise", #noun verb
            "will this price vary bhkwise",  #noun verb
            "does this builder has any projects in pune", #verb noun (verb to noun dobj)
            "does the gym in this projects has cross - fit facility", #verb noun (verb to noun dobj)
            "is this apartment located in aundh?", #noun verb (noun to verb acl)
            "are the prices going to drop in magarpatta", #noun verb (noun to verb vbg find next verb)
            "is this project worth for the money I am paying", #noun adj (adj to prep)
            "Are these developer's projects approved by hdfc?",#noun to verb
            "Is any 3bhk available with 24hr power backup for a budget of 10cr",
            "Is any 3 bhk available with 24hr power backup for a budget of 10cr",
            "do you help in resale of new flats",
            "are all these properties verified by hdfc",
            "do you have properties in mysore",
            "is the prashant nilaya project approved",
            "are you going to send me the location of this project",
            "Is there any projects available with a gym?",
            "Are the projects approved by HDFC?",
            "Are any projects available for 4cr?",
            "Are there any flats which is near to railway station?",
            "are there any properties costing around 5.5cr",
            "is this project really having all mentioned amenities.",
            "is this project ready to move",
            "is any 2bhk available by this year end?",
            "is this project available by 2018?",
            "is there any expert team in hdfc red who can take responsibilty",
            "is this price valid and can it be negotiated",
            "Are these developer's projects are approved by hdfc?",
            "can you give me price",
            "can you tell me the price",
            "can you share the price details",
            "could you help me with the price details",
            "could you tell me the price",
            "would you help me with the price",
            "would you tell me the price",
            "would you share the price",
            "would this price vary bhkwise",
            "will you help me to get price details",
            "will you tell me the price",
            "will you share the price",
            "will this price vary bhkwise",
            "can i know the price",
            "could i know the price",
            "would i know the price details",
            "will i get the price details"
            ]

        for query in query_list:
            print query
            data = json.dumps({'sentence': query})
            completed_job_request = self.gm_client.submit_job("yn_specific_worker", data)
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
