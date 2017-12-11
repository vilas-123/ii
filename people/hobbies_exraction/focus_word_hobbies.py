#!/usr/bin/env python
# -*- coding: utf-8 -*


class Hobbies():
    def extract_interest(self, table_data):
        interest_primary = [data[0] if data[0].lower() in ["loves", "likes", "interest", "interests", "interested", "fond", "enjoys", "hobbies", "hobby"] else '' for data in table_data[1:]]
        return interest_primary

    def extract_hobbies(self, table_data):
        hobbies = [''] * len(table_data[1:])
        interest_found = -1
        type_interest = -1
        for data_ind, data in enumerate(table_data[1:]):
            if interest_found == -1 and  data[5] != "":
                interest_found = data_ind
                if data[0].lower() in ["loves", "likes", "enjoys"]:
                    type_interest = 0
                if data[0].lower() in ["fond"]:
                    type_interest = 1
                if data[0].lower() in ["hobby", "interest"]:
                    type_interest = 2
                if data[0].lower() in ["interested"]:
                    type_interest = 3
                if data[0].lower() in ["hobbies"]:
                    type_interest = 4
                if data[0].lower() in ["interests"]:
                    type_interest = 5
            elif interest_found != -1:
                if data_ind == interest_found + 1:
                    if type_interest == 0:
                        hobbies = self.get_hobbies(data_ind, hobbies, table_data)
                    if type_interest == 1:
                        if data[0].lower() == "of":
                            hobbies = self.get_hobbies(data_ind + 1, hobbies, table_data)
                    if type_interest == 2:
                        if data[0].lower() == "is" or data[0].lower() == "in":
                            hobbies = self.get_hobbies(data_ind + 1, hobbies, table_data)
                    if type_interest == 3:
                        if data[0].lower() == "in":
                            hobbies = self.get_hobbies(data_ind + 1, hobbies, table_data)
                    if type_interest == 4:
                        if data[0].lower() == "are":
                            hobbies = self.get_hobbies(data_ind + 1, hobbies, table_data)
                    if type_interest == 5:
                        if data[0].lower() == "are" or data[0].lower() == "in":
                            hobbies = self.get_hobbies(data_ind + 1, hobbies, table_data)
                else:
                    interest_found = -1
                    type_interest = -1
        return hobbies

    def get_hobbies(self, data_ind, hobbies, table_data):
        hobbies_started = 0
        for data_inn_ind, data_inn in enumerate(table_data[data_ind + 1:]):
            if hobbies_started == 0 and data_inn_ind == 3:
                break
            #print(data_inn_ind, data_inn, hobbies_started)
            if hobbies_started != -1 and (("NN" in data_inn[3]) or ("amod" in data_inn[1] and "JJ" in data_inn[3])):
                hobbies[data_inn_ind + data_ind] = data_inn[0]
                hobbies_started = 1
            elif hobbies_started == 1 and (("NN" in data_inn[3]) or ("," in data_inn[3]) or ("CC" in data_inn[3])):
                hobbies[data_inn_ind + data_ind] = data_inn[0]
                hobbies_started = 1
            if hobbies_started == 1:
                if not ("CC" in table_data[1:][data_ind + data_inn_ind][3] or "," in table_data[1:][data_ind + data_inn_ind][3] or "NN" in table_data[1:][data_ind + data_inn_ind][3] or "JJ" in table_data[1:][data_ind + data_inn_ind][3]):
                    hobbies_started = -1
        return hobbies

    def find_focus_words(self, table_data):
        table_data[0].append("Interest")
        interest_data = self.extract_interest(table_data)
        for interest_index, interest in enumerate(interest_data):
            table_data[interest_index + 1].append(interest)

        table_data[0].append("Hobbies")
        hobby_words = self.extract_hobbies(table_data)
        for hobby_index, hobby in enumerate(hobby_words):
            table_data[hobby_index + 1].append(hobby)

        return hobby_words
