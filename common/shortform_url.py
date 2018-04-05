import re
import json

class ShortFormChecker(object):

    
    def shortFormChecker(self, company_name, url, url_dct):
        return_flag = False
        try:
            company_name = re.sub(" +", " ", company_name.lower() ).strip()
            snip = url_dct.get("snip", "")
            snip = re.sub(" +", " ", snip.lower() )
            
            summary = url_dct.get("summary", "")
            summary = re.sub(" +", " ", summary )
            init_words = ""
            for each_word in company_name.split():
                if each_word:
                    init_words += each_word[0]
            # print "COMP:  ", company_name,"\n"
            # print "SNIP: " , snip, "\n\nSUMMARY: ", summary
        
            if snip and summary:
                snip_match_full = re.search(r"\b"+company_name+r"\b", snip)
                summary_match_full = re.search(r"\b"+company_name+r"\b", summary)
        
                snip_match_abbr = re.search(r"\b"+company_name+r"\b", snip)
                summary_match_abbr = re.search(r"\b"+company_name+r"\b", summary)
        
                init_words_match_abbr = re.search(r"\b"+init_words+r"\b", snip)
                init_words_match_summary = re.search(r"\b"+init_words+r"\b", summary)
        
                if snip_match_abbr or snip_match_abbr or summary_match_abbr or summary_match_full or init_words_match_abbr or init_words_match_summary:
                    return_flag = True
        except Exception as er1:
            print "Exception in shortFormChecker", er1
        return return_flag
    
    def shortFormCheckerPressRelease(self, company_name, url, snip,summary):
        return_flag = False
        try:
            company_name = re.sub(" +", " ", company_name.lower() ).strip()
            # snip = url_dct.get("snip", "")
            snip = re.sub(" +", " ", snip.lower() )
            # 
            # summary = url_dct.get("summary", "")
            summary = re.sub(" +", " ", summary )
            init_words = ""
            for each_word in company_name.split():
                if each_word:
                    init_words += each_word[0]
            # print "COMP:  ", company_name,"\n"
            # print "SNIP: " , snip, "\n\nSUMMARY: ", summary
        
            if snip and summary:
                snip_match_full = re.search(r"\b"+company_name+r"\b", snip)
                summary_match_full = re.search(r"\b"+company_name+r"\b", summary)
        
                snip_match_abbr = re.search(r"\b"+company_name+r"\b", snip)
                summary_match_abbr = re.search(r"\b"+company_name+r"\b", summary)
        
                init_words_match_abbr = re.search(r"\b"+init_words+r"\b", snip)
                init_words_match_summary = re.search(r"\b"+init_words+r"\b", summary)
        
                if snip_match_abbr or snip_match_abbr or summary_match_abbr or summary_match_full or init_words_match_abbr or init_words_match_summary:
                    return_flag = True
        except Exception as er1:
            print "Exception in shortFormChecker", er1
        
        return return_flag

