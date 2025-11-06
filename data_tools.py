#!/usr/bin/env python
# coding: utf-8

# In[21]:


import urllib
import os
import glob
import xarray as xr
import pandas as pd
import bgcargo_color_functions as bgc_colors

# ### gb & df import and viewing functions



def get_nc(wmo, filetype):
    """
    Given a WMO, and optional filetype argument (default values Sprof.nc)
    Download the single specified file from the GDAC. 
    """
    filename = "{}_{}".format(wmo, filetype)
    standard_url = "https://data-argo.ifremer.fr/dac/aoml/{}/{}".format(wmo, filename)

    with urllib.request.urlopen(standard_url) as response, open(filename, "wb") as out:
        out.write(response.read())
    return filename




def decode_df_utf8( df):
    for col, dtype in df.dtypes.items():
        if dtype == object:
            df[col] = ( df[col].apply(lambda x: x.decode('utf-8', errors='ignore') if isinstance( x, bytes) else x)
                               .astype("string") )
    return df




def load_sprof( wmo, filetype="Sprof.nc", force_debug=False):
    """
    Given a WMO, Use Xarray to extract netCDF data into seperate data frames define by the variable dimensions.
    """
    sprof = get_nc( wmo, filetype)
    ds = xr.open_dataset( sprof) 

    NPROF_vars = []
    NPROF_NLEVEL_vars = []
    NPROF_NPARAM_vars = []
    NPROF_NCALIB_NPARAM_vars = []
    
    
    for var in ds.data_vars: 
        dims = ds[var].dims
        if dims == ("N_PROF",):
            NPROF_vars.append(var)
        elif dims == ("N_PROF", "N_LEVELS"): 
            NPROF_NLEVEL_vars.append(var)
        elif dims == ("N_PROF", "N_PARAM",): 
            NPROF_NPARAM_vars.append(var)
        elif dims == ("N_PROF", "N_CALIB", "N_PARAM",):
            NPROF_NCALIB_NPARAM_vars.append(var)

    df_NPROF = ds[NPROF_vars].to_dataframe().reset_index()
    df_NPROF = decode_df_utf8( df_NPROF)
    if(force_debug): print(f"\tdf_NPROF.head():\n{df_NPROF.head()}")

    df_NPROF_NLEVEL = ds[NPROF_NLEVEL_vars].to_dataframe().reset_index()
    df_NPROF_NLEVEL = decode_df_utf8( df_NPROF_NLEVEL)
    if(force_debug): print(f"\tdf_NPROF_NLEVEL.head():\n{df_NPROF_NLEVEL.head()}")

    df_NPROF_NPARAM = ds[NPROF_NPARAM_vars].to_dataframe().reset_index()
    df_NPROF_NPARAM = decode_df_utf8( df_NPROF_NPARAM)
    df_NPROF_NPARAM["STATION_PARAMETERS"] = df_NPROF_NPARAM["STATION_PARAMETERS"].str.replace(" ", "")
    if(force_debug): print(f"\tdf_NPROF_NPARAM.head():\n{df_NPROF_NPARAM.head()}")

    df_SCI_CALIB = ds[NPROF_NCALIB_NPARAM_vars].to_dataframe().reset_index()
    df_SCI_CALIB = decode_df_utf8( df_SCI_CALIB)
    if(force_debug): print(f"df_SCI_CALIB.head()): \n{df_SCI_CALIB.head()}")
    
    data_map = { "wmoID_str":           wmo,
                 "NPROF_df":            df_NPROF,
                 "NPROF_NLEVEL_df":     df_NPROF_NLEVEL, 
                 "NPROF_NPARAM_df":     df_NPROF_NPARAM, 
                 "SCI_CALIB_df":        df_SCI_CALIB,
                 "NPROF_list":          df_NPROF["N_PROF"].tolist(),
                 "Lat_np":              df_NPROF["LATITUDE"].to_numpy(),
                 "Lon_np":              df_NPROF["LONGITUDE"].to_numpy(),
                 "JULD_list":           df_NPROF["JULD"].tolist(),
               }
    
    return data_map




def get_df(wmo, filetype="Sprof.nc"):
    """
    Given a WMO, and optional filetype argument (default values Sprof.nc)
    Use Xarray to extract netCDF data. 
    """
    sprof = get_nc(wmo, filetype)
    #print(sprof)
    ds = xr.open_dataset(sprof)
    df = ds.to_dataframe().reset_index()

    #utf-8 decoding
    for col, dtype in df.dtypes.items():
        if dtype == object:
                df[col] = ( df[col]
                            .str.decode('utf-8', errors='ignore')
                            .fillna(df[col])
                            .infer_objects(copy=False)
                            )
    
    df = df.drop_duplicates() 
    return df


# ### helper functions




