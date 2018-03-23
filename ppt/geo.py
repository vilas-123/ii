import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy
import cartopy.io.shapereader as shpreader
import cartopy.crs as ccrs
import json
import random
import numpy as np

class GeographicalMap():
    
    def __init__(self):        
        with open("./ppt/colours.json") as colours:
            self.colour_hex = json.load(colours)
            
    def getCountry(self, dict_of_countries):
        list_company_countries = []
        # dict_of_countries = json.loads(dict_of_countries)
        for continent in dict_of_countries:
            list_company_countries.extend(dict_of_countries[continent])
        return list_company_countries
    
    def plotMap(self, ax):
        ax.add_feature(cartopy.feature.OCEAN)
        ax.set_extent([-150, 60, -25, 60])
        shpfilename = shpreader.natural_earth(resolution='110m', category='cultural', name='admin_0_countries')
        reader = shpreader.Reader(shpfilename)
        countries = reader.records()        
        return countries
    
    def getColour(self, list_company_countries):
        colour_hex_value = random.sample(range(1,len(self.colour_hex["colours_code"])),len(list_company_countries))
        # print 
        return colour_hex_value
    
    def generateMap(self , dict_of_countries, img_path):
        plt.gcf().clear()
        ax = plt.axes(projection=ccrs.PlateCarree())
        countries = self.plotMap(ax)
        list_company_countries = self.getCountry(dict_of_countries)
        colour_list = self.getColour(list_company_countries)
        for index,country in enumerate(countries):
            if "ISO_A2" in country.attributes.keys() : tmp_label = 'ISO_A2'
            else : tmp_label = 'iso_a2'
            if country.attributes[tmp_label] in list_company_countries:
                if "ADM0_A3" in country.attributes.keys() : tmp_label1 = 'ADM0_A3'
                else : tmp_label1 = 'adm0_a3'
                ax.add_geometries(country.geometry, ccrs.PlateCarree(),facecolor = self.colour_hex["colours_code"][index],label = country.attributes[tmp_label1])                
                if "ISO_A3" in country.attributes.keys() : tmp_label2 = 'ISO_A3'
                else : tmp_label2 = 'iso_a3'
                ax.text(country.geometry.centroid.bounds[0] - 5,  country.geometry.centroid.bounds[1] ,country.attributes[tmp_label2] , transform=ccrs.Geodetic(),fontsize = 4,
                bbox=dict(facecolor='white', alpha=0.2, boxstyle='round'))
            else:
                ax.add_geometries(country.geometry, ccrs.PlateCarree(),facecolor = '#ffffff')
        data = np.arange(3000).reshape((300,10))
        plt.imshow(data)
        plt.tight_layout()
        plt.savefig(str(img_path), bbox_inches='tight',pad_inches = 0,dpi = 300, transparent = True)
        # plt.show()
    
if __name__ == '__main__':
    with open("geodata.json","r") as filename:
        dict_of_countries = json.load(filename)
    obj = GeographicalMap()
    obj.generateMap(dict_of_countries)
    
    
