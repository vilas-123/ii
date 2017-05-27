import json

class TraverseTree(object):
    def __init__(self):
        # with open('nested_data.json') as f:
        #     data = json.load(f)
        # self.run(data)
        pass
        
    def flatten(self, data):
        
        for emp in data:
            temp = {}
            temp["name"] = emp["fullName"]
            self.flat_data.append(temp)
            
            if "children" in emp and emp["children"]:
                self.flatten(emp["children"])
        
    def run(self, data):
        if data:
            data = data[0]
        self.flat_data = []
        employee_list = []
        # print json.dumps(data, indent = 4)
        # raw_input("---")
        if "children" in data and data["children"]:
            employee_list = data["children"]
            print employee_list
            self.flatten(employee_list)
        return self.flat_data        
if __name__ == '__main__':
    obj = TraverseTree()
    