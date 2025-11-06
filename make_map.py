#!/usr/bin/env python
# coding: utf-8

# In[4]:


from glob import glob

from datetime import datetime

import io
import zipfile
import requests

import numpy as np

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.ticker import StrMethodFormatter

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import cartopy.mpl.ticker as cticker
import cartopy.io.shapereader as shpreader


# https://www.naturalearthdata.com/downloads/10m-physical-vectors/


def load_bathymetry(zip_file_url):
    """Read zip file from Natural Earth containing bathymetry shapefiles"""
    
    # Download and extract shapefiles
    r = requests.get(zip_file_url)
    z = zipfile.ZipFile(io.BytesIO(r.content))
    z.extractall("ne_10m_bathymetry_all/")

    # Read shapefiles, sorted by depth
    shp_dict = { }
    files = glob('ne_10m_bathymetry_all/*.shp')
    assert len(files) > 0
    files.sort()
    depths = [ ]
    for f in files:
        depth = '-' + f.split('_')[-1].split('.')[0]  
        depths.append(depth)
        bbox = (-100, 35, -75, 15)#(90, -15, 160, 60)  # (x0, y0, x1, y1)
        nei = shpreader.Reader(f, bbox=bbox)
        shp_dict[depth] = nei
        
    depths = np.array(depths)[::-1] 
    #print(f"depth_str: {depths} ({type(depths)})") 

    #limit depth ranges for gulf
    depths = np.array(['-0', '-200', '-1000', '-2000', '-3000', '-4000'])
    #print(f"new_depth_str: {depths} ({type(depths)})") 
    #print(f"shp_dict: {shp_dict} ({type(shp_dict)})") 
    
    return depths, shp_dict




def add_bathymetry( ax, shp_dict, depths_str, colors_depths):
    #add bathymetry
    for i, depth_str in enumerate(depths_str):
        ax.add_geometries(shp_dict[depth_str].geometries(),
                          crs=ccrs.PlateCarree(),
                          color=colors_depths[i])
        
    # Add land
    ax.add_feature(cfeature.LAND, color='grey')
    ax.coastlines(lw=0.5, resolution='10m')




def add_cycle_markers( ax, Lon_list, Lat_list, color_list, max_map=False, color_lines=False):
    line_color = 'black'
    if color_lines: 
        line_color = color_list[0]
    if max_map:
        marker_sizes = [100, 7, 30]
    else: 
        marker_sizes = [150, 20, 50]
    ##first profile
    ax.scatter([Lon_list[0]], [Lat_list[0]],
               c=[color_list[0]], s=marker_sizes[0],
               edgecolors=['white'],
               linewidths=1, 
               marker='*',  #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
               transform=ccrs.PlateCarree(), zorder=6)
    ##majority of markers
    ax.scatter( Lon_list, Lat_list,
               c=color_list,
               s=marker_sizes[1], marker='o', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
               transform=ccrs.PlateCarree(),
               zorder =5)
    ##last/most recent profile
    ax.scatter([Lon_list[-1]], [Lat_list[-1]],
               c=[color_list[-1]], s=marker_sizes[2],
               edgecolors=['white'],
               linewidths=1, 
               marker='D',  #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
               transform=ccrs.PlateCarree(), zorder=6)
    #ploting trajectory line
    ax.plot( Lon_list, Lat_list,
            color=line_color,
            linestyle='--',
            linewidth=0.5,
            transform=ccrs.PlateCarree(),
            zorder=4)
    
    #ref_locations_lon = [-67.7812, -67.3467, -66.908, -66.4711, -65.9959, -66.0024, -66.0009, -66, -66.0008, -66.0007, -65.9973, -65.5657, -65.1339]
    #ref_locations_lat = [16.2729, 16.5396, 16.8062, 17.0707, 17.3629, 17.496, 17.6303, 17.6668, 17.7005, 17.7336, 17.9367, 17.9478, 17.9575]
    #ax.scatter(  ref_locations_lon,
    #             ref_locations_lat,
    #            c="black",
    #            s=30, marker='o',
    #             linewidth=1,
    #             transform=ccrs.PlateCarree(),
    #             zorder=7)