def add_param_list( float_map, dropNone=True):
    """
    Given a float map add the contents of "STATION_PARAMETERS" as a list of Strings for every wmoID: data_map pair
    """
    for k in float_map.keys(): 
        param_list = float_map["4903622"]["NPROF_NPARAM_df"]["STATION_PARAMETERS"].unique().tolist()
        param_list = [s.replace(" ", "") for s in param_list]
        if dropNone: param_list= [param for param in param_list if param]
        float_map[k]["param_list"] = param_list





def add_JULD_delta( float_map):
    """
    Given a float map use the contents of "JULD" to calculate the timedelta between each profile and add 
    it as an additonal column in NPROF_df for every wmoID: data_map pair.
    """
    for k in float_map.keys(): 
        float_map[k]["NPROF_df"]["JULD_diff"] = float_map[k]["NPROF_df"]["JULD"].diff()




def add_data_mode( float_map): 
    """
    Given a float map, extract the contents of 'PARAMETER_DATA_MODE' and return the highest level data flag. 
    i.e. 'D' > 'A' > 'R' 
    """
    for f in float_map.keys():
        float_map[f]["PDM_best_map"] = {}
        float_map[f]["PDM_MAP"] = {}
        for p in float_map[f]['param_list']: 
            float_map[f]["PDM_MAP"][p] = {}
            gb = float_map[f]['NPROF_NPARAM_df'].groupby('STATION_PARAMETERS')
            param_group = gb.get_group(p)
            PDM_list = param_group["PARAMETER_DATA_MODE"].unique().tolist()
            if 'D' in PDM_list:
                float_map[f]["PDM_best_map"][p] = "D"
            elif 'A' in PDM_list:
                float_map[f]["PDM_best_map"][p] = "A"
            elif 'R' in PDM_list: 
                float_map[f]["PDM_best_map"][p] = "R"
            else: 
                float_map[f]["PDM_best_map"][p] = ""
            for n in float_map[f]['NPROF_list']:
                result = param_group[param_group['N_PROF']==n]['PARAMETER_DATA_MODE'] 
                if result.empty:
                    float_map[f]["PDM_MAP"][p][n] = ""
                else: 
                    float_map[f]["PDM_MAP"][p][n] = result.iloc[0]
            





def add_activity_status( float_map, missing_prof_threshold= 3,force_debug=False):
    current_timestamp = pd.Timestamp.now()
    for f in float_map.keys():
        last_profile_timestamp = float_map[f]["NPROF_df"]["JULD"].iloc[-1]
        last_profile_timedelta = float_map[f]["NPROF_df"]["JULD_diff"].iloc[-1]
        time_since_last_transmission = current_timestamp - last_profile_timestamp
        rounded_time_since_last_transmission = float(time_since_last_transmission.total_seconds() / 86400)
        
        if time_since_last_transmission > last_profile_timedelta*missing_prof_threshold: 
            float_map[f]["activity_status"] = "Inactive"
        elif time_since_last_transmission <= last_profile_timedelta*1.15: 
            float_map[f]["activity_status"] = "Active"
        else: 
            float_map[f]["activity_status"] = F"Overdue (~{rounded_time_since_last_transmission:.1f} days)"
        
        if(force_debug):
            print(f"WMO: {f}")
            print(f"\tcurrent_timestamp: {current_timestamp}")
            print(f"\tlast_profile_timestamp: {last_profile_timestamp}")
            print(f"\ttime_since_last_transmission: {time_since_last_transmission}")
            print(f"\tlast_profile_timedelta: {last_profile_timedelta}")
            print(f"\tactive?: {float_map[f]['activity_status']}")
    
def add_colors( float_map, color_scale="rainbow"):
    for f in float_map.keys():
        if "colors" not in float_map[f]:
            float_map[f]["colors"]={}
        if color_scale not in float_map[f]["colors"]:
            float_map[f]["colors"][color_scale] ={}
        float_map[f]["colors"][color_scale]["rgb_colors"] = bgc_colors.get_color_scale_rgb( len(float_map[f]['NPROF_list']) , color_scale)
        float_map[f]["colors"][color_scale]["hex_colors"] = [bgc_colors.rgb_to_hex(c) for c in float_map[f]["colors"][color_scale]["rgb_colors"]] 
        float_map[f]["colors"][color_scale]["plotly_colors"] = bgc_colors.rgb_to_plotly_colorscale(float_map[f]["colors"][color_scale]["rgb_colors"])
    



def preview_df( df): 
    """
    Given a data frame display upto 200 rows and all columns.
    """
    with pd.option_context(
        'display.max_rows', 200,
        'display.min_rows', 50,
        'display.max_columns', None): display(df)





