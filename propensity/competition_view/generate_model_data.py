import os
import json
import pickle
import pandas as pd
import numpy as np

class DataGenerator():

    def __init__(self):
        pass

    def generate_data(self, model_name):
        classification_sections = ["primary themes", "secondary themes", "objectives"]
        themes_mapping = {"business use case":"business","analyst testimony":"testimony"}

        file1 = pd.ExcelFile("/home/shashank/Downloads/Theme and Objective - IOT.xlsx")
        first_df = file1.parse("Final Themes")
        first_df = first_df.rename(columns=dict(map(lambda x:(x,x.strip().lower()), first_df.columns)))
        file2 = pd.ExcelFile("/home/shashank/Downloads/Competition _view100.xlsx")
        second_df = file2.parse("Themes", skiprows=3)
        second_df = second_df.rename(columns=dict(map(lambda x:(x,x.strip().lower()), second_df.columns)))
        for section in classification_sections:
            dataset = {
                "LightNLU":[],
                "word2vec":[]
                }
            if section == "objectives":
                second_df[section] = second_df.apply(self.get_objective_val, axis=1)
            else:
                second_df[section] = second_df.apply(self.get_theme_val, axis=1)
            for df in [first_df, second_df]:
                df = df[[section, "text"]]
                df = df.dropna()
                df[section] = df[section].apply(lambda x:x.strip().lower().split("-")[0].strip())
                df[section] = df[section].apply(lambda x:themes_mapping.get(x,x))
                dataset["word2vec"].extend(map(lambda x:tuple(x), df.values))

                LightNLU_df = df.rename(columns={section:"intent"})
                dataset["LightNLU"].extend(LightNLU_df.to_dict('records'))

            if model_name == "LightNLU" and dataset[model_name]:
                if not os.path.exists(model_name): os.makedirs(model_name)
                with open("{}/competition_view_{}.json".format(model_name, section.replace(" ","_")), "w") as f:
                    json.dump({"light_nlu_data":{"common_examples":dataset[model_name]}}, f, indent=4)

            elif model_name == "word2vec" and dataset[model_name]:
                if not os.path.exists(model_name): os.makedirs(model_name)
                np.random.shuffle(dataset[model_name])
                with open("{}/competition_view_{}_dump.pkl".format(model_name, section.replace(" ","_")),"w") as f:
                    pickle.dump(dataset[model_name],f)

    def get_theme_val(self, row):
        valid_columns = ["technology","business","testimony"]
        row_dict = row.to_dict()
        row_dict = dict(filter(lambda x:x[0] in valid_columns, row_dict.items()))
        colname = sorted(row_dict.items(), key=lambda x:x[1], reverse=True)[0][0]
        return colname

    def get_objective_val(self, row):
        valid_columns = ['awareness','consideration', 'decision']
        row_dict = row.to_dict()
        row_dict = dict(filter(lambda x:x[0] in valid_columns, row_dict.items()))
        colname = sorted(row_dict.items(), key=lambda x:x[1], reverse=True)[0][0]
        return colname

if __name__ == '__main__':
    obj = DataGenerator()
    obj.generate_data("LightNLU")