def add_depth_colorbar( fig, ax, norm, depths, blues_cm, x0=1.15, y0=0.05, width=0.025, height=0.5):
    # add depth colorbar
    #ax1 = fig.add_axes([1, 0.1, 0.025, 0.4])  #x0, y0 , width , height
    ax1 = ax.inset_axes([x0, y0, width, height])
    depths_m = [str(d) for d in depths]
    depths_m.append(' ')
    formatter = StrMethodFormatter("{x: >5s}") #{x:>10s} #{x} m


    sm = plt.cm.ScalarMappable(cmap=blues_cm, norm=norm)
    cbar = fig.colorbar(mappable=sm,
                        cax=ax1,
                        spacing='uniform',#spacing='uniform', 'proportional'
                        extend='min',
                        ticks=depths,
                        label='Depth (m)') 
                        #format=formatter)
    
    
    #cbar.ax.tick_params(axis='x', which='both', length=0)
    #cbar.solids.set_edgecolor('none')
    
    #new_tick_locations = [50, -250, -1000, -2000, -3000, -4000]
    #new_tick_lables = ["0",  "-200", "-1000", "-2000","-3000", "-4000"]
    #cbar.set_ticks(new_tick_locations)
    #cbar.set_ticklabels(new_tick_lables)
    cbar.ax.tick_params(length=0, which='both')

    #depth_labels = [f"{f: >5}" for f in depths]
    #cbar.ax.set_yticklabels(depth_labels)
    cbar.ax.tick_params(pad=35)
    cbar.ax.yaxis.labelpad = 10
    ticks = cbar.ax.yaxis.get_majorticklabels()
    for tick in ticks[:]:
        tick.set_horizontalalignment("right")
    ticks[0].set_va("top")



def add_cycle_sidebar( ax, color_list, nprof_list, legend_colors, legend_profiles,):

    #add cycle sidebar
    middle_handles = [ matplotlib.lines.Line2D([0], [0], 
                                               marker='o', color='w', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                               markerfacecolor=colors, 
                                               markersize=8, 
                                               label=profile_num)
                      for profile_num, colors in zip( legend_profiles[1:-1], legend_colors[1:-1] )]
    first_handle   = [ matplotlib.lines.Line2D([0], [0], 
                                               marker='*', color='w', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                               markerfacecolor=legend_colors[0], 
                                               markersize=15, 
                                               label=f"{legend_profiles[0]}") ] #\n{date_list[0].strftime('%m-%d-%y')}") ]
    last_handle    = [ matplotlib.lines.Line2D([0], [0], 
                                               marker='D', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                               color='w', 
                                               markerfacecolor=legend_colors[-1], 
                                               markersize=8, 
                                               label=f"{legend_profiles[-1]}") ] #\n{date_list[-1].strftime('%m-%d-%y')}") ]
    handles = first_handle + middle_handles + last_handle  
    ax.legend( handles=handles, title='Cycle #', bbox_to_anchor=(1.1, 1), loc='upper left')


# In[29]:


def add_cycle_sidebar_multi( ax, WMOs, floats_legend_colors, floats_legend_profiles, floats_date_list, max_map, file_name ):
    #add cycle sidebar
    handles = []
    labels  = []
    if max_map: 
        marker_size_set = [ 12, 8]
    elif file_name == "gulf_floats":
        marker_size_set = [ 12, 8]
    else: 
        marker_size_set = [15,8]
    for float_i in range( len( WMOs )):
        #title_proxy = [ Rectangle((0,0), 0, 0, color='w') ] 
        title_proxy   = [ matplotlib.lines.Line2D([0], [0], 
                                                   marker='*', color='w', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                                   markerfacecolor='w', 
                                                   markersize=0, 
                                                   label=f"WMO ID {WMOs[ float_i]}") ] #\n{date_list[0].strftime('%m-%d-%y')}") ]
        first_handle   = [ matplotlib.lines.Line2D([0], [0], 
                                                   marker='*', color='w', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                                   markerfacecolor=floats_legend_colors[float_i][0], 
                                                   markersize= marker_size_set[0], 
                                                   label=f"Cycle {floats_legend_profiles[float_i][0]+1} {floats_date_list[float_i][0].strftime('%Y-%m-%d')}") ] #\n{date_list[0].strftime('%m-%d-%y')}") ]
        last_handle    = [ matplotlib.lines.Line2D([0], [0], 
                                                   marker='D', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                                   color='w', 
                                                   markerfacecolor=floats_legend_colors[float_i][-1], 
                                                   markersize= marker_size_set[1], 
                                                   label=f"Cycle {floats_legend_profiles[float_i][-1]+1} {floats_date_list[float_i][-1].strftime('%Y-%m-%d')}") ] #\n{date_list[-1].strftime('%m-%d-%y')}") ]
        #handles.append( title_proxy + first_handle + last_handle)
        #titles.append(F"$\tWMO ID {WMOs[ float_i]}$")
        labels.append( f"WMO ID {WMOs[ float_i]}")
        labels.append( f"Cycle {floats_legend_profiles[float_i][0]+1} {floats_date_list[float_i][0].strftime('%Y-%m-%d')}")
        labels.append( f"Cycle {floats_legend_profiles[float_i][-1]+1} {floats_date_list[float_i][-1].strftime('%Y-%m-%d')}")
        handles.extend( title_proxy)
        handles.extend( first_handle)
        handles.extend( last_handle)
    ##ax2 = ax.twinx()
    ##ax2.yaxis.set_visible(False)leg = plt.legend(prop={'family': 'Georgia', 'size': 15})
    if max_map:
        leg = ax.legend( handles=handles, prop={'size': 7},  bbox_to_anchor=(1.1, 1), loc='upper left') #labels,
    elif file_name == "gulf_floats":
        leg = ax.legend( handles=handles, prop={'size': 8},  bbox_to_anchor=(1.1, 1), loc='upper left') #labels,
    else:
        leg = ax.legend( handles=handles, prop={'size': 'medium'},  bbox_to_anchor=(1.1, 1), loc='upper left') #labels,
    labels = leg.get_texts()
    #labels[0].set_size(10)
    #labels[0].set_weight('semibold')
    #labels[3].set_size(10)
    #labels[3].set_weight('semibold')
    #labels[6].set_weight('semibold')
    #labels[9].set_weight('semibold')
    for i in range(len(labels)):
      # if max_map: 

        if i%3 ==0: 
            labels[i].set_weight('semibold')
    ##ax2.legend( handles=handles[1], title=f"WMO ID {WMOs[1]}", bbox_to_anchor=(1.1, 0.8), loc='upper left')

   # title_proxy = Rectangle((0,0), 0, 0, color='w')
    
   # ax.legend([title_proxy, plot1, title_proxy, plot2], 
   #           ["$\textbf{title1}$", "label1","$\textbf{title2}$", "label2"])

def add_cycle_sidebar_multi_copy( ax, WMOs, floats_legend_colors, floats_legend_profiles, floats_date_list ):
    #add cycle sidebar
    handles = []
    titles = []
    for float_i in range( len( WMOs )):
        first_handle   = [ matplotlib.lines.Line2D([0], [0], 
                                                   marker='*', color='w', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                                   markerfacecolor=floats_legend_colors[float_i][0], 
                                                   markersize=15, 
                                                   label=f"Cycle {floats_legend_profiles[float_i][0]+1} {floats_date_list[float_i][0].strftime('%Y-%m-%d')}") ] #\n{date_list[0].strftime('%m-%d-%y')}") ]
        last_handle    = [ matplotlib.lines.Line2D([0], [0], 
                                                   marker='D', #https://matplotlib.org/stable/api/markers_api.html#module-matplotlib.markers
                                                   color='w', 
                                                   markerfacecolor=floats_legend_colors[float_i][-1], 
                                                   markersize=8, 
                                                   label=f"Cycle {floats_legend_profiles[float_i][-1]+1} {floats_date_list[float_i][-1].strftime('%Y-%m-%d')}") ] #\n{date_list[-1].strftime('%m-%d-%y')}") ]
        handles.append( first_handle + last_handle)
        #handles.extend( first_handle)
        #handles.extend( last_handle)
    ##ax2 = ax.twinx()
    ##ax2.yaxis.set_visible(False)
    ax.legend( handles=handles[0], title=f"WMO ID {WMOs[0]}", bbox_to_anchor=(1.1, 1),   loc='upper left')
    ##ax2.legend( handles=handles[1], title=f"WMO ID {WMOs[1]}", bbox_to_anchor=(1.1, 0.8), loc='upper left')

    title_proxy = Rectangle((0,0), 0, 0, color='w')
    
    ax.legend([title_proxy, plot1, title_proxy, plot2], 
              ["$\textbf{title1}$", "label1","$\textbf{title2}$", "label2"])