def preview_gb(gb, group_key=0):
    """
    Given a (pandas) group by object, and a group key/index.
    Display upto 200 rows and all columns of the specificed group by object.
    """
    with pd.option_context(
        'display.max_rows', 200,
        'display.min_rows', 50,
        'display.max_columns', None): display(gb.get_group(group_key))




def get_B_nc(wmo, unique_profs): 
    """
    Given a WMO. 
    Create a directory if one does not already exist. 
    Download all the BR or BD files from the GDAC.
    """
    files_downloaded = [ ]
    os.chdir('/Users/madison.soden/BGCARGO_work/core_vis_project_ipynb')
    
    dir_exists = os.path.exists(os.path.join(os.getcwd(), f'{wmo}'))
    if not dir_exists:
        os.makedirs(os.path.join(os.getcwd(), f'{wmo}'))

    os.chdir(f"{wmo}")  

    
    for prof_num in unique_profs:
        prof_string = f"{(prof_num+1):03}"
        
        standard_url = "https://data-argo.ifremer.fr/dac/aoml/{}/profiles/".format(wmo) 
        try:
            BD_filename = "BD{}_{}.nc".format(wmo, prof_string)
            BD_url = standard_url + "BD{}_{}.nc".format(wmo, prof_string)
            #print(f"{prof_num} \n  {BD_filename} \n  {BD_url}")
            with urllib.request.urlopen(BD_url) as response, open(BD_filename, "wb") as out:
                out.write(response.read())
            files_downloaded.append(BD_filename)
        except: 
            BR_filename = "BR{}_{}.nc".format(wmo, prof_string)
            BR_url = standard_url + BR_filename
            #print(f"{prof_num} \n  {BR_filename} \n  {BR_url}")
            with urllib.request.urlopen(BR_url) as response, open(BR_filename, "wb") as out:
                out.write(response.read())
            files_downloaded.append(BR_filename)
            
    os.chdir("../") 
    return files_downloaded




#def load_Bnc( fileName, param_List): #DRAFT
#    """
#    Example function call: 
#        df = load_sprof("/Users/madison.soden/Downloads/2904010_Sprof.nc", ["DOXY"])
#    """
#    #loading relevant sprof into pandas array
#    ds = xr.open_dataset(fileName, drop_variables=["DATA_TYPE", "HANDBOOK_VERSION", "HISTORY_SOFTWARE", "HISTORY_SOFTWARE_RELEASE", 
#                                                   "HISTORY_REFERENCE", "HISTORY_DATE", "REFERENCE_DATE_TIME", "DATE_CREATION", "HISTORY_ACTION",
#                                                   "HISTORY_QCTEST", "HISTORY_START_PRES", "HISTORY_STOP_PRES", "PI_NAME", "PROJECT_NAME", "SCIENTIFIC_CALIB_COEFFICIENT"
#                                                   "SCIENTIFIC_CALIB_EQUATION", 'PLATFORM_TYPE', 'FLOAT_SERIAL_NO', 'FIRMWARE_VERSION', 'WMO_INST_TYPE', 'JULD', 
#                                                   'JULD_QC', 'JULD_LOCATION', 'LATITUDE', 'LONGITUDE', 'POSITION_QC', 'POSITIONING_SYSTEM', 'VERTICAL_SAMPLING_SCHEME',
#                                                   'DIRECTION', 'DATA_CENTRE', 'DC_REFERENCE', 'SCIENTIFIC_CALIB_EQUATION', 'SCIENTIFIC_CALIB_COEFFICIENT', 'SCIENTIFIC_CALIB_COMMENT', 
#                                                   'SCIENTIFIC_CALIB_DATE', 'HISTORY_INSTITUTION', 'HISTORY_STEP', 'HISTORY_PARAMETER', 'HISTORY_PREVIOUS_VALUE'])
#
#    
#    keep_column_list = ['N_PROF', 'N_LEVELS', 'PRES', 'PRES_ADJUSTED'] ,
#    for p in param_List:
#        keep_column_list.append(p)
#        keep_column_list.append(p+"_QC")
#        keep_column_list.append(p+"_ADJUSTED")
#        keep_column_list.append(p+"_ADJUSTED_QC")
#        keep_column_list.append(p+"_ADJUSTED_ERROR")
#    
#    # convert to pandas df
#    df = ds.to_dataframe().reset_index()
#        #print(df.columns)
#    
#    df_Bnc = df.reindex(columns= keep_column_list)
#    #df = df.reindex(columns=df.columns.union(["PRES_ADJUSTED", "PRES_ADJUSTED_QC", ...]))
#        #print(df_sprof.head(25))
#    df_Bnc = df_Bnc.loc[df_Bnc["DOXY"].notna()]
#    df_Bnc = df_Bnc.drop_duplicates()
#    
#    return df_Bnc


# In[ ]:




