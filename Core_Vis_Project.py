#!/usr/bin/env python
# coding: utf-8

# ### Imports, version checking, global declarations 

# In[14]:


#basic libraries
import importlib
import time
import os
import glob
#import urllib
import netCDF4
#import xarray as xr
import pandas as pd
import numpy as np
import netCDF4
from datetime import datetime
from IPython.display import display

#image/ploting libraries
import plotly
import gsw
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib
import matplotlib.pyplot as plt
from PIL import Image

#custom libraries
import bgcargo_color_functions as bgc_colors
import bgcargo_conversion_maps as bgc_conversion
import data_tools as data_tools
import GDAC_file_info as make_GDAC
import DMQC_Status as DMQC
import make_T_S as make_T_S
import make_profile_plots as prof_plots
import make_last_profile as last_prof

#global settings
pd.options.mode.copy_on_write = True

# Verify working directory and plotly version
os.chdir('/Users/madison.soden/BGCARGO_work/core_vis_project_ipynb')
print("Working directory:", os.getcwd())
print(f"Plotly Version = {plotly.__version__}")


# In[15]:


WMO_list_active    = [ "4903622", "7901009", "2904010", "2904011", "6999992", "4903904"] 
WMO_list_inactive  = [ "4903624", "4903625"] 
WMO_list_gulf      = [ "4903622", "4903624", "4903625", "7901009", "2904010", "2904011"] 
WMO_list_caribbean = [ "6999992", "4903904"] 


# In[3]:


export_figs=True
export_path="Pictures" # "./Pictures"
params_to_run = ['PRES', 'TEMP', 'PSAL', 'DOXY', 'BBP700', 'CHLA', 'PH_IN_SITU_TOTAL', 'NITRATE']


# ### Make float data

# In[4]:


#float dictonary structure refference:
###data_map = { "wmoID_str":           wmo,
###             "NPROF_df":            df_NPROF,
###             "NPROF_NLEVEL_df":     df_NPROF_NLEVEL, 
###             "NPROF_NPARAM_df":     df_NPROF_NPARAM, 
###             "SCI_CALIB_df":        df_SCI_CALIB,
###             "NPROF_list":          df_NPROF["N_PROF"].tolist(),
###             "Lat_np":              df_NPROF["LATITUDE"].to_numpy(),
###             "Lon_np":              df_NPROF["LONGITUDE"].to_numpy(),
###             "JULD_list":           df_NPROF["JULD"].tolist(),

import data_tools
importlib.reload(data_tools) #Jupyter Notebook specific lines to avoid having to restart kernel to load module updates

float_map = {}
for wmoID in WMO_list_active+WMO_list_inactive: #["4903622", "7901009"]:
    data_map = data_tools.load_sprof( wmoID, ) #force_debug=True)
    float_map[wmoID] = data_map

data_tools.add_param_list( float_map)  
data_tools.add_JULD_delta( float_map)  #float_map["4903622"]["NPROF_df"]["JULD_diff"].iloc[-1]-> 5 days 08:16:06.000881664
data_tools.add_data_mode(  float_map)  #float_map["4903622"]["PDM_best_map"]["NITRATE"] -> 'D' 
                                       #float_map["4903622"]["PDM_MAP"]["NITRATE"][12] -> "A"
data_tools.add_activity_status( float_map, missing_prof_threshold= 3) 
                                       #float_map["4903622"]['activity_status'] -> "Inactive", "Active", or "Overdue"
data_tools.add_colors( float_map, color_scale="rainbow") 


# In[10]:


#%store float_map


# In[5]:


#print("4903622/24/25: R/V Ronald H. Brown") 
#print("7901009: R/V Unknown")
#print("2904010/2904011/6999992/4903904: R/V Gunter")
#print("")
#
#for f in float_map.keys(): 
#    print(f)
#    age = float_map[f]["NPROF_df"]["JULD"].iloc[-1] - float_map[f]["NPROF_df"]["JULD"].iloc[0]
#    decimal_years = age/ pd.Timedelta(days=365.25)
#    print(f"Age: {decimal_years:.2f} years")
#    print(f"Deployed: {float_map[f]['NPROF_df']['JULD'].iloc[0].strftime('%Y-%m-%d')}")
#    print(f"Latitude: {float_map[f]['Lat_np'][0]}")
#    print(f"Longitude: {float_map[f]['Lon_np'][0]}")


# ### Last Profile Plots

# In[16]:


for f in float_map.keys():
    fig = last_prof.make_latest_profile_fig( float_map[f], color_scheme)
    if export_figs: 
        fig.write_image( 
            f"{export_path}/{f}/{f}_latest_prof.png",
            format="png", width=1600, height=800, scale=2 )


# ### DMQC Status figure declaration and initalization

# In[6]:


import DMQC_Status as DMQC
importlib.reload(DMQC) #Jupyter Notebook specific lines to avoid having to restart kernel to load module updates

for f in float_map.keys():
    print(f"Running WMO: {f}")
    float_map[f]["DMQC_status_fig"]=DMQC.make_DMQC_STATUS_fig( float_map[f], show_grid=False)
    
