import json, pymongo
from copy import deepcopy
import time
from people.constructTree import ConstructTree


class MongoConvert(object):
    def __init__(self):
        self.tree_obj = ConstructTree()
        with open("./web/config.json","r") as config_file:
            self.config = json.load(config_file)
        if self.config["mongo_security_flag"]:
            self.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_client = MongoClient()
        # self.mongo_client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        MONGO_DB = "tata_company_data"
        self.mongo_db = self.mongo_client[MONGO_DB]
        # self.collection = "tata_people_profile"

    def flattenDict(self, org_chart_data):
        for each in org_chart_data:
            self.flatten_data.append(each)
            if each["children"]:
                children = deepcopy(each["children"])
                each["children"] = []
                self.flattenDict(children)

    def processData(self, voted_data):
        print "data received >>>>>",json.dumps(voted_data, indent = 4)
        root = voted_data[0]
        person_list = voted_data[0]["children"]
        print len(person_list)
        counter = 0
        for person_dict in person_list:

            if "@#@" not in person_dict["fullName"]:
                counter += 1
                person_dict["fullName"] = person_dict["fullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
        print len(person_list)
        root["children"] = person_list
        voted_data[0] = root
        print len(voted_data[0]["children"])
        # print ">>>>>",json.dumps(voted_data, indent = 4)
        # raw_input("---")
        return voted_data

    def processDataDiscover(self, voted_data):
        print len(voted_data)
        counter = 0
        for person_dict in voted_data:
            print json.dumps(person_dict, indent = 4)
            if person_dict["reportsToId"]: #to ensure no change in root node
                if "@#@" not in person_dict["fullName"]:
                    counter += 1
                    person_dict["fullName"] = person_dict["fullName"] + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter)
        no_of_children = 3
        tree = self.tree_obj.start(voted_data, no_of_children)
        # print "*"*50
        # print json.dumps(tree, indent = 4)
        # print "#"*50
        # raw_input("---")
        return tree

    def peopleData(self, collection):
        cursor = self.mongo_db[collection].find({})
        print cursor.count()
        counter = 1
        for data in cursor:
            if "_id" in data:
                print data["_id"]
                mongo_id = data["_id"]
                del data["_id"]
            send_to_flatten = deepcopy(data["company_data"])
            self.flatten_data = []
            self.flattenDict(send_to_flatten)
            print "*"*50
            # print json.dumps(self.flatten_data, indent = 4)
            print "*"*50
            # raw_input("---")
            discover_flag = False
            discover_flag = next((True for i in self.flatten_data if "discoverydb" in i["image_url"]), False)
            source_link = "https://www.kable.co.uk/"
            if discover_flag:
                tree = self.processDataDiscover(self.flatten_data)
                data["company_data"] = tree
                source_link = "https://discoverorg.com/"
                if "source" in tree[0]:
                    source_link = tree[0]["source"]
                data.update({
                "crawled_timestamp" : time.time(),
                "source_name" : "discover",
                "source_link" : [source_link]
                    })
                # print "discover >>>>",json.dumps(tree, indent = 4)
                # raw_input("++++")
            else:
                tree = self.processData(data["company_data"])
                data["company_data"] = tree
                data.update({
                "crawled_timestamp" : time.time(),
                "source_name" : "kable",
                "source_link" : [source_link]
                    })
            # print "other >>>>",json.dumps(data, indent = 4)
                # raw_input("++++")
                # raw_input("some other source found !!!")

            self.mongo_db[collection].update({"_id" : mongo_id},data)
            print "*"*50
            # print json.dumps(data, indent = 4)
            print "*"*50
            # raw_input("===")
            self.flatten_data = []

    def processGeoData(self):
        cursor = self.mongo_db["tata_geographic_collection"].find({})
        for data in cursor:
            if "_id" in data:
                print data["_id"]
                mongo_id = data["_id"]
                del data["_id"]

            # print json.dumps(data, indent = 4)
            data.update({
                "crawled_timestamp" : time.time(),
                "source_name" : "kable"
                })
            comp_data = data["company_data"]
            counter = 0
            for key,val in comp_data.iteritems():
                if not key == "sources":
                    new_val = []
                    for code in val:
                        counter += 1
                        new_val.append(code + "@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(time.time()) + "_" + str(counter))
                    comp_data[key] = new_val
            if "sources" in comp_data:
                temp = comp_data["sources"]
                del comp_data["sources"]
                comp_data["source_link"] = temp

            data["company_data"] = comp_data
            print json.dumps(data, indent=4)
            self.mongo_db["tata_geographic_collection"].update({"_id" : mongo_id},data)



if __name__ == '__main__':
    obj = MongoConvert()
    coll_name = "tata_people_collection"
    obj.peopleData(coll_name)
    obj.processGeoData()