def get_sample_prof_idx(temp_list, n):
    idx = np.round(np.linspace(0, len(temp_list) - 1, n)).astype(int)
    return [temp_list[i] for i in idx]




def add_text_title_dates( ax, legend_profiles, date_list, wmoID): 
    ##created on date
    ax.text(0, -0.05, 
            f"Map Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
            verticalalignment='top', 
            horizontalalignment='left', 
            transform=ax.transAxes,)
    
    ##adding first/last cycle dates
    ax.text(1.1, 1.05, 
            f"Cycle {legend_profiles[0]}: \n {date_list[0].strftime('%Y-%m-%d')}",
            verticalalignment='top', 
            horizontalalignment='left', 
            transform=ax.transAxes,)
    ax.text(1.1, 0.65, 
            f"Cycle {legend_profiles[-1]}: \n {date_list[-1].strftime('%Y-%m-%d')}",
            verticalalignment='top', 
            horizontalalignment='left', 
            transform=ax.transAxes,)

    #adding float name
    ##ax.text(0.5, 1.5, 
    ##        f"WMO {wmoID}",
    ##        size=24,
    ##        verticalalignment='top', 
    ##        horizontalalignment='center', 
    ##        transform=ax.transAxes,)
    ax.set_title(f'WMO {wmoID}', size=16, pad=20)




def add_text_title_multi( ax, max_map, title="Biogeochemical-Argo Floats"): 
    
    ##created on date
    if max_map: 
        y_coor = -0.1
    else: 
        y_coor = -0.05
    ax.text(0, y_coor, 
            f"Map Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
            verticalalignment='top', 
            horizontalalignment='left', 
            transform=ax.transAxes,)

    #Figure title
    ax.set_title(title, size=16, pad=20)





def add_logo( ax, max_map=False, png_file_path = "/Users/madison.soden/Pictures/noaa_25_logo1.png"):
    logo = matplotlib.image.imread(png_file_path)
    imgbox = matplotlib.offsetbox.OffsetImage(logo, zoom=0.1)
    imgbox.set_alpha(0.5) 
    if max_map: 
        x_coor = 0.8
        y_coor = 1
    else:
        x_coor = 0
        y_coor = 1
    ab =  matplotlib.offsetbox.AnnotationBbox(imgbox,
                                              (x_coor, y_coor),
                                              xycoords='axes fraction',
                                              box_alignment=(0, 1),
                                              pad=0.1,
                                              frameon=False)
    ax.add_artist(ab)


def scale_bar_simple(ax, length=200, location=(0.85, 0.1), fontsize=8, color='black'):
    """Draw a simple scale bar on a Cartopy axis.

    Parameters:
    ax (matplotlib.axes.Axes): The axes to draw the scale bar on.
    length (int): The length of the scale bar in km.
    location (tuple): The (x, y) coordinates of the scale bar's center in axes coordinates (0-1).
    fontsize (int): The font size for the scale bar's label.
    color (str): The color of the scale bar.
    """
    # Calculate the position in data coordinates
    llx0, llx1, lly0, lly1 = ax.get_extent(ccrs.PlateCarree())
    
    sbx = llx0 + (llx1 - llx0) * location[0]
    sby = lly0 + (lly1 - lly0) * location[1]
    
    # Calculate the horizontal length in degrees
    # This is a rough approximation and depends on latitude
    h_length_deg = length / (111.32 * np.cos(np.deg2rad(sby)))
    
    # Create the scale bar line
    ax.plot([sbx, sbx + h_length_deg], [sby, sby], transform=ccrs.PlateCarree(),
            color=color, linewidth=5)
    
    # Add the text label
    ax.text(sbx + h_length_deg / 2, sby + 0.03, f'{length} km',
            transform=ccrs.PlateCarree(), horizontalalignment='center',
            verticalalignment='bottom', fontsize=fontsize)



