# from references_and_assets imp
from copy import deepcopy
from nltk import ngrams
import json

class ProdMarketing():
    def __init__(self):
        self.struct_json,self.syns_json = self.readJson()
    
    def readJson(self):
        with open("inputs/struct.json","r") as json_file:
            struct_json = json.load(json_file)
        with open("inputs/synonym.json","r") as json_file:
            syns_json = json.load(json_file)
        return struct_json,syns_json
    
    def searchAlgo(self,q_grams):
        matches = {}
        ordered_keys = sorted(q_grams, key=lambda key: q_grams[key],reverse = True)
        for key in ordered_keys:
            for q_gram in q_grams[key]:
                path,status,cur_path = [],[False],""
                source_json = deepcopy(self.struct_json)
                path,status = self.stumbleOn(q_gram,path,cur_path,status,source_json)
                # print path,status
                if any(status):
                    matches[q_gram] = filter(None , path)           #applied set operation on q_gram list so that avoid dub.
        return matches
    
    def stumbleOn(self,q_gram,path,cur_path,status,source_json):    #recursive function
        # print "----->>>>>",q_gram,path
        for key,value in source_json.items():
            if key in ["spfiles"] : continue                        #important step level 2
            if key not in ["spfiles"] and (key.lower() in [q_gram] or (key in self.syns_json and list(set([q_gram]).intersection(set(map(lambda syns: syns.lower() ,self.syns_json[key])))))):
                cur_path = str(cur_path + "/@/" + key) if cur_path else key            #current path track
                status[-1] = True
                path.append(cur_path)
                status.append(False)
                break
                # print key ,path; import pdb; pdb.set_trace()
            elif isinstance(value,dict) and value:
                cur_path = str(cur_path + "/@/" + key) if cur_path else key             #current path track
                path,status = self.stumbleOn(q_gram,path,cur_path,status,value)
                # print "<<<<<<------ ",cur_path,status
                if not status[-1] : cur_path = "/@/".join(cur_path.split("/@/")[:-1])   #important step level 1 & depends on status.append(False) # remove folder name from path if no match found 
        return path,status
                
    def takeOff(self,query):
        return query
    
    def grams(self,query):
        q_grams = {}
        words_num = len(query)
        g_limit = 4 if words_num > 4 else words_num
        q_grams = dict(map(lambda grams: (grams,map(lambda ngram : " ".join(ngram),ngrams(query.split(), grams))),range(1,g_limit,1)))
        return q_grams
    
    def itsGenealogy(self,value,path):
        response = {}
        f_loc = "/".join(path) + "/"
        documents = value["spfiles"] if "spfiles" in value else []
        response["documents"] = map(lambda f_name : f_loc + f_name,documents)
        response["successor"] = filter(lambda sub_topic: sub_topic not in ["spfiles"] , value.keys())
        response["predecessor"] =   path [-2] if path and len(path) >= 2 else ""
        response["matched"] = path[-1] if path else ""
        response["path"] = path
        return response
        
    
    def iterOnJson(self,values):
        response = []
        struct_json = deepcopy(self.struct_json)
        dirs_name = map(lambda path: path.split("/@/"),deepcopy(values))
        response = map(lambda path: self.itsGenealogy(reduce(lambda values, key: values[key], path, struct_json),path) , dirs_name)
        # print response
        return response
    
    def botInterface(self,query,):
        response = {}
        # query = self.takeOff(query)
        q_grams = self.grams(query)
        matches = self.searchAlgo(q_grams)
        # import pdb; pdb.set_trace()
        if matches:
            response.update(dict(map(lambda (key,values): (str(key),self.iterOnJson(values)),matches.items())))
        # matches =  self.references_and_assets(q_grams)
        print "PRODUCT MARKETING : " ,json.dumps(response,indent =4)
        return response
    
    
    
if __name__ == '__main__':
    while True:
        #"give me white paper on APAC "
        query = raw_input("Query : ")
        # print "query : ",query
        print json.dumps(ProdMarketing().botInterface(query.lower()),indent =4)
        
        
    
    
    
    