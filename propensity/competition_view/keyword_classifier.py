import tweepy
import json,traceback,re,string
import pandas as pd

class KeywordClassifier(object):

    def __init__(self):
        self.initialize()

    def removeEmptyRowSColumns(self,df):
        df = df.dropna(axis='columns', how='all')
        df = df.dropna(axis='rows', how='all')
        return df

    def initialize(self):
        try:
            self.special_char = "!@#$%^&*()[]{};:,./<>?\|`~-=_+"
            self.translation_table = string.maketrans(self.special_char, ' ' * len(self.special_char))
            category = ['Network','Cloud & Hosting','UCC','Security','Mobility','Digital','Media']
            xls = pd.ExcelFile('./propensity/competition_view/competition view data.xlsx')
            xl_file = xls.parse('keywords')
            xl_file = xl_file.fillna('')
            xl_file = self.removeEmptyRowSColumns(xl_file)
            df = xl_file[['Intent Topics', 'Unnamed: 1', 'Unnamed: 2', 'Unnamed: 3','Unnamed: 4', 'Unnamed: 5', 'Unnamed: 6', 'Unnamed: 7','Unnamed: 8']]
            df.columns = list(df.iloc[0].values)
            df = df.iloc[1:]
            column = list(df.columns.values)
            self.keyword_dict = {each :list(set(list(filter(None,list(df[each].values)))))+[each] for each in column if each in category}
        except Exception as e:
            print "Error in initialize:\n", traceback.format_exc(), e
            self.keyword_dict={}
            self.translation_table={}

    def getClassificationDict(self,matched_result,category,sub_category):
        result=[]
        for each in matched_result:
            if isinstance(each,tuple): each = filter(None,list(each))
            elif isinstance(each,list): each = filter(None,each)
            elif isinstance(each,str) : each = [each]
            for e in each : result.append({'category' :category,'sub_category':sub_category,'keyword_matched':e})
        return result

    def getClassificationFromString(self,text) :
        # print ("getClassificationFromString !!!!!")
        result = []
        try:
            for category,keyword_list in self.keyword_dict.items():
                for sub_category in keyword_list:
                    matched_result = re.findall('\\b('+sub_category+')\\b', text, flags=re.IGNORECASE)
                    matched_result = [str(each) if isinstance(each,unicode) else each for each in matched_result]
                    temp = self.getClassificationDict(matched_result,category,sub_category)
                    if temp and isinstance(temp,list):result.extend(temp)
                    if temp and isinstance(temp,dict):result.append(temp)
        except Exception as e:
            print traceback.format_exc()
        return result

    def camelCaseSplit(self,identifier):
        matches = re.finditer('.+?(?:(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|$)', identifier)
        return [m.group(0) for m in matches]

    def getHastagText(self,text):
        try:
            if bool(re.search(r'\d', text)) : text = re.sub(r'\d+', '', text)
            if text and text.isalpha() and not (text.isupper() or text.islower()): word_from_hastag = (' ').join(self.camelCaseSplit(text))
            else : word_from_hastag = text
        except Exception as e:
            print traceback.format_exc()
            word_from_hastag = text
        return word_from_hastag

    def getClassificationFromHastags(self,text) :
        # print ("getClassificationFromHastags !!!!!")
        result = []
        try:
            hastags = list({tag.strip("#") for tag in text.split() if tag.startswith("#")})
            hastags = [str(each_hastag).translate(self.translation_table) for each_hastag in hastags]
            hastags = [self.getHastagText(each_hastag.strip()) for each_hastag in hastags if not each_hastag.isdigit() ]
            for each in hastags:
                temp = self.getClassificationFromString(each)
                if temp : result.extend(temp)
        except Exception as e:
            print traceback.format_exc()
        return result,hastags

    def genratePattern(self,pattern):
        pattern=str(pattern)
        variations = [pattern,pattern.replace(" ", "")]

        pattern_without_specialchar = pattern.translate(None,self.special_char)
        if pattern_without_specialchar not in variations :variations.append(pattern_without_specialchar)

        pattern_without_specialchar_space  = pattern_without_specialchar.replace(" ", "")
        if pattern_without_specialchar_space not in variations :variations.append(pattern_without_specialchar_space)

        pattern_without_bracket = re.sub(r'\([^)]*\)', '', pattern).replace(" |", "|")
        if pattern_without_bracket not in variations :variations.append(pattern_without_bracket)

        pattern_without_bracket_space = pattern_without_bracket.replace(" ", "")
        if pattern_without_bracket_space not in variations :variations.append(pattern_without_bracket_space)

        pattern_without_bracket_specialchar = pattern_without_bracket.translate(None,self.special_char)
        if pattern_without_bracket_specialchar not in variations :variations.append(pattern_without_bracket_specialchar)

        pattern_without_bracket_specialchar_space = pattern_without_bracket_specialchar.replace(" ", "")
        if pattern_without_bracket_specialchar_space not in variations :variations.append(pattern_without_bracket_specialchar_space)

        return variations

    def getClassificationByVariation(self,text,hastags):
        # print ("getClassificationByVariation !!!!!")
        result = []
        try:
            for category,keyword_list in self.keyword_dict.items():
                for sub_category in keyword_list:
                    shortcode = [each.replace('(', '').replace(')', '') for each in re.findall('\([^)]*\)', sub_category)]
                    variations = self.genratePattern(sub_category)
                    if shortcode :
                        for each in shortcode:
                            if each not in variations :variations.append(each)
                    # print json.dumps(variations,indent=4)
                    pattern = ('|').join(variations)
                    matched_result = re.findall('\\b('+pattern+')\\b', text, flags=re.IGNORECASE)
                    if not matched_result and hastags: re.findall('\\b('+pattern+')\\b', (' ').join(hastags), flags=re.IGNORECASE)
                    matched_result = [str(each) if isinstance(each,unicode) else each for each in matched_result]
                    temp = self.getClassificationDict(matched_result,category,sub_category)
                    if temp:result.extend(temp)
        except Exception as e:
            print traceback.format_exc()
        return result

    def keywordClassification(self, text):
        final_result = {}
        try:
            text = re.sub(r'[^\x00-\x7f]',r'',text)
            result_from_string = self.getClassificationFromString(text)
            result_from_hastags, hastags = self.getClassificationFromHastags(text)
            result_from_variations = self.getClassificationByVariation(text,hastags)

            merged_result = result_from_string + result_from_hastags + result_from_variations
            merged_result = {frozenset(item.items()):item for item in merged_result}.values()

            for each in merged_result:
                category, sub_category = each.get('category',''),each.get('sub_category','')
                if sub_category and category:
                    if category not in final_result: final_result[category] = []
                    if sub_category not in final_result[category]:final_result[category].append(sub_category)

        except Exception as e:
            print "Error in classify_competiton_text:\n", traceback.format_exc(), e
        return final_result

if __name__ == '__main__':
    KeywordClassifier().keywordClassification("network")
