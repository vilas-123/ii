import re
import os
import json
import pickle
import traceback
import pandas as pd
import numpy as np

class DataGenerator():

    def __init__(self):
        pass

    def generate_data(self, model_name):
        classification_sections = ["primary themes", "secondary themes", "objectives"]
        themes_mapping = {"business use case":"business","analyst testimony":"testimony"}
        file1 = pd.ExcelFile("./propensity/competition_excels/Theme and Objective - IOT.xlsx")
        first_df = file1.parse("Final Themes")
        first_df = first_df.rename(columns=dict(map(lambda x:(x,x.strip().lower()), first_df.columns)))
        file2 = pd.ExcelFile("./propensity/competition_excels/Competition _view100.xlsx")
        second_df = file2.parse("Themes", skiprows=3)
        second_df = second_df.rename(columns=dict(map(lambda x:(x,re.sub(r"^sub.+?theme(.+)?", "sub theme", x, flags=re.I).strip().lower()), second_df.columns)))
        file3 = pd.ExcelFile("./propensity/competition_excels/competition view data_new_tweets.xlsx")
        third_df = file3.parse("Tweets1")
        third_df = third_df.rename(columns=dict(map(lambda x:(x,re.sub(r"^sub.+?theme(.+)?", "sub theme", x, flags=re.I).strip().lower()), third_df.columns)))
        third_df = third_df.rename(columns={"tweet":"text","link":"source"})
        forth_df = file3.parse(" Tweets2")
        forth_df = forth_df.rename(columns=dict(map(lambda x:(x,re.sub(r"^sub.+?theme(.+)?", "sub theme", x, flags=re.I).strip().lower()), forth_df.columns)))
        forth_df = forth_df.rename(columns={"tweet":"text","link":"source"})

        assert all(second_df.columns == third_df.columns)
        assert all(second_df.columns == forth_df.columns)
        assert all(third_df.columns == forth_df.columns)
        print "Merging excels"
        second_df = pd.concat([second_df,third_df,forth_df], axis=0)

        theme_type_dataset = {"technology":[], "business":[], "testimony":[]}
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
                df["sub_theme"] = df[section].apply(self.get_subtheme_val)
                df[section] = df[section].apply(lambda x:x.strip().lower().split("-")[0].strip())
                df[section] = df[section].apply(lambda x:themes_mapping.get(x,x).strip().lower())

                word2vec_df = df[[section, "text"]]
                dataset["word2vec"].extend(map(lambda x:tuple(x), word2vec_df.values))

                LightNLU_df = df.rename(columns={section:"intent"})
                LightNLU_df = LightNLU_df.dropna()

                for theme_type in theme_type_dataset:
                    theme_type_df = LightNLU_df[LightNLU_df["intent"] == theme_type]
                    theme_type_df = theme_type_df[["sub_theme", "text"]]
                    theme_type_df = theme_type_df.dropna()
                    theme_type_df = theme_type_df.rename(columns={"sub_theme":"intent"})
                    theme_type_dataset[theme_type].extend(theme_type_df.to_dict('records'))

                LightNLU_df = LightNLU_df[["intent", "text"]]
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

        for theme_type, data in theme_type_dataset.items():

            if not os.path.exists(model_name): os.makedirs(model_name)
            if data and model_name == "LightNLU":
                with open("{}/competition_view_{}.json".format(model_name, theme_type.replace(" ","_")), "w") as f:
                    json.dump({"light_nlu_data":{"common_examples":data}}, f, indent=4)
                print "\t",theme_type, len(data), "saved..!!"

    def get_theme_val(self, row):
        colname = ""
        try:
            valid_columns = ["technology","business","testimony"]
            original_row_dict = row.to_dict()
            row = row.fillna("")
            row_dict = dict(filter(lambda x:x[0] in valid_columns and x[1], original_row_dict.items()))
            if row_dict:
                colname = sorted(row_dict.items(), key=lambda x:x[1], reverse=True)[0][0]
                ordered_colnames = list(row.keys())
                sub_theme_index = ordered_colnames.index(colname) + 1
                sub_theme = ", ".join(map(lambda x:x.strip().lower().strip("#").strip(), row.values[sub_theme_index].split(",")))
                colname = (colname + " - " + sub_theme) if sub_theme else colname
        except Exception as e:
            import pdb; pdb.set_trace()
        return colname

    def get_objective_val(self, row):
        valid_columns = ['awareness','consideration', 'decision']
        row_dict = row.to_dict()
        row_dict = dict(filter(lambda x:x[0] in valid_columns, row_dict.items()))
        colname = sorted(row_dict.items(), key=lambda x:x[1], reverse=True)[0][0]
        return colname

    def get_subtheme_val(self, data_str):
        subtheme = ""
        try:
            splitted_data = data_str.strip().lower().split("-")
            if len(splitted_data) > 1:
                data_str = "-".join(splitted_data[1:]).strip().replace("+","&")
                data_str = "+".join(map(lambda x:re.sub(r"#|@","",x).strip(),data_str.split(",")))
                subtheme = data_str.strip().lower().replace(" ","_")
        except Exception as e:
            print "Error in get_subtheme_val:\n", traceback.format_exc(), e
        return subtheme
        # lambda x:"+".join("-".join(x.strip().lower().split("-")[1:]).strip().replace("+","&").replace(" ","_").split(", ")) if len(x.strip().lower().split("-")) > 1 else "")
if __name__ == '__main__':
    obj = DataGenerator()
    obj.generate_data("LightNLU")
