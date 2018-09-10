import json
import traceback


class ConstructTree(object):
    def __init__(self):
        # with open("people.json") as f:
        #     org_chart = json.load(f)
        # new_org_chart = []
        # for i in org_chart :
        #     if "reportsToId" not in i:
        #         i["reportsToId"] = None
        #     new_org_chart.append(i)
        # for i in org_chart :
        #     i["children"] = []
        # print json.dumps(org_chart,indent = 4)
        
        
        self.level_1_no = 6
        # self.start(new_org_chart)
        
    def returnLevels(self, chart, parent_ids):
        level = []
        level_ids = []
        for each in chart:
            if each["reportsToId"] in parent_ids:
                level.append(each)
                level_ids.append(each["web_id"])
        chart = [emp for emp in chart if emp["web_id"] not in level_ids]
        return level, level_ids, chart 
    
    def createData(self, parent_level, child_level, no_of_children,source_links):
        for each in parent_level:
            # children = [child for child in child_level if child["reportsToId"] == each["web_id"]]
            children = filter(
                                lambda c:
                                    bool(c["status_feedback"] or c["children"]) and  bool(c["reportsToId"] == each["web_id"])
                                ,child_level
                        )
            children = sorted(children, key = lambda x:len(x["children"]), reverse = True)
            if each.get("source_link") and each["source_link"] not in source_links: source_links.append(each["source_link"])
            if children:
                each["children"] = [] #don't remove this line, memory persistance issue
                each["children"].extend(children[:no_of_children])
                
                for ch in each["children"]:
                    if ch.get("source_link") and ch["source_link"] not in source_links: source_links.append(ch["source_link"])

                #remove selected children for next iteration
                for child in children:
                    child_level = [i for i in child_level if i["web_id"] != child["web_id"]]
        
        return parent_level
    
    # def findLevelOneWithChildren(self, level):
    def maintainOrderOfDiscover(self, level_1):
        try:
            level_1_no_child = [emp for emp in level_1 if not emp["no_of_children"]]
            level_1_with_child = [emp for emp in level_1 if emp["no_of_children"]]
            level_1 = level_1_with_child + level_1_no_child
        except Exception:
            print "ERROR in maintainOrderOfDiscover\n", traceback.format_exc()
        return level_1
    
    def start(self, chart, no_of_children, level_1_no):

        level_2, level_2_ids = [],[]
        level_3, level_3_ids = [],[]
        level_4, level_4_ids = [],[]
        level_5, level_5_ids = [],[]
        source_links = []

        #level 1
        level_1 = []
        level_1_ids = []
        for each in chart:
            if not each["reportsToId"]:
                level_1.append(each)
        chart = [emp for emp in chart if emp["web_id"] not in level_1_ids]
        # level_1.sort(key=lambda x:x["no_of_children"], reverse = True)
        
        level_1 = self.maintainOrderOfDiscover(level_1)
        level_1 = level_1[:level_1_no]
        level_1_ids = [emp["web_id"] for emp in level_1]
        
        if chart:
            #level 2
            level_2, level_2_ids,chart = self.returnLevels(chart, level_1_ids)
            
        if chart:
            #level 3
            level_3, level_3_ids,chart = self.returnLevels(chart, level_2_ids)
        if chart:
            #level 4
            level_4, level_4_ids,chart = self.returnLevels(chart, level_3_ids)
        if chart:
            #level 5
            level_5, level_5_ids,chart = self.returnLevels(chart, level_4_ids)

        no_of_children_lower = 6
        # level_4 = self.createData(level_4, level_5, no_of_children_lower)
        level_3 = self.createData(level_3, level_4, no_of_children_lower,source_links)
        level_2 = self.createData(level_2, level_3, no_of_children_lower,source_links)
        level_1 = self.createData(level_1, level_2, no_of_children,source_links)
        
        return level_1,source_links
        
if __name__ == '__main__':
    obj = ConstructTree()
    