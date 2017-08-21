from pattern.en import singularize
from nltk.stem import PorterStemmer
from nltk import word_tokenize, pos_tag, ne_chunk
import sys
# import spacy
# sentence = "Exl Pvt Ltd this Year Analysis"
class Organisation(object):
    def __init__(self):
        self.stm = PorterStemmer()
        self.debug = 1
        self.adj = ["angry","angrier","angriest","bad","worse","worst","big","bigger","biggest","bitter","bitterer","bitterest","black","blacker","blackest","bland","blander","blandest","bloody","bloodier","bloodiest","blue","bluer","bluest","bold","bolder","boldest","bossy","bossier","bossiest","brave","braver","bravest","brief","briefer","briefest","bright","brighter","brightest","broad","broader","broadest","busy","busier","busiest","calm","calmer","calmest","cheap","cheaper","cheapest","chewy","chewier","chewiest","chubby","chubbier","chubbiest","classy","classier","classiest","clean","cleaner","cleanest","clear","clear","clearest","clever","cleverer","cleverest","close","closer","closest","cloudy","cloudier","cloudiest","clumsy","clumsier","clumsiest","coarse","coarser","coarsest","cold","colder","coldest","cool","cooler","coolest","crazy","crazier","craziest","creamy","creamier","creamiest","creepy","creepier","creepiest","crispy","crispier","crispiest","cruel","crueller","cruellest","crunchy","crunchier","crunchiest","curly","curly","curliest","curvy","curvier","curviest","cute","cuter","cutest","damp","damper","dampest","dark","darker","darkest","deadly","deadlier","deadliest","deep","deeper","deepest","dense","denser","densest","dirty","dirtier","dirtiest","dry","drier","driest","dull","duller","dullest","dumb","dumber","dumbest","dusty","dustier","dustiest","early","earlier","earliest","easy","easier","easiest","faint","fainter","faintest","fair","fairer","fairest","fancy","fancier","fanciest","far","further/farther","furthest/farthest","fast","faster","fastest","fat","fatter","fattest","few","fewer","fewest","fierce","fiercer","fiercest","filthy","filthier","filthiest","fine","finer","finest","firm","firmer","firmest","fit","fitter","fittest","flaky","flakier","flakiest","flat","flatter","flattest","fresh","fresher","freshest","friendly","friendlier","friendliest","full","fuller","fullest","funny","funnier","funniest","gentle","gentler","gentlest","gloomy","gloomier","gloomiest","good","better","best","grand","grander","grandest","grave","graver","gravest","greasy","greasier","greasiest","great","greater","greatest","greedy","greedier","greediest","gross","grosser","grossest","guilty","guilter","guiltiest","hairy","hairier","hairiest","handy","handier","handiest","happy","happier","happiest","hard","harder","hardest","harsh","harsher","harshest","healthy","healthier","healthiest","heavy","heavier","heaviest","high","higher","highest","hip","hipper","hippest","hot","hotter","hottest","humble","humbler","humblest","hungry","hungrier","hungriest","icy","icier","iciest","itchy","itchier","itchiest","juicy","juicier","juiciest","kind","kinder","kindest","large","larger","largest","late","later","latest","lazy","lazier","laziest","light","lighter","lightest","likely","likelier","likeliest","little","littler","littlest","lively","livelier","liveliest","lonely","lonlier","loneliest","long","longer","longest","loud","louder","loudest","lovely","lovelier","loveliest","low","lower","lowest","mad","madder","maddest","mean","meaner","meanest","messy","messier","messiest","mild","milder","mildest","moist","moister","moistest","narrow","narrower","narrowest","nasty","nastier","nastiest","naughty","naughtier","naughtiest","near","nearer","nearest","neat","neater","neatest","needy","needier","neediest","new","newer","newest","nice","nicer","nicest","noisy","noisier","noisiest","odd","odder","oddest","oily","oilier","oiliest","old","older/elder","oldest/eldest","plain","plainer","plainest","polite","politer","politest","poor","poorer","poorest","pretty","prettier","prettiest","proud","prouder","proudest","pure","purer","purest","quick","quicker","quickest","quiet","quieter","quietest","rare","rarer","rarest","raw","rawer","rawest","rich","richer","richest","ripe","riper","ripest","risky","riskier","riskiest","roomy","roomier","roomiest","rough","rougher","roughest","rude","ruder","rudest","rusty","rustier","rustiest","sad","sadder","saddest","safe","safer","safest","salty","saltier","saltiest","sane","saner","sanest","scary","scarier","scariest","shallow","shallower","shallowest","sharp","sharper","sharpest","shiny","shinier","shiniest","short","shorter","shortest","shy","shyer","shyest","silly","sillier","silliest","simple","simpler","simplest","sincere","sincerer","sincerest","skinny","skinnier","skinniest","sleepy","sleepier","sleepiest","slim","slimmer","slimmest","slimy","slimier","slimiest","slow","slower","slowest","small","smaller","smallest","smart","smarter","smartest","smelly","smellier","smelliest","smoky","smokier","smokiest","smooth","smoother","smoothest","soft","softer","softest","soon","sooner","soonest","sore","sorer","sorest","sorry","sorrier","sorriest","sour","sourer","sourest","spicy","spicier","spiciest","steep","steeper","steepest","stingy","stingier","stingiest","strange","stranger","strangest","strict","stricter","strictest","strong","stronger","strongest","sunny","sunnier","sunniest","sweaty","sweatier","sweatiest","sweet","sweeter","sweetest","tall","taller","tallest","tan","tanner","tannest","tasty","tastier","tastiest","thick","thicker","thickest","thin","thinner","thinnest","thirsty","thirstier","thirstiest","tiny","tinier","tiniest","tough","tougher","toughest","true","truer","truest","ugly","uglier","ugliest","warm","warmer","warmest","weak","weaker","weakest","wealthy","wealthier","wealthiest","weird","weirder","weirdest","wet","wetter","wettest","wide","wider","widest","wild","wilder","wildest","windy","windier","windiest","wise","wiser","wisest","worldly","worldlier","worldliest","worthy","worthier","worthiest","young","younger","youngest"]
        self.sentences = ["what do you know about tata aig plans in 2017",
                    "i want to know about tata exlsi",
                    "what are the inmarsat india strategies this year",
                    "analysis report of inmarsat india",
                    "show the exl light systems results",
                    "Give me details of exl light systems",
                    "analysis of tata chemicals",
                    "Give me details of Mircosoft light systems",
                    "Give me detailed information for Mircosoft light systems",
                    "Show me detailed information for Oracle systems",
                    "Can you show me information for Oracle systems",
                    "show microsoft private ltd analysis report",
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
                    "swot analysis of microsoft",
                    "do you have information of genpact global",
                    "do you have information on strategies of genpact global"]

    def findOrg(self, query=""):
        org = ""
        exclude_nouns = [self.stm.stem(singularize(i)) for i in [ "reports", "analysis", "information", "results", "strategy", "year", "data", "analytic", "analyse", "details"]]
        if query:
            self.sentences = [query]
        for isent in self.sentences:
            # print "isent------",isent
            # print "early tags---->",pos_tag(word_tokenize(isent))
            tmp_sent= []
            print pos_tag(word_tokenize(isent))
            for i in pos_tag(word_tokenize(isent)):
                if "NN" or "JJ" in i[1]:
                    if self.stm.stem(singularize(i[0])) not in exclude_nouns:
                        tmp_sent.append(i[0].title())
                else:
                    tmp_sent.append(i[0])
            chunks = list(ne_chunk(pos_tag(word_tokenize(" ".join(tmp_sent)))))
            print chunks
            # print chunks
            # c1 = chunks[0]
            orgname=[]
            neworgname = []
            for c in chunks:
                if hasattr(c, "label") and hasattr(c, "leaves"):
                    # print c.label()
                    
                    if c.label() == "ORGANIZATION" or c.label() == "PERSON":
                        # print c.label()
                        # print c.leaves()
                        orgname.extend(c.leaves())
            if orgname != []:
                for i in orgname:
                    if "NN" in i[1]:
                        
                        if any(i[0].lower() not in x for x in exclude_nouns):
                            if self.debug: print i
                            neworgname.append(i[0].strip())
            
            if neworgname:
                if self.debug: print "neworgname[0]", neworgname[0]
                self.adj.extend(["me"])
                for word in self.adj:
                    if word == neworgname[0].lower():
                        del neworgname[0]
                org = " ".join(neworgname).lower()
            if self.debug:print "extracted----->", org
            if query:
                return org
    
if __name__ == '__main__':
    obj_ = Organisation()
    try:
        obj_.findOrg(sys.argv[1])
    except:
        obj_.findOrg()