def scale_bar(ax, length=200, location=(0.85, 0.05), linewidth=3):
    ## function taken from https://stackoverflow.com/questions/32333870/how-can-i-show-a-km-ruler-on-a-cartopy-matplotlib-plot 
    ## user Siyh
    """
    ax is the axes to draw the scalebar on.
    length is the length of the scalebar in km.
    location is center of the scalebar in axis coordinates.
    (ie. 0.5 is the middle of the plot)
    linewidth is the thickness of the scalebar.
    """
    #Get the limits of the axis in lat long
    llx0, llx1, lly0, lly1 = ax.get_extent(ccrs.LambertCylindrical())
    
    #Make tmc horizontally centred on the middle of the map,
    #vertically at scale bar location
    sbllx = (llx1 + llx0) / 2
    sblly = lly0 + (lly1 - lly0) * location[1]
    tmc = ccrs.TransverseMercator(sbllx, sblly)
    
    #Get the extent of the plotted area in coordinates in metres
    x0, x1, y0, y1 = ax.get_extent(tmc)
    #Turn the specified scalebar location into coordinates in metres
    sbx = x0 + (x1 - x0) * location[0]
    sby = y0 + (y1 - y0) * location[1]
    sby_text = y0 + (y1 - y0) * (location[1]+0.01)
    
    #Calculate a scale bar length if none has been given
    #(Theres probably a more pythonic way of rounding the number but this works)
    if not length: 
        length = (x1 - x0) / 5000 #in km
        ndim = int(np.floor(np.log10(length))) #number of digits in number
        length = round(length, -ndim) #round to 1sf
        #Returns numbers starting with the list
        def scale_number(x):
            if str(x)[0] in ['1', '2', '5']: return int(x)        
            else: return scale_number(x - 10 ** ndim)
        length = scale_number(length) 

    #Generate the x coordinate for the ends of the scalebar
    bar_xs = [sbx - length * 500, sbx + length * 500]
    #Plot the scalebar
    ax.plot(bar_xs, [sby, sby], transform=tmc, color='k', linewidth=linewidth)
    #Plot the scalebar label
    ##print(f"sbx: {sbx} \n sby: {sby} \n sby_text: {sby_text}")
    ax.text(sbx, sby_text, str(length) + ' km', transform=tmc,
            horizontalalignment='center', verticalalignment='bottom',
            fontsize=10)




def make_max_map( float_map, wmo_subset, export_path, forced_color_list, **kwargs):
    float_map_insts = {f: float_map[f] for f in wmo_subset}
    make_map( float_map_insts, export_path, file_name="max_map",
                     force_legend_size=400,
                     force_lat_range=[30.1, 9.9], 
                     force_lon_range=[-98.0, -62.0], 
                     force_color_list = forced_color_list, 
                     max_map=True)
    

def make_gulf_caribbean_maps( float_map, wmo_subset_gulf, wmo_subset_caribbean, export_path, forced_color_list_g, forced_color_list_c ):
    float_map_insts_g = {f: float_map[f] for f in wmo_subset_gulf}
    float_map_insts_c = {f: float_map[f] for f in wmo_subset_caribbean}
    

    make_map( float_map_insts_g, export_path, file_name = "gulf_map",
                    force_legend_size=200, 
                    #force_lat_range=[19.0, 17.0], 
                    #force_lon_range=[-69.0, -66.0], 
                    force_color_list= forced_color_list_g,
                    #force_debug=True,
                    )
    

    make_map( float_map_insts_c, export_path, file_name="caribbean_map",
                    force_legend_size=50, 
                    #force_lat_range=[19.0, 17.0], 
                    #force_lon_range=[-69.0, -66.0], 
                    force_color_list= forced_color_list_c,
                    #force_debug=True,
                    )