for f in float_map.keys():
    float_map[f]["DMQC_status_fig"].show()
    if export_figs: 
        float_map[f]["DMQC_status_fig"].write_image( f"{export_path}/{f}/{f}_DMQC_status.png",
            format="png", width=800, height=800, scale=2 )


# ### {PARAM}_Multicycle, {PARAM}_QC, and {PARAM}_Anomoly generation and export

# In[7]:


import make_profile_plots as prof_plots
importlib.reload(prof_plots) #Jupyter Notebook specific lines to avoid having to restart kernel to load module updates

color_scheme="rainbow"
slow_debug = False

for f in float_map.keys():
    wmo = float_map[f]["wmoID_str"]
    for PARAM in params_to_run: 
        print(f"Run {f}, {PARAM}")
        Param_fig   = prof_plots.make_PARAM_PRES_fig(    float_map[f], PARAM, color_scheme)
        Param_qc_fig= prof_plots.make_PARAM_QC_fig(    float_map[f], PARAM)
        Anomoly_fig = prof_plots.make_PARAM_Anomoly_fig( float_map[f], PARAM, color_scheme)
        if export_figs: 
            Param_fig.write_image( f"{export_path}/{wmo}/{wmo}_{PARAM}_multi_prof.png", 
                                   format="png", width=800, height=800, scale=2 )
            if slow_debug: time.sleep(1)  #Jupyter Notebook specific delay to prevent browser overload
            print(f"{f}, {PARAM}, normal fig")
            Param_qc_fig.write_image( f"{export_path}/{wmo}/{wmo}_{PARAM}_qc.png", 
                                   format="png", width=800, height=800, scale=2 )
            if slow_debug: time.sleep(1)  #Jupyter Notebook specific delay to prevent browser overload
            print(f"{f}, {PARAM}, qc fig")
            Anomoly_fig.write_image( f"{export_path}/{wmo}/{wmo}_{PARAM}_multi_anomoly.png", 
                                   format="png", width=800, height=800, scale=2 )
            if slow_debug: time.sleep(1)  #Jupyter Notebook specific delay to prevent browser overload
            print(f"{f}, {PARAM}, anomoly fig")


# ### Maps generation and export

# In[8]:


import make_map as make_map
importlib.reload(make_map) #Jupyter Notebook specific lines to avoid having to restart kernel to load module updates

wmo_subset_max = ["4903622", "7901009", "2904010", "2904011", "6999992", "4903904"]
forced_color_list_max = [ "#551153", "#d300c9", "#3a00db", "#0e3724", "#d3c334", "#e16203"]
wmo_subset_gulf = ["4903622", "7901009", "2904010", "2904011"]
wmo_subset_caribbean = ["6999992", "4903904"]
forced_color_list_g = ["#551153", "#d300c9", "#3a00db", "#0e3724"]
forced_color_list_c = [ "#d3c334", "#e16203"]

make_map.make_max_map(float_map, wmo_subset_max, export_path, forced_color_list_max)
                                      
make_map.make_gulf_caribbean_maps( float_map, wmo_subset_gulf, wmo_subset_caribbean, export_path, forced_color_list_g, forced_color_list_c)

make_map.make_all_single_maps(float_map, export_path)
#make_all_single_maps(floats_data_c)
#make_all_single_maps(floats_data_inactive)


# ### Making T-S figure funtion declaration and calls

# In[ ]:


importlib.reload(make_T_S) #Jupyter Notebook specific lines to avoid having to restart kernel to load module updates

potential_density_anomaly="0" #potential_density_anomaly="0", "1000", "2000"
color_scheme="rainbow"
slow_debug = False

for f in float_map.keys():
    wmo = float_map[f]["wmoID_str"]
    t_s_fig = make_T_S.make_Temp_PSAL_fig( float_map[f], color_scheme, potential_density_anomaly) 
    t_s_fig.show()
    print(f"Run {f}, make temp_sal")
    if export_figs: 
        t_s_fig.write_image( f"{export_path}/{wmo}/{wmo}_t_s_{potential_density_anomaly}_plot.png", 
                               format="png", width=800, height=800, scale=2 )
        if slow_debug: time.sleep(1) #Jupyter Notebook specific delay to prevent browser overload


# ### Initalizing and declaring GDAC file info

# In[39]:


import data_tools as data_tools
importlib.reload(data_tools) #Jupyter Notebook specific lines to avoid having to restart kernel to load module updates
importlib.reload(make_GDAC) #Jupyter Notebook specific lines to avoid having to restart kernel to load module updates

redownload=False
B_download_dir_path = '/Users/madison.soden/BGCARGO_work/core_vis_project_ipynb'
noaa_icon_png_path = "/Users/madison.soden/Pictures/noaa_25_logo3.png"
os.chdir(B_download_dir_path)

for f in float_map.keys():
    gdac_file_info_fig= make_GDAC.make_GDAC_file_info_fig( float_map[f], B_download_dir_path, noaa_icon_png_path , redownload, show_grid=True)
    gdac_file_info_fig.show()
    if export_figs: 
        gdac_file_info_fig.write_image( f"{export_path}/{f}/{f}_DMQC_status.png",
            format="png", width=800, height=800, scale=2 )


# In[ ]:




