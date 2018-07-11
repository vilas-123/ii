import traceback
import regex
import logging

# logging.basicConfig(format='%(pathname)s : %(levelname)s : %(lineno)s : %(message)s', level=logging.INFO)
class HorizontalQueries():

    def __init__(self):
        self.word_maps = {"sites": "locations", "site": "locations"}
        self.word_maps_keys = self.word_maps.keys()
        self.op_word_mapping = {
            # 'counts_list': ['no of', 'no.of', 'no. of', 'number of', 'how many', 'count'],
            #
            # 'total_list': ['total', 'total of'],
            #
            # 'group_list': ['by', 'each', 'every', 'wise', 'group by'],
            #
            'and_greater': [
                'minimum', 'minimum of', 'min', 'min of', 'grtr', 'greater',
                'and greater', 'greater than', 'greater thn', 'hghr', 'higher',
                'higher thn', 'higher than', 'more than', 'more thn', 'above', 'abov',
                'not below', 'not lesser than', 'not less than', "more than equal to"
            ],

            'or_greater': [
                'or greater', 'or more', 'or above', 'or abov', 'or higher',
                # 'and abov', 'and higher', 'and above'
            ],

            'and_lesser': [
                'within', 'less than', 'not grtr than', 'not grtr thn',
                'not greater than', 'not greater thn', 'lower', 'lower thn',
                'not higher than', 'maximum', 'max', 'below', 'upto', 'up to', 'under',
                'till', 'not above', 'not abov', 'not more than', 'not more thn',
                'and less', "less than equal to"
            ],

            'or_lesser': [
                'or lesser', 'and lesser', 'and below', 'or below', 'or less',
            ],
            'equal_to': ['equal to']

            # 'whoare': ['names of', 'name of', 'who are', 'who r', 'list of', 'who is ', 'whos']
        }

        _dict = {}
        for op in self.op_word_mapping:
            for i in self.op_word_mapping[op]:
                _dict[i] = op
        self.op_word_mapping = _dict

        self.icp_products = [
            "internet", "mss", "hosting", "ethernet", "gvpn", "mmx", "move", "sd wan",
            "ucaas", "ghcc", "gsip", "izo wan"
        ]

        self.region = {
            'india': ['ind', 'india', 'indian'],
            'europe': ['eu', 'european union', 'europe'],
            'americas': ['america', 'american', 'americas'],
            'apac': ['apac'],
            'mecaa': ['mecaa']
        }

        self.industry = {
            "Information Technology": ['information technology'],
            "Manufacturing": ['manufacturing'],
            "It Enabled Services (ites)": ['it enabled services (ites)', 'ites', 'it enabled services'],
            "Financial": ['financial'],
            "Professional": ['professional'],
            "Hospitality & Travel": ['hospitality', 'travel'],
            "Construction, Infrastructure & Real Estate": ['construction', 'infrastructure ', 'real estate'],
            "Trade, Retail, Logistics": ['trade', 'retail', 'logistics', 'logistic'],
            "Engineering company / Utility": ['engineering company', 'engineering', 'utility'],
        }


    def make_filter(self,geo_spans, op_list, query, mongo_query_filters):
        """
        geo_spans example:
        [('global_footprint', (90, 105)), ('client_sites', (128, 137))]

        op_list example:
        [('and_greater', (107, 116), 150), ('or_lesser', (121, 129), 180)]
        """
        op_type = {
                'and_greater': '$gte',
                'or_greater': '$gte',
                'and_lesser': '$lte',
                'or_lesser': '$lte',
                'equal_to': '$eq'
        }
        i = 0
        while geo_spans and op_list:
            # if len(geo_spans) == 1 and not op_list:
            #     pass
            if len(op_list) == len(geo_spans):
                op_list = [(op[0], op[-1]) for op in op_list]
                geo_spans = [geo[0] for geo in geo_spans]
                tmp = zip(geo_spans, op_list)
                for i in tmp:
                    mongo_query_filters[i[0]] = {op_type[i[1][0]]: i[1][1]}
                # field_op_map.extend(zip(geo_spans, op_list))
                geo_spans = []
                op_list = []
            elif op_type[op_list[i][0]] == op_type[op_list[i+1][0]]:
                # field_op_map.append((geo_spans[0][0], (op_list[0][0], op_list[0][-1])))
                mongo_query_filters[geo_spans[0][0]] = {op_type[op_list[0][0]]: op_list[0][-1]}
                geo_spans.pop(0)
                op_list.pop(0)
            else:
                start_ind = min(geo_spans[i][1][0], op_list[i][1][0], op_list[i+1][1][0])
                end_ind = max(geo_spans[i][1][0], op_list[i][1][0], op_list[i+1][1][0])
                tag = geo_spans[i][0]

                match = ''

                if tag == 'client_sites':
                    match = regex.search(r'\bfootprints?\b|\bcountry\b|\bcountries\b', query[start_ind: end_ind])
                elif tag == 'global_footprint':
                    match = regex.search(r'\blocations?\b', query[start_ind:end_ind])

                if match:
                    # field_op_map.append((geo_spans[0][0], (op_list[0][0], op_list[0][-1])))
                    mongo_query_filters[geo_spans[0][0]] = {op_type[op_list[0][0]]: op_list[0][-1]}
                    geo_spans.pop(0)
                    op_list.pop(0)
                else:
                    mongo_query_filters[geo_spans[0][0]] = {
                            op_type[op_list[0][0]]: op_list[0][-1],
                            op_type[op_list[1][0]]: op_list[1][-1]
                    }
                    geo_spans.pop(0)
                    op_list.pop(0)
                    op_list.pop(0)
        return mongo_query_filters

    def getMongoQuery(self,query):
        original_query = query
        query = query.lower()
        resp = ""
        mongo_query_filters = {}
        try:

            # cleaning : sites to locations, and likewise
            for word in self.word_maps_keys:
                ry = regex.compile(r'(\b\L<words>\b)', words=self.word_maps_keys)
                query = ry.sub(lambda match: self.word_maps[match.group(0)], query)

            # =========================================================================

            # Extracting comparison operators like more than, less than and likewise
            op_list = []
            num_rx = regex.compile(r'(\d+)\s?(million|mill?|billion|bil?)?')
            op_rx = regex.compile(r'\b\L<ops>\b', ops=self.op_word_mapping.keys())

            def cal_back(match):
                _num = num_rx.search(query[match.span()[1]:])
                if _num:
                    num = int(_num.groups()[0])
                    bil_mil = str(_num.groups()[1])
                    if bil_mil in ['billion', 'bil']:
                        num *= 1000
                    op_list.append((self.op_word_mapping[match.group()], match.span(), num))
                return match.group(0)

            query = op_rx.sub(cal_back, query)

            op_list.sort(key=lambda x: x[1][0])

            # =========================================================================

            # Check for icp products
            icp_rx = regex.compile(r'(\b\L<products>\b)', products=self.icp_products)
            product_list = []
            for pat in icp_rx.finditer(query):
                product_list.append([pat.span(), str(pat.group())])
            has_icp = True if product_list else False

            if has_icp:
                if len(product_list) > 1:
                    start_ind = product_list[0][0][0]
                    end_ind = product_list[-1][0][1]
                    sub_string = query[start_ind: end_ind]

                    product_list = [product[1].upper() for product in product_list]
                    if 'or' in sub_string and 'and' not in sub_string:
                        icp_filter = {'$in': product_list}
                    else:
                        icp_filter = {'$all': product_list}
                else:
                    product_list = [product_list[0][1].upper()]
                    icp_filter = {'$in': product_list}
                mongo_query_filters['icp_products'] = icp_filter

            # =========================================================================

            # Check for industry
            industry_list = []
            for _industry in self.industry:
                industry_rx = regex.compile(r'(\b\L<industry>\b)', industry=self.industry[_industry])
                for pat in industry_rx.finditer(query):
                    industry_list.append([pat.span(), _industry])
            has_industry = True if industry_list else False

            if has_industry:
                # if more than one industry is mentioned the mongo query by default uses a or
                industry_list = [_industry[1] for _industry in industry_list]
                industry_filter = {"$regex":"|".join(industry_list),"$options":"i"}
                mongo_query_filters['industry'] = industry_filter

            # =========================================================================
            region_list = []
            for _region in self.region:
                region_rx = regex.compile(r'(\b\L<region>\b)', region=self.region[_region])
                for pat in region_rx.finditer(query):
                    region_list.append([pat.span(), _region])
            has_region = True if region_list else False

            if has_region:
                # if more than one region is mentioned the mongo query by default uses a or
                region_list = [_region[1] for _region in region_list]
                region_filter = {"$regex":"|".join(region_list),"$options":"i"}
                mongo_query_filters['hq_region'] = region_filter


            # =========================================================================

            geo_spans = []

            # Check for footprint
            footprint_rx = regex.search(r'(\bfootprints?\b|\bcountry\b|\bcountries\b)', query)
            if footprint_rx:
                geo_spans.append(('global_footprint', footprint_rx.span()))
            has_footprint = True if footprint_rx else False

            # Check for sites
            sites_rx = regex.search(r'locations?', query)
            if sites_rx:
                geo_spans.append(('client_sites', sites_rx.span()))
            has_sites = True if sites_rx else False


            # Check for ict spent
            ict_rx = regex.search(r'(\bict (?:spen[t,d])?)', query)
            if ict_rx:
                geo_spans.append(('ict_spent', ict_rx.span()))
            has_ict = True if ict_rx else False

            # Check for revenue
            revenue_rx = regex.search(r'\b(revenue|turnover)\b', query)
            if revenue_rx:
                geo_spans.append(('company_revenue', revenue_rx.span()))
            has_revenue = True if revenue_rx else False

            geo_spans.sort(key=lambda x: x[1][0])

            mongo_query_filters = self.make_filter(geo_spans, op_list, query, mongo_query_filters)
            print "Mongo Query: ", mongo_query_filters
            if mongo_query_filters:
                if region_list: resp = resp + "<br><b>Region" + ("s" if len(region_list)>1 else "") + ":</b> " + ", ".join(region_list)
                if product_list: resp = resp + "<br><b>Product" + ("s" if len(product_list)>1 else "") + ":</b> " + ", ".join(product_list)
                if industry_list: resp = resp + "<br><b>Industr" + ("ies" if len(industry_list)>1 else "y") + ":</b> " + ", ".join(industry_list)
                for section in ["client_sites","global_footprint","ict_spent", "company_revenue"]:
                    if mongo_query_filters.get(section):
                        section_display = "<b>" + section.replace("_"," ").title() + "</b>" + (" <small>(million)</small>" if section in ["ict_spent", "company_revenue"] else "")
                        if len(mongo_query_filters[section])==1:
                            key = mongo_query_filters[section].keys()[0]
                            resp = resp + "<br>" + section_display + (" > " if key == "$gte" else " < " if key == "$lte" else ": ") + str(mongo_query_filters[section][key])
                        else:
                            resp = resp + "<br>" + str(mongo_query_filters[section]["$gte"]) + " < " + section_display + " < " + str(mongo_query_filters[section]["$lte"])
        except Exception as e:
            print "Exception in horizontal section:\n",traceback.format_exc(),e
        return mongo_query_filters, resp

    def getExistanceFlags(self, query):
        query = query.lower()
        flags_dict = {"icp":False,"industry":False,"region":False,"ict":False,"revenue":False}

        #checking existance of ICP
        icp_rx = regex.compile(r'(\b\L<products>\b)', products=self.icp_products)
        icp_rx = icp_rx.search(query)
        flags_dict["icp"] = True if icp_rx else False

        #checking existance of Industry
        for _industry in self.industry:
            industry_rx = regex.compile(r'(\b\L<industry>\b)', industry=self.industry[_industry])
            industry_rx = industry_rx.search(query)
            if industry_rx:
                flags_dict["industry"] = True
                break

        ##checking existance of Region
        # region_rx = regex.compile(r'(\b\L<region>\b)', region=self.region)
        # region_rx = region_rx.search(query)
        # flags_dict["region"] = True if region_rx else False

        flags_dict["ict"] = bool(regex.search(r'(\bict (?:spen[t,d])?\b)', query))
        flags_dict["revenue"] = bool(regex.search(r'\b(revenue|turnover)\b', query))
        return flags_dict

if __name__ == '__main__':
    obj = HorizontalQueries()
    from pprint import pformat
    while True:
        query = raw_input('Query: ').lower()
        if query == '1':
            logging.info('Long live the federation ... ')
            break
        mongo_query_filters = obj.horizontal(query)
        logging.debug(pformat(mongo_query_filters))
