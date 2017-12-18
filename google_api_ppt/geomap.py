import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy
import cartopy.io.shapereader as shpreader
import cartopy.crs as ccrs
import json
import random
import numpy as np
import traceback

with open("colours.json") as colours:
        colour_hex = json.load(colours)
def getCountry(dict_of_countries):
    list_company_countries = []
    # dict_of_countries = json.loads(dict_of_countries)
    for continent in dict_of_countries:
        list_company_countries.extend(dict_of_countries[continent])
    return list_company_countries

def plotMap(ax):
    ax.add_feature(cartopy.feature.OCEAN)
    ax.set_extent([-150, 60, -25, 60])
    shpfilename = shpreader.natural_earth(resolution='110m',
                                          category='cultural',
                                          name='admin_0_countries')
    reader = shpreader.Reader(shpfilename)
    countries = reader.records()
    
    return countries

def getColour(list_company_countries):
    colour_hex_value = random.sample(range(1,len(colour_hex["colours_code"])),len(list_company_countries))
    # print 
    return colour_hex_value

def generateMap(dict_of_countries, img_path):
    try:
        plt.gcf().clear()
        # dict_of_countries = json.loads(dict_of_countries)
        ax = plt.axes(projection=ccrs.PlateCarree())
        # print dict_of_countries
        countries = plotMap(ax)
        list_company_countries = getCountry(dict_of_countries)
        colour_list = getColour(list_company_countries)
        
        for index,country in enumerate(countries):
            country_attributes=''
            if 'ISO_A2' in country.attributes : country_attributes = country.attributes['ISO_A2']
            if 'iso_a2' in country.attributes : country_attributes = country.attributes['iso_a2']
            if country_attributes and country_attributes in list_company_countries:
                
                ax.add_geometries(country.geometry, ccrs.PlateCarree(),
                                  facecolor = colour_hex["colours_code"][index])
                                  
                # ax.text(country.geometry.centroid.bounds[0] - 5,  country.geometry.centroid.bounds[1] ,country.attributes['iso_a3'] , transform=ccrs.Geodetic(),fontsize = 4,
                # bbox=dict(facecolor='white', alpha=0.2, boxstyle='round'))
            else:
                
                ax.add_geometries(country.geometry, ccrs.PlateCarree(),
                                  facecolor = '#ffffff'
                                  )
        data = np.arange(3000).reshape((300,10))
        plt.imshow(data)
        plt.tight_layout()
        plt.savefig(str(img_path), bbox_inches='tight',pad_inches = 0,dpi = 300, transparent = True)
        return img_path
    except Exception as error:
        print ('An error occurred: %s' % error)
        print (traceback.format_exc())
        return ''
        # plt.show()
    
# if __name__ == '__main__':
#     with open("geodata.json","r") as filename:
#         dict_of_countries = json.load(filename)
#     obj = GeographicalMap()
#     obj.generateMap(dict_of_countries)