def make_all_single_maps(floats_map_insts, export_path): 
    for i in floats_map_insts.keys():
        if "map" in i: continue
        #start_time = time.time()
        make_map( floats_map_insts[i], export_path)
        #print("--- %s seconds ---" % (time.time() - start_time))



def make_map( float_map_insts, export_path, **kwargs): 
    """
    Main make_map wrapper handles single float function call, or float subset function call. 
    Attaches plt objects to float_map for single function calls and returns objects for set function calls. 
    """
    if "wmoID_str" in float_map_insts: 
        make_map_single(float_map_insts, export_path, **kwargs)
    else:
        return make_map_multi(float_map_insts, export_path, **kwargs)




def make_map_single(float_data, export_path, **kwargs):

    legend_size = kwargs.get('force_legend_size', None)
    if not legend_size:  
        legend_size = 200


        
    #unpack float_data
    wmoID      = float_data["wmoID_str"]
    nprof_list = float_data["NPROF_list"]
    Lat_list   = float_data['Lat_np']
    Lon_list   = float_data['Lon_np']
    date_list  = float_data['JULD_list']
    color_list = float_data["colors"]['rainbow']['hex_colors']


    
    #import bathymetry
    depths_str, shp_dict = load_bathymetry( 'https://naturalearth.s3.amazonaws.com/' +
                                            '10m_physical/ne_10m_bathymetry_all.zip')
    
   
    
    
    #limit depth ranges
    depths = depths_str.astype(int)
    depths = np.array([0, -200, -1000, -2000, -3000, -4000])
    num_depths = len(depths)
    other_depths = np.delete(depths, np.argmin(depths))
    boundaries = [min(depths)] + sorted( other_depths+0.01)  
    norm = matplotlib.colors.BoundaryNorm(boundaries, num_depths)
    blues_cm = matplotlib.colormaps['Blues_r'].resampled( num_depths)
    colors_depths = blues_cm(norm(depths))


    
    # calculate lat/ lon ranges
    # lon0/x0 lon1/x1
    x0 = min(Lon_list) -5
    x1 = max(Lon_list) +5
    y0 = max(Lat_list) +7
    y1 = min(Lat_list) -7
    # lat0/y0 lat1/y1


    # init figure and axis
    subplot_kw = {'projection': ccrs.LambertCylindrical()}
    fig, ax = plt.subplots(subplot_kw=subplot_kw, figsize=(9, 7))
    ax.set_extent([x0, x1, y0, y1], crs=ccrs.PlateCarree())  # x0, x1, y0, y1
    #[-100, -75, 35, 15]
    
    # Add each depth level
    add_bathymetry( ax, shp_dict, depths_str, colors_depths)

    #format figure
    ax.gridlines(draw_labels=True)
    ax.set_position([0.03, 0.05, 0.8, 0.8])
    ax.add_feature(cfeature.BORDERS, linestyle=':')
    fig.subplots_adjust(left=0.1, right=0.9, top=0.85, bottom=0.1)

    #add scale bar
    scale_bar_simple(ax, length = legend_size)
    
    # add depth colorbar
    add_depth_colorbar( fig, ax, norm, depths, blues_cm)

    #add cycle sidebar
    legend_colors = get_sample_prof_idx(color_list, 7)
    legend_profiles = get_sample_prof_idx( nprof_list, 7)
    add_cycle_sidebar( ax, color_list, nprof_list, legend_colors, legend_profiles,)
    
    #adding  title and dates
    add_text_title_dates( ax, legend_profiles, date_list, wmoID)


    #ploting cycle markers
    add_cycle_markers( ax, Lon_list, Lat_list, color_list)

    #add noaa logo
    add_logo( ax,)

    #misc. image generation/formating settings
    ax.set_rasterized(True)
    
    plt.savefig(f'{export_path}/Maps/{wmoID}_map.png', format='png', dpi=300)
    #plt.show()




