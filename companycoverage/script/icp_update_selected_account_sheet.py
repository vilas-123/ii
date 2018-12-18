import json
import random

limit = 500

def read_file():
    with open("input/icp_5000_account_names.json","r") as rf1:
        filtered_accounts = json.load(rf1)

    with open("input/tata_top_5000_selected_accounts.json","r") as rf2:
        selected_accounts = json.load(rf2)

    return filtered_accounts,selected_accounts


def write_file(selected_500,selected_accounts):
    final_account_list = list(set(selected_accounts + selected_500))
    print "selected_accounts_lenght  : ", len(selected_accounts)
    print "final_account_list_lenght  : ",len(final_account_list)
    with open("input/tata_top_5000_selected_accounts.json","w") as wf:
        json.dump(final_account_list,wf,indent = 4)

def select_accounts(filtered_accounts,selected_accounts):
    #remove the common elements
    new_list = list(set(filtered_accounts) ^ set(selected_accounts))
    #select 500 random elements
    selected_500 = random.sample(new_list,limit)
    return selected_500


if __name__ == "__main__":
    filtered_accounts,selected_accounts = read_file()
    selected_500 = select_accounts(filtered_accounts,selected_accounts)
    write_file(selected_500,selected_accounts)