def make_map_multi(floats_data, export_path, file_name, **kwargs):
    """
    Creates a single map with data from multiple floats.
    Returns matplotlib type plt figure

    Args:
        floats_data (list): A list of dictionaries, where each dictionary
                            contains data for a single float.
                            Each dictionary must have the following keys:
                            'wmoID', 'nprof_list', 'Lat_list', 'Lon_list',
                            'date_list', 'color_list'.
    """
    
    #setting up kwargs functionality 
    kwargs_lat_lon_import = False
    kwargs_color_import   = False
    debug_switch          = kwargs.get('force_debug',       False)
    legend_size           = kwargs.get('force_legend_size', None)
    forced_lat_range      = kwargs.get('force_lat_range',   None)
    forced_lon_range      = kwargs.get('force_lon_range',   None)
    forced_color_list     = kwargs.get('force_color_list',  None)
    max_map               = kwargs.get('max_map',           False) #bool value used to trigger format resizeing for gulf and puerto rico floats 
    file_name             = kwargs.get('file_name',         'combined_floats_map')
    
    if debug_switch: print("multi map function opened") 
    
        
    #double check kwargs typing and formatting
    if( forced_lat_range and forced_lon_range ): kwargs_lat_lon_import = True
    if kwargs_lat_lon_import and not (isinstance(forced_lat_range, list) and len(forced_lat_range) == 2):
        print("Error: 'forced_lat_range' must be a two-item list.")
        kwargs_lat_lon_import = False

    if kwargs_lat_lon_import and not (isinstance(forced_lon_range, list) and len(forced_lon_range) == 2):
        print("Error: 'forced_lon_range' must be a two-item list.")
        kwargs_lat_lon_import = False

    if kwargs_lat_lon_import and not all(isinstance(lat_lon, float) for lat_lon in forced_lat_range + forced_lon_range):
        print("Error: All Forced lat/lon range values must be floats.")
        kwargs_lat_lon_import = False

    if not legend_size:  
        legend_size = 200
    if forced_color_list: kwargs_color_import = True
    if debug_switch: print(f"kwargs lat lon verified {kwargs_lat_lon_import}")
    if debug_switch: print(f"kwargs color verified {kwargs_color_import}")

    
    
    # Consolidate lists from all floats
    all_lats = np.concatenate([float_data['Lat_np'] for float_data in floats_data.values()])
        #[lat for float_data in floats_data for lat in float_data['Lat_np']]
    all_lons = np.concatenate([float_data['Lon_np'] for float_data in floats_data.values()])
        #[lon for float_data in floats_data for lon in float_data['Lon_np']]



    
    # Import bathymetry
    depths_str, shp_dict =  load_bathymetry(
                            'https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_bathymetry_all.zip'
                            )

    #print(depths_str)
    
    # Limit depth ranges
    depths = np.array([0, -200, -1000, -2000, -3000, -4000])
    num_depths = len(depths)
    other_depths = np.delete(depths, np.argmin(depths))
    boundaries =  [min(depths)] + sorted(other_depths + 0.01) 
    #print(F"boundaries: {boundaries}")
    norm = matplotlib.colors.BoundaryNorm(boundaries, num_depths)
    blues_cm = matplotlib.colormaps['Blues_r'].resampled(num_depths)
    colors_depths = blues_cm(norm(depths))
    #print(colors_depths)
    if debug_switch: print("Map bathemetry imported")


    
    # Calculate lat/lon ranges based on all floats
    lon_range = max(all_lons) - min(all_lons)
    lat_range = max(all_lats) - min(all_lats)
    if lon_range<2: 
        lon_range = 5
    if lat_range<2: 
        lat_range = 5
        
    x0 = float ( min(all_lons) - 0.4*lon_range )
    x1 = float ( max(all_lons) + 0.4*lon_range )
    y0 = float ( min(all_lats) - 0.3*lat_range )
    y1 = float ( max(all_lats) + 0.3*lat_range )

    if(  kwargs_lat_lon_import):
        x0 = min(forced_lon_range) 
        x1 = max(forced_lon_range)  
        y0 = min(forced_lat_range) 
        y1 = max(forced_lat_range) 
   
    if debug_switch: print("map range set")


    
    # Init figure and axis
    mapproj = ccrs.LambertCylindrical() 
    dataproj = ccrs.PlateCarree()
    subplot_kw = {'projection': mapproj}
    fig, ax = plt.subplots(subplot_kw=subplot_kw, figsize=(9, 7))
    ax.set_extent([x0, x1, y0, y1], crs=dataproj)

    
    
    # Add bathymetry
    add_bathymetry(ax, shp_dict, depths_str, colors_depths)  
    if debug_switch: print("figure initalized")


    # Format figure
    ax.gridlines(draw_labels=True)
    ax.set_position([0.03, 0.05, 0.8, 0.8])
    ax.add_feature(cfeature.BORDERS, linestyle=':')
    fig.subplots_adjust(left=0.1, right=0.9, top=0.85, bottom=0.1)

    # Add scale bar
    scale_bar_simple(ax, length = legend_size)

    # Add depth colorbar
    if max_map: 
        add_depth_colorbar(fig, ax, norm, depths, blues_cm, y0=-0.1, height=.25)
    elif file_name == "gulf_floats": 
        add_depth_colorbar(fig, ax, norm, depths, blues_cm, height=.4)
    else: 
        add_depth_colorbar(fig, ax, norm, depths, blues_cm)
    
    if debug_switch: print("figure formatted")
     
    
    #Initalize group lists
    wmoID_multi = []
    nprof_list_multi = []
    date_list_multi = []
    legend_colors_multi   = []
    legend_profiles_multi = []
    color_list_multi = []

    
    # Iterate through each float's data and plot
    float_list = list(floats_data.keys())
    for float_i in float_list:
        wmoID_multi.append(      floats_data[float_i]["wmoID_str"])#floats_data[float_i]['wmoID'])    
        nprof_list             = floats_data[float_i]["NPROF_list"]#floats_data[float_i]['nprof_list']
        Lat_list               = floats_data[float_i]['Lat_np']#floats_data[float_i]['Lat_list']
        Lon_list               = floats_data[float_i]['Lon_np']#floats_data[float_i]['Lon_list']
        date_list_multi.append(  floats_data[float_i]['JULD_list'])#floats_data[float_i]['date_list'])
        color_list             = floats_data[float_i]["colors"]['rainbow']['hex_colors']#floats_data[float_i]['color_list']

        float_list_index = float_list.index(float_i)
        #Overwrite color_list if forced_color_list implmented
        if kwargs_color_import: 
            float_color = forced_color_list[float_list_index]
            color_list = [float_color] * len(color_list)
        else:
            color_list = floats_data[float_list_index ]['color_list']


        
        # Plot cycle markers
        add_cycle_markers(ax, Lon_list, Lat_list, color_list, max_map, color_lines=True,)


        
        # generate legend colors, color_list, and profiles
        legend_colors_multi.append(   get_sample_prof_idx(color_list, 7))
        legend_profiles_multi.append( get_sample_prof_idx(nprof_list, 7))
        nprof_list_multi.append(      nprof_list)
        color_list_multi.append(      color_list)
        
    if debug_switch: print("floats plotted")


    
    #Add title and date created
    add_text_title_multi(ax, max_map) #can force parameter title=
        #alternate title: f'WMOs { wmo_multi_string}' 
        ##wmo_multi_string = ', '.join(wmoID_multi)
    
    #Add Cycle sidebar

    add_cycle_sidebar_multi( ax, wmoID_multi, legend_colors_multi, legend_profiles_multi, date_list_multi, max_map, file_name)
    
    # Add NOAA logo
    add_logo(ax, max_map)

    if debug_switch: print("text, title and logo added")


    
    # Misc. image generation/formatting settings
    ax.set_rasterized(True)
    
    plt.savefig(f'{export_path}/Maps/{file_name}.png', format='png', dpi=300, bbox_inches='tight